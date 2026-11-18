"""Read-only GitHub PR import for the local CodeTrust server."""

import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

import snapshot

REPO = r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}"
NUMBER = r"[1-9][0-9]{0,9}"
SHA = r"[0-9a-f]{40}"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def import_pr(reference: str, repository: str) -> dict:
    match = re.fullmatch(rf"https://github\.com/({REPO})/pull/({NUMBER})/?", reference)
    if match:
        repository, number = match.groups()
    elif re.fullmatch(NUMBER, reference) and re.fullmatch(REPO, repository):
        number = reference
    else:
        raise ValueError("Nhập URL PR trên github.com hoặc số PR cùng kho owner/repo.")
    if repository.split("/")[1] in {".", ".."}:
        raise ValueError("Tên kho GitHub không hợp lệ.")

    root = f"https://api.github.com/repos/{repository}"
    pr_path = f"/pulls/{number}"
    token = os.environ.get("CODETRUST_GITHUB_TOKEN", "").strip()
    opener = build_opener(NoRedirect())
    deadline = time.monotonic() + 45

    def get(path, limit=5_000_000, raw=False):
        headers = {"Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
                   "User-Agent": "CodeTrust"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ValueError("Quá thời gian nhập PR GitHub.")
        try:
            with opener.open(Request(root + path, headers=headers), timeout=min(10, remaining)) as response:
                content = response.read(limit + 1)
        except HTTPError as exc:
            exc.close()
            raise ValueError(f"GitHub trả HTTP {exc.code}. Kiểm tra quyền đọc kho và giới hạn API.") from None
        except (URLError, TimeoutError):
            raise ValueError("Không thể kết nối GitHub hoặc yêu cầu đã hết thời gian.") from None
        if raw:
            return content
        if len(content) > limit:
            raise ValueError("Phản hồi GitHub vượt giới hạn nhập.")
        return json.loads(content)

    def revision(pr):
        return pr["base"]["sha"], pr["head"]["sha"]

    pr = get(pr_path)
    base, head = revision(pr)
    if not all(re.fullmatch(SHA, sha) for sha in (base, head)):
        raise ValueError("GitHub không trả về SHA hợp lệ.")
    if pr["changed_files"] > 100:
        raise ValueError("Bản nhập trực tiếp hỗ trợ tối đa 100 tệp thay đổi trong một PR.")
    rows = get(pr_path + "/files?per_page=100")
    latest = get(pr_path)
    if revision(latest) != (base, head) or len(rows) != latest["changed_files"]:
        raise ValueError("PR đã thay đổi khi đang tải. Hãy thử lại.")

    entries, patches = [], {}
    downloaded = 0
    for row in rows:
        path = row["filename"]
        entry = {"path": path, "role": "changed"}
        entries.append(entry)
        if row["status"] == "removed":
            entry["force"] = "deleted"
            continue
        candidates, _ = snapshot.build_manifest([entry])
        if candidates:
            if downloaded >= snapshot.MAX_TOTAL_CHARS * 4:
                entry["force"] = "over_total_limit"
                continue
            sha = row["sha"]
            if not re.fullmatch(SHA, sha):
                raise ValueError("GitHub không trả về mã blob hợp lệ.")
            entry["data"] = get(f"/git/blobs/{sha}", snapshot.MAX_FILE_CHARS * 4, raw=True)
            downloaded += len(entry["data"])
            if isinstance(row.get("patch"), str):
                patches[path] = row["patch"]
    files, manifest = snapshot.build_manifest(entries)
    if not files:
        raise ValueError("PR không có tệp .py hoặc .ts phù hợp để phân tích.")
    diff, changed_lines = {}, {}
    budget = snapshot.MAX_DIFF_TOTAL
    for file in files:
        path = file["path"]
        if path in patches:
            patch = patches[path]
            changed_lines[path] = snapshot.parse_changed_lines(patch)
            diff[path] = patch[:min(budget, snapshot.MAX_DIFF_CHARS)]
            budget -= len(diff[path])
    return {
        "kind": "github_pr", "title": f"PR #{number} · {pr['title']}",
        "files": files, "manifest": manifest, "diff": diff, "changed_lines": changed_lines,
        "changed_files": [file["path"] for file in files],
        "source": {"repository": repository, "base_commit": base, "head_commit": head,
                   "snapshot_kind": "github_pr", "commit_verified": True,
                   "pr_url": f"https://github.com/{repository}/pull/{number}",
                   "patch_unavailable": [file["path"] for file in files if file["path"] not in patches]},
    }
