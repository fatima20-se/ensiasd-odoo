from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestRegles(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Filiere = cls.env['ensiasd.filiere']
        cls.gi = Filiere.create({'name': 'Génie Informatique', 'code': 'GI'})
        cls.ia = Filiere.create({'name': 'Intelligence Artificielle', 'code': 'IA'})
        cls.prof = cls.env['res.users'].create(
            {'name': 'Prof Test', 'login': 'prof_test'})
        cls.mod = cls.env['ensiasd.module'].create({
            'name': 'Algorithmique', 'code': 'ALG', 'filiere_id': cls.gi.id,
            'enseignant_ids': [(4, cls.prof.id)]})
        cls.etu = cls.env['ensiasd.etudiant'].create({
            'name': 'Etudiant Test', 'cne': 'X1', 'filiere_id': cls.gi.id})

    def _note(self, **kw):
        vals = {'etudiant_id': self.etu.id, 'module_id': self.mod.id}
        vals.update(kw)
        return self.env['ensiasd.note'].create(vals)

    def test_note_hors_bornes(self):
        with self.assertRaises(ValidationError):
            self._note(note_controle=25, note_examen=10)

    def test_note_finale(self):
        note = self._note(note_controle=12, note_examen=14)
        self.assertEqual(note.note_finale, 13.2)
        self.assertEqual(note.resultat, 'valide')

    def test_mauvaise_filiere(self):
        autre = self.env['ensiasd.module'].create({
            'name': 'Deep Learning', 'code': 'DL', 'filiere_id': self.ia.id})
        with self.assertRaises(ValidationError):
            self.env['ensiasd.note'].create({
                'etudiant_id': self.etu.id, 'module_id': autre.id,
                'note_controle': 10, 'note_examen': 10})

    def test_conflit_seance(self):
        vals = {'module_id': self.mod.id, 'professeur_id': self.prof.id,
                'jour': '0', 'heure_debut': 8, 'heure_fin': 10, 'salle': 'A1'}
        self.env['ensiasd.seance'].create(vals)
        vals.update({'heure_debut': 9, 'salle': 'B2'})
        with self.assertRaises(ValidationError):
            self.env['ensiasd.seance'].create(vals)