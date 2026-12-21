"""Read-only GitLab merge request import for the local CodeTrust server (GitLab REST API v4).

The server only contacts the GitLab instance named in CODETRUST_GITLAB_URL (default
https://gitlab.com), so a pasted URL cannot make it fetch from another host. A token, if needed,
comes from CODETRUST_GITLAB_TOKEN (scope read_api) and is sent as PRIVATE-TOKEN.
Output has the same shape as github_pr.import_pr, with kind "gitlab_mr".
"""

import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

import snapshot

PROJECT = r"[A-Za-z0-9][A-Za-z0-9_.-]*(?:/[A-Za-z0-9][A-Za-z0-9_.-]*){1,19}"
NUMBER = r"[1-9][0-9]{0,9}"
SHA = r"[0-9a-f]{40}"
MAX_FILES = 100


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def instance() -> str:
    url = (os.environ.get("CODETRUST_GITLAB_URL", "").strip() or "https://gitlab.com").rstrip("/")
    parsed = urlparse(url)
    if parsed.scheme != "https" and parsed.hostname not in {"localhost", "127.0.0.1"}:
        raise ValueError("CODETRUST_GITLAB_URL phải dùng https.")
    if parsed.path not in {"", "/"} or parsed.query or not parsed.hostname:
        raise ValueError("CODETRUST_GITLAB_URL chỉ gồm scheme và host, ví dụ https://gitlab.company.local.")
    return url


def parse_reference(reference: str, project: str, base: str) -> tuple[str, str]:
    """MR URL on the configured instance, or an MR number (iid) plus a project path."""
    host = re.escape(base)
    match = re.fullmatch(rf"{host}/({PROJECT})/-/merge_requests/({NUMBER})/?", reference)
    if match:
        project, number = match.groups()
    elif re.fullmatch(NUMBER, reference) and re.fullmatch(PROJECT, project):
        number = reference
    else:
        raise ValueError(f"Nhập URL merge request trên {base} hoặc số MR cùng đường dẫn dự án nhóm/dự án.")
    if any(part in {".", ".."} or part.endswith((".git", ".atom")) for part in project.split("/")):
        raise ValueError("Đường dẫn dự án GitLab không hợp lệ.")
    return project, number


def import_mr(reference: str, project: str = "") -> dict:
    base = instance()
    project, number = parse_reference(reference, project, base)
    root = f"{base}/api/v4/projects/{quote(project, safe='')}"
    mr_path = f"/merge_requests/{number}"
    token = os.environ.get("CODETRUST_GITLAB_TOKEN", "").strip()
    opener = build_opener(NoRedirect())
    deadline = time.monotonic() + 45

    def get(path, limit=5_000_000, raw=False):
        headers = {"Accept": "application/json", "User-Agent": "CodeTrust"}
        if token:
            headers["PRIVATE-TOKEN"] = token
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ValueError("Quá thời gian nhập merge request GitLab.")
        try:
            with opener.open(Request(root + path, headers=headers), timeout=min(10, remaining)) as response:
                content = response.read(limit + 1)
        except HTTPError as exc:
            exc.close()
            raise ValueError(f"GitLab trả HTTP {exc.code}. Kiểm tra quyền read_api và đường dẫn dự án.") from None
        except (URLError, TimeoutError):
            raise ValueError("Không thể kết nối GitLab hoặc yêu cầu đã hết thời gian.") from None
        if len(content) > limit:
            raise ValueError("Phản hồi GitLab vượt giới hạn nhập.")
        return content if raw else json.loads(content)

    def revision(mr):
        refs = mr.get("diff_refs") or {}
        return refs.get("base_sha"), refs.get("head_sha")

    mr = get(mr_path)
    base_sha, head_sha = revision(mr)
    if not all(isinstance(sha, str) and re.fullmatch(SHA, sha) for sha in (base_sha, head_sha)):
        raise ValueError("GitLab không trả về SHA base/head hợp lệ (diff_refs).")
    rows = []
    for page in range(1, MAX_FILES // 20 + 2):
        batch = get(f"{mr_path}/diffs?per_page=20&page={page}")
        rows.extend(batch)
        if len(batch) < 20:
            break
    if len(rows) > MAX_FILES:
        raise ValueError(f"Bản nhập trực tiếp hỗ trợ tối đa {MAX_FILES} tệp thay đổi trong một merge request.")
    if revision(get(mr_path)) != (base_sha, head_sha):
        raise ValueError("Merge request đã thay đổi khi đang tải. Hãy thử lại.")

    entries, patches = [], {}
    downloaded = 0
    for row in rows:
        path = row["new_path"]
        entry = {"path": path, "role": "changed"}
        entries.append(entry)
        if row.get("deleted_file"):
            entry["force"] = "deleted"
            continue
        candidates, _ = snapshot.build_manifest([entry])
        if candidates:
            if downloaded >= snapshot.MAX_TOTAL_CHARS * 4:
                entry["force"] = "over_total_limit"
                continue
            entry["data"] = get(f"/repository/files/{quote(path, safe='')}/raw?ref={head_sha}",
                                snapshot.MAX_FILE_CHARS * 4, raw=True)
            downloaded += len(entry["data"])
            if isinstance(row.get("diff"), str) and row["diff"] and not row.get("too_large"):
                patches[path] = row["diff"]
    files, manifest = snapshot.build_manifest(entries)
    if not files:
        raise ValueError("Merge request không có tệp .py hoặc .ts phù hợp để phân tích.")
    diff, changed_lines = {}, {}
    budget = snapshot.MAX_DIFF_TOTAL
    for file in files:
        path = file["path"]
        if path in patches:
            patch = patches[path]
            changed_lines[path] = snapshot.parse_changed_lines(patch)
            diff[path] = patch[:min(budget, snapshot.MAX_DIFF_CHARS)]
            budget -= len(diff[path])
    web_url = f"{base}/{project}/-/merge_requests/{number}"  # built locally, never taken from the response
    return {
        "kind": "gitlab_mr", "title": f"MR !{number} · {mr.get('title', '')}",
        "files": files, "manifest": manifest, "diff": diff, "changed_lines": changed_lines,
        "changed_files": [file["path"] for file in files],
        "source": {"repository": project, "base_commit": base_sha, "head_commit": head_sha,
                   "snapshot_kind": "gitlab_mr", "commit_verified": True, "pr_url": web_url,
                   "patch_unavailable": [file["path"] for file in files if file["path"] not in patches]},
    }
