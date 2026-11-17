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
import textwrap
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


_SAFE_CALLS = {"len", "abs", "min", "max", "isinstance", "bool", "int", "float", "str", "all", "any"}
_BASIC_TYPES = {"int", "float", "bool", "str", "list", "dict", "set", "tuple"}


def _is_pure_expr(node: ast.AST, allowed_names: set[str]) -> bool:
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.Name):
        return node.id in allowed_names
    if isinstance(node, ast.Attribute):
        return isinstance(node.value, ast.Name) and node.value.id in allowed_names
    if isinstance(node, ast.UnaryOp):
        return _is_pure_expr(node.operand, allowed_names)
    if isinstance(node, ast.BinOp):
        return _is_pure_expr(node.left, allowed_names) and _is_pure_expr(node.right, allowed_names)
    if isinstance(node, ast.BoolOp):
        return all(_is_pure_expr(v, allowed_names) for v in node.values)
    if isinstance(node, ast.Compare):
        return _is_pure_expr(node.left, allowed_names) and all(_is_pure_expr(c, allowed_names) for c in node.comparators)
    if isinstance(node, ast.IfExp):
        return _is_pure_expr(node.test, allowed_names) and _is_pure_expr(node.body, allowed_names) and _is_pure_expr(node.orelse, allowed_names)
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return all(_is_pure_expr(e, allowed_names) for e in node.elts)
    if isinstance(node, ast.Subscript):
        return _is_pure_expr(node.value, allowed_names) and _is_pure_expr(node.slice, allowed_names)
    if isinstance(node, ast.Call):
        return (isinstance(node.func, ast.Name) and node.func.id in _SAFE_CALLS and not node.keywords
                and all(_is_pure_expr(a, allowed_names) for a in node.args))
    return False


def _exc_name(exc: ast.AST | None) -> str | None:
    if isinstance(exc, ast.Call):
        exc = exc.func
    name = ast.unparse(exc) if isinstance(exc, (ast.Name, ast.Attribute)) else None
    return name if name and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", name) else None


def _return_post(fn: ast.FunctionDef, target_node: ast.AST | None) -> tuple[str, str]:
    if isinstance(fn.returns, ast.Constant) and fn.returns.value is None:
        return "__return__ is None", "hàm chú thích trả về None"
    if isinstance(fn.returns, ast.Name) and fn.returns.id in _BASIC_TYPES:
        return f"isinstance(__return__, {fn.returns.id})", f"hàm chú thích kiểu trả về `{fn.returns.id}`"
    if isinstance(target_node, ast.Return):
        if target_node.value is None or (isinstance(target_node.value, ast.Constant) and target_node.value.value is None):
            return "__return__ is None", "câu lệnh return trả về None"
        return "__return__ is not None", "câu lệnh return trả về giá trị khác None"
    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
    if returns and all(r.value is None or (isinstance(r.value, ast.Constant) and r.value.value is None) for r in returns):
        return "__return__ is None", "các nhánh return đều trả về None"
    return "__return__ is not None" if returns else "True", "hậu điều kiện mặc định theo nhánh return"


def _parse_function_source(function_source: str) -> ast.FunctionDef | None:
    try:
        tree = ast.parse(function_source)
    except IndentationError:
        lines = function_source.splitlines()
        body_indents = [len(ln) - len(ln.lstrip(" ")) for ln in lines[1:] if ln.strip()]
        pad = " " * max(0, min(body_indents) - 4) if body_indents else ""
        tree = ast.parse(textwrap.dedent(pad + function_source))
    return next((n for n in tree.body if isinstance(n, ast.FunctionDef)), None)


def suggest_local_contract(function_source: str, statement: dict[str, Any], function_start_line: int = 1) -> dict[str, Any]:
    """Deterministic AST-based PEP316 draft for a confirmed statement; never saved or run automatically."""
    fn = _parse_function_source(function_source)
    if fn is None:
        raise ValueError("Không phân tích được hàm để gợi ý hợp đồng.")
    params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if fn.args.vararg:
        params.add(fn.args.vararg.arg)
    if fn.args.kwarg:
        params.add(fn.args.kwarg.arg)
    rel_line = max(1, int(statement.get("line") or function_start_line) - function_start_line + 1)
    target_node = next((n for n in ast.walk(fn) if isinstance(n, ast.stmt) and getattr(n, "lineno", None) == rel_line), None)

    raises: list[str] = []
    guards: list[tuple[int, str, str]] = []
    for node in ast.walk(fn):
        if isinstance(node, ast.Raise):
            name = _exc_name(node.exc)
            if name and name not in raises:
                raises.append(name)
        if isinstance(node, ast.If) and len(node.body) == 1 and isinstance(node.body[0], ast.Raise) and not node.orelse:
            name = _exc_name(node.body[0].exc)
            if name and _is_pure_expr(node.test, params):
                guards.append((node.lineno, ast.unparse(node.test), name))

    pre_parts: list[str] = []
    notes: list[str] = []
    post, post_note = _return_post(fn, target_node)
    notes.append(post_note)

    if isinstance(target_node, ast.Assert) and _is_pure_expr(target_node.test, params):
        expr = ast.unparse(target_node.test)
        if len(expr) <= 280:
            pre_parts.append(expr)
            notes.append("suy từ assert trên tham số")
    elif statement.get("kind") in {"raise", "exception"} or isinstance(target_node, ast.Raise):
        matched = [g for g in guards if g[0] == rel_line or g[0] == rel_line - 1]
        if matched:
            notes.append(f"giữ ngoại lệ {', '.join(g[2] for g in matched)} từ nhánh bảo vệ")
    else:
        for _, cond, exc_name in guards:
            cand = f"not ({cond})"
            if len(cand) <= 200:
                pre_parts.append(cand)
                notes.append(f"loại điều kiện gây {exc_name}")
        if pre_parts:
            raises = [r for r in raises if r not in {g[2] for g in guards}]

    pre = " and ".join(dict.fromkeys(pre_parts))
    if len(pre) > 300:
        pre = pre_parts[0][:300]
    contract = validate_contract(pre, post, raises[:5])
    return {
        "contract": contract,
        "rationale_vi": "Bản nháp suy diễn cục bộ từ AST (" + "; ".join(notes) + "). Hãy kiểm tra/chỉnh sửa trước khi thêm hợp đồng.",
    }


def _find_target(source: str, function: str) -> tuple[ast.FunctionDef, str | None] | None:
    body = ast.parse(source).body
    if "." not in function:
        node = next((n for n in body if isinstance(n, ast.FunctionDef) and n.name == function), None)
        return (node, None) if node is not None else None
    class_name, method_name = function.split(".", 1)
    cls_node = next((n for n in body if isinstance(n, ast.ClassDef) and n.name == class_name), None)
    if cls_node is None:
        return None
    node = next((n for n in cls_node.body if isinstance(n, ast.FunctionDef) and n.name == method_name), None)
    return (node, class_name) if node is not None else None


def _method_kind(node: ast.FunctionDef) -> str:
    names = {d.id for d in node.decorator_list if isinstance(d, ast.Name)}
    if "staticmethod" in names:
        return "staticmethod"
    if "classmethod" in names:
        return "classmethod"
    return "instance"


def _call_arguments(a: ast.arguments, skip_first: bool = False) -> list[str]:
    pos = [*a.posonlyargs, *a.args]
    if skip_first and pos:
        pos = pos[1:]
    call = [p.arg for p in pos]
    call += [f"*{a.vararg.arg}"] if a.vararg else []
    call += [f"{k.arg}={k.arg}" for k in a.kwonlyargs]
    call += [f"**{a.kwarg.arg}"] if a.kwarg else []
    return call


def build_harness(source: str, function: str, contract: dict[str, Any] | None = None) -> str | None:
    """Module-level wrapper that re-raises only AssertionError so CrossHair reports failing asserts.

    CrossHair's own `asserts` analysis treats leading asserts as preconditions, so it cannot be used here.
    """
    found = _find_target(source, function)
    if found is None:
        return None
    node, class_name = found
    a = node.args
    if class_name is None:
        call_expr = f"{function}({', '.join(_call_arguments(a))})"
    else:
        kind = _method_kind(node)
        method_name = node.name
        if kind == "staticmethod":
            call_expr = f"{class_name}.{method_name}({', '.join(_call_arguments(a))})"
        elif kind == "classmethod":
            if a.posonlyargs:
                a.posonlyargs = a.posonlyargs[1:]
            elif a.args:
                a.args = a.args[1:]
            call_expr = f"{class_name}.{method_name}({', '.join(_call_arguments(a))})"
        else:
            first = a.posonlyargs[0] if a.posonlyargs else (a.args[0] if a.args else None)
            if first is None:
                return None
            if first.annotation is None:
                first.annotation = ast.Name(id=class_name, ctx=ast.Load())
            call_expr = f"{first.arg}.{method_name}({', '.join(_call_arguments(a, skip_first=True))})"

    if contract:
        doc = "".join(f"    {k}: {contract[k]}\n" for k in ("pre", "post") if contract[k])
        doc += f"    raises: {', '.join(contract['raises'])}\n" if contract["raises"] else ""
        return f"\n\ndef {HARNESS}({ast.unparse(a)}):\n    \"\"\"\n{doc}    \"\"\"\n    return {call_expr}\n"
    return (f"\n\ndef {HARNESS}({ast.unparse(a)}):\n    \"\"\"\n    post: True\n    \"\"\"\n    try:\n"
            f"        {call_expr}\n    except AssertionError:\n        raise\n    except Exception:\n        pass\n")


def run_check(files: list[dict[str, str]], path: str, function: str, line: int | None = None,
              contract: dict[str, Any] | None = None, per_condition: int = PER_CONDITION_TIMEOUT, wall: int = WALL_TIMEOUT) -> dict[str, Any]:
    base = {"tool": "crosshair", "tool_version": CROSSHAIR_VERSION, "analysis_kind": "PEP316 harness over assertions",
            "per_condition_timeout": per_condition, "wall_timeout": wall, "target": f"{path}:{function}"}
    command = crosshair_command()
    if not command:
        return {**base, "status": "error", "reason": "CrossHair chưa được cài (pip install crosshair-tool==" + CROSSHAIR_VERSION + ")."}
    parts = function.split(".")
    if len(parts) not in (1, 2) or not all(p.isidentifier() for p in parts) or not all(p.isidentifier() for p in Path(path).with_suffix("").parts):
        return {**base, "status": "unsupported", "reason": "Tên hàm không phải hàm hoặc phương thức lớp cấp module đơn giản; CrossHair chưa được chạy."}
    method_short_name = parts[-1]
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
        frames = [int(n) for n in re.findall(rf'File "[^"]*{re.escape(Path(path).name)}", line (\d+), in {re.escape(method_short_name)}\b', output)]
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
