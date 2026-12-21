"""Validate PR snapshot files and parse changed line ranges."""

from __future__ import annotations

import hashlib
import re
from pathlib import PurePosixPath
from typing import Any

MAX_FILES = 80
MAX_FILE_CHARS = 60_000
MAX_TOTAL_CHARS = 450_000
MAX_DIFF_CHARS = 60_000
MAX_DIFF_TOTAL = 300_000
IGNORED_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".tox", ".mypy_cache", ".pytest_cache"}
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
    "deleted": "Tệp bị xóa trong thay đổi.",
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


def parse_changed_lines(diff_text: str) -> list[list[int]]:
    """New-side line ranges that were added or modified in a unified diff."""
    lines: list[int] = []
    current = remaining = 0
    for row in diff_text.splitlines():
        header = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", row)
        if header:
            current = int(header.group(1))
            remaining = int(header.group(2) or 1)
        elif remaining and row.startswith(("+", " ")):
            if row.startswith("+"):
                lines.append(current)
            current += 1
            remaining -= 1
    ranges: list[list[int]] = []
    for n in lines:
        if ranges and n == ranges[-1][1] + 1:
            ranges[-1][1] = n
        else:
            ranges.append([n, n])
    return ranges
