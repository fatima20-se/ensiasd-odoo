from datetime import datetime, time, timedelta

import pytz

from odoo import Command, api, fields, models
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

    # ---------- intégration avec le module Calendrier d'Odoo ----------
    event_id = fields.Many2one(
        'calendar.event', 'Événement calendrier', readonly=True,
        copy=False, ondelete='set null')
    debut_calendrier = fields.Datetime(related='event_id.start', store=True)
    fin_calendrier = fields.Datetime(related='event_id.stop', store=True)

    def _sync_calendrier(self):
        """Crée ou met à jour l'événement du calendrier (surveillants invités)."""
        Event = self.env['calendar.event'].sudo().with_context(
            dont_notify=True, no_mail_to_attendees=True)
        tz = pytz.timezone('Africa/Casablanca')  # fuseau de l'école
        for rec in self:
            jour = datetime.combine(rec.date, time.min)
            debut, fin = [
                tz.localize(jour + timedelta(hours=h)).astimezone(pytz.utc).replace(tzinfo=None)
                for h in (rec.heure_debut, rec.heure_fin)]
            vals = {
                'name': '%s (%s)' % (rec.name, rec.filiere_id.code or ''),
                'start': debut, 'stop': fin, 'location': rec.salle,
                'partner_ids': [Command.set(rec.surveillant_ids.partner_id.ids)],
            }
            if rec.event_id:
                rec.event_id.sudo().with_context(
                    dont_notify=True, no_mail_to_attendees=True).write(vals)
            else:
                rec.sudo().event_id = Event.create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        recs = super().create(vals_list)
        recs._sync_calendrier()
        return recs

    def write(self, vals):
        res = super().write(vals)
        if {'type', 'module_id', 'date', 'heure_debut', 'heure_fin',
                'salle', 'surveillant_ids'} & set(vals):
            self._sync_calendrier()
        return res

    def unlink(self):
        self.event_id.sudo().unlink()
        return super().unlink()

    @api.model
    def _sync_all(self):
        """Appelé à chaque mise à jour du module : rattrape les évaluations déjà saisies."""
        self.search([('event_id', '=', False)])._sync_calendrier()
