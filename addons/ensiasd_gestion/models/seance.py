from odoo import api, fields, models
from odoo.exceptions import ValidationError

JOURS = [('0', 'Lundi'), ('1', 'Mardi'), ('2', 'Mercredi'),
         ('3', 'Jeudi'), ('4', 'Vendredi'), ('5', 'Samedi')]


class Seance(models.Model):
    _name = 'ensiasd.seance'
    _description = 'Séance d’enseignement'
    _order = 'jour, heure_debut'

    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    filiere_id = fields.Many2one(
        related='module_id.filiere_id', store=True, string='Filière')
    professeur_id = fields.Many2one('res.users', 'Professeur', required=True)
    jour = fields.Selection(JOURS, required=True)
    heure_debut = fields.Float('Début', required=True)
    heure_fin = fields.Float('Fin', required=True)
    salle = fields.Char('Salle', required=True)

    @api.constrains('jour', 'heure_debut', 'heure_fin', 'salle',
                    'professeur_id', 'module_id')
    def _check_regles(self):
        for rec in self:
            if not 0 <= rec.heure_debut < rec.heure_fin <= 24:
                raise ValidationError(
                    'L’heure de fin doit être après l’heure de début.')
            if rec.professeur_id not in rec.module_id.enseignant_ids:
                raise ValidationError('Ce professeur n’enseigne pas ce module.')
            autres = self.sudo().search([
                ('id', '!=', rec.id), ('jour', '=', rec.jour),
                ('heure_debut', '<', rec.heure_fin),
                ('heure_fin', '>', rec.heure_debut)])
            if autres.filtered(lambda s: s.professeur_id == rec.professeur_id):
                raise ValidationError(
                    'Le professeur a déjà une séance sur ce créneau.')
            if autres.filtered(lambda s: s.salle == rec.salle):
                raise ValidationError('La salle est déjà occupée sur ce créneau.')
            if autres.filtered(lambda s: s.filiere_id == rec.filiere_id):
                raise ValidationError(
                    'La filière a déjà une séance sur ce créneau.')