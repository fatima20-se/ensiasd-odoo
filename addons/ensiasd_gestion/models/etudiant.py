from odoo import fields, models


class Etudiant(models.Model):
    _name = 'ensiasd.etudiant'
    _description = 'Étudiant'
    _inherits = {'res.partner': 'partner_id'}

    partner_id = fields.Many2one(
        'res.partner', required=True, ondelete='restrict')
    cne = fields.Char('CNE / Massar', required=True)
    date_naissance = fields.Date('Date de naissance')
    filiere_id = fields.Many2one('ensiasd.filiere', 'Filière', required=True)
    user_id = fields.Many2one('res.users', 'Compte utilisateur')

    _cne_unique = models.Constraint('unique(cne)', 'Ce CNE existe déjà.')