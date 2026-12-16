import base64
import io
import logging
import time
import requests
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)

CHUNK_CHARS = 8000
SYSTEM_PROMPT = (
    'Tu es un assistant pédagogique. Tu résumes des supports de cours en français, '
    'de façon fidèle : tu n’ajoutes aucune information absente du texte.'
)
GROUPE_PROF = 'ensiasd_gestion.group_professeur'
ERREURS_TEMPORAIRES = {
    None: 'Le service IA a dépassé le délai de réponse.',
    429: 'Le service IA a atteint sa limite de requêtes.',
    502: 'Le service IA est temporairement indisponible (HTTP 502).',
    503: 'Le service IA est temporairement indisponible (HTTP 503).',
    504: 'Le service IA a dépassé le délai de réponse (HTTP 504).',
}


class Cours(models.Model):
    _name = 'ensiasd.cours'
    _description = 'Cours avec résumé IA'
    _order = 'create_date desc'

    name = fields.Char('Titre du cours', required=True)
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    filiere_id = fields.Many2one(
        related='module_id.filiere_id', store=True, string='Filière')
    professeur_id = fields.Many2one(
        'res.users', 'Professeur', required=True,
        default=lambda self: self.env.user)
    fichier = fields.Binary('Support (PDF)', attachment=True, groups=GROUPE_PROF)
    fichier_nom = fields.Char('Nom du fichier', groups=GROUPE_PROF)
    resume = fields.Text('Résumé')
    etat = fields.Selection(
        [('brouillon', 'Brouillon'), ('genere', 'Résumé généré'),
         ('erreur', 'Erreur')],
        default='brouillon', required=True)
    message_erreur = fields.Text('Message d’erreur', readonly=True, groups=GROUPE_PROF)
    modele_ia = fields.Char('Modèle utilisé', readonly=True, groups=GROUPE_PROF)
    date_resume = fields.Datetime('Date du résumé', readonly=True)

    @api.constrains('professeur_id', 'module_id')
    def _check_professeur(self):
        for rec in self:
            if rec.professeur_id not in rec.module_id.enseignant_ids:
                raise ValidationError('Ce professeur n’enseigne pas ce module.')

    # ---------- extraction du texte ----------
    def _extraire_texte(self):
        self.ensure_one()
        if not self.fichier:
            raise UserError('Déposez d’abord un fichier PDF.')
        try:
            from pypdf import PdfReader
        except ImportError:
            raise UserError('La bibliothèque pypdf n’est pas installée dans le conteneur Odoo.')
        try:
            reader = PdfReader(io.BytesIO(base64.b64decode(self.fichier)))
            texte = '\n'.join((p.extract_text() or '') for p in reader.pages).strip()
        except Exception as e:
            raise UserError('Impossible de lire ce PDF : %s' % e)
        if not texte:
            raise UserError('Aucun texte extrait : le PDF est peut-être scanné (OCR nécessaire).')
        return texte

    @staticmethod
    def _decouper(texte, taille=CHUNK_CHARS):
        morceaux, courant = [], ''
        for para in texte.split('\n'):
            while len(para) > taille:
                if courant:
                    morceaux.append(courant)
                    courant = ''
                morceaux.append(para[:taille])
                para = para[taille:]
            if len(courant) + len(para) + 1 > taille and courant:
                morceaux.append(courant)
                courant = ''
            courant += para + '\n'
        if courant.strip():
            morceaux.append(courant)
        return morceaux

    # ---------- appel au modèle d'IA ----------
    def _appeler_llm(self, prompt):
        param = self.env['ir.config_parameter'].sudo()
        url = param.get_param('ensiasd_resume_ia.api_url')
        cle = param.get_param('ensiasd_resume_ia.api_key', '')
        modele = param.get_param('ensiasd_resume_ia.model')

        if not url or not modele:
            raise UserError(
                'Configuration IA manquante : définissez les paramètres système '
                'ensiasd_resume_ia.api_url et ensiasd_resume_ia.model '
                '(et ensiasd_resume_ia.api_key si le service en demande une).')

        entetes = {'Content-Type': 'application/json'}
        if cle:
            entetes['Authorization'] = 'Bearer ' + cle

        corps = {
            'model': modele,
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': prompt},
            ],
            'temperature': 0.2,
        }

        for tentative in range(3):
            try:
                rep = requests.post(
                    url, headers=entetes, json=corps, timeout=(5, 25)
                )
            except requests.exceptions.Timeout:
                rep = None
            except requests.exceptions.RequestException:
                raise UserError('Impossible de joindre le service IA.') from None

            statut = rep.status_code if rep is not None else None
            if statut in ERREURS_TEMPORAIRES:
                secondes = 2 ** tentative
                attente = rep.headers.get('Retry-After') if rep is not None else None
                if attente:
                    try:
                        secondes = max(0.0, float(attente))
                    except ValueError:
                        pass
                if tentative == 2 or secondes > 5:
                    raise UserError(ERREURS_TEMPORAIRES[statut] + ' Réessayez dans quelques instants.')
                _logger.info('Service IA (%s), nouvel essai dans %s s.', statut or 'délai', secondes)
                time.sleep(secondes)
                continue

            try:
                rep.raise_for_status()
            except requests.exceptions.RequestException:
                raise UserError(
                    'Le service IA a renvoyé une erreur HTTP %s.' % statut
                ) from None
            try:
                resume = rep.json()['choices'][0]['message']['content']
            except (KeyError, IndexError, TypeError, ValueError):
                raise UserError('Réponse inattendue du modèle d’IA.') from None
            if not isinstance(resume, str) or not resume.strip():
                raise UserError('Le modèle d’IA n’a renvoyé aucun résumé.')
            return modele, resume.strip()

    # ---------- action du bouton ----------
    def action_generer_resume(self):
        for cours in self:
            try:
                texte = cours._extraire_texte()
                morceaux = cours._decouper(texte)
                if len(morceaux) == 1:
                    modele, resume = cours._appeler_llm(
                        'Résume ce cours en français : un court paragraphe '
                        'd’introduction, puis les points clés en liste, puis les '
                        'définitions importantes.\n\n' + morceaux[0])
                else:
                    partiels = []
                    for morceau in morceaux:
                        modele, partiel = cours._appeler_llm(
                            'Résume fidèlement cette partie d’un cours en '
                            'français :\n\n' + morceau)
                        partiels.append(partiel)
                    modele, resume = cours._appeler_llm(
                        'Voici les résumés des parties d’un même cours. Fusionne-les '
                        'en un résumé structuré en français : introduction, points '
                        'clés en liste, définitions importantes.\n\n'
                        + '\n\n'.join(partiels))
                cours.write({
                    'resume': resume,
                    'etat': 'genere',
                    'message_erreur': False,
                    'modele_ia': modele,
                    'date_resume': fields.Datetime.now(),
                })
            except UserError as e:
                cours.write({'etat': 'erreur', 'message_erreur': str(e)})
                _logger.warning('Résumé impossible pour le cours %s : %s', cours.id, e)
        return True
