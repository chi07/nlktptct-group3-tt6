import unittest

import server
import verifier

needs_crosshair = unittest.skipUnless(verifier.crosshair_command(), "CrossHair chưa được cài")
FILES = [{"path": "m.py", "content": "def bad(x: int):\n    assert x != 7\n    return x\n\ndef good(x: int):\n    assert x * x >= 0\n    return x\n"}]


class VerifierTests(unittest.TestCase):
    @needs_crosshair
    def test_counterexample_found(self):
        result = verifier.run_check(FILES, "m.py", "bad")
        self.assertEqual(result["status"], "counterexample")
        self.assertEqual(result["assertion_line"], 2)
        self.assertIn("7", result["call"])
        self.assertTrue(verifier.run_check(FILES, "m.py", "bad", 2)["on_confirmed_line"])
        self.assertFalse(verifier.run_check(FILES, "m.py", "bad", 3)["on_confirmed_line"])

    @needs_crosshair
    def test_no_counterexample_is_not_a_proof(self):
        result = verifier.run_check(FILES, "m.py", "good")
        self.assertIn(result["status"], {"no_counterexample_found", "confirmed_all_paths"})
        self.assertIn("chứng minh", result["reason"])

    @needs_crosshair
    def test_exhausted_paths_are_distinguished_from_unconfirmed(self):
        easy = [{"path": "m.py", "content": "def f(x: int):\n    assert abs(x) >= 0\n"}]
        self.assertEqual(verifier.run_check(easy, "m.py", "f")["status"], "confirmed_all_paths")

    @needs_crosshair
    def test_other_exceptions_are_not_assertion_failures(self):
        files = [{"path": "m.py", "content": "def f(x: int):\n    if x < 0:\n        raise ValueError('neg')\n    assert x >= 0\n"}]
        self.assertIn(verifier.run_check(files, "m.py", "f")["status"], {"no_counterexample_found", "confirmed_all_paths"})

    @needs_crosshair
    def test_timeout_and_bad_inputs_have_distinct_statuses(self):
        self.assertEqual(verifier.run_check(FILES, "m.py", "bad", wall=0)["status"], "timeout")
        self.assertEqual(verifier.run_check(FILES, "m.py", "missing")["status"], "unsupported")
        self.assertEqual(verifier.run_check(FILES, "m.py", "a.b")["status"], "unsupported")
        escape = [{"path": "../x.py", "content": ""}]
        self.assertEqual(verifier.run_check(escape, "x.py", "f")["status"], "unsupported")


CONTRACT_FILES = [{"path": "c.py", "content": "def clamp(x: int, hi: int) -> int:\n    if hi < 0:\n        raise ValueError('hi')\n    return x if x < hi else hi + 1\n"}]


class ContractTests(unittest.TestCase):
    def test_validation_rejects_unsafe_or_malformed_expressions(self):
        for pre, post, raises in [("", "", []), ("", "a\nb", []), ("", 'x"""', []), ("", "x +", []), ("", "True", ["a b"]), ("", "x" * 301, [])]:
            with self.assertRaises(ValueError, msg=(pre, post, raises)):
                verifier.validate_contract(pre, post, raises)

    @needs_crosshair
    def test_violated_contract_gives_counterexample_and_declared_raises_are_allowed(self):
        wrong = verifier.validate_contract("", "__return__ <= hi", ["ValueError"])
        result = verifier.run_check(CONTRACT_FILES, "c.py", "clamp", None, wrong)
        self.assertEqual(result["status"], "counterexample")
        self.assertIn("hi", result["call"])
        right = verifier.validate_contract("hi >= 0", "__return__ <= hi + 1", [])
        self.assertIn(verifier.run_check(CONTRACT_FILES, "c.py", "clamp", None, right)["status"], {"no_counterexample_found", "confirmed_all_paths"})
        undeclared = verifier.validate_contract("", "True", [])
        self.assertEqual(verifier.run_check(CONTRACT_FILES, "c.py", "clamp", None, undeclared)["status"], "counterexample")


class RunChecksTests(unittest.TestCase):
    def make_review(self, status):
        review = server.analyze({"prompt": "p", "files": FILES, "ai_generated_files": ["m.py"]})
        statement = next(s for s in review["statements"] if s["kind"] == "assertion" and s["function_context"] == "bad")
        handler = server.Handler.__new__(server.Handler)
        handler.save_validation(review["id"], {"item_id": statement["id"], "status": status, "text": "x khác 7"})
        return review["id"]

    @needs_crosshair
    def test_only_confirmed_and_approved_checks_run(self):
        rid = self.make_review("confirmed")
        checks = server.propose_checks(rid)["checks"]
        self.assertEqual(checks[0]["status"], "awaiting_reviewer_approval")
        with self.assertRaises(ValueError):
            server.run_checks(rid, [])
        out = server.run_checks(rid, [checks[0]["id"]])
        self.assertEqual(out["checks"][0]["result"]["status"], "counterexample")
        server_review = server.REVIEWS[rid]
        handler = server.Handler.__new__(server.Handler)
        handler.save_validation(rid, {"item_id": checks[0]["source_statement"], "status": "rejected"})
        self.assertNotIn("derived_checks", server_review)
        with self.assertRaises(ValueError):
            server.run_checks(rid, [checks[0]["id"]])

    @needs_crosshair
    def test_contract_requires_confirmed_statement_and_runs_after_approval(self):
        review = server.analyze({"prompt": "p", "files": CONTRACT_FILES, "ai_generated_files": ["c.py"]})
        statement = next(s for s in review["statements"] if s["kind"] == "return")
        rid = review["id"]
        with self.assertRaises(ValueError):
            server.add_contract(rid, {"statement_id": statement["id"], "post": "__return__ <= hi"})
        handler = server.Handler.__new__(server.Handler)
        handler.save_validation(rid, {"item_id": statement["id"], "status": "confirmed"})
        server.add_contract(rid, {"statement_id": statement["id"], "pre": "hi >= 0", "post": "__return__ <= hi"})
        checks = server.propose_checks(rid)["checks"]
        self.assertEqual([c["kind"] for c in checks], ["contract"])
        out = server.run_checks(rid, [checks[0]["id"]])
        self.assertEqual(out["checks"][0]["result"]["status"], "counterexample")
        handler.save_validation(rid, {"item_id": statement["id"], "status": "rejected"})
        self.assertEqual(server.propose_checks(rid)["checks"], [])

    def test_edited_assertion_is_not_executed(self):
        rid = self.make_review("edited")
        check = server.propose_checks(rid)["checks"][0]
        self.assertEqual(check["status"], "needs_formalization")
        with self.assertRaises(ValueError):
            server.run_checks(rid, [check["id"]])


if __name__ == "__main__":
    unittest.main()
