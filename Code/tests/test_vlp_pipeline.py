import unittest
from unittest.mock import patch

import server
import vlp


class LiterateVisitorTests(unittest.TestCase):
    def test_translates_review_relevant_python_to_vietnamese_and_keeps_symbols(self):
        visitor = server.LiterateVisitor(
            "orders.py",
            "def validate(total: int):\n"
            "    if total <= 0:\n"
            "        raise ValueError('invalid')\n"
            "    return save(total)\n",
        )
        import ast
        visitor.visit(ast.parse(visitor.source))

        texts = [item["text"] for item in visitor.items]
        self.assertTrue(any("Khai báo hàm `validate(total: int)`" in text for text in texts))
        self.assertTrue(any("Nếu `total <= 0`" in text for text in texts))
        self.assertTrue(any("Phát sinh `ValueError('invalid')`" in text for text in texts))
        self.assertTrue(any("Trả về `save(total)`" in text for text in texts))
        self.assertTrue(all(item["function_context"] == "validate" for item in visitor.items[1:]))


class VLPHelpersTests(unittest.TestCase):
    def test_prompt_decomposition_preserves_verbatim_units_and_parent(self):
        prompt = "When total is positive, save the order and return its id."
        response = {"items": [
            {"quote": "When total is positive", "parent_index": -1, "kind": "condition"},
            {"quote": "save the order", "parent_index": 0, "kind": "behavior"},
            {"quote": "return its id", "parent_index": 0, "kind": "behavior"},
        ]}
        with patch.object(vlp, "_structured_response", return_value=response):
            units = vlp.decompose_prompt(prompt)
        self.assertEqual([unit["text"] for unit in units], [item["quote"] for item in response["items"]])
        self.assertIsNone(units[0]["parent_id"])
        self.assertEqual(units[1]["parent_id"], units[0]["id"])
        self.assertEqual(prompt[units[2]["start"]:units[2]["end"]], units[2]["text"])

    def test_embedding_cosine_orders_semantically_similar_vectors(self):
        self.assertAlmostEqual(vlp._cosine([1, 0], [1, 0]), 1.0)
        self.assertAlmostEqual(vlp._cosine([1, 0], [0, 1]), 0.0)


class AnalyzeConsentTests(unittest.TestCase):
    def test_external_model_is_not_called_without_explicit_consent(self):
        payload = server.sample_payload()
        with patch.object(server, "run_vlp") as run_vlp:
            review = server.analyze(payload)
        run_vlp.assert_not_called()
        self.assertEqual(review["analysis_mode"], "local_heuristic")

    def test_external_model_runs_only_after_explicit_consent(self):
        payload = server.sample_payload()
        payload["allow_external_ai"] = True
        with patch.object(server, "run_vlp", side_effect=lambda review: {**review, "analysis_mode": "vlp_partial"}) as run_vlp:
            review = server.analyze(payload)
        run_vlp.assert_called_once()
        self.assertEqual(review["analysis_mode"], "vlp_partial")


if __name__ == "__main__":
    unittest.main()
