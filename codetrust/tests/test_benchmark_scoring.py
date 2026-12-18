import copy
import unittest

from benchmark import run, run_resumable
from benchmark.cases import CASES
from benchmark.rescore import rescore_report


class FalsePositiveTests(unittest.TestCase):
    def scores(self, index, findings):
        for runner in (run, run_resumable):
            with self.subTest(runner=runner.__name__):
                result = runner.evaluate(lambda payload: copy.deepcopy(findings), cases=[CASES[index]])
                self.assertEqual(result["scoring_version"], run.SCORING_VERSION)
                yield result["per_kind"]

    def test_wrong_label_on_positive_is_fp_of_prediction_and_fn_of_truth(self):
        for stats in self.scores(0, [{"kind": "wrong_operand_value", "line": 1}]):
            self.assertEqual((stats["missing_steps"]["tp"], stats["missing_steps"]["fp"], stats["missing_steps"]["fn"]), (0, 0, 1))
            self.assertEqual(stats["wrong_operand_value"]["fp"], 1)
            self.assertEqual(sum(s["fp"] for s in stats.values()), 1)

    def test_negative_case_distributes_all_findings_including_duplicates(self):
        found = [{"kind": kind} for kind in ("missing_steps", "wrong_operand_value", "wrong_operand_value")]
        for stats in self.scores(2, found):
            self.assertEqual(stats["missing_steps"]["fp"], 1)
            self.assertEqual(stats["wrong_operand_value"]["fp"], 2)
            self.assertEqual(sum(s["tp"] + s["fn"] for s in stats.values()), 0)

    def test_correct_and_incorrect_predictions_keep_localization(self):
        line = run.marker_line(CASES[0], "db.append(email)")
        found = [{"kind": "missing_steps", "line": line}, {"kind": "redundant_steps", "line": line}]
        for stats in self.scores(0, found):
            self.assertEqual((stats["missing_steps"]["tp"], stats["missing_steps"]["localized"], stats["missing_steps"]["precision"]), (1, 1, 1))
            self.assertEqual(stats["redundant_steps"]["fp"], 1)

    def test_cached_predictions_use_corrected_scoring_without_detector_call(self):
        row = {"id": "case_01", "kind": "missing_steps", "label": "positive",
               "found": ["wrong_operand_value"], "findings": [{"kind": "wrong_operand_value"}]}
        def no_call(payload):
            self.fail("Cached prediction must not call the detector")
        result = run_resumable.evaluate(no_call, cases=CASES[:1], cache={"case_01": row})
        self.assertEqual(result["per_kind"]["wrong_operand_value"]["fp"], 1)
        self.assertEqual(result["per_kind"]["missing_steps"]["fp"], 0)


class OfflineRescoringTests(unittest.TestCase):
    def old_report(self):
        result = run.evaluate(lambda p: [{"kind": "missing_steps", "line": 4}, {"kind": "wrong_operand_value"}], cases=CASES[:1])
        # Reconstruct the historical, incorrectly assigned FP.
        result["per_kind"]["missing_steps"].update(fp=1, precision=0.5)
        result["per_kind"]["wrong_operand_value"].update(fp=0, precision=None)
        result.pop("scoring_version")
        result["run"] = {"code_sha256": "original-generation-hash"}
        return result

    def test_label_only_rescore_preserves_predictions_provenance_and_localization(self):
        original = self.old_report()
        frozen = copy.deepcopy(original)
        result = rescore_report(original)
        self.assertEqual(original, frozen)
        self.assertEqual(result["cases"], original["cases"])
        self.assertEqual(result["run"], original["run"])
        self.assertEqual(result["per_kind"]["missing_steps"]["localized"], 1)
        self.assertEqual(result["per_kind"]["missing_steps"]["precision"], 1)
        self.assertEqual(result["per_kind"]["wrong_operand_value"]["fp"], 1)
        self.assertIn("preserved", result["rescoring"]["localization"])

    def test_resumable_errors_remain_excluded_and_saved_lines_are_used(self):
        result = run_resumable.evaluate(lambda p: [{"kind": "missing_steps", "line": 4}], cases=CASES[:1])
        result["cases"].append({"id": "case_02", "kind": "missing_steps", "label": "positive", "error": "provider down"})
        result.update(errors=1, total=2, complete=False)
        rescored = rescore_report(result)
        self.assertEqual(rescored["per_kind"]["missing_steps"]["fn"], 0)
        self.assertEqual(rescored["errors"], 1)
        self.assertEqual(rescored["completed"], 1)
        self.assertEqual(rescored["rescoring"]["localization"], "recomputed_from_saved_lines")

    def test_inconsistent_oracle_or_saved_counts_are_rejected(self):
        for change in ("oracle", "tp", "predictions"):
            with self.subTest(change=change):
                report = self.old_report()
                if change == "oracle":
                    report["cases"][0]["kind"] = "redundant_steps"
                elif change == "tp":
                    report["per_kind"]["missing_steps"]["tp"] = 0
                else:
                    report["cases"][0]["found"].append("redundant_steps")
                with self.assertRaises(ValueError):
                    rescore_report(report)


if __name__ == "__main__":
    unittest.main()
