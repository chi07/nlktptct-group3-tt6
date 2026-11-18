"""Safe snapshot/diff ingestion (SRS FR-03): manifest, zip archives and read-only local git.

Nothing here executes uploaded code or touches the network. Archives are read in memory (never extracted to disk);
git is invoked read-only (rev-parse, diff, ls-tree, cat-file) inside repositories under an approved root list.
"""

from __future__ import annotations

import hashlib
import io
import os
import re
import stat
import subprocess
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

MAX_FILES = 80
MAX_FILE_CHARS = 60_000
MAX_TOTAL_CHARS = 450_000
MAX_ARCHIVE_BYTES = 2_000_000
MAX_ARCHIVE_ENTRIES = 2_000
MAX_ARCHIVE_UNCOMPRESSED = 8_000_000
MAX_RATIO = 200
MAX_DIFF_CHARS = 60_000
MAX_DIFF_TOTAL = 300_000
GIT_TIMEOUT = 30
GIT_OUTPUT_LIMIT = 5_000_000
IGNORED_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".tox", ".mypy_cache", ".pytest_cache"}
REF_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/@~^-]{0,99}$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
REASONS = {
    "bad_path": "Đường dẫn không hợp lệ (tuyệt đối, chứa .. hoặc ký tự cấm).",
    "symlink": "Liên kết tượng trưng (symlink) bị chặn.",
    "ignored_dir": "Nằm trong thư mục bị bỏ qua (.git, __pycache__, .venv, node_modules…).",
    "not_python": "Định dạng không hỗ trợ. Chọn .py hoặc .ts.",
    "duplicate": "Đường dẫn bị lặp.",
    "too_large": "Vượt giới hạn kích thước tệp.",
    "not_utf8": "Không phải văn bản UTF-8 hoặc chứa byte NUL.",
    "over_file_limit": "Vượt giới hạn số tệp của phiên.",
    "over_total_limit": "Vượt giới hạn tổng kích thước của phiên.",
    "encrypted": "Tệp trong archive bị mã hóa.",
    "archive_bomb": "Tỷ lệ nén bất thường (nghi zip bomb).",
    "deleted": "Tệp bị xóa trong thay đổi.",
    "submodule": "Submodule bị bỏ qua.",
}


def normalize_path(raw: str) -> str:
    text = raw.replace("\\", "/")
    if not text or "\x00" in text or len(text) > 300 or re.match(r"^[A-Za-z]:", text):
        raise ValueError("Đường dẫn tệp không hợp lệ.")
    path = PurePosixPath(text)
    if path.is_absolute() or not path.parts or any(part in {"..", "."} for part in path.parts):
        raise ValueError("Đường dẫn tệp không hợp lệ.")
    return str(path)


def build_manifest(entries: list[dict[str, Any]], max_files: int = MAX_FILES, max_file_chars: int = MAX_FILE_CHARS,
                   max_total_chars: int = MAX_TOTAL_CHARS) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    """entries: {path, data: bytes, symlink?: bool, role?: str}. Returns (accepted files, manifest of every entry with reason)."""
    accepted: list[dict[str, str]] = []
    manifest: list[dict[str, Any]] = []
    seen: set[str] = set()
    total = 0
    for entry in entries:
        raw = str(entry["path"])
        role = entry.get("role")

        def record(status: str, reason: str | None = None, path: str = raw, **extra: Any) -> None:
            manifest.append({"path": path, "status": status, "reason": reason, "detail": REASONS.get(reason or "", ""), **({"role": role} if role else {}), **extra})

        try:
            path = normalize_path(raw)
        except ValueError:
            record("skipped", "bad_path")
            continue
        data = entry.get("data", b"")
        checks = [
            (entry.get("force"), True), ("symlink", entry.get("symlink")), ("ignored_dir", any(p in IGNORED_DIRS for p in path.split("/")[:-1])),
            ("not_python", not path.endswith((".py", ".ts"))), ("duplicate", path in seen), ("too_large", len(data) > max_file_chars * 4),
        ]
        reason = next((name for name, hit in checks if hit and name), None)
        text = ""
        if reason is None:
            try:
                text = data.decode("utf-8")
                reason = "not_utf8" if "\x00" in text else "too_large" if len(text) > max_file_chars else None
            except UnicodeDecodeError:
                reason = "not_utf8"
        if reason is None and len(accepted) >= max_files:
            reason = "over_file_limit"
        if reason is None and total + len(text) > max_total_chars:
            reason = "over_total_limit"
        if reason:
            record("skipped", reason, path)
            continue
        seen.add(path)
        total += len(text)
        accepted.append({"path": path, "content": text})
        record("accepted", None, path, chars=len(text), sha256=hashlib.sha256(data).hexdigest())
    return accepted, manifest


def read_zip(data: bytes) -> list[dict[str, Any]]:
    """Validate a zip before reading any member. Raises ValueError for unsupported or hostile archives."""
    if len(data) > MAX_ARCHIVE_BYTES:
        raise ValueError(f"Archive vượt giới hạn {MAX_ARCHIVE_BYTES:,} byte.")
    if not data.startswith(b"PK\x03\x04"):
        raise ValueError("Định dạng archive không được hỗ trợ; chỉ nhận .zip.")
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ValueError("Archive zip bị hỏng.") from exc
    infos = [i for i in archive.infolist() if not i.is_dir()]
    if len(archive.infolist()) > MAX_ARCHIVE_ENTRIES:
        raise ValueError(f"Archive có quá {MAX_ARCHIVE_ENTRIES} mục.")
    if sum(i.file_size for i in infos) > MAX_ARCHIVE_UNCOMPRESSED:
        raise ValueError(f"Dung lượng giải nén vượt {MAX_ARCHIVE_UNCOMPRESSED:,} byte (nghi zip bomb).")
    names = [i.filename.replace("\\", "/") for i in infos]
    roots = {n.split("/", 1)[0] for n in names}
    strip = len(roots) == 1 and all("/" in n for n in names)
    entries: list[dict[str, Any]] = []
    for info, name in zip(infos, names):
        path = name.split("/", 1)[1] if strip else name
        mode = info.external_attr >> 16
        if info.flag_bits & 0x1:
            entries.append({"path": path, "data": b"", "force": "encrypted"})
        elif stat.S_ISLNK(mode):
            entries.append({"path": path, "data": b"", "symlink": True})
        elif info.file_size > MAX_FILE_CHARS * 4 or (info.file_size > 1_000_000 and info.compress_size and info.file_size / info.compress_size > MAX_RATIO):
            entries.append({"path": path, "data": b"", "force": "archive_bomb" if info.file_size > 1_000_000 else "too_large"})
        else:
            with archive.open(info) as member:
                entries.append({"path": path, "data": member.read(MAX_FILE_CHARS * 4 + 1)})
    return entries


def import_zip(data: bytes) -> dict[str, Any]:
    files, manifest = build_manifest(read_zip(data))
    if not files:
        raise ValueError("Archive không chứa tệp .py hoặc .ts hợp lệ.")
    return {"kind": "zip", "files": files, "manifest": manifest, "diff": {}, "changed_lines": {},
            "source": {"repository": None, "base_commit": None, "head_commit": None, "snapshot_kind": "zip", "commit_verified": False,
                       "archive_sha256": hashlib.sha256(data).hexdigest()}}


def parse_changed_lines(diff_text: str) -> list[list[int]]:
    """New-side line ranges that were added or modified in a unified diff."""
    lines: list[int] = []
    current = 0
    for row in diff_text.splitlines():
        header = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", row)
        if header:
            current = int(header.group(1))
        elif current and row.startswith("+") and not row.startswith("+++"):
            lines.append(current)
            current += 1
        elif current and row.startswith(" "):
            current += 1
    ranges: list[list[int]] = []
    for n in lines:
        if ranges and n == ranges[-1][1] + 1:
            ranges[-1][1] = n
        else:
            ranges.append([n, n])
    return ranges


def approved_roots() -> list[Path]:
    raw = os.environ.get("CODETRUST_REPO_ROOTS")
    roots = raw.split(os.pathsep) if raw else [str(Path(__file__).resolve().parent.parent)]
    return [Path(r).expanduser().resolve() for r in roots if r]


def _git(repo: Path, *args: str, check: bool = True) -> bytes:
    env = {"PATH": os.environ.get("PATH", ""), "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"}
    try:
        done = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args], capture_output=True, env=env, timeout=GIT_TIMEOUT)
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        raise ValueError("Không chạy được git (không có git hoặc quá thời gian).") from exc
    if check and done.returncode != 0:
        raise ValueError("Git từ chối thao tác (commit không tồn tại hoặc kho không đọc được).")
    return done.stdout[:GIT_OUTPUT_LIMIT]


def import_git(repository: str, base: str, head: str, include_context: bool = True) -> dict[str, Any]:
    """Read-only import of the files changed between two commits (plus, optionally, the rest of head as context)."""
    if not (REF_RE.match(base) and REF_RE.match(head)):
        raise ValueError("Tên commit/nhánh base hoặc head không hợp lệ.")
    repo = Path(repository).expanduser().resolve()
    if not any(repo == root or root in repo.parents for root in approved_roots()):
        raise ValueError("Kho này nằm ngoài danh sách thư mục được duyệt (CODETRUST_REPO_ROOTS).")
    if not repo.is_dir():
        raise ValueError("Không tìm thấy kho git.")
    top = _git(repo, "rev-parse", "--show-toplevel").decode().strip()
    if Path(top).resolve() != repo:
        raise ValueError("Cần trỏ tới thư mục gốc của kho git.")
    sha = {name: _git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode().strip() for name, ref in (("base", base), ("head", head))}
    status = _git(repo, "diff", "--name-status", "-z", "--no-renames", sha["base"], sha["head"]).split(b"\x00")
    changed: dict[str, str] = {}
    for code, path in zip(status[0::2], status[1::2]):
        if code:
            changed[path.decode("utf-8", "replace")] = code.decode()[:1]
    modes: dict[str, str] = {}
    listing = _git(repo, "ls-tree", "-r", "-z", sha["head"]).split(b"\x00")
    for row in listing:
        meta, _, path = row.partition(b"\t")
        if path:
            modes[path.decode("utf-8", "replace")] = meta.split()[0].decode()
    entries: list[dict[str, Any]] = []
    ordered = [p for p in changed if changed[p] != "D"]
    if include_context:
        ordered += sorted(p for p in modes if p not in changed and p.endswith((".py", ".ts")))
    for path in ordered[:MAX_FILES + 40]:
        role = "changed" if path in changed else "context"
        mode = modes.get(path)
        if mode is None:
            continue
        if mode == "120000" or mode == "160000":
            entries.append({"path": path, "data": b"", "symlink": True, "role": role})
            continue
        if not path.endswith((".py", ".ts")):
            entries.append({"path": path, "data": b"", "role": role})
            continue
        if int(_git(repo, "cat-file", "-s", f"{sha['head']}:{path}") or 0) > MAX_FILE_CHARS * 4:
            entries.append({"path": path, "data": b"", "force": "too_large", "role": role})
        else:
            entries.append({"path": path, "data": _git(repo, "cat-file", "blob", f"{sha['head']}:{path}"), "role": role})
    deleted = [{"path": p, "status": "skipped", "reason": "deleted", "detail": REASONS["deleted"], "role": "changed"} for p, c in changed.items() if c == "D"]
    files, manifest = build_manifest(entries)
    manifest += deleted
    roles = {m["path"]: m.get("role") for m in manifest}
    diff: dict[str, str] = {}
    changed_lines: dict[str, list[list[int]]] = {}
    budget = MAX_DIFF_TOTAL
    for file in files:
        if file["path"] not in changed:
            continue
        text = _git(repo, "diff", "--no-renames", "-U3", sha["base"], sha["head"], "--", file["path"]).decode("utf-8", "replace")
        changed_lines[file["path"]] = parse_changed_lines(text)
        diff[file["path"]] = text[:min(MAX_DIFF_CHARS, budget)]
        budget -= len(diff[file["path"]])
    changed_files = [f["path"] for f in files if roles.get(f["path"]) == "changed"]
    if not changed_files:
        raise ValueError("Không có tệp .py hoặc .ts nào thay đổi giữa hai commit.")
    return {"kind": "git", "files": files, "manifest": manifest, "diff": diff, "changed_lines": changed_lines, "changed_files": changed_files,
            "source": {"repository": repo.name, "base_commit": sha["base"], "head_commit": sha["head"], "snapshot_kind": "git", "commit_verified": True}}
