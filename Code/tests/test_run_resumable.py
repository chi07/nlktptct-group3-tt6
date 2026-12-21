import contextlib
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

import llm_provider
import vlp
import vlp_patch
from benchmark import run_resumable as rr
from benchmark.cases import CASES
from benchmark.oracle import ORACLE


def quota_429():
    body = json.dumps({"error": {"code": "insufficient_quota", "message": "You exceeded your current quota"}}).encode()
    return urllib.error.HTTPError("https://api.openai.com/v1/responses", 429, "429", {}, io.BytesIO(body))


class ResumeLogicTests(unittest.TestCase):
    def test_quota_stops_run_marks_rest_not_run_and_keeps_finished_cases(self):
        calls = []

        def detector(payload):
            calls.append(payload["id"])
            if len(calls) == 4:
                raise llm_provider.VLPQuotaError("quota")
            return []

        result = rr.evaluate(detector)
        self.assertEqual(len(calls), 4)
        self.assertEqual((result["completed"], result["not_run"], result["errors"]), (3, len(CASES) - 3, 0))
        self.assertFalse(result["complete"])

    def test_upstream_openai_quota_also_stops_the_run(self):
        calls = []

        def detector(payload):
            calls.append(payload["id"])
            if len(calls) == 2:  # the real upstream message, raised by vlp._post_json on insufficient_quota
                env = {"OPENAI_API_KEY": "k", "OPENAI_BASE_URL": "https://api.openai.com/v1"}
                with patch("urllib.request.urlopen", side_effect=quota_429()), patch.dict("os.environ", env), \
                        patch.object(vlp, "load_local_env"):
                    vlp._post_json("responses", {})
            if len(calls) == 3:
                raise vlp.VLPError("Dịch vụ mô hình trả lỗi HTTP 500.")
            return []

        result = rr.evaluate(detector)
        self.assertEqual(len(calls), 2)
        self.assertEqual((result["completed"], result["errors"], result["not_run"]), (1, 0, len(CASES) - 1))
        self.assertFalse(rr.is_quota(vlp.VLPError("Dịch vụ mô hình trả lỗi HTTP 500.")))

    def test_resume_runs_only_missing_and_errored_cases(self):
        first_calls = []

        def flaky(payload):
            first_calls.append(payload["id"])
            if payload["id"] == "case_02":
                raise RuntimeError("boom")
            if len(first_calls) == 5:
                raise llm_provider.VLPQuotaError("quota")
            return [{"kind": ORACLE[payload["id"]]["kind"], "line": 1}]

        first = rr.evaluate(flaky)
        self.assertEqual(first["errors"], 1)
        second_calls = []
        final = rr.evaluate(lambda p: second_calls.append(p["id"]) or [], cache={r["id"]: r for r in first["cases"]})
        self.assertNotIn("case_01", second_calls)
        self.assertIn("case_02", second_calls)
        self.assertEqual(len(second_calls), len(CASES) - 3)
        self.assertTrue(final["complete"])

    def test_errors_are_excluded_from_the_score_not_counted_as_misses(self):
        def detector(payload):
            raise RuntimeError("provider down")

        result = rr.evaluate(detector)
        self.assertEqual(result["errors"], len(CASES))
        self.assertTrue(all(v["fn"] == 0 and v["recall"] is None for v in result["per_kind"].values()))

    def test_reused_rows_keep_their_findings_in_the_score(self):
        cache = {"case_01": {"id": "case_01", "label": "positive", "kind": "missing_steps",
                             "found": ["missing_steps"], "findings": [{"kind": "missing_steps", "line": None}]}}
        self.assertEqual(rr.evaluate(lambda p: [], cache=cache)["per_kind"]["missing_steps"]["tp"], 1)

    def test_cached_false_positive_goes_to_predicted_kind(self):
        cache = {"case_01": {"id": "case_01", "label": "positive", "kind": "missing_steps",
                             "found": ["redundant_steps"], "findings": [{"kind": "redundant_steps", "line": 5}]}}
        stats = rr.summarize(list(cache.values()))["per_kind"]
        self.assertEqual((stats["missing_steps"]["fn"], stats["missing_steps"]["fp"]), (1, 0))
        self.assertEqual(stats["redundant_steps"]["fp"], 1)

    def test_progress_callback_sees_each_case(self):
        sizes = []
        rr.evaluate(lambda p: [], on_progress=lambda rows: sizes.append(len(rows)))
        self.assertEqual(sizes, list(range(1, len(CASES) + 1)))


class CodeHashTests(unittest.TestCase):
    def test_hash_covers_server_and_corpus_and_changes_with_them(self):
        self.assertIn("server.py", rr.HASHED)
        self.assertIn("benchmark/cases.py", rr.HASHED)
        before = rr.code_hash()
        real = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda self: real(self) + (b"#x" if self.name == "server.py" else b"")):
            self.assertNotEqual(rr.code_hash(), before)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(vlp_patch.restore)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = str(Path(self.tmp.name) / "r.json")

    def run_cli(self, *args):
        fake = {"llm": lambda payload: []}
        with patch.object(rr, "DETECTORS", fake), patch.object(llm_provider, "install", return_value=False), \
                patch.object(rr.vlp_extras, "install", side_effect=lambda f: tuple(f)):
            with contextlib.redirect_stdout(io.StringIO()):
                rr.main(["--detector", "llm", "--allow-external-ai", "--out", self.out, *args])

    def test_resume_refuses_when_configuration_changed(self):
        self.run_cli("--extras", "judge")
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli("--extras", "judge,trace", "--resume")
        self.assertIn("extras", str(ctx.exception))

    def test_resume_with_same_configuration_is_accepted_and_recorded(self):
        self.run_cli("--extras", "judge")
        self.run_cli("--extras", "judge", "--resume")
        self.assertEqual(len(json.loads(Path(self.out).read_text())["run"]["resumed_at"]), 1)

    def test_external_ai_requires_explicit_flag(self):
        with patch.object(llm_provider, "install", return_value=True), patch.object(llm_provider, "is_local", return_value=False), \
                self.assertRaises(SystemExit):
            rr.main(["--detector", "llm"])


if __name__ == "__main__":
    unittest.main()
