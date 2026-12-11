from odoo import fields, models


class Filiere(models.Model):
    _name = 'ensiasd.filiere'
    _description = 'Filière'

    name = fields.Char('Intitulé', required=True)
    code = fields.Char('Code', required=True)

    _code_unique = models.Constraint(
        'unique(code)', 'Le code de la filière doit être unique.')