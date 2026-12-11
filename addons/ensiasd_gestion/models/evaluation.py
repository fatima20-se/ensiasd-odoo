from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Evaluation(models.Model):
    _name = 'ensiasd.evaluation'
    _description = 'Contrôle ou examen'
    _order = 'date, heure_debut'

    name = fields.Char(compute='_compute_name', store=True)
    type = fields.Selection(
        [('controle', 'Contrôle'), ('examen', 'Examen')], required=True)
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    filiere_id = fields.Many2one(
        related='module_id.filiere_id', store=True, string='Filière')
    date = fields.Date(required=True)
    heure_debut = fields.Float('Début', required=True)
    heure_fin = fields.Float('Fin', required=True)
    salle = fields.Char('Salle', required=True)
    surveillant_ids = fields.Many2many(
        'res.users', 'ensiasd_eval_surveillant_rel', 'eval_id', 'user_id',
        'Surveillants')

    @api.depends('type', 'module_id.code', 'date')
    def _compute_name(self):
        for rec in self:
            rec.name = '%s - %s - %s' % (
                dict(self._fields['type'].selection).get(rec.type, ''),
                rec.module_id.code or '', rec.date or '')

    @api.constrains('date', 'heure_debut', 'heure_fin', 'salle',
                    'surveillant_ids', 'module_id')
    def _check_regles(self):
        for rec in self:
            if not 0 <= rec.heure_debut < rec.heure_fin <= 24:
                raise ValidationError(
                    'L’heure de fin doit être après l’heure de début.')
            autres = self.sudo().search([
                ('id', '!=', rec.id), ('date', '=', rec.date),
                ('heure_debut', '<', rec.heure_fin),
                ('heure_fin', '>', rec.heure_debut)])
            if autres.filtered(lambda e: e.salle == rec.salle):
                raise ValidationError('La salle est déjà utilisée sur ce créneau.')
            if autres.filtered(lambda e: e.filiere_id == rec.filiere_id):
                raise ValidationError(
                    'La filière a déjà une évaluation sur ce créneau.')
            if autres.surveillant_ids & rec.surveillant_ids:
                raise ValidationError('Un surveillant est déjà pris sur ce créneau.')
            cours = self.env['ensiasd.seance'].sudo().search([
                ('jour', '=', str(rec.date.weekday())),
                ('professeur_id', 'in', rec.surveillant_ids.ids),
                ('heure_debut', '<', rec.heure_fin),
                ('heure_fin', '>', rec.heure_debut)])
            if cours:
                raise ValidationError('Un surveillant donne cours sur ce créneau.')