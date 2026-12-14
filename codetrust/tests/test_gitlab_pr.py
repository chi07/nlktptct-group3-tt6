import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import gitlab_pr
import server

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs"))
import asis_metrics_gitlab as metrics  # noqa: E402

ENV = {"CODETRUST_GITLAB_URL": "https://gitlab.company.local", "CODETRUST_GITLAB_TOKEN": "t"}


def body(value):
    return io.BytesIO(json.dumps(value).encode())


class GitlabMRTests(unittest.TestCase):
    def setUp(self):
        self.base, self.head = "a" * 40, "b" * 40
        self.mr = {"iid": 7, "title": "Clamp total", "diff_refs": {"base_sha": self.base, "head_sha": self.head},
                   "web_url": "https://evil.example/x"}
        self.diffs = [
            {"new_path": "billing/total.py", "diff": "@@ -1 +1,2 @@\n-x = 1\n+x = 2\n+y = 3", "deleted_file": False},
            {"new_path": "README.md", "diff": "@@ -1 +1 @@\n-a\n+b", "deleted_file": False},
            {"new_path": "old.py", "diff": "", "deleted_file": True},
        ]

    @patch.dict(os.environ, ENV)
    @patch("gitlab_pr.build_opener")
    def test_snapshot_and_local_review(self, build_opener):
        opener = build_opener.return_value
        opener.open.side_effect = [body(self.mr), body(self.diffs), body(self.mr), io.BytesIO(b"x = 2\ny = 3\n")]
        imported = server.store_snapshot(gitlab_pr.import_mr(
            "https://gitlab.company.local/team/core/api/-/merge_requests/7"))
        self.assertEqual(imported["kind"], "gitlab_mr")
        self.assertEqual(imported["source"]["repository"], "team/core/api")
        self.assertEqual(imported["source"]["head_commit"], self.head)
        self.assertEqual(imported["source"]["pr_url"], "https://gitlab.company.local/team/core/api/-/merge_requests/7")
        self.assertEqual(imported["changed_lines"], {"billing/total.py": [[1, 2]]})
        self.assertEqual([x["reason"] for x in imported["manifest"]], [None, "not_python", "deleted"])
        urls = [call.args[0].full_url for call in opener.open.call_args_list]
        self.assertTrue(all(u.startswith("https://gitlab.company.local/api/v4/projects/team%2Fcore%2Fapi") for u in urls))
        self.assertTrue(urls[-1].endswith(f"/repository/files/billing%2Ftotal.py/raw?ref={self.head}"))
        self.assertEqual(opener.open.call_args.args[0].get_header("Private-token"), "t")

    @patch.dict(os.environ, ENV)
    @patch("gitlab_pr.build_opener")
    def test_number_and_project(self, build_opener):
        build_opener.return_value.open.side_effect = [body(self.mr), body(self.diffs[:1]), body(self.mr),
                                                      io.BytesIO(b"x = 2\n")]
        imported = gitlab_pr.import_mr("7", "team/api")
        self.assertEqual(imported["title"], "MR !7 · Clamp total")

    @patch.dict(os.environ, ENV)
    @patch("gitlab_pr.build_opener")
    def test_rejects_mr_that_changed_during_import(self, build_opener):
        changed = {**self.mr, "diff_refs": {"base_sha": self.base, "head_sha": "d" * 40}}
        build_opener.return_value.open.side_effect = [body(self.mr), body([]), body(changed)]
        with self.assertRaisesRegex(ValueError, "đã thay đổi"):
            gitlab_pr.import_mr("7", "team/api")

    @patch.dict(os.environ, ENV)
    @patch("gitlab_pr.build_opener")
    def test_rejects_other_host_before_network(self, build_opener):
        for ref in ("https://gitlab.com/team/api/-/merge_requests/7",
                    "https://gitlab.company.local.evil.org/team/api/-/merge_requests/7",
                    "https://gitlab.company.local/team/../api/-/merge_requests/7"):
            with self.assertRaises(ValueError):
                gitlab_pr.import_mr(ref)
        build_opener.assert_not_called()

    @patch.dict(os.environ, {"CODETRUST_GITLAB_URL": "http://gitlab.company.local"})
    def test_requires_https_instance(self):
        with self.assertRaisesRegex(ValueError, "https"):
            gitlab_pr.import_mr("7", "team/api")


class GitlabMetricsTests(unittest.TestCase):
    def test_first_review_and_approval(self):
        mr = {"iid": 1, "created_at": "2026-10-01T08:00:00Z", "state": "merged", "author": {"id": 5}}
        notes = [
            {"created_at": "2026-10-01T09:00:00Z", "system": False, "author": {"id": 5}, "body": "self note"},
            {"created_at": "2026-10-01T12:00:00Z", "system": False, "author": {"id": 9}, "body": "why?"},
            {"created_at": "2026-10-02T02:00:00Z", "system": True, "author": {"id": 9},
             "body": "approved this merge request"},
        ]
        row = metrics.mr_row(mr, notes)
        self.assertEqual(row["hours_to_first_review"], 4.0)
        self.assertEqual(row["hours_to_approve"], 18.0)
        self.assertTrue(row["merged"])

    def test_no_review(self):
        row = metrics.mr_row({"iid": 2, "created_at": "2026-10-01T08:00:00Z", "author": {"id": 1}}, [])
        self.assertIsNone(row["hours_to_first_review"])
        self.assertEqual(metrics.summarize([row])["hours_to_first_review"]["n"], 0)

    def test_summary_quartiles(self):
        stats = metrics.summary([1, 2, 3, 4, 5, None])
        self.assertEqual((stats["n"], stats["median"]), (5, 3))


if __name__ == "__main__":
    unittest.main()
