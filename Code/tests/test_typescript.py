import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import server
import snapshot


@unittest.skipUnless(shutil.which("node") and
                     (Path(server.__file__).parent / "node_modules/typescript").is_dir(),
                     "Run npm ci from the Code directory to test TypeScript")
class TypeScriptTests(unittest.TestCase):
    def test_imported_typescript_review(self):
        source = "export async function total(x: number): Promise<number> {\n  if (x < 0) throw Error('negative');\n  return await Promise.resolve(x);\n}"
        files, manifest = snapshot.build_manifest([
            {"path": "total.ts", "data": source.encode()},
            {"path": "ignored.js", "data": b"let x = 1;"},
        ])
        self.assertEqual(len(files), 1)
        self.assertEqual(manifest[-1]["status"], "skipped")
        review = server.analyze({"files": files, "ai_generated_files": ["total.ts"], "prompt": "Return total."})
        units = review["statements"]
        self.assertEqual({unit["kind"] for unit in units}, {"function", "condition", "raise", "return", "await", "call"})
        self.assertEqual(units[1]["parent_id"], units[0]["id"])
        self.assertEqual(units[1]["line"], 2)
        self.assertEqual(server.propose_checks(review["id"])["checks"], [])

    def test_syntax_error_has_path_and_line(self):
        with self.assertRaisesRegex(ValueError, "broken.ts:1:"):
            server.analyze({"files": [{"path": "broken.ts", "content": "const x: = 1;"}],
                            "ai_generated_files": ["broken.ts"]})

    def test_python_repair_rejects_typescript_before_model_call(self):
        review = server.analyze({"files": [{"path":"total.ts", "content":"function total(x: number) { return x; }"}],
                                 "ai_generated_files":["total.ts"]})
        handler = server.Handler.__new__(server.Handler)
        for kind in ("function", "return"):
            with self.subTest(kind=kind):
                statement = next(s for s in review["statements"] if s["kind"] == kind)
                handler.save_validation(review["id"], {
                    "item_id": statement["id"], "status": "edited", "text": "Return x + 1",
                })
                with patch.object(server, "propose_repair") as model:
                    with self.assertRaisesRegex(ValueError, "Python"):
                        server.propose_repair_for(review["id"], {
                            "statement_id": statement["id"], "allow_external_ai": True,
                        })
                model.assert_not_called()

    def test_python_repair_preserves_typescript_context_in_child_snapshot(self):
        source = "export function other(x: number) { return x; }"
        review = server.analyze({"files":[{"path":"main.py", "content":"def f(x: int):\n    return x\n"},
                                          {"path":"context.ts", "content":source}], "ai_generated_files":["main.py"]})
        s = next(s for s in review["statements"] if s["path"] == "main.py" and s["kind"] == "return")
        handler = server.Handler.__new__(server.Handler)
        handler.save_validation(review["id"], {"item_id":s["id"], "status":"edited", "text":"Return x + 1"})
        with patch.object(server, "propose_repair", return_value={"revised_function":"def f(x: int):\n    return x + 1", "explanation_vi":"x"}):
            p = server.propose_repair_for(review["id"], {"statement_id":s["id"], "allow_external_ai":True})
        child = server.apply_repair(review["id"], {"repair_id":p["id"], "approved":True, "expected_snapshot_sha256":review["snapshot_sha256"]})
        self.assertEqual(next(f["content"] for f in child["files"] if f["path"] == "context.ts"), source)
        self.assertTrue(any(s.get("language") == "typescript" for s in child["statements"]))
        self.assertEqual(child["crosshair"]["status"], "not_run")
