import io
import json
import os
import tempfile
import unittest
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

import server
import verifier
import vlp

needs_crosshair = unittest.skipUnless(verifier.crosshair_command(), "CrossHair chưa được cài")
BUGGY = "def clamp(x: int):\n    assert x != 7\n    return x\n"
FIXED = "def clamp(x: int):\n    if x == 7:\n        return 6\n    assert x != 7\n    return x"
handler = server.Handler.__new__(server.Handler)


def make(consent=True, files=None):
    files = files or [{"path": "m.py", "content": BUGGY}]
    return server.analyze({"prompt": "Return x, never 7.", "files": files, "ai_generated_files": ["m.py"], "allow_external_ai": False} | ({"allow_external_ai": True} if consent else {}))


class RepairLoopTests(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(server, "run_vlp", side_effect=lambda review: review)
        patcher.start()
        self.addCleanup(patcher.stop)

    def confirmed_check(self, review):
        statement = next(s for s in review["statements"] if s["kind"] == "assertion")
        handler.save_validation(review["id"], {"item_id": statement["id"], "status": "confirmed"})
        return server.propose_checks(review["id"])["checks"][0]

    def test_apply_reserves_repair_and_releases_on_failure(self):
        review = make(consent=False)
        statement = next(s for s in review["statements"] if s["kind"] == "assertion")
        handler.save_validation(review["id"], {"item_id": statement["id"], "status": "edited", "text": "Never return 7."})
        with patch.object(server, "propose_repair", return_value={"revised_function": FIXED, "explanation_vi": "fixed"}):
            proposal = server.propose_repair_for(review["id"], {"statement_id": statement["id"], "allow_external_ai": True})
        repair = server.REVIEWS[review["id"]]["repairs"][0]
        payload = {"repair_id": proposal["id"], "approved": True, "expected_snapshot_sha256": review["snapshot_sha256"]}
        entered, resume = Event(), Event()

        def fail_analysis(_, **kwargs):
            entered.set()
            if not resume.wait(5):
                raise TimeoutError("test synchronization")
            raise RuntimeError("analysis failed")

        with patch.object(server, "analyze", side_effect=fail_analysis), ThreadPoolExecutor(1) as pool:
            first = pool.submit(server.apply_repair, review["id"], payload)
            try:
                self.assertTrue(entered.wait(5))
                with self.assertRaises(ValueError):
                    server.apply_repair(review["id"], payload)
            finally:
                resume.set()
            with self.assertRaisesRegex(RuntimeError, "analysis failed"):
                first.result(timeout=5)
        self.assertEqual(repair["status"], "proposed")
        self.assertNotEqual(server.apply_repair(review["id"], payload)["id"], review["id"])
        self.assertEqual(repair["status"], "applied")

    def test_check_summary_accumulates_and_is_invalidated(self):
        review = make(consent=False, files=[{"path": "m.py", "content":
                                             "def f(x):\n    assert x > 0\n    assert x < 9\n"}])
        review_id = review["id"]
        assertions = [s for s in review["statements"] if s["kind"] == "assertion"]
        for statement in assertions:
            handler.save_validation(review_id, {"item_id": statement["id"], "status": "confirmed"})
        first, second = server.propose_checks(review_id)["checks"]
        with patch.object(verifier, "run_check", side_effect=[
            {"status": "no_counterexample_found"}, {"status": "counterexample"},
        ]):
            server.run_checks(review_id, [first["id"]])
            result = server.run_checks(review_id, [second["id"]])
        self.assertEqual(result["crosshair"]["outcomes"], ["counterexample", "no_counterexample_found"])
        self.assertEqual(result["crosshair"]["validation_sequence"], 2)
        handler.save_validation(review_id, {"item_id": assertions[0]["id"], "status": "rejected"})
        stored = server.get_review(review_id)
        self.assertNotIn("derived_checks", stored)
        self.assertEqual(stored["crosshair"]["status"], "not_run")
        self.assertNotIn("outcomes", stored["crosshair"])

    def test_llm_features_require_consent(self):
        review = make(consent=False)
        with self.assertRaises(ValueError):
            server.propose_repair_for(review["id"], {"check_id": "x"})
        with self.assertRaises(ValueError):
            server.suggest_contract_for(review["id"], {"statement_id": "x"})

    @needs_crosshair
    def test_counterexample_to_repair_to_recheck(self):
        review = make()
        check = self.confirmed_check(review)
        with self.assertRaises(ValueError):
            server.propose_repair_for(review["id"], {"check_id": check["id"]})
        server.run_checks(review["id"], [check["id"]])
        with patch.object(server, "propose_repair", return_value={"revised_function": FIXED, "explanation_vi": "x"}) as call:
            repair = server.propose_repair_for(review["id"], {"check_id": check["id"]})
        self.assertEqual(call.call_args.args[2]["kind"], "counterexample")
        self.assertIn("7", call.call_args.args[2]["result"]["call"])
        self.assertEqual(repair["status"], "proposed")
        self.assertIn("assert x != 7", server.REVIEWS[review["id"]]["files"][0]["content"])
        with self.assertRaises(ValueError):
            server.apply_repair(review["id"], {"repair_id": repair["id"]})
        apply_payload = {"repair_id": repair["id"], "approved": True, "expected_snapshot_sha256": review["snapshot_sha256"]}
        with patch.object(verifier, "run_check") as run:
            new = server.apply_repair(review["id"], apply_payload)
            run.assert_not_called()
        self.assertNotEqual(new["id"], review["id"])
        self.assertIn("return 6", new["files"][0]["content"])
        self.assertIn("assert x != 7", server.REVIEWS[review["id"]]["files"][0]["content"])
        self.assertEqual(new["crosshair"]["status"], "not_run")
        self.assertTrue(all(s["validation"]["status"] == "pending" for s in new["statements"]))
        repeated = server.apply_repair(review["id"], apply_payload)
        self.assertEqual(new["id"], repeated["id"])
        new_check = self.confirmed_check(new)
        results = server.run_checks(new["id"], [new_check["id"]])
        self.assertIn(results["checks"][0]["result"]["status"], {"confirmed_all_paths", "no_counterexample_found"})
        self.assertEqual(results["required_checks"][0]["status"], "needs_formalization")
        returned = next(s for s in new["statements"] if s["kind"] == "return")
        handler.save_validation(new["id"], {"item_id": returned["id"], "status": "confirmed"})
        server.add_contract(new["id"], {"statement_id": returned["id"], "goal_id": results["required_checks"][0]["id"],
            "pre": "", "post": "__return__ != 7"})
        checks = server.propose_checks(new["id"])["checks"]
        contract_check = next(c for c in checks if c["kind"] == "contract")
        checked = server.run_checks(new["id"], [contract_check["id"]])
        self.assertEqual(checked["repair_verification"]["status"], "checked_within_bounds")

    def test_invalid_repairs_are_rejected(self):
        review = make()
        statement = next(s for s in review["statements"] if s["kind"] == "assertion")
        handler.save_validation(review["id"], {"item_id": statement["id"], "status": "confirmed"})
        finding = {"id": "f1", "kind": "wrong_operand_value", "question": "q", "statement_id": statement["id"], "validation": {"status": "confirmed", "note": "n"}}
        server.REVIEWS[review["id"]]["findings"].append(finding)
        for bad in ["def clamp(:", "def other(x):\n    return x", "x = 1\ndef clamp(x):\n    return x"]:
            with patch.object(server, "propose_repair", return_value={"revised_function": bad, "explanation_vi": ""}):
                with self.assertRaises(ValueError, msg=bad):
                    server.propose_repair_for(review["id"], {"finding_id": "f1"})
        with patch.object(server, "propose_repair", return_value={"revised_function": FIXED, "explanation_vi": ""}) as call:
            server.propose_repair_for(review["id"], {"finding_id": "f1"})
        self.assertEqual(call.call_args.args[2]["mismatch_type"], "wrong_operand_value")

    def test_contract_suggestion_is_validated_and_not_saved(self):
        review = make()
        statement = next(s for s in review["statements"] if s["kind"] == "return")
        with self.assertRaises(ValueError):
            server.suggest_contract_for(review["id"], {"statement_id": statement["id"]})
        handler.save_validation(review["id"], {"item_id": statement["id"], "status": "confirmed"})
        good = {"pre": "", "post": "__return__ == x", "raises": [], "rationale_vi": "r"}
        with patch.object(server, "suggest_contract", return_value=good):
            out = server.suggest_contract_for(review["id"], {"statement_id": statement["id"]})
        self.assertTrue(out["valid"])
        self.assertEqual(out["status"], "draft_not_saved")
        self.assertNotIn("contracts", server.REVIEWS[review["id"]])
        with patch.object(server, "suggest_contract", return_value={**good, "post": "a\nb"}):
            self.assertFalse(server.suggest_contract_for(review["id"], {"statement_id": statement["id"]})["valid"])


class IsolationTests(unittest.TestCase):
    @needs_crosshair
    def test_network_and_writes_outside_workdir_are_blocked_when_sandbox_available(self):
        with tempfile.TemporaryDirectory() as outside:
            target = outside + "/leak"
            code = ("import socket\ndef f(x: int):\n    try:\n        socket.create_connection(('1.1.1.1', 53), 1)\n        net = True\n    except OSError:\n        net = False\n"
                    f"    try:\n        open({target!r}, 'w')\n        wrote = True\n    except OSError:\n        wrote = False\n    assert not net and not wrote\n    return x\n")
            result = verifier.run_check([{"path": "m.py", "content": code}], "m.py", "f")
            if not result["isolation"]["network_blocked"]:
                self.skipTest("Không có công cụ cô lập mạng trên máy này")
            self.assertIn(result["status"], {"confirmed_all_paths", "no_counterexample_found"})
            if result["isolation"]["fs_write_restricted"]:
                self.assertFalse(os.path.exists(target))


class CallEdgeTests(unittest.TestCase):
    def test_edges_follow_imports_and_do_not_guess_ambiguous_names(self):
        files = [{"path": "pkg/a.py", "content": "from .b import helper\nfrom pkg import c\nimport pkg.c as cc\ndef run():\n    helper()\n    c.util()\n    cc.util()\n    local()\n    unknown()\ndef local(): pass\n"},
                 {"path": "pkg/b.py", "content": "def helper(): pass\ndef local(): pass\n"}, {"path": "pkg/c.py", "content": "def util(): pass\n"},
                 {"path": "other.py", "content": "def helper(): pass\ndef unknown(): pass\n"}]
        edges = server.analyze({"files": files, "ai_generated_files": ["pkg/a.py"]})["call_edges"]
        self.assertEqual([(e["line"], e["to_path"], e["resolution"]) for e in edges],
                         [(5, "pkg/b.py", "import"), (6, "pkg/c.py", "import"), (7, "pkg/c.py", "import"), (8, "pkg/a.py", "same_file"), (9, "other.py", "name_only")])


class QuotaTests(unittest.TestCase):
    def test_exhausted_credits_are_reported_as_quota_not_rate_limit(self):
        body = json.dumps({"error": {"code": "credit_balance_exhausted", "type": "insufficient_quota", "message": "You have no credits remaining."}}).encode()
        error = urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(body))
        with patch("urllib.request.urlopen", side_effect=error), patch.dict("os.environ", {"OPENAI_API_KEY": "k"}):
            with self.assertRaises(vlp.VLPError) as ctx:
                vlp._post_json("responses", {})
        self.assertIn("quota", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
