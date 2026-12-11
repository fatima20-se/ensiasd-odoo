from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    etudiant_ids = fields.One2many(
        'ensiasd.etudiant', 'user_id', 'Fiche étudiant')
    filiere_id = fields.Many2one(
        'ensiasd.filiere', string='Filière (étudiant)',
        compute='_compute_filiere_id')

    @api.depends('etudiant_ids.filiere_id')
    def _compute_filiere_id(self):
        for user in self:
            user.filiere_id = user.sudo().etudiant_ids[:1].filiere_id