"""CrossHair worker: bounded symbolic checks of user-confirmed assertions.

Isolation is best effort (temp dir, scrubbed env, CPU/file rlimits, wall-clock timeout, plus sandbox-exec on macOS or
unshare -n and RLIMIT_AS on Linux when available; the result's `isolation` field says what was applied); it is NOT a hardened sandbox. Run only on code the reviewer approved.
Outcomes: counterexample (inputs that raise AssertionError / violate the contract) | confirmed_all_paths (CrossHair exhausted
its paths within the symbolic bounds; still not a proof for unsupported types or opaque calls) | no_counterexample_found (bounded, not a proof) |
timeout | unsupported (check cannot be built) | error (tool missing or abnormal exit) | unknown (kept for compatibility, no longer produced).
"""

from __future__ import annotations

import ast
import os
import re
try:
    import resource
except ImportError:
    resource = None
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

CROSSHAIR_VERSION = "0.0.113"
PER_CONDITION_TIMEOUT = 5
WALL_TIMEOUT = 60


def crosshair_command() -> list[str] | None:
    for exe in (
        Path(sys.executable).parent / "crosshair",
        Path(sys.executable).parent / "crosshair.exe",
        Path(__file__).parent / ".venv" / "bin" / "crosshair",
        Path(__file__).parent / ".venv" / "Scripts" / "crosshair.exe",
    ):
        if exe.exists():
            return [str(exe)]
    probe = subprocess.run([sys.executable, "-c", "import crosshair"], capture_output=True)
    return [sys.executable, "-m", "crosshair"] if probe.returncode == 0 else None


MEMORY_LIMIT = 4 << 30


def _limits() -> None:
    if resource is None:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (WALL_TIMEOUT, WALL_TIMEOUT))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1_000_000, 1_000_000))
    if sys.platform.startswith("linux"):
        resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))


def isolation_prefix(root: Path) -> tuple[list[str], dict[str, bool]]:
    """Best-effort OS confinement: no network and writes only under `root`. Reports what was actually applied."""
    applied = {"network_blocked": False, "fs_write_restricted": False, "memory_limited": sys.platform.startswith("linux")}
    if sys.platform == "darwin" and shutil.which("sandbox-exec"):
        profile = ('(version 1)(allow default)(deny network*)(deny file-write*)'
                   f'(allow file-write* (subpath "{root}") (literal "/dev/null") (literal "/dev/dtracehelper"))')
        return ["sandbox-exec", "-p", profile], {**applied, "network_blocked": True, "fs_write_restricted": True}
    if sys.platform.startswith("linux") and shutil.which("unshare") and subprocess.run(["unshare", "-n", "true"], capture_output=True).returncode == 0:
        return ["unshare", "-n"], {**applied, "network_blocked": True}
    return [], applied


HARNESS = "__codetrust_harness__"


def validate_contract(pre: str, post: str, raises: list[str]) -> dict[str, Any]:
    """Reviewer-formalized PEP316 contract. Expressions are Python; `__return__` is available in post."""
    clean = {"pre": pre.strip(), "post": post.strip(), "raises": [r.strip() for r in raises]}
    if not clean["post"]:
        raise ValueError("Hợp đồng cần có hậu điều kiện (post).")
    for key in ("pre", "post"):
        text = clean[key]
        if len(text) > 300 or "\n" in text or "\\" in text or "'''" in text or '"""' in text:
            raise ValueError(f"{key} phải là một biểu thức Python một dòng, tối đa 300 ký tự.")
        if text:
            try:
                ast.parse(text, mode="eval")
            except SyntaxError as exc:
                raise ValueError(f"{key} không phải biểu thức Python hợp lệ.") from exc
    if len(clean["raises"]) > 5 or not all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", r) for r in clean["raises"]):
        raise ValueError("raises phải là tối đa 5 tên ngoại lệ hợp lệ.")
    return clean


def build_harness(source: str, function: str, contract: dict[str, Any] | None = None) -> str | None:
    """Module-level wrapper that re-raises only AssertionError so CrossHair reports failing asserts.

    CrossHair's own `asserts` analysis treats leading asserts as preconditions, so it cannot be used here.
    """
    node = next((n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == function), None)
    if node is None:
        return None
    a = node.args
    call = [*(p.arg for p in a.posonlyargs + a.args)]
    call += [f"*{a.vararg.arg}"] if a.vararg else []
    call += [f"{k.arg}={k.arg}" for k in a.kwonlyargs]
    call += [f"**{a.kwarg.arg}"] if a.kwarg else []
    if contract:
        doc = "".join(f"    {k}: {contract[k]}\n" for k in ("pre", "post") if contract[k])
        doc += f"    raises: {', '.join(contract['raises'])}\n" if contract["raises"] else ""
        return f"\n\ndef {HARNESS}({ast.unparse(a)}):\n    \"\"\"\n{doc}    \"\"\"\n    return {function}({', '.join(call)})\n"
    return (f"\n\ndef {HARNESS}({ast.unparse(a)}):\n    \"\"\"\n    post: True\n    \"\"\"\n    try:\n"
            f"        {function}({', '.join(call)})\n    except AssertionError:\n        raise\n    except Exception:\n        pass\n")


def run_check(files: list[dict[str, str]], path: str, function: str, line: int | None = None,
              contract: dict[str, Any] | None = None, per_condition: int = PER_CONDITION_TIMEOUT, wall: int = WALL_TIMEOUT) -> dict[str, Any]:
    base = {"tool": "crosshair", "tool_version": CROSSHAIR_VERSION, "analysis_kind": "PEP316 harness over assertions",
            "per_condition_timeout": per_condition, "wall_timeout": wall, "target": f"{path}:{function}"}
    command = crosshair_command()
    if not command:
        return {**base, "status": "error", "reason": "CrossHair chưa được cài (pip install crosshair-tool==" + CROSSHAIR_VERSION + ")."}
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", function) or not all(p.isidentifier() for p in Path(path).with_suffix("").parts):
        return {**base, "status": "unsupported", "reason": "Tên hàm không phải hàm cấp module đơn giản; CrossHair chưa được chạy."}
    with tempfile.TemporaryDirectory(prefix="codetrust-") as tmp:
        root = Path(tmp).resolve()
        for file in files:
            if file["path"] == path:
                harness = build_harness(file["content"], function, contract)
                if harness is None:
                    return {**base, "status": "unsupported", "reason": "Không tìm thấy hàm cấp module đồng bộ để tạo harness."}
                file = {**file, "content": file["content"] + harness}
            target = (root / file["path"]).resolve()
            if root not in target.parents:
                return {**base, "status": "unsupported", "reason": "Đường dẫn tệp không hợp lệ."}
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(file["content"], encoding="utf-8")
        prefix, isolation = isolation_prefix(root)
        base = {**base, "isolation": isolation}
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(root), "HOME": str(root), "PYTHONDONTWRITEBYTECODE": "1"}
        if os.name == "nt" and "SYSTEMROOT" in os.environ:
            env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
        try:
            done = subprocess.run(
                [*prefix, *command, "check", "--report_all", "--report_verbose", f"--per_condition_timeout={per_condition}",
                 ".".join([*Path(path).with_suffix("").parts, HARNESS])],
                cwd=root, env=env, capture_output=True, text=True, timeout=wall,
                preexec_fn=_limits if resource is not None else None)
        except subprocess.TimeoutExpired:
            return {**base, "status": "timeout", "reason": f"Hết thời gian chờ {wall}s; chưa có kết luận."}
    output = (done.stdout + done.stderr).strip()
    if contract and done.returncode == 1 and "when calling" in output:
        call = re.search(r"when calling (.*)", output)
        why = re.search(r"error: (.*?)\s*when calling", output.replace("\n", " "))
        return {**base, "status": "counterexample", "call": call.group(1).replace(HARNESS, function)[:300] if call else None,
                "violation": why.group(1)[:300] if why else None, "contract": contract}
    if not contract and done.returncode == 1 and "AssertionError" in output and "when calling" in output:
        call = re.search(r"when calling (.*)", output)
        frames = [int(n) for n in re.findall(rf'File "[^"]*{re.escape(Path(path).name)}", line (\d+), in {re.escape(function)}\b', output)]
        asserted = frames[-1] if frames else None
        return {**base, "status": "counterexample", "call": call.group(1).replace(HARNESS, function)[:300] if call else None,
                "assertion_line": asserted, "on_confirmed_line": None if line is None or asserted is None else asserted == line}
    plain = re.sub(r"\x1b\[[0-9;]*m", "", output)
    extra = {"contract": contract} if contract else {}
    if done.returncode == 0 and "Confirmed over all paths" in plain:
        return {**base, "status": "confirmed_all_paths", **extra,
                "reason": "CrossHair đã duyệt hết các đường đi trong giới hạn biểu diễn ký hiệu; kết quả vẫn phụ thuộc kiểu và lời gọi được hỗ trợ, không thay cho chứng minh."}
    if done.returncode == 0 and "Not confirmed" in plain:
        return {**base, "status": "no_counterexample_found", **extra,
                "reason": "Không tìm thấy phản ví dụ trong giới hạn thời gian nhưng chưa duyệt hết đường đi; đây không phải chứng minh."}
    return {**base, "status": "error", "reason": "CrossHair kết thúc bất thường hoặc có cảnh báo.", "tool_output": output[:1000]}
