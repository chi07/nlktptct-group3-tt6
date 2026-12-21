import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch

import server
import snapshot

def reasons(manifest):
    return {(m["path"], m["reason"]) for m in manifest}


class ManifestTests(unittest.TestCase):
    def test_every_entry_gets_a_status_and_reason(self):
        entries = [{"path": p, "data": d} for p, d in [("a.py", b"x=1\n"), ("../evil.py", b""), ("/abs.py", b""), ("c.txt", b"hi"), ("a.py", b"y=2\n"),
                                                       ("pkg/__pycache__/m.py", b""), ("bin.py", b"\xff\xfe"), ("nul.py", b"a\x00b"), ("big.py", b"x" * 70_000)]]
        entries.append({"path": "link.py", "data": b"", "symlink": True})
        files, manifest = snapshot.build_manifest(entries)
        self.assertEqual([f["path"] for f in files], ["a.py"])
        self.assertEqual(reasons(manifest), {("a.py", None), ("../evil.py", "bad_path"), ("/abs.py", "bad_path"), ("c.txt", "not_python"), ("a.py", "duplicate"),
                                             ("pkg/__pycache__/m.py", "ignored_dir"), ("bin.py", "not_utf8"), ("nul.py", "not_utf8"), ("big.py", "too_large"), ("link.py", "symlink")})
        self.assertTrue(all(m["detail"] for m in manifest if m["status"] == "skipped"))

    def test_session_limits_are_reported_not_silently_dropped(self):
        entries = [{"path": f"f{i}.py", "data": b"x=1\n"} for i in range(5)]
        files, manifest = snapshot.build_manifest(entries, max_files=3)
        self.assertEqual((len(files), sum(m["reason"] == "over_file_limit" for m in manifest)), (3, 2))
        files, manifest = snapshot.build_manifest(entries, max_total_chars=9)
        self.assertEqual((len(files), sum(m["reason"] == "over_total_limit" for m in manifest)), (2, 3))

    def test_changed_line_ranges(self):
        self.assertEqual(snapshot.parse_changed_lines("@@ -1,3 +1,4 @@\n a\n+b\n+c\n d\n@@ -10 +20,2 @@\n-x\n+y\n+z\n"), [[2, 3], [20, 21]])

    def test_diff_counts_added_prefix_increment_but_not_file_headers(self):
        diff = (
            "--- a/count.ts\n+++ b/count.ts\n"
            "@@ -1 +1,3 @@\n const count = 0;\n+++count;\n+return count;\n"
            "--- a/other.ts\n+++ b/other.ts\n"
            "@@ -5 +4,0 @@\n-removed\n"
        )
        self.assertEqual(snapshot.parse_changed_lines(diff), [[2, 3]])


class SourceMetadataTests(unittest.TestCase):
    base = {"files": [{"path": "a.py", "content": "x = 1\n"}, {"path": "notes.txt", "content": "hello"}], "ai_generated_files": ["a.py"]}

    def test_manual_commit_must_be_a_hash_and_is_not_verified(self):
        review = server.analyze({**self.base, "repository": "shop", "base_commit": "abcdef1", "head_commit": "A" * 40, "acceptance_criteria": " ok "})
        self.assertEqual((review["source"]["snapshot_kind"], review["source"]["commit_verified"]), ("manual_upload", False))
        self.assertEqual(review["source"]["snapshot_sha256"], review["snapshot_sha256"])
        for bad in [{"head_commit": "main"}, {"base_commit": "zzzzzzz"}, {"repository": "x" * 301}, {"acceptance_criteria": 5}]:
            with self.assertRaises(ValueError, msg=bad):
                server.analyze({**self.base, **bad})

    def test_non_python_files_are_in_manifest_and_a_python_file_is_required(self):
        review = server.analyze(self.base)
        self.assertEqual(reasons(review["manifest"]), {("a.py", None), ("notes.txt", "not_python")})
        self.assertEqual([f["path"] for f in review["files"]], ["a.py"])
        with self.assertRaises(ValueError):
            server.analyze({"files": [{"path": "notes.txt", "content": "x"}], "ai_generated_files": ["a.py"]})

    def test_criteria_feed_local_trace_links(self):
        review = server.analyze({"files": [{"path": "a.py", "content": "def parse_invoice(data):\n    return data\n"}], "ai_generated_files": ["a.py"], "prompt": "Do something",
                                 "acceptance_criteria": "Parse the invoice data"})
        self.assertTrue(any("invoice" in link["overlap_terms"] for link in review["trace_links"]))


class SnapshotHttpTests(unittest.TestCase):
    def setUp(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (httpd.shutdown(), httpd.server_close()))
        self.base = f"http://127.0.0.1:{httpd.server_address[1]}"

    def post(self, path, payload, headers=None):
        request = urllib.request.Request(
            self.base + path, data=json.dumps(payload).encode(), method="POST",
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            return urllib.request.urlopen(request)
        except urllib.error.HTTPError as exc:
            return exc

    def test_http_requires_pr_snapshot_and_uses_server_metadata(self):
        for route in ("/api/snapshots/zip", "/api/snapshots/git"):
            with self.post(route, {}) as response:
                self.assertEqual(response.code, 404)
        with self.post("/api/snapshots/zip", {}, {"Content-Type": "application/zip"}) as response:
            self.assertEqual(response.code, 403)
        with urllib.request.urlopen(self.base + "/api/sample/repair") as response:
            sample = json.load(response)
        payload = {"snapshot_id": sample["id"], "ai_generated_files": sample["changed_files"]}
        with self.post("/api/reviews/analyze", payload, {"Origin": "http://evil.example"}) as response:
            self.assertEqual(response.code, 403)
        for invalid in ({}, {"snapshot_id": "unknown"}, {**payload, "files": sample["files"]}):
            with self.post("/api/reviews/analyze", invalid) as response:
                self.assertEqual(response.code, 400)
        with self.post("/api/reviews/analyze", {**payload, "title": "forged", "head_commit": "a" * 40}) as response:
            self.assertEqual(response.status, 201)
            review = json.load(response)
        self.assertEqual(review["title"], sample["title"])
        self.assertEqual(review["source"]["snapshot_kind"], "sample_pr")
        self.assertIsNone(review["source"]["head_commit"])
        self.assertEqual(review["files"], sample["files"])

    def test_review_endpoints_require_exact_routes(self):
        review = server.analyze_pr({
            "snapshot_id": server.sample_pr_snapshot("/api/sample/repair")["id"],
            "ai_generated_files": ["clamp.py"],
        })
        path = f"/api/reviews/{review['id']}"
        for method, route in (
            ("GET", f"/api/reviews/extra/{review['id']}"),
            ("DELETE", f"/api/reviews/extra/{review['id']}"),
            ("POST", path + "/extra/validation"),
        ):
            request = urllib.request.Request(
                self.base + route, method=method, data=b"{}" if method == "POST" else None,
                headers={"Content-Type": "application/json"},
            )
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(request)
            with raised.exception as response:
                self.assertEqual(response.code, 404)
        with urllib.request.urlopen(self.base + path) as response:
            self.assertEqual(json.load(response)["id"], review["id"])

    def test_http_imports_and_analyzes_github_pr_by_snapshot_id(self):
        file = {"path": "total.py", "content": "x = 2\n"}
        imported = {
            "kind": "github_pr", "title": "PR #42 · Total", "files": [file],
            "manifest": [{"path": file["path"], "status": "accepted"}],
            "diff": {file["path"]: "@@ -1 +1 @@\n-x = 1\n+x = 2"},
            "changed_lines": {file["path"]: [[1, 1]]}, "changed_files": [file["path"]],
            "source": {"pr_url": "https://github.com/team/demo/pull/42", "repository": "team/demo",
                       "base_commit": "a" * 40, "head_commit": "b" * 40,
                       "snapshot_kind": "github_pr", "commit_verified": True},
        }
        with patch("github_pr.import_pr", return_value=imported) as import_pr:
            with self.post("/api/snapshots/github-pr", {"pr": "42", "repository": "team/demo"}) as response:
                self.assertEqual(response.status, 201)
                snap = json.load(response)
        import_pr.assert_called_once_with("42", "team/demo")
        with self.post("/api/reviews/analyze", {
            "snapshot_id": snap["id"], "prompt_source": "unavailable", "ai_generated_files": snap["changed_files"],
        }) as response:
            self.assertEqual(response.status, 201)
            review = json.load(response)
        self.assertEqual(review["source"]["pr_url"], imported["source"]["pr_url"])
        self.assertEqual(review["source"]["head_commit"], "b" * 40)
        self.assertTrue(review["statements"][0]["in_diff"])


    def test_http_imports_and_analyzes_gitlab_mr_by_snapshot_id(self):
        file = {"path": "total.py", "content": "x = 2\n"}
        imported = {
            "kind": "gitlab_mr", "title": "MR !7 · Total", "files": [file],
            "manifest": [{"path": file["path"], "status": "accepted"}],
            "diff": {file["path"]: "@@ -1 +1 @@\n-x = 1\n+x = 2"},
            "changed_lines": {file["path"]: [[1, 1]]}, "changed_files": [file["path"]],
            "source": {"pr_url": "https://gitlab.com/team/demo/-/merge_requests/7", "repository": "team/demo",
                       "base_commit": "c" * 40, "head_commit": "d" * 40,
                       "snapshot_kind": "gitlab_mr", "commit_verified": True},
        }
        with patch("gitlab_pr.import_mr", return_value=imported) as import_mr:
            with self.post("/api/snapshots/gitlab-mr", {"mr": "7", "project": "team/demo"}) as response:
                self.assertEqual(response.status, 201)
                snap = json.load(response)
        import_mr.assert_called_once_with("7", "team/demo")
        with self.assertRaises(ValueError):
            server.describe_source({"head_commit": "e" * 40}, imported)
        with self.post("/api/reviews/analyze", {
            "snapshot_id": snap["id"], "prompt_source": "unavailable", "ai_generated_files": snap["changed_files"],
        }) as response:
            self.assertEqual(response.status, 201)
            review = json.load(response)
        self.assertEqual(review["source"]["snapshot_kind"], "gitlab_mr")
        self.assertEqual(review["source"]["head_commit"], "d" * 40)
        self.assertTrue(review["statements"][0]["in_diff"])

if __name__ == "__main__":
    unittest.main()
