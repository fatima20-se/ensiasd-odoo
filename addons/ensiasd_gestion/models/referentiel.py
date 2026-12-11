from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Filiere(models.Model):
    _name = 'ensiasd.filiere'
    _description = 'Filière'

    name = fields.Char('Intitulé', required=True)
    code = fields.Char('Code', required=True)
    module_ids = fields.One2many('ensiasd.module', 'filiere_id', 'Modules')
    
    _code_unique = models.Constraint(
        'unique(code)', 'Le code de la filière doit être unique.')


class Module(models.Model):
    _name = 'ensiasd.module'
    _description = 'Module d’enseignement'

    name = fields.Char('Intitulé', required=True)
    code = fields.Char('Code', required=True)
    filiere_id = fields.Many2one('ensiasd.filiere', 'Filière', required=True)
    semestre = fields.Selection(
        [('S1', 'S1'), ('S2', 'S2'), ('S3', 'S3'),
         ('S4', 'S4'), ('S5', 'S5'), ('S6', 'S6')], 'Semestre')
    coefficient = fields.Float('Coefficient', default=1.0)
    poids_controle = fields.Float(
        'Poids du contrôle', default=0.4,
        help='Part du contrôle dans la note finale (0.4 = 40 %).')
    enseignant_ids = fields.Many2many(
        'res.users', 'ensiasd_module_enseignant_rel', 'module_id', 'user_id',
        'Enseignants')

    _code_unique = models.Constraint(
        'unique(code)', 'Le code du module doit être unique.')

    @api.constrains('poids_controle')
    def _check_poids(self):
        for rec in self:
            if not 0 <= rec.poids_controle <= 1:
                raise ValidationError(
                    'Le poids du contrôle doit être compris entre 0 et 1.')