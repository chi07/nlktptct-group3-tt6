import ast
import json
import unittest

from benchmark.cases import CASES
from benchmark.oracle import ORACLE
from benchmark.run import KINDS, evaluate, marker_line
import vlp


class CorpusTests(unittest.TestCase):
    def test_kinds_match_paper_taxonomy_and_each_has_pos_and_neg(self):
        self.assertEqual(KINDS, sorted(vlp.MISMATCH_TYPES))
        for kind in KINDS:
            labels = [v["label"] for v in ORACLE.values() if v["kind"] == kind]
            self.assertGreaterEqual(labels.count("positive"), 2, kind)
            self.assertGreaterEqual(labels.count("negative"), 1, kind)

    def test_sources_parse_and_markers_exist(self):
        self.assertEqual({c["id"] for c in CASES}, set(ORACLE))
        for case in CASES:
            ast.parse(case["files"][0]["content"])
            if ORACLE[case["id"]]["label"] == "positive":
                self.assertGreater(marker_line(case, ORACLE[case["id"]]["marker"]), 0)

    def test_detector_visible_data_has_no_oracle_leak(self):
        blob = json.dumps(CASES).lower()
        for key in ("positive", "negative", "oracle", "mismatch", "marker", "bug", "defect"):
            self.assertNotIn(key, blob)
        for truth in ORACLE.values():
            self.assertNotIn(truth["kind"], blob)
            if "why" in truth:
                self.assertNotIn(truth["why"].lower(), blob)

    def test_scoring_with_perfect_and_null_detectors(self):
        truth = {c["id"]: ORACLE[c["id"]] for c in CASES}

        def perfect(payload):
            t = truth[payload["id"]]
            return [{"kind": t["kind"], "line": marker_line(payload, t["marker"])}] if t["label"] == "positive" else []

        good = evaluate(perfect)["per_kind"]
        self.assertTrue(all(v["precision"] == 1 and v["recall"] == 1 and v["localized"] == 2 for v in good.values()))
        bad = evaluate(lambda p: [])["per_kind"]
        self.assertTrue(all(v["recall"] == 0 and v["precision"] is None for v in bad.values()))
        noisy = evaluate(lambda p: [{"kind": "wrong_action_operation", "line": 1}])["per_kind"]
        self.assertEqual(noisy["wrong_action_operation"]["tp"], 2)
        self.assertEqual(sum(v["fp"] for v in noisy.values()), len(CASES) - 2)
        # Every false alarm is of the predicted kind, not the oracle kind of the case.
        self.assertEqual(noisy["wrong_action_operation"]["fp"], len(CASES) - 2)

    def test_false_positive_goes_to_predicted_kind(self):
        case = next(c for c in CASES if c["id"] == "case_01")
        self.assertEqual(ORACLE["case_01"]["kind"], "missing_steps")
        result = evaluate(lambda p: [{"kind": "wrong_operand_value", "line": None}], cases=[case])["per_kind"]
        self.assertEqual((result["missing_steps"]["fn"], result["missing_steps"]["fp"]), (1, 0))
        self.assertEqual(result["wrong_operand_value"]["fp"], 1)
