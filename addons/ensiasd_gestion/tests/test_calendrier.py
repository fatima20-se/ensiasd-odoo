from datetime import datetime

import pytz

from odoo.tests.common import TransactionCase


class TestCalendrier(TransactionCase):

    def test_evaluation_cree_evenement(self):
        filiere = self.env['ensiasd.filiere'].create(
            {'name': 'Filière cal', 'code': 'CAL'})
        module = self.env['ensiasd.module'].create(
            {'name': 'Module cal', 'code': 'CAL-01', 'filiere_id': filiere.id})
        prof = self.env['res.users'].create(
            {'name': 'Prof cal', 'login': 'prof_cal'})
        ev = self.env['ensiasd.evaluation'].create({
            'type': 'examen', 'module_id': module.id, 'date': '2027-01-20',
            'heure_debut': 9.0, 'heure_fin': 11.0, 'salle': 'S1',
            'surveillant_ids': [(6, 0, prof.ids)]})
        self.assertTrue(ev.event_id)
        self.assertIn(prof.partner_id, ev.event_id.partner_ids)
        self.assertEqual(ev.event_id.location, 'S1')
        attendu = pytz.timezone('Africa/Casablanca').localize(
            datetime(2027, 1, 20, 9)).astimezone(pytz.utc).replace(tzinfo=None)
        self.assertEqual(ev.event_id.start, attendu)  # 9h heure du Maroc
        self.assertEqual((ev.event_id.stop - ev.event_id.start).seconds, 7200)
        ev.salle = 'S2'
        self.assertEqual(ev.event_id.location, 'S2')
        event = ev.event_id
        ev.unlink()
        self.assertFalse(event.exists())
