import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from benchmark import run_resumable as rr
from benchmark.cases_s03x import CASES_X
from benchmark.oracle import ORACLE
from benchmark.oracle_s03x import ORACLE_X
from benchmark.run import KINDS, marker_line


class S03xCorpusTest(unittest.TestCase):
    def test_ids_match_oracle_and_do_not_clash(self):
        ids = [case["id"] for case in CASES_X]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(ORACLE_X))
        self.assertFalse(set(ids) & set(ORACLE))

    def test_six_defective_and_three_clean_per_kind_after_merge(self):
        merged = Counter((v["kind"], v["label"]) for v in {**ORACLE, **ORACLE_X}.values())
        for kind in KINDS:
            self.assertEqual(merged[(kind, "positive")], 6, kind)
            self.assertEqual(merged[(kind, "negative")], 3, kind)
        self.assertEqual(set(v["kind"] for v in ORACLE_X.values()), set(KINDS))

    def test_markers_exist_in_code(self):
        by_id = {case["id"]: case for case in CASES_X}
        for case_id, truth in ORACLE_X.items():
            if truth["label"] == "positive":
                self.assertGreaterEqual(marker_line(by_id[case_id], truth["marker"]), 1, case_id)

    def test_payload_carries_no_label(self):
        text = json.dumps(CASES_X)
        for truth in ORACLE_X.values():
            self.assertNotIn(truth.get("why", "\0"), text)
        for case in CASES_X:
            self.assertFalse({"label", "kind", "marker", "why"} & set(case))

    def test_extension_code_compiles(self):
        for case in CASES_X:
            compile(case["files"][0]["content"], case["id"], "exec")

    def test_oracle_detector_scores_perfectly_on_all(self):
        cases, oracle = rr.CORPORA["all"]
        by_id = {case["id"]: case for case in cases}

        def perfect(payload):
            truth = oracle[payload["id"]]
            if truth["label"] != "positive":
                return []
            return [{"kind": truth["kind"], "line": marker_line(by_id[payload["id"]], truth["marker"])}]

        stats = rr.evaluate(perfect, cases=cases, oracle=oracle)["per_kind"]
        self.assertEqual(sum(v["tp"] for v in stats.values()), 42)
        self.assertEqual(sum(v["fp"] + v["fn"] for v in stats.values()), 0)

    def test_lock_mismatch_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "oracle_lock.json"
            lock.write_text(json.dumps({"locked_at": "x", "sha256": {name: "0" for name in rr.LOCKED}}))
            with mock.patch.object(rr, "LOCK", lock), self.assertRaises(SystemExit):
                rr.check_lock()
            lock.write_text(json.dumps({"locked_at": "x", "sha256": {n: rr.file_sha256(n) for n in rr.LOCKED}}))
            with mock.patch.object(rr, "LOCK", lock):
                self.assertEqual(rr.check_lock()["locked_at"], "x")


if __name__ == "__main__":
    unittest.main()
