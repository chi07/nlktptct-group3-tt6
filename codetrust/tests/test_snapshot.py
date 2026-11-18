import io
import json
import os
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import server
import snapshot

GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def make_zip(members):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in members:
            if isinstance(content, zipfile.ZipInfo):
                archive.writestr(content, "target")
            else:
                archive.writestr(name, content)
    return buffer.getvalue()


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


class ZipTests(unittest.TestCase):
    def test_hostile_members_are_skipped_with_reasons(self):
        link = zipfile.ZipInfo("proj/link.py")
        link.external_attr = 0o120777 << 16
        data = make_zip([("proj/a.py", "x = 1\n"), ("proj/../../evil.py", "x"), ("proj/data.json", "{}"), ("proj/.git/hooks.py", "x"), ("proj/link.py", link)])
        result = snapshot.import_zip(data)
        self.assertEqual([f["path"] for f in result["files"]], ["a.py"])
        self.assertEqual(reasons(result["manifest"]), {("a.py", None), ("../../evil.py", "bad_path"), ("data.json", "not_python"), (".git/hooks.py", "ignored_dir"), ("link.py", "symlink")})
        self.assertFalse(result["source"]["commit_verified"])

    def test_unsupported_corrupt_and_bomb_archives_are_rejected(self):
        for data in [b"\x1f\x8b\x08gzip", b"PK\x03\x04junk", b"", make_zip([("a.py", "x" * 100)]) + b"x" * (snapshot.MAX_ARCHIVE_BYTES + 1)]:
            with self.assertRaises(ValueError):
                snapshot.import_zip(data)
        with self.assertRaises(ValueError):
            snapshot.import_zip(make_zip([("a.py", "0" * 5_000_000), ("b.py", "0" * 5_000_000)]))
        with self.assertRaises(ValueError):
            snapshot.import_zip(make_zip([("only.txt", "no python here")]))


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=GIT_ENV)


class GitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name).resolve() / "shop"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "symbolic-ref", "HEAD", "refs/heads/main")
        (self.repo / "svc.py").write_text("def total(x):\n    return x\n")
        (self.repo / "util.py").write_text("def helper():\n    return 1\n")
        (self.repo / "old.py").write_text("x = 1\n")
        git(self.repo, "add", "."); git(self.repo, "commit", "-qm", "base")
        self.base = "main"
        git(self.repo, "checkout", "-qb", "feature")
        (self.repo / "svc.py").write_text("def total(x):\n    if x < 0:\n        raise ValueError('neg')\n    return x * 2\n")
        (self.repo / "old.py").unlink()
        (self.repo / "notes.md").write_text("hi")
        os.symlink("/etc/passwd", self.repo / "evil.py")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "change")
        env = patch.dict(os.environ, {"CODETRUST_REPO_ROOTS": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_import_reads_only_the_diff_with_manifest_and_changed_lines(self):
        result = snapshot.import_git(str(self.repo), self.base, "feature")
        self.assertEqual(result["changed_files"], ["svc.py"])
        self.assertEqual({f["path"] for f in result["files"]}, {"svc.py", "util.py"})
        self.assertEqual(result["changed_lines"], {"svc.py": [[2, 4]]})
        self.assertIn("+    return x * 2", result["diff"]["svc.py"])
        self.assertTrue(result["source"]["commit_verified"])
        self.assertEqual(len(result["source"]["head_commit"]), 40)
        self.assertEqual(reasons(result["manifest"]) - {("util.py", None)}, {("svc.py", None), ("old.py", "deleted"), ("notes.md", "not_python"), ("evil.py", "symlink")})

    def test_context_can_be_disabled(self):
        self.assertEqual([f["path"] for f in snapshot.import_git(str(self.repo), self.base, "feature", include_context=False)["files"]], ["svc.py"])

    def test_unapproved_or_malformed_requests_are_rejected(self):
        for repo, base, head in [(self.tmp.name + "/../etc", "main", "feature"), ("/", "main", "feature"), (str(self.repo), "--output=/tmp/x", "feature"),
                                 (str(self.repo), "main", "nope"), (str(self.repo / "nodir"), "main", "feature"), (str(self.repo), "main", "main")]:
            with self.assertRaises(ValueError, msg=(repo, base, head)):
                snapshot.import_git(repo, base, head)
        with patch.dict(os.environ, {"CODETRUST_REPO_ROOTS": "/nonexistent-root"}):
            with self.assertRaises(ValueError):
                snapshot.import_git(str(self.repo), "main", "feature")
        (self.repo / "sub").mkdir()
        with self.assertRaises(ValueError):
            snapshot.import_git(str(self.repo / "sub"), "main", "feature")

    def test_analyze_uses_snapshot_metadata_and_marks_diff_statements(self):
        snap = server.import_snapshot_git({"repository": str(self.repo), "base": "main", "head": "feature"})
        review = server.analyze({"prompt": "Reject negative totals.", "acceptance_criteria": "Double the total.", "snapshot_id": snap["id"], "files": snap["files"],
                                 "ai_generated_files": snap["changed_files"], "base_commit": "main"[:0], "head_commit": snap["source"]["head_commit"][:10]})
        self.assertEqual(review["source"]["head_commit"], snap["source"]["head_commit"])
        self.assertTrue(review["source"]["commit_verified"])
        self.assertEqual(review["source"]["snapshot_kind"], "git")
        self.assertIn("svc.py", review["diff"])
        raise_item = next(s for s in review["statements"] if s["kind"] == "exception")
        self.assertTrue(raise_item["in_diff"])
        self.assertFalse(next(s for s in review["statements"] if s["path"] == "util.py")["in_diff"])
        self.assertIn("Double the total.", review["requirements_text"])
        self.assertEqual(review["acceptance_criteria"], "Double the total.")
        with self.assertRaises(ValueError):
            server.analyze({"snapshot_id": snap["id"], "files": [{"path": "svc.py", "content": "tampered = 1\n"}], "ai_generated_files": ["svc.py"]})
        with self.assertRaises(ValueError):
            server.analyze({"snapshot_id": "missing", "files": snap["files"], "ai_generated_files": snap["changed_files"]})
        with self.assertRaises(ValueError):
            server.analyze({"snapshot_id": snap["id"], "files": snap["files"], "ai_generated_files": snap["changed_files"], "head_commit": "0" * 40})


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


if __name__ == "__main__":
    unittest.main()
