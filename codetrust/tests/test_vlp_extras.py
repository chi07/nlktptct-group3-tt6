import unittest
from unittest.mock import patch

import vlp
import vlp_extras
import vlp_patch


def pu(i, text="req", kind="behavior", parent=None):
    return {"id": f"prompt-unit-{i}", "text": text, "kind": kind, "parent_id": parent, "start": 0, "end": len(text)}


def doc(i, text="doc"):
    return {"id": f"stmt-{i}", "path": "m.py", "line": i, "kind": "return", "text": text, "function_context": "f"}


def pair(p, d, sim=0.5):
    return {"prompt_unit": p, "doc_unit": d, "similarity": sim, "prompt_context": "", "context": ""}


class BuildTraceTests(unittest.TestCase):
    def setUp(self):
        self.p1, self.p2, self.p3 = pu(1, "validate"), pu(2, "lowercase"), pu(3, "background", kind="context")
        self.d1, self.d2, self.d3 = doc(1), doc(2), doc(3)
        self.candidates = [pair(self.p1, self.d1, 0.9), pair(self.p1, self.d2, 0.4), pair(self.p2, self.d3, 0.3)]

    def judged(self, *rows):
        return [{**c, "is_implementation_relevant_link": ok, "rationale": why} for c, (ok, why) in zip(self.candidates, rows)]

    def trace(self, judged, prompts=None, docs=None):
        return vlp_extras.build_trace(prompts or [self.p1, self.p2, self.p3], docs or [self.d1, self.d2, self.d3], self.candidates, judged)

    def test_rejected_candidates_are_kept_with_rationale(self):
        t = self.trace(self.judged((True, "match"), (False, "different step"), (False, "unrelated")))
        self.assertEqual([p["doc_unit"]["id"] for p in t["accepted"]], ["stmt-1"])
        rejected = {(r["prompt_unit_id"], r["statement_id"]): r for r in t["rejected_candidates"]}
        self.assertEqual(rejected[("prompt-unit-1", "stmt-2")]["rationale"], "different step")
        self.assertEqual(len(rejected), 2)

    def test_candidates_without_a_judgment_are_recorded_not_dropped(self):
        t = self.trace(self.judged((True, "m"), (False, "x"), (False, "y"))[:2])
        status = {(r["prompt_unit_id"], r["statement_id"]): r["status"] for r in t["rejected_candidates"]}
        self.assertEqual(status[("prompt-unit-2", "stmt-3")], "no_judgment")

    def test_unlinked_units_are_computed_in_code_and_context_is_ignored(self):
        t = self.trace(self.judged((True, "m"), (False, "x"), (False, "y")))
        self.assertEqual([(u["id"], u["had_candidates"]) for u in t["unlinked"]["prompt_units"]], [("prompt-unit-2", True)])
        self.assertEqual([d["id"] for d in t["unlinked"]["documentation_units"]], ["stmt-2", "stmt-3"])

    def test_prompt_unit_without_candidates_and_no_prompt_cases(self):
        t = vlp_extras.build_trace([self.p2], [self.d1], [], [])
        self.assertFalse(t["unlinked"]["prompt_units"][0]["had_candidates"])
        self.assertEqual(vlp_extras.build_trace([], [self.d1], [], [])["unlinked"], {"prompt_units": [], "documentation_units": []})


class DedupeTests(unittest.TestCase):
    def test_identical_text_collapses_and_children_are_remapped(self):
        units = [pu(1, "If empty"), pu(2, "raise", parent="prompt-unit-1"), pu(3, "If empty"), pu(4, "raise2", parent="prompt-unit-3")]
        kept = vlp_extras.dedupe_units(units)
        self.assertEqual([u["id"] for u in kept], ["prompt-unit-1", "prompt-unit-2", "prompt-unit-4"])
        self.assertEqual(kept[2]["parent_id"], "prompt-unit-1")


class PipelineTests(unittest.TestCase):
    """Runs the real vlp.run_vlp with a fake LLM, with and without the add-ons."""

    def setUp(self):
        self.calls = []
        self.addCleanup(vlp_patch.restore)

        def fake(name, instructions, data, schema):
            self.calls.append((name, instructions, data))
            if name == "vlp_prompt_units":
                return {"items": [
                    {"quote": "Validate the email", "parent_index": -1, "kind": "behavior"},
                    {"quote": "Convert it to lowercase", "parent_index": -1, "kind": "behavior"},
                    {"quote": "Validate the email", "parent_index": -1, "kind": "behavior"}]}
            if name == "vlp_trace_link_judgments":
                return {"items": [{"pair_index": i, "is_implementation_relevant_link":
                                   row["documentation_unit"]["id"] == "stmt-1" and row["prompt_unit"]["id"] == "prompt-unit-1",
                                   "rationale": "r"} for i, row in enumerate(data["candidate_pairs"])]}
            return {"items": []}

        def fake_embeddings(texts):
            return [[1.0, float(i)] for i, _ in enumerate(texts)]

        # Plain functions (not MagicMock) so the signature guard sees the real parameter names.
        for patcher in (patch.object(vlp, "_structured_response", new=fake),
                        patch.object(vlp, "_embeddings", new=fake_embeddings)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def review(self):
        code = "def f(x):\n    if '@' not in x:\n        raise ValueError('bad')\n    return x\n"
        return {"prompt": "Validate the email. Convert it to lowercase.", "prompt_source": "original",
                "files": [{"path": "m.py", "content": code}],
                "statements": [{"id": "stmt-1", "path": "m.py", "line": 2, "kind": "condition", "text": "Nếu '@' not in x", "ai_generated_scope": True},
                               {"id": "stmt-2", "path": "m.py", "line": 4, "kind": "return", "text": "Trả về x", "ai_generated_scope": True}]}

    def instructions(self, name):
        return next(i for n, i, _ in self.calls if n == name)

    def test_without_install_the_shared_pipeline_is_unchanged(self):
        review = vlp.run_vlp(self.review())
        self.assertNotIn("rejected_candidates", review)
        self.assertNotIn("unlinked", review)
        self.assertNotEqual(self.instructions("vlp_trace_link_judgments"), vlp_extras.JUDGE_RELATION_ONLY)
        self.assertEqual(len(review["prompt_units"]), 3)  # duplicate quote not collapsed by default

    def test_install_applies_prompts_dedupe_and_trace(self):
        vlp_extras.install()
        review = vlp.run_vlp(self.review())
        self.assertEqual(self.instructions("vlp_trace_link_judgments"), vlp_extras.JUDGE_RELATION_ONLY)
        self.assertEqual(self.instructions("vlp_prompt_units"), vlp_extras.DECOMPOSITION)
        self.assertEqual([u["text"] for u in review["prompt_units"]], ["Validate the email", "Convert it to lowercase"])
        self.assertEqual([(l["requirement_id"], l["statement_id"]) for l in review["trace_links"]], [("prompt-unit-1", "stmt-1")])
        self.assertEqual(len(review["rejected_candidates"]), 3)
        self.assertEqual([u["id"] for u in review["unlinked"]["prompt_units"]], ["prompt-unit-2"])
        self.assertEqual([d["id"] for d in review["unlinked"]["documentation_units"]], ["stmt-2"])
        self.assertEqual(review["vlp"]["extras"], list(vlp_extras.ALL))

    def test_mismatch_step_receives_unlinked_lists_and_note(self):
        vlp_extras.install()
        vlp.run_vlp(self.review())
        _, instructions, data = next(c for c in self.calls if c[0] == "vlp_mismatch_findings")
        self.assertEqual([u["id"] for u in data["unlinked_prompt_units"]], ["prompt-unit-2"])
        self.assertIn("computed deterministically", instructions)

    def test_features_are_independent(self):
        vlp_extras.install(("judge",))
        review = vlp.run_vlp(self.review())
        self.assertEqual(self.instructions("vlp_trace_link_judgments"), vlp_extras.JUDGE_RELATION_ONLY)
        self.assertNotEqual(self.instructions("vlp_prompt_units"), vlp_extras.DECOMPOSITION)
        self.assertNotIn("unlinked", review)

    def test_state_does_not_leak_between_runs(self):
        vlp_extras.install()
        vlp.run_vlp(self.review())
        self.calls.clear()
        vlp.decompose_prompt("x")  # outside run_vlp: no stale trace state
        self.assertIsNone(vlp_extras._state.get())

    def test_unknown_feature_is_rejected(self):
        with self.assertRaises(ValueError):
            vlp_extras.install(("nope",))

    def test_signature_guard_matches_current_vlp_and_detects_change(self):
        vlp_extras.check_compat()
        with patch.object(vlp, "judge_links", lambda pairs, extra: []), self.assertRaises(RuntimeError):
            vlp_extras.check_compat()


if __name__ == "__main__":
    unittest.main()
