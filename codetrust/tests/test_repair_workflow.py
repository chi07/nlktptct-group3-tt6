"""S08 lifecycle tests. Model output is mocked; no oracle is sent to a real service."""
import ast
import copy
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch

import repair
import server
import verifier

BUGGY = "def clamp(x: int, hi: int) -> int:\n    assert hi >= 0\n    return max(0, x)\n"
FIXED = "def clamp(x: int, hi: int) -> int:\n    assert hi >= 0\n    return min(hi, max(0, x))"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.handler = server.Handler.__new__(server.Handler)
        self.review = server.analyze({"title": "clamp", "prompt": "Clamp x to [0, hi].", "prompt_source": "reconstructed",
            "acceptance_criteria": "Result is between zero and hi.", "repository": "shop", "head_commit": "a" * 40,
            "files": [{"path": "m.py", "content": BUGGY}, {"path": "context.py", "content": "# untouched\nx = 1\n"}],
            "ai_generated_files": ["m.py"]})
        self.id = self.review["id"]
        self.statement = next(s for s in self.review["statements"] if s["kind"] == "return")
        self.decide(self.statement, "edited", text="Return the value within [0, hi].")

    def decide(self, statement, status, **kw):
        return self.handler.save_validation(self.id, {"item_id": statement["id"], "status": status, **kw})

    def proposal(self, revised=FIXED, **extra):
        with patch.object(server, "propose_repair", return_value={"revised_function": revised, "explanation_vi": "Clamp upper bound"}) as model:
            proposal = server.propose_repair_for(self.id, {"statement_id": self.statement["id"], "allow_external_ai": True, **extra})
        self.evidence = model.call_args.args[2]
        return proposal

    def apply(self, proposal):
        return server.apply_repair(self.id, {"repair_id": proposal["id"], "approved": True,
            "expected_snapshot_sha256": self.review["snapshot_sha256"]})

    def test_proposal_contains_feedback_criteria_and_exact_candidate(self):
        original = copy.deepcopy(server.get_review(self.id)["files"])
        proposal = self.proposal(reviewer_note="Do not change the signature.")
        self.assertEqual(self.evidence["revised_statement"], "Return the value within [0, hi].")
        self.assertEqual(self.evidence["acceptance_criteria"], self.review["acceptance_criteria"])
        self.assertNotIn("oracle", json.dumps(self.evidence))
        self.assertIn("+    return min", proposal["diff"])
        self.assertEqual(server.get_review(self.id)["files"], original)
        with patch.object(verifier, "run_check") as run, patch.object(server, "run_vlp") as model:
            child = self.apply(proposal)
        run.assert_not_called()
        model.assert_not_called()
        self.assertEqual(child["files"], proposal["candidate_files"])
        self.assertEqual(child["files"][1], original[1])
        self.assertEqual(child["acceptance_criteria"], self.review["acceptance_criteria"])
        self.assertEqual(child["source"]["repository"], "shop")
        self.assertEqual(child["source"]["modified_from_commit"], "a" * 40)
        self.assertFalse(child["source"]["commit_verified"])
        self.assertEqual(child["source"]["snapshot_kind"], "repair")
        self.assertEqual(child["parent_review_id"], self.id)
        self.assertEqual(child["root_review_id"], self.id)
        self.assertNotEqual(child["snapshot_sha256"], self.review["snapshot_sha256"])
        self.assertEqual(child["repair_diff"]["m.py"], proposal["diff"])
        self.assertTrue(all(s["validation"]["status"] == "pending" for s in child["statements"]))
        self.assertEqual(child["crosshair"]["status"], "not_run")
        self.assertFalse(child["external_ai_consent"])
        self.assertEqual(len(server.get_review(self.id)["children"]), 1)
        self.assertEqual(self.apply(proposal)["id"], child["id"])

    def test_candidate_keeps_signature_decorators_and_untouched_bytes(self):
        source = "# header\n@decorator(flag=True)\ndef f(x: int = 1, *, y=2) -> int:\n    return x\n\n# footer\nz = 9\n"
        updated = "@decorator(flag=True)\ndef f(x: int = 1, *, y=2) -> int:\n    return x + y"
        candidate = repair.candidate([{"path": "a.py", "content": source}], "a.py", "f", updated, 60000, 450000)
        self.assertTrue(candidate["candidate_files"][0]["content"].startswith("# header\n@decorator"))
        self.assertTrue(candidate["candidate_files"][0]["content"].endswith("\n# footer\nz = 9\n"))
        for bad in [updated.replace("y=2", "y=3"), updated.replace(" -> int", " -> str"), updated.replace("@decorator(flag=True)\n", ""), updated + "\nx = 1"]:
            with self.assertRaises(ValueError):
                repair.candidate([{"path": "a.py", "content": source}], "a.py", "f", bad, 60000, 450000)

    def test_candidate_rejects_noop_size_async_and_extra_code(self):
        for bad in [BUGGY, "async " + FIXED, FIXED + "\ndef second(): pass", "def clamp(:", FIXED.replace("hi: int", "hi: str")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.proposal(bad)
        with self.assertRaises(ValueError):
            repair.candidate(self.review["files"], "m.py", "clamp", FIXED, 20, 450000)

    def test_preview_with_no_final_newline_has_separate_removed_and_added_lines(self):
        p = repair.candidate([{"path":"m.py", "content":"def f(x):\n    return x"}],
                             "m.py", "f", "def f(x):\n    return x + 1", 60000, 450000)
        self.assertIn("-    return x\n+    return x + 1\n", p["diff"])

    def test_requirements_fingerprint_distinguishes_criteria_without_changing_source_hash(self):
        other = server.analyze({"prompt":self.review["prompt"], "prompt_source":self.review["prompt_source"],
            "files":self.review["files"], "ai_generated_files":["m.py"], "acceptance_criteria":"Different requirement"})
        self.assertEqual(other["snapshot_sha256"], self.review["snapshot_sha256"])
        self.assertNotEqual(other["requirements_sha256"], self.review["requirements_sha256"])

    def test_stale_feedback_contract_and_results(self):
        p = self.proposal()
        self.decide(self.statement, "edited", text="Different intended result")
        with self.assertRaises(ValueError): self.apply(p)
        self.assertEqual(server.get_review(self.id)["repairs"][0]["status"], "stale")
        p = self.proposal()
        server.get_review(self.id)["contracts"] = [{"changed": True}]
        with self.assertRaises(ValueError): self.apply(p)
        server.get_review(self.id).pop("contracts")
        p = self.proposal()
        server.get_review(self.id)["derived_checks"] = [{"result": {"status": "error"}}]
        with self.assertRaises(ValueError): self.apply(p)

    def test_waiting_model_cannot_publish_after_review_changes_or_deletion(self):
        for deleted in (False, True):
            with self.subTest(deleted=deleted):
                entered, resume = Event(), Event()
                def waiting(*args):
                    entered.set()
                    self.assertTrue(resume.wait(5))
                    return {"revised_function": FIXED, "explanation_vi": "x"}
                with patch.object(server, "propose_repair", side_effect=waiting), ThreadPoolExecutor(1) as pool:
                    future = pool.submit(server.propose_repair_for, self.id, {"statement_id": self.statement["id"], "allow_external_ai": True})
                    try:
                        self.assertTrue(entered.wait(5))
                        if deleted: server.REVIEWS.pop(self.id)
                        else: self.decide(self.statement, "edited", text="new intent")
                    finally: resume.set()
                    with self.assertRaises(ValueError): future.result(5)

    def test_apply_cannot_publish_orphan_after_validation_changes(self):
        p = self.proposal()
        entered, resume = Event(), Event()
        original = server.analyze
        before = set(server.REVIEWS)
        def waiting(*args, **kwargs):
            entered.set()
            self.assertTrue(resume.wait(5))
            return original(*args, **kwargs)
        with patch.object(server, "analyze", side_effect=waiting), ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.apply, p)
            try:
                self.assertTrue(entered.wait(5))
                with self.assertRaises(ValueError): self.apply(p)
                self.decide(self.statement, "edited", text="New requirement")
            finally: resume.set()
            with self.assertRaises(ValueError): future.result(5)
        self.assertEqual(set(server.REVIEWS), before)
        self.assertEqual(server.get_review(self.id)["children"], [])
        self.assertEqual(server.get_review(self.id)["repairs"][0]["status"], "stale")

    def test_provider_error_does_not_modify_source_or_create_proposal(self):
        before = copy.deepcopy(server.get_review(self.id))
        with patch.object(server, "propose_repair", side_effect=server.VLPError("Service unavailable")):
            with self.assertRaises(server.VLPError):
                server.propose_repair_for(self.id, {"statement_id":self.statement["id"], "allow_external_ai":True})
        self.assertEqual(server.get_review(self.id), before)

    def test_reject_limits_consent_target_and_approval(self):
        with self.assertRaises(ValueError):
            server.propose_repair_for(self.id, {"statement_id": self.statement["id"]})
        with self.assertRaises(ValueError):
            server.propose_repair_for(self.id, {"statement_id": self.statement["id"], "finding_id": "f", "allow_external_ai": True})
        p = self.proposal()
        with self.assertRaises(ValueError): server.apply_repair(self.id, {"repair_id": p["id"], "approved": True})
        server.reject_repair(self.id, {"repair_id": p["id"], "reason": "wrong behavior"})
        with self.assertRaises(ValueError): self.apply(p)
        server.get_review(self.id)["repair_round"] = 3
        with self.assertRaises(ValueError): self.proposal()

    def test_missing_steps_target_is_explicit_and_context_files_cannot_be_patched(self):
        server.get_review(self.id)["findings"].append({"id":"missing", "kind":"missing_steps", "question":"q", "validation":{"status":"confirmed"}})
        with patch.object(server, "propose_repair", return_value={"revised_function":FIXED, "explanation_vi":"x"}):
            with self.assertRaises(ValueError): server.propose_repair_for(self.id, {"finding_id":"missing", "allow_external_ai":True})
            p = server.propose_repair_for(self.id, {"finding_id":"missing", "path":"m.py", "function":"clamp", "allow_external_ai":True})
            self.assertEqual(p["function"], "clamp")
            with self.assertRaises(ValueError): server.propose_repair_for(self.id, {"finding_id":"missing", "path":"context.py", "function":"f", "allow_external_ai":True})

    def test_removed_assertion_remains_unresolved_until_formalized_and_approved(self):
        assertion = next(s for s in self.review["statements"] if s["kind"] == "assertion")
        self.decide(assertion, "confirmed")
        p = self.proposal(FIXED.replace("    assert hi >= 0\n", ""))
        child = self.apply(p)
        goal = child["required_checks"][0]
        self.assertEqual(goal["status"], "needs_formalization")
        self.assertEqual(child["repair_verification"]["checked"], 0)
        with self.assertRaises(ValueError): server.run_checks(child["id"], ["anything"])
        statement = next(s for s in child["statements"] if s["kind"] == "return")
        self.handler.save_validation(child["id"], {"item_id": statement["id"], "status":"confirmed"})
        server.add_contract(child["id"], {"statement_id":statement["id"], "goal_id":goal["id"], "pre":"hi >= 0", "post":"0 <= __return__ <= hi"})
        check = server.propose_checks(child["id"])["checks"][0]
        with patch.object(verifier, "run_check", return_value={"status":"timeout"}):
            result = server.run_checks(child["id"], [check["id"]])
        self.assertEqual(result["repair_verification"]["checked"], 0)
        self.assertEqual(result["required_checks"][0]["status"], "timeout")

    def test_line_shift_preserves_assertion_goal_and_revalidation_is_required(self):
        assertion = next(s for s in self.review["statements"] if s["kind"] == "assertion")
        self.decide(assertion, "confirmed")
        p = self.proposal(FIXED.replace("    assert", "    # new context\n    assert"))
        child = self.apply(p)
        goal = child["required_checks"][0]
        self.assertEqual(goal["status"], "awaiting_revalidation")
        s = next(s for s in child["statements"] if s["id"] == goal["statement_id"])
        self.assertNotEqual(s["line"], assertion["line"])
        self.assertEqual(server.propose_checks(child["id"])["checks"], [])
        self.handler.save_validation(child["id"], {"item_id":s["id"], "status":"confirmed"})
        check = server.propose_checks(child["id"])["checks"][0]
        with patch.object(verifier, "run_check", return_value={"status":"no_counterexample_found"}):
            result = server.run_checks(child["id"], [check["id"]])
        self.assertEqual(result["repair_verification"]["checked"], 1)
        self.assertEqual(result["checks"][0]["result"]["snapshot_sha256"], child["snapshot_sha256"])

    def test_assertion_hidden_behind_false_condition_requires_formalization(self):
        assertion = next(s for s in self.review["statements"] if s["kind"] == "assertion")
        self.decide(assertion, "confirmed")
        p = self.proposal(FIXED.replace("    assert hi >= 0", "    if False:\n        assert hi >= 0"))
        child = self.apply(p)
        self.assertEqual(child["required_checks"][0]["status"], "needs_formalization")
        self.assertEqual(child["repair_verification"]["checked"], 0)

    def test_second_round_consent_lineage_and_limit_are_preserved(self):
        first = self.apply(self.proposal())
        s = next(s for s in first["statements"] if s["kind"] == "return")
        self.handler.save_validation(first["id"], {"item_id":s["id"], "status":"edited", "text":"Use an explicit upper bound branch"})
        with self.assertRaises(ValueError): server.propose_repair_for(first["id"], {"statement_id":s["id"]})
        revised = "def clamp(x: int, hi: int) -> int:\n    assert hi >= 0\n    if x > hi:\n        return hi\n    return max(0, x)"
        with patch.object(server, "propose_repair", return_value={"revised_function":revised,"explanation_vi":"x"}):
            p = server.propose_repair_for(first["id"], {"statement_id":s["id"], "allow_external_ai":True})
        second = server.apply_repair(first["id"], {"repair_id":p["id"], "approved":True, "expected_snapshot_sha256":first["snapshot_sha256"]})
        self.assertEqual(second["repair_round"], 2)
        self.assertEqual(second["root_review_id"], self.id)
        self.assertEqual(second["parent_review_id"], first["id"])
        self.assertFalse(second["external_ai_consent"])


class HttpWorkflowTests(unittest.TestCase):
    def test_full_http_lifecycle(self):
        app = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        thread = Thread(target=app.serve_forever, daemon=True)
        thread.start()
        base = "http://127.0.0.1:" + str(app.server_port)
        def request(route, payload=None):
            req = Request(base + route, data=json.dumps(payload).encode() if payload is not None else None,
                          headers={"Content-Type":"application/json"})
            with urlopen(req) as response: return json.load(response)
        try:
            sample = request("/api/sample/repair")
            review = request("/api/reviews/analyze", {
                "snapshot_id": sample["id"], "ai_generated_files": sample["changed_files"], "prompt": sample["prompt"],
            })
            prefix = "/api/reviews/" + review["id"]
            statement = next(s for s in review["statements"] if s["kind"] == "return")
            request(prefix + "/validation", {"item_id":statement["id"], "status":"edited", "text":"Use upper bound"})
            with patch.object(server, "propose_repair", return_value={"revised_function":FIXED, "explanation_vi":"x"}):
                p = request(prefix + "/repair/propose", {"statement_id":statement["id"], "allow_external_ai":True})
                rejected = request(prefix + "/repair/propose", {"statement_id":statement["id"], "allow_external_ai":True})
            request(prefix + "/repair/reject", {"repair_id":rejected["id"]})
            child = request(prefix + "/repair/apply", {"repair_id":p["id"], "approved":True, "expected_snapshot_sha256":review["snapshot_sha256"]})
            self.assertEqual(request("/api/reviews/" + child["id"])["parent_review_id"], review["id"])
            self.assertEqual(child["crosshair"]["status"], "not_run")
            self.assertEqual(request(prefix)["repairs"][1]["status"], "rejected")
        finally:
            app.shutdown()
            app.server_close()
            thread.join(5)
