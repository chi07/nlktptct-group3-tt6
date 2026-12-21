"""S06: version-aware API knowledge base, verifier and version cross-check tool."""

import sys
import unittest

import apikb
import apikb_versions
import server

ALL = ["3.10", "3.11", "3.12", "3.13"]


def run(code, pythons=None):
    return apikb.verify_file("m.py", code, pythons=pythons or ALL)


def found(code, bucket="violations", pythons=None):
    return sorted((r["kb_id"], r["category"], tuple(r["pythons"])) for r in run(code, pythons)[bucket])


class KnowledgeBaseShapeTests(unittest.TestCase):
    def test_every_entry_was_checked_against_interpreters(self):
        kb = apikb.load_kb()
        self.assertGreaterEqual(len(kb["entries"]), 100)
        self.assertEqual(kb["target_pythons"], ALL)
        for entry in kb["entries"]:
            self.assertEqual(entry["verified"]["status"], "probed", entry["id"])
            self.assertTrue(set(ALL) <= set(entry["verified"]["pythons"]), entry["id"])
            self.assertIn(entry["kind"], {"function", "class", "module", "attribute"})

    def test_kb_matches_the_running_interpreter(self):
        version = "%d.%d" % sys.version_info[:2]
        kb = apikb.load_kb()
        if version not in kb.get("verified_with", {}):
            self.skipTest(f"Python {version} is outside the probed range")
        observed = apikb_versions.run_probes({version: sys.executable}, kb)[version]
        problems = {e["id"]: apikb_versions.check_entry(e, {version: observed[e["id"]]})[0] for e in kb["entries"]}
        self.assertEqual({k: v for k, v in problems.items() if v}, {})


class VersionAwareVerifierTests(unittest.TestCase):
    def test_removed_and_not_yet_added_apis(self):
        self.assertEqual(found("import itertools\nlist(itertools.batched([1], 2))\n"),
                         [("itertools.batched", "unavailable_api", ("3.10", "3.11"))])
        self.assertEqual(found("import itertools\nlist(itertools.batched([1], 2))\n", pythons=["3.12"]), [])
        self.assertEqual(found("import inspect\ninspect.getargspec(f)\n"), [("inspect.getargspec", "unavailable_api", ("3.11", "3.12", "3.13"))])

    def test_removed_modules_and_names_in_imports_and_references(self):
        self.assertEqual(found("import distutils.core\n"), [("distutils", "unavailable_api", ("3.12", "3.13"))])
        self.assertEqual(found("from distutils.core import setup\n"), [("distutils", "unavailable_api", ("3.12", "3.13"))])
        self.assertEqual(found("import tomllib\n"), [("tomllib", "unavailable_api", ("3.10",))])
        self.assertEqual(found("from collections import Mapping\n"), [("collections.Mapping", "unavailable_api", tuple(ALL))])
        self.assertEqual(found("import collections\nok = isinstance(x, collections.Mapping)\n"),
                         [("collections.Mapping", "unavailable_api", tuple(ALL))])
        self.assertEqual(found("import datetime\nnow = datetime.datetime.now(datetime.UTC)\n"),
                         [("datetime.UTC", "unavailable_api", ("3.10",))])
        self.assertEqual(found("import cgi\n", "warnings"), [("cgi", "deprecated", ("3.11", "3.12"))])

    def test_parameter_changes_between_versions(self):
        self.assertEqual(found("import random\nrandom.shuffle(xs, random.random)\n"),
                         [("random.shuffle", "param_version", ("3.11", "3.12", "3.13"))])
        self.assertEqual(found("import shutil\nshutil.rmtree(p, onexc=h)\n"), [("shutil.rmtree", "param_version", ("3.10", "3.11"))])
        self.assertEqual(found("import json\nd = json.loads(s, encoding='utf-8')\n"), [("json.loads", "param_version", tuple(ALL))])
        self.assertEqual(found("import glob\nfiles = glob.glob('*.py', root_dir=d)\n"), [])

    def test_exact_per_version_shapes(self):
        # 3.13 renamed hashlib.sha256's first parameter (string -> data) and made `string` keyword-only.
        self.assertEqual(found("import hashlib\nh = hashlib.sha256(b'x')\n"), [])
        self.assertEqual(found("import hashlib\nh = hashlib.sha256(data=b'x')\n"),
                         [("hashlib.sha256", "param_version", ("3.10", "3.11", "3.12"))])

    def test_signature_binding(self):
        self.assertEqual(found("import shutil\nshutil.copy2('a', 'b', 'c')\n"), [("shutil.copy2", "signature", tuple(ALL))])
        self.assertEqual(found("import os\nos.makedirs()\n"), [("os.makedirs", "signature", tuple(ALL))])
        self.assertEqual(found("import os\np = os.path.join('a', path='b')\n"), [("os.path.join", "signature", tuple(ALL))])
        self.assertEqual(found("import os\nos.makedirs('d', exist_ok=True)\nos.makedirs(*a, **k)\n"), [])

    def test_closed_keyword_sets_behind_kwargs(self):
        self.assertEqual(found("import json\ns = json.dumps(d, indnet=2)\n"), [("json.dumps", "signature", tuple(ALL))])
        self.assertEqual(found("import json\ns = json.dumps(d, cls=Enc, indnet=2)\n"), [])
        self.assertEqual(found("import csv\nw = csv.writer(fh, delimiter=';', sep=',')\n"), [("csv.writer", "signature", tuple(ALL))])
        self.assertEqual(found("import subprocess\nr = subprocess.run(['ls'], cwd='/', text=True)\n"), [])
        self.assertEqual(found("import subprocess\nr = subprocess.run(['ls'], process_group=0)\n"), [("subprocess.run", "signature", ("3.10",))])
        self.assertEqual(found("import subprocess\nr = subprocess.run(check=True)\n"), [("subprocess.run", "signature", tuple(ALL))])
        self.assertEqual(found("import sqlite3\nc = sqlite3.connect(':memory:', autocommit=True)\nc.close()\n"),
                         [("sqlite3.connect", "param_version", ("3.10", "3.11"))])

    def test_value_rules(self):
        cases = {
            "import re\nr = re.compile('(')\n": "re.compile",
            "import statistics\nm = statistics.stdev([1.0])\n": "statistics.stdev",
            "import statistics\nm = statistics.mean([])\n": "statistics.mean",
            "fh = open('f', encoding='utf-9')\nfh.close()\n": "builtins.open",
            "import math\nv = math.log(0)\n": "math.log",
            "q, r = divmod(7, 0)\n": "builtins.divmod",
            "c = chr(-1)\n": "builtins.chr",
            "import zipfile\nwith zipfile.ZipFile('a.zip', 'rw') as z:\n    pass\n": "zipfile.ZipFile",
            "import math\nv = math.log(8, 1)\n": "math.log",
            "import math\nv = math.factorial(3.0)\n": "math.factorial",
        }
        for code, kb_id in cases.items():
            self.assertEqual([r["kb_id"] for r in run(code)["violations"]], [kb_id], code)
        self.assertEqual(run("import re\nr = re.compile(r'(a|b)+')\nimport math\nv = math.log(2)\n")["violations"], [])

    def test_deprecations_are_warnings_not_violations(self):
        code = "import datetime, re\nt = datetime.datetime.utcnow()\nr = re.sub('a', 'b', s, 1)\n"
        result = run(code)
        self.assertEqual(result["violations"], [])
        self.assertEqual(sorted((w["kb_id"], tuple(w["pythons"])) for w in result["warnings"]),
                         [("datetime.datetime.utcnow", ("3.12", "3.13")), ("re.sub", ("3.13",))])
        self.assertEqual(run("import re\nr = re.sub('a', 'b', s, count=1)\n")["warnings"], [])
        self.assertEqual(found("import random\nrandom.shuffle(xs, random.random)\n", "warnings"),
                         [("random.shuffle", "deprecated", ("3.10",))])

    def test_resource_handling(self):
        leak = "def f(p):\n    fh = open(p)\n    return fh.read()\n"
        self.assertEqual([w["category"] for w in run(leak)["warnings"]], ["resource"])
        for ok in ("def f(p):\n    with open(p) as fh:\n        return fh.read()\n",
                   "def f(p):\n    fh = open(p)\n    try:\n        return fh.read()\n    finally:\n        fh.close()\n",
                   "def f(p):\n    fh = open(p)\n    return fh\n",
                   "class C:\n    def __init__(self, p):\n        self.fh = open(p)\n"):
            self.assertEqual(run(ok)["warnings"], [], ok)
        self.assertEqual([w["category"] for w in run("data = open('f').read()\n")["warnings"]], ["resource"])
        self.assertEqual([w["category"] for w in run("import json\nd = json.load(open('f'))\n")["warnings"]], ["resource"])

    def test_discarded_results(self):
        self.assertEqual([w["category"] for w in run("xs = [2, 1]\nsorted(xs)\n")["warnings"]], ["discarded_result"])
        self.assertEqual(run("xs = [2, 1]\nys = sorted(xs)\nprint(sorted(xs))\n")["warnings"], [])

    def test_kb_misses_are_reported_for_stdlib_only(self):
        result = run("import textwrap, mylib\nlines = textwrap.wrap(s, widht=3)\nmylib.go()\n")
        self.assertEqual([m["qualname"] for m in result["kb_misses"]], ["textwrap.wrap"])
        self.assertEqual(run("raise ValueError('x')\n")["kb_misses"], [])
        self.assertEqual(result["violations"], [])

    def test_target_python_validation(self):
        self.assertEqual(apikb.target_pythons(["3.12", "3.10", "3.12"]), ["3.10", "3.12"])
        self.assertEqual(apikb.target_pythons("3.11"), ["3.11"])
        for bad in (["2.7"], [], "x", [3.1]):
            with self.assertRaises(ValueError):
                apikb.target_pythons(bad)

    def test_lookup_and_alternatives_for_s05(self):
        info = apikb.lookup("itertools.batched", ["3.11", "3.12"])
        self.assertEqual({v: s["available"] for v, s in info["pythons"].items()}, {"3.11": False, "3.12": True})
        self.assertIn("strict", info["pythons"]["3.12"]["keywords"] + ["strict"])
        alts = apikb.alternatives("shutil.copyfile", 3)
        self.assertEqual(len(alts), 3)
        self.assertEqual([a["qualname"] for a in alts], ["shutil.copy", "shutil.copy2", "shutil.move"])
        self.assertTrue(all(a["source"] == "curated" for a in alts))
        self.assertIsNone(apikb.lookup("no.such.api"))
        self.assertLessEqual(len(apikb.alternatives("textwrap.wrap", 3)), 3)


class ServerIntegrationTests(unittest.TestCase):
    def payload(self, code, **extra):
        return {"prompt": "p", "files": [{"path": "a.py", "content": code}], "ai_generated_files": ["a.py"], **extra}

    def test_analyze_uses_requested_pythons(self):
        code = "import itertools, textwrap\nlist(itertools.batched([1, 2], 2))\nlines = textwrap.wrap('a b', 1)\n"
        review = server.analyze(self.payload(code, target_pythons=["3.12", "3.13"]))
        self.assertEqual(review["target_pythons"], ["3.12", "3.13"])
        self.assertEqual(review["api_checks"]["violations"], [])
        review = server.analyze(self.payload(code))
        self.assertEqual(review["target_pythons"], ALL)
        self.assertEqual([v["pythons"] for v in review["api_checks"]["violations"]], [["3.10", "3.11"]])
        self.assertEqual(review["api_checks"]["coverage"], {"stdlib_calls": 3, "in_kb": 2, "ratio": 0.6667})

    def test_analyze_rejects_unknown_pythons(self):
        with self.assertRaises(ValueError):
            server.analyze(self.payload("x = 1\n", target_pythons=["3.8"]))


class VersionToolTests(unittest.TestCase):
    def observed(self, present, params=None, probes=None, warnings=None):
        return {v: {"exists": v in present, "kind": "function", "params": params(v) if callable(params) else params,
                    "signature": "(x)", "probes": (probes or {}).get(v, []), "import_warnings": (warnings or {}).get(v, [])}
                for v in ["3.9", "3.10", "3.11", "3.12", "3.13"]}

    def test_detects_wrong_removal_version(self):
        entry = {"id": "m.f", "qualname": "m.f", "kind": "function", "removed_in": "3.13"}
        problems, _ = apikb_versions.check_entry(entry, self.observed({"3.9", "3.10", "3.11"}))
        self.assertEqual(problems, ["3.12: KB expects present, interpreter has it absent"])

    def test_param_ranges_are_derived_and_checked(self):
        def params(v):
            names = ["x"] + (["random"] if v in ("3.9", "3.10") else []) + (["strict"] if v == "3.13" else [])
            return [{"name": n, "kind": "pos_or_kw", "required": n == "x"} for n in names]
        obs = self.observed({"3.9", "3.10", "3.11", "3.12", "3.13"}, params)
        merged, _ = apikb_versions.merge_params({}, obs)
        self.assertEqual([(p["name"], p.get("added_in"), p.get("removed_in")) for p in merged],
                         [("x", None, None), ("random", None, "3.11"), ("strict", "3.13", None)])
        good = {"id": "f", "qualname": "f", "removed_params": {"random": "3.11"}, "added_params": {"strict": "3.13"}}
        self.assertEqual(apikb_versions.check_entry(good, obs)[0], [])
        bad = {"id": "f", "qualname": "f", "removed_params": {"random": "3.12"}}
        self.assertEqual(len(apikb_versions.check_entry(bad, obs)[0]), 1)
        self.assertEqual(apikb_versions.legacy_fields(merged), (1, 2, ["x", "strict"]))

    def test_probe_expectations_with_from_and_until(self):
        entry = {"id": "f", "qualname": "f", "deprecated_in": "3.11",
                 "probes": [{"code": "f()", "expect": "warn:DeprecationWarning", "from": "3.11", "until": "3.13"}]}
        outcomes = {"3.9": ["ok"], "3.10": ["ok"], "3.11": ["warn:DeprecationWarning"], "3.12": ["warn:DeprecationWarning"], "3.13": ["ok"]}
        obs = self.observed({"3.9", "3.10", "3.11", "3.12", "3.13"}, None, outcomes)
        self.assertEqual(apikb_versions.check_entry(entry, obs)[0], [])
        outcomes["3.13"] = ["warn:DeprecationWarning"]
        self.assertEqual(len(apikb_versions.check_entry(entry, self.observed({"3.9", "3.10", "3.11", "3.12", "3.13"}, None, outcomes))[0]), 1)

    def test_module_import_warning_is_checked(self):
        entry = {"id": "old", "qualname": "old", "kind": "module", "deprecated_in": "3.11", "removed_in": "3.13"}
        obs = self.observed({"3.9", "3.10", "3.11", "3.12"}, warnings={"3.11": ["DeprecationWarning"], "3.12": ["DeprecationWarning"]})
        for v in obs:
            obs[v]["kind"] = "module"
        self.assertEqual(apikb_versions.check_entry(entry, obs)[0], [])
        obs["3.12"]["import_warnings"] = []
        self.assertEqual(apikb_versions.check_entry(entry, obs)[0], ["3.12: import DeprecationWarning missing"])


if __name__ == "__main__":
    unittest.main()
