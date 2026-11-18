import shutil
import unittest
from pathlib import Path

import server
import snapshot


@unittest.skipUnless(shutil.which("node") and
                     (Path(server.__file__).parent / "node_modules/typescript").is_dir(),
                     "Run npm ci --prefix codetrust to test TypeScript")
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
