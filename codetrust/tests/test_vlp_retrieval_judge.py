"""Tests for the shared retrieval and link-judge steps of vlp.py (no network, no add-ons)."""

import unittest
from unittest.mock import patch

import vlp


def pu(i, text="req", kind="behavior", parent=None):
    return {"id": f"prompt-unit-{i}", "text": text, "kind": kind, "parent_id": parent, "start": 0, "end": len(text)}


def doc(i, text="doc", line=None):
    return {"id": f"stmt-{i}", "path": "m.py", "line": line or i, "kind": "return", "text": text,
            "function_context": "f", "ai_generated_scope": True}


def pair(p, d, sim=0.5):
    return {"prompt_unit": p, "doc_unit": d, "similarity": sim, "prompt_context": "", "context": ""}


class RetrieveTop3Tests(unittest.TestCase):
    def test_returns_k_most_similar_docs_per_prompt_unit_in_order(self):
        prompts = [pu(1)]
        docs = [doc(i) for i in range(1, 6)]
        # prompt vector [1,0]; docs ordered by cosine: d3 > d1 > d5 > d2 > d4
        vectors = [[1, 0]] + [[0.6, 0.8], [0.0, 1.0], [1.0, 0.1], [-1.0, 0.0], [0.8, 0.6]]
        with patch.object(vlp, "_embeddings", return_value=vectors):
            pairs = vlp.retrieve_candidates(prompts, docs, k=3)
        self.assertEqual([p["doc_unit"]["id"] for p in pairs], ["stmt-3", "stmt-5", "stmt-1"])
        self.assertTrue(all(a["similarity"] >= b["similarity"] for a, b in zip(pairs, pairs[1:])))

    def test_empty_inputs_and_oversized_pr(self):
        self.assertEqual(vlp.retrieve_candidates([], [doc(1)]), [])
        self.assertEqual(vlp.retrieve_candidates([pu(1)], []), [])
        with self.assertRaises(vlp.VLPError):
            vlp.retrieve_candidates([pu(i) for i in range(1, 150)], [doc(i) for i in range(1, 160)])


class JudgeLinksTests(unittest.TestCase):
    def test_maps_judgments_by_index_ignores_out_of_range_and_skips_unjudged(self):
        pairs = [pair(pu(1), doc(1)), pair(pu(1), doc(2)), pair(pu(2), doc(3))]
        reply = {"items": [
            {"pair_index": 0, "is_implementation_relevant_link": True, "rationale": "ok"},
            {"pair_index": 2, "is_implementation_relevant_link": False, "rationale": "no"},
            {"pair_index": 99, "is_implementation_relevant_link": True, "rationale": "bogus"},
        ]}
        with patch.object(vlp, "_structured_response", return_value=reply):
            judged = vlp.judge_links(pairs)
        self.assertEqual([(j["doc_unit"]["id"], j["is_implementation_relevant_link"]) for j in judged],
                         [("stmt-1", True), ("stmt-3", False)])

    def test_no_pairs_makes_no_call(self):
        with patch.object(vlp, "_structured_response") as call:
            self.assertEqual(vlp.judge_links([]), [])
        call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
