import unittest
import server
from reproduction.figure3 import buggy_copy, clarified_copy, compare


class Figure3Tests(unittest.TestCase):
    def test_collision_exposes_source_loss_and_overwrite(self):
        files = {'source': 'new', 'target': 'existing'}
        with self.assertRaises(KeyError):
            buggy_copy(files, 'source', 'target')
        self.assertNotIn('source', files)
        self.assertEqual(files['target'], 'new')

    def test_clarification_preserves_source_and_existing_destinations(self):
        files = {'source': 'new', 'target': 'existing', 'target_1': 'older'}
        original = dict(files)
        destination = clarified_copy(files, 'source', 'target')
        self.assertEqual(destination, 'target_2')
        self.assertEqual(files, {**original, 'target_2': 'new'})

    def test_no_collision(self):
        for implementation in (buggy_copy, clarified_copy):
            with self.subTest(implementation=implementation.__name__):
                files = {'source': 'new'}
                self.assertEqual(implementation(files, 'source', 'target'), 'target')
                self.assertEqual(files, {'source': 'new', 'target': 'new'})

    def test_review_payload_excludes_oracle(self):
        payload = server.figure3_payload()
        review = server.analyze(payload)
        self.assertTrue(any(unit["kind"] == "condition" for unit in review["statements"]))
        self.assertNotIn("clarified_copy", payload["files"][0]["content"])
        self.assertNotIn("suffix", payload["prompt"])

    def test_compare_finds_first_gap_and_preserves_input(self):
        files = {"a": "x", "b": "x", "b_2": "y"}
        result = compare(files, "a", "b")
        self.assertEqual(files, {"a": "x", "b": "x", "b_2": "y"})
        self.assertFalse(result["buggy_copy"]["contract_ok"])
        self.assertTrue(result["clarified_copy"]["contract_ok"])
        self.assertEqual(result["clarified_copy"]["target"], "b_1")

    def test_compare_preconditions(self):
        for src, dst in [("missing", "b"), ("a", "a"), ("a", "")]:
            with self.assertRaises(ValueError):
                compare({"a": "x"}, src, dst)
