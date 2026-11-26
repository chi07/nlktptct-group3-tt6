import unittest

import apikb
import server


def check(code):
    return apikb.verify_file("m.py", code)


def kinds(code):
    return sorted(v["kb_id"] for v in check(code)["violations"])


class ApiKbTests(unittest.TestCase):
    def test_kb_entries_have_source_and_valid_shape(self):
        kb = apikb.load_kb()
        self.assertTrue(kb["doc_version"])
        for entry in kb["entries"]:
            self.assertTrue(entry["source_url"].startswith("https://docs.python.org/3/"), entry["id"])
            if entry["kind"] in ("function", "class"):
                self.assertIn("min_args", entry)

    def test_documented_violations_are_found(self):
        cases = {
            "builtins.open": "open('f', 'rw')",
            "builtins.int": "int('1', 40)",
            "builtins.range": "range(0, 5, 0)",
            "random.randint": "import random\nrandom.randint(5, 1)",
            "time.sleep": "from time import sleep as nap\nnap(-1)",
            "math.sqrt": "import math\nmath.sqrt(-4)",
            "os.remove": "import os as o\no.remove('a', 'b')",
        }
        for kb_id, code in cases.items():
            self.assertEqual(kinds(code), [kb_id], code)

    def test_valid_usage_is_not_flagged(self):
        code = ("import random, os\nopen('f', 'rb+')\nopen('f', mode='w')\nint('1', 16)\nint('0x1', 0)\nrange(0, 5, 2)\n"
                "random.randint(1, 5)\nos.remove('a')\nshutil = None\n")
        self.assertEqual(check(code)["violations"], [])

    def test_shadowed_and_unimported_names_are_not_checked(self):
        self.assertEqual(kinds("def open(a, b, c):\n    pass\nopen(1, 2, 3)\n"), [])
        self.assertEqual(kinds("class R:\n    def randint(self, a, b):\n        pass\nrandom = R()\nrandom.randint(5, 1)\n"), [])
        self.assertEqual(kinds("def f(math):\n    return math.sqrt(-1)\n"), [])

    def test_unknown_keyword_and_arity(self):
        self.assertEqual(kinds("import os\nos.remove(pth='a')\n"), ["os.remove"])
        self.assertEqual(kinds("import os\nos.remove(*args)\n"), [])

    def test_unresolved_method_calls_only_get_candidates(self):
        result = check("def f(path):\n    path.remove_file()\n")
        self.assertEqual(result["violations"], [])
        self.assertTrue(all(u["status"] == "candidate_unselected" for u in result["unresolved"]))
        self.assertLessEqual(len(apikb.retrieve("remove delete file", 3)), 3)
        self.assertEqual(apikb.retrieve("remove delete file", 3)[0]["kb_id"], "os.remove")

    def test_analyze_reports_api_checks_for_ai_scope_only(self):
        files = [{"path": "a.py", "content": "import math\nmath.sqrt(-1)\n"}, {"path": "b.py", "content": "import math\nmath.sqrt(-2)\n"}]
        review = server.analyze({"prompt": "p", "files": files, "ai_generated_files": ["a.py"]})
        self.assertEqual([v["path"] for v in review["api_checks"]["violations"]], ["a.py"])

    def test_figure3_fixture_has_no_false_alarm(self):
        review = server.analyze(server.figure3_payload())
        self.assertEqual(review["api_checks"]["violations"], [])


if __name__ == "__main__":
    unittest.main()
