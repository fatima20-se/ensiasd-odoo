from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Note(models.Model):
    _name = 'ensiasd.note'
    _description = 'Notes d’un étudiant dans un module'

    etudiant_id = fields.Many2one(
        'ensiasd.etudiant', 'Étudiant', required=True, ondelete='cascade')
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    filiere_id = fields.Many2one(
        related='module_id.filiere_id', store=True, string='Filière')
    note_controle = fields.Float('Note contrôle', digits=(4, 2))
    note_examen = fields.Float('Note examen', digits=(4, 2))
    note_finale = fields.Float(
        'Note finale', digits=(4, 2), compute='_compute_finale', store=True)
    resultat = fields.Selection(
        [('incomplet', 'Incomplet'), ('valide', 'Validé'),
         ('ajourne', 'Ajourné')],
        compute='_compute_finale', store=True)

    _unique_note = models.Constraint(
        'unique(etudiant_id, module_id)',
        'Cet étudiant a déjà une ligne de notes pour ce module.')

    @api.depends('note_controle', 'note_examen', 'module_id.poids_controle')
    def _compute_finale(self):
        for rec in self:
            p = rec.module_id.poids_controle
            rec.note_finale = round(
                rec.note_controle * p + rec.note_examen * (1 - p), 2)
            if not (rec.note_controle and rec.note_examen):
                rec.resultat = 'incomplet'
            else:
                rec.resultat = 'valide' if rec.note_finale >= 10 else 'ajourne'

    @api.constrains('note_controle', 'note_examen', 'etudiant_id', 'module_id')
    def _check_regles(self):
        for rec in self:
            for n in (rec.note_controle, rec.note_examen):
                if not 0 <= n <= 20:
                    raise ValidationError(
                        'Une note doit être comprise entre 0 et 20.')
            if rec.etudiant_id.filiere_id != rec.module_id.filiere_id:
                raise ValidationError(
                    'Ce module n’appartient pas à la filière de l’étudiant.')