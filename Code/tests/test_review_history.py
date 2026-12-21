import unittest
import server


class ReviewHistoryTests(unittest.TestCase):
    def test_decisions_preserve_history_and_clear_stale_edits(self):
        review = server.analyze(server.sample_payload())
        item_id = review['statements'][0]['id']
        handler = object.__new__(server.Handler)
        handler.save_validation(review['id'], {'item_id': item_id, 'status': 'edited', 'text': 'Revised behavior'})
        handler.save_validation(review['id'], {'item_id': item_id, 'status': 'rejected'})
        saved = server.REVIEWS[review['id']]
        self.assertNotIn('revised_text', saved['statements'][0])
        self.assertEqual(saved['validation_history'][1]['previous_text'], 'Revised behavior')
        self.assertEqual(saved['validation_history'][1]['before']['status'], 'edited')
        self.assertEqual(len(saved['snapshot_sha256']), 64)
        self.assertEqual(review['statements'][0]['validation']['status'], 'pending')

    def test_invalid_edit_does_not_append_history(self):
        review = server.analyze(server.sample_payload())
        handler = object.__new__(server.Handler)
        with self.assertRaises(ValueError):
            handler.save_validation(review['id'], {'item_id': review['statements'][0]['id'], 'status': 'edited', 'text': ''})
        self.assertEqual(server.REVIEWS[review['id']]['validation_history'], [])
