import io
import json
import unittest
from unittest.mock import patch

import github_pr
import server


class GithubPRTests(unittest.TestCase):
    def setUp(self):
        self.base, self.head, self.blob = ("a" * 40, "b" * 40, "c" * 40)
        self.pr = {"title": "Calculate total", "changed_files": 3,
                   "base": {"sha": self.base}, "head": {"sha": self.head}}

    @patch("github_pr.build_opener")
    def test_snapshot_and_local_review(self, build_opener):
        rows = [
            {"filename": "total.py", "status": "modified", "sha": self.blob,
             "patch": "@@ -1 +1 @@\n-x = 1\n+x = 2"},
            {"filename": "readme.md", "status": "modified"},
            {"filename": "old.py", "status": "removed"},
        ]
        opener = build_opener.return_value
        opener.open.side_effect = [io.BytesIO(json.dumps(x).encode()) for x in
                                   (self.pr, rows, self.pr)] + [io.BytesIO(b"x = 2\n")]
        imported = server.store_snapshot(github_pr.import_pr("42", "team/demo"))
        self.assertEqual(imported["source"]["head_commit"], self.head)
        self.assertEqual(imported["changed_lines"], {"total.py": [[1, 1]]})
        self.assertEqual([x["reason"] for x in imported["manifest"]], [None, "not_python", "deleted"])
        self.assertTrue(opener.open.call_args.args[0].full_url.endswith(f"/git/blobs/{self.blob}"))
        review = server.analyze({"title": imported["title"], "prompt_source": "unavailable",
                                 "snapshot_id": imported["id"], "files": imported["files"],
                                 "ai_generated_files": imported["changed_files"]})
        self.assertEqual(review["source"]["pr_url"], "https://github.com/team/demo/pull/42")
        self.assertTrue(review["statements"][0]["in_diff"])

    @patch("github_pr.build_opener")
    def test_rejects_pr_that_changed_during_import(self, build_opener):
        changed = {**self.pr, "head": {"sha": "d" * 40}}
        build_opener.return_value.open.side_effect = [
            io.BytesIO(json.dumps(x).encode()) for x in (self.pr, [], changed)
        ]
        with self.assertRaisesRegex(ValueError, "đã thay đổi"):
            github_pr.import_pr("https://github.com/team/demo/pull/42", "")

    @patch("github_pr.build_opener")
    def test_rejects_non_github_url_before_network(self, build_opener):
        with self.assertRaises(ValueError):
            github_pr.import_pr("https://example.org/team/demo/pull/42", "")
        build_opener.assert_not_called()
