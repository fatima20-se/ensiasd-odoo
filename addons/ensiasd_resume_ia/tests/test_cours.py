
import base64
import pypdf
from unittest.mock import patch, MagicMock
from io import BytesIO

from odoo.exceptions import ValidationError, AccessError, UserError
from odoo.tests.common import TransactionCase


class TestCours(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        Filiere = cls.env['ensiasd.filiere']
        cls.gi = Filiere.create({
            'name': 'Génie Informatique',
            'code': 'GI'
        })
        cls.ia = Filiere.create({
            'name': 'Intelligence Artificielle',
            'code': 'IA'
        })

        g_prof = cls.env.ref('ensiasd_gestion.group_professeur')
        g_etu = cls.env.ref('ensiasd_gestion.group_etudiant')

        cls.prof = cls.env['res.users'].create({
            'name': 'Prof Cours',
            'login': 'prof_cours',
            'group_ids': [(4, g_prof.id)]
        })
        cls.autre_prof = cls.env['res.users'].create({
            'name': 'Autre Prof',
            'login': 'autre_prof',
            'group_ids': [(4, g_prof.id)]
        })
        cls.etu_user = cls.env['res.users'].create({
            'name': 'Etudiant Cours',
            'login': 'etu_cours',
            'group_ids': [(4, g_etu.id)]
        })

        cls.env['ensiasd.etudiant'].create({
            'name': 'Etudiant Cours',
            'cne': 'C1',
            'filiere_id': cls.gi.id,
            'user_id': cls.etu_user.id
        })

        Module = cls.env['ensiasd.module']
        cls.mod_gi = Module.create({
            'name': 'Algorithmique',
            'code': 'ALG',
            'filiere_id': cls.gi.id,
            'enseignant_ids': [(4, cls.prof.id)]
        })
        cls.mod_ia = Module.create({
            'name': 'Deep Learning',
            'code': 'DL',
            'filiere_id': cls.ia.id,
            'enseignant_ids': [(4, cls.prof.id)]
        })

    def _cours(self, module, **kw):
        vals = {
            'name': 'Cours test',
            'module_id': module.id,
            'professeur_id': self.prof.id
        }
        vals.update(kw)
        return self.env['ensiasd.cours'].create(vals)

    def test_generation_resume(self):
        cours = self._cours(self.mod_gi)
        Cours = type(cours)

        with patch.object(
            Cours, '_extraire_texte',
            return_value='Texte du cours'
        ), patch.object(
            Cours, '_appeler_llm',
            return_value=('modele-test', 'Résumé test')
        ):
            cours.action_generer_resume()

        self.assertEqual(cours.etat, 'genere')
        self.assertEqual(cours.resume, 'Résumé test')

    def test_erreur_sans_fichier(self):
        cours = self._cours(self.mod_gi)
        cours.action_generer_resume()
        self.assertEqual(cours.etat, 'erreur')

    def test_professeur_hors_module(self):
        with self.assertRaises(ValidationError):
            self._cours(
                self.mod_gi,
                professeur_id=self.autre_prof.id
            )

    def test_etudiant_voit_sa_filiere_et_resumes_generes(self):
        visible = self._cours(
            self.mod_gi,
            etat='genere',
            resume='ok'
        )
        self._cours(self.mod_gi, etat='brouillon')
        self._cours(
            self.mod_ia,
            etat='genere',
            resume='autre filière'
        )

        vus = self.env['ensiasd.cours'].with_user(
            self.etu_user
        ).search([])

        self.assertEqual(vus, visible)

    def test_decoupage_cours_long(self):
        texte = 'A' * 17000

        morceaux = self.env['ensiasd.cours']._decouper(
            texte, taille=8000
        )

        self.assertEqual(len(morceaux), 3)
        self.assertEqual(
            [len(m) for m in morceaux],
            [8000, 8000, 1001]
        )

    def test_decoupage_conserve_le_texte(self):
        texte = 'Introduction\nChapitre 1\nChapitre 2'

        morceaux = self.env['ensiasd.cours']._decouper(texte)

        self.assertEqual(''.join(morceaux), texte + '\n')

    def test_retry_erreurs_429_et_503(self):
        params = self.env['ir.config_parameter'].sudo()
        params.set_param(
            'ensiasd_resume_ia.api_url',
            'https://example.com/chat/completions'
        )
        params.set_param(
            'ensiasd_resume_ia.api_key',
            'test-key'
        )
        params.set_param(
            'ensiasd_resume_ia.model',
            'modele-test'
        )

        reponse_ok = MagicMock()
        reponse_ok.status_code = 200
        reponse_ok.json.return_value = {
            'choices': [{
                'message': {'content': 'Résumé réussi'}
            }]
        }

        for statut, entetes, delai in [(429, {'Retry-After': '0'}, 0.0), (503, {}, 1)]:
            with self.subTest(statut=statut):
                reponse_erreur = MagicMock(status_code=statut, headers=entetes)
                with patch(
                    'requests.post', side_effect=[reponse_erreur, reponse_ok]
                ) as appel, patch('time.sleep') as attente:
                    modele, resume = self.env['ensiasd.cours']._appeler_llm('Texte du cours')

                self.assertEqual(modele, 'modele-test')
                self.assertEqual(resume, 'Résumé réussi')
                self.assertEqual(appel.call_count, 2)
                attente.assert_called_once_with(delai)

    def test_etudiant_ne_peut_pas_lire_pdf(self):
        cours = self._cours(self.mod_gi)

        with self.assertRaises(AccessError):
            cours.with_user(self.etu_user).fichier

    def test_erreur_serveur_ia(self):
        params = self.env['ir.config_parameter'].sudo()
        params.set_param(
            'ensiasd_resume_ia.api_url',
            'https://example.com/chat/completions'
        )
        params.set_param(
            'ensiasd_resume_ia.model',
            'modele-test'
        )

        reponse = MagicMock()
        reponse.status_code = 500
        reponse.raise_for_status.side_effect = (
            __import__('requests').exceptions.HTTPError(
                'Erreur serveur'
            )
        )

        with patch('requests.post', return_value=reponse):
            with self.assertRaises(UserError):
                self.env['ensiasd.cours']._appeler_llm(
                    'Texte du cours'
                )

    def test_extraction_pdf_avec_texte(self):
        cours = self._cours(
            self.mod_gi,
            fichier=base64.b64encode(
                b'pdf-factice'
            ).decode()
        )

        with patch.object(
            pypdf.PdfReader,
            '__init__',
            return_value=None
        ), patch.object(
            pypdf.PdfReader,
            'pages',
            new_callable=lambda: property(
                lambda self: [
                    MagicMock(
                        extract_text=lambda: 'Introduction au cours'
                    )
                ]
            )
        ):
            texte = cours._extraire_texte()

        self.assertEqual(texte, 'Introduction au cours')

    def test_extraction_pdf_sans_texte(self):
        cours = self._cours(
            self.mod_gi,
            fichier=base64.b64encode(
                b'pdf-factice'
            ).decode()
        )

        with patch.object(
            pypdf.PdfReader,
            '__init__',
            return_value=None
        ), patch.object(
            pypdf.PdfReader,
            'pages',
            new_callable=lambda: property(
                lambda self: [
                    MagicMock(extract_text=lambda: '')
                ]
            )
        ):
            with self.assertRaises(UserError):
                cours._extraire_texte()
