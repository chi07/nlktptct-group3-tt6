"""Local-only CodeTrust research prototype (stdlib-only server; code runs only in the approved CrossHair worker, see verifier.py)."""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import re
import os
import subprocess
import sys
import threading
import traceback
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import apikb
import github_pr
import gitlab_pr
import repair as repair_tools
import snapshot
import verifier
import vlp
from snapshot import MAX_FILE_CHARS, MAX_FILES, MAX_TOTAL_CHARS
from vlp import VLPError, configured_model, propose_repair, run_vlp, suggest_contract

HOST = "127.0.0.1"
PORT = int(os.environ.get("CODETRUST_PORT", "8000"))
MAX_BODY = 600_000
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
REVIEW_ROUTE = re.compile(r"/api/reviews/([^/]+)(?:/([^/]+(?:/[^/]+)?))?")

REVIEWS: dict[str, dict[str, Any]] = {}
SNAPSHOTS: dict[str, dict[str, Any]] = {}
MAX_SNAPSHOTS = 20
TEXT_LIMITS = {"repository": 300, "acceptance_criteria": 4_000}
GLOSSARY_LIMIT = 8_000
LOCK = threading.Lock()


def words(text: str) -> set[str]:
    """Lowercase word set; snake_case and camelCase identifiers are split so `order_total` matches "order total"."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return {word.lower() for word in re.findall(r"[^\W_]{3,}", text)}


def parse_glossary(raw: Any) -> list[tuple[str, set[str]]]:
    """Parse "cụm từ = term" lines (or a dict) into (normalized phrase, code words) pairs."""
    if raw in (None, ""):
        return []
    if isinstance(raw, dict):
        pairs = list(raw.items())
    elif isinstance(raw, str):
        if len(raw) > GLOSSARY_LIMIT:
            raise ValueError("Từ điển miền quá dài.")
        pairs = [line.split("=", 1) for line in raw.splitlines() if "=" in line]
    else:
        raise ValueError("Từ điển miền không hợp lệ.")
    entries = []
    for phrase, term in pairs:
        phrase, terms = " ".join(str(phrase).lower().split()), words(str(term))
        if phrase and terms:
            entries.append((phrase, terms))
    return entries


def _phrase(text: str) -> str:
    return " " + " ".join(re.findall(r"[^\W_]+", text.lower())) + " "


def glossary_words(requirement: str, glossary: list[tuple[str, set[str]]]) -> set[str]:
    """Code words for glossary phrases that occur as whole phrases in the requirement."""
    text = _phrase(requirement)
    return {term for phrase, terms in glossary if _phrase(phrase) in text for term in terms}


BINARY_OPERATORS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**", ast.MatMult: "@",
                    ast.LShift: "<<", ast.RShift: ">>", ast.BitOr: "|", ast.BitXor: "^", ast.BitAnd: "&"}


class LiterateVisitor(ast.NodeVisitor):
    """Extract syntax-directed review statements with exact Python source lines."""

    def __init__(self, path: str, source: str):
        self.path = path
        self.source = source
        self.lines = source.splitlines()
        self.items: list[dict[str, Any]] = []
        self.functions: list[str] = []
        self.classes: list[str] = []
        self.function_defs: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []

    def add(self, node: ast.AST, kind: str, text: str) -> None:
        if not text:
            return
        row = getattr(node, "lineno", 1)
        self.items.append({
            "id": f"{self.path}:{row}:{len(self.items) + 1}",
            "path": self.path,
            "line": row,
            "end_line": getattr(node, "end_lineno", row),
            "kind": kind,
            "text": text,
            "source": "ast_rule",
            "function_context": self.functions[-1] if self.functions else None,
            "class_context": self.classes[-1] if self.classes else None,
            "python_level": kind == "call",
            "verification_kind": "assertion" if kind == "assertion" else None,
            "validation": {"status": "pending", "note": ""},
        })

    def signature(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
        a = node.args

        def fmt(arg: ast.arg, default: ast.expr | None = None) -> str:
            value = arg.arg + (f": {self.render(arg.annotation)}" if arg.annotation else "")
            return value + (f" = {self.render(default)}" if default is not None else "")

        positional = [*a.posonlyargs, *a.args]
        defaults = [None] * (len(positional) - len(a.defaults)) + list(a.defaults)
        args: list[str] = []
        for index, (arg, default) in enumerate(zip(positional, defaults)):
            args.append(fmt(arg, default))
            if a.posonlyargs and index == len(a.posonlyargs) - 1:
                args.append("/")
        if a.vararg:
            args.append("*" + fmt(a.vararg))
        elif a.kwonlyargs:
            args.append("*")
        args.extend(fmt(arg, default) for arg, default in zip(a.kwonlyargs, a.kw_defaults))
        if a.kwarg:
            args.append("**" + fmt(a.kwarg))
        result = f"{node.name}({', '.join(args)})"
        if node.returns:
            result += f" → {self.render(node.returns)}"
        return result

    def decorators(self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> str:
        return f" Được trang trí bởi {', '.join(f'`@{self.render(d)}`' for d in node.decorator_list)}." if node.decorator_list else ""

    def loop_else(self, node: ast.For | ast.AsyncFor | ast.While) -> None:
        if node.orelse:
            self.add(node.orelse[0], "condition", "Nếu vòng lặp kết thúc mà không gặp `break` thì thực hiện khối `else` của vòng lặp.")

    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:  # noqa: N802
        label = "hàm bất đồng bộ" if isinstance(node, ast.AsyncFunctionDef) else "hàm"
        self.add(node, "function", f"Khai báo {label} `{self.signature(node)}`.{self.decorators(node)}")
        self.functions.append(node.name)
        self.function_defs.append((node.name, node))
        self.generic_visit(node)
        self.functions.pop()

    visit_AsyncFunctionDef = visit_FunctionDef  # noqa: N815

    def visit_ClassDef(self, node: ast.ClassDef) -> None:  # noqa: N802
        bases = f" kế thừa từ `{', '.join(self.render(base) for base in node.bases)}`" if node.bases else ""
        self.add(node, "class", f"Khai báo lớp `{node.name}`{bases}.{self.decorators(node)}")
        self.classes.append(node.name)
        self.generic_visit(node)
        self.classes.pop()

    def visit_If(self, node: ast.If) -> None:  # noqa: N802
        self.add(node, "condition", f"Nếu `{self.render(node.test)}` thì thực hiện nhánh điều kiện.")
        if node.orelse and not isinstance(node.orelse[0], ast.If):
            self.add(node.orelse[0], "condition", "Nếu điều kiện trên không đúng thì thực hiện nhánh `else`.")
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:  # noqa: N802
        self.add(node, "loop", f"Với mỗi `{self.render(node.target)}` trong `{self.render(node.iter)}`, lặp qua thân vòng lặp.")
        self.loop_else(node)
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> None:  # noqa: N802
        self.add(node, "loop", f"Bất đồng bộ, với mỗi `{self.render(node.target)}` trong `{self.render(node.iter)}`, lặp qua thân vòng lặp.")
        self.loop_else(node)
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:  # noqa: N802
        self.add(node, "loop", f"Lặp lại khi `{self.render(node.test)}` còn đúng.")
        self.loop_else(node)
        self.generic_visit(node)

    def visit_Return(self, node: ast.Return) -> None:  # noqa: N802
        value = f"`{self.render(node.value)}`" if node.value else "không có giá trị"
        self.add(node, "return", f"Trả về {value}.")
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:  # noqa: N802
        value = f"`{self.render(node.exc)}`" if node.exc else "ngoại lệ hiện tại"
        cause = "" if node.cause is None else " và loại bỏ ngữ cảnh ngoại lệ trước đó (`from None`)" if isinstance(node.cause, ast.Constant) and node.cause.value is None else f", với nguyên nhân `{self.render(node.cause)}`"
        self.add(node, "exception", f"Phát sinh {value}{cause}.")
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:  # noqa: N802
        message = f" với thông báo `{self.render(node.msg)}`" if node.msg else ""
        self.add(node, "assertion", f"Yêu cầu điều kiện `{self.render(node.test)}` đúng{message}.")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
        name = self.render(node.func)
        args = ", ".join([*(self.render(arg) for arg in node.args), *(f"{k.arg}={self.render(k.value)}" if k.arg else f"**{self.render(k.value)}" for k in node.keywords)])
        self.add(node, "call", f"Gọi `{name}({args})`.{vlp.CALL_NOTE}")
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:  # noqa: N802
        targets = ", ".join(self.render(target) for target in node.targets)
        self.add(node, "assignment", f"Gán giá trị `{self.render(node.value)}` cho `{targets}`.")
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:  # noqa: N802
        value = f" với giá trị `{self.render(node.value)}`" if node.value else ""
        self.add(node, "assignment", f"Khai báo `{self.render(node.target)}` có kiểu `{self.render(node.annotation)}`{value}.")
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:  # noqa: N802
        self.add(node, "condition", "Thực hiện khối `try`; các nhánh xử lý ngoại lệ được liệt kê riêng.")
        for handler in node.handlers:
            error = self.render(handler.type) if handler.type else "mọi ngoại lệ"
            alias = f" dưới tên `{handler.name}`" if handler.name else ""
            self.add(handler, "exception", f"Khi gặp {error}{alias}, thực hiện nhánh xử lý ngoại lệ.")
        if node.orelse:
            self.add(node.orelse[0], "condition", "Nếu khối `try` không phát sinh ngoại lệ thì thực hiện khối `else`.")
        if node.finalbody:
            self.add(node.finalbody[0], "condition", "Sau các nhánh trên, luôn thực hiện khối `finally`.")
        self.generic_visit(node)

    visit_TryStar = visit_Try  # noqa: N815

    def _with(self, node: ast.With | ast.AsyncWith, prefix: str) -> None:
        items = ", ".join(self.render(i.context_expr) + (f" as {self.render(i.optional_vars)}" if i.optional_vars else "") for i in node.items)
        self.add(node, "context", f"{prefix}Mở ngữ cảnh `{items}`, thực hiện thân khối rồi đóng ngữ cảnh khi kết thúc khối.")
        self.generic_visit(node)

    def visit_With(self, node: ast.With) -> None:  # noqa: N802
        self._with(node, "")

    def visit_AsyncWith(self, node: ast.AsyncWith) -> None:  # noqa: N802
        self._with(node, "Bất đồng bộ: ")

    def visit_AugAssign(self, node: ast.AugAssign) -> None:  # noqa: N802
        op = BINARY_OPERATORS.get(type(node.op), type(node.op).__name__)
        self.add(node, "assignment", f"Cập nhật `{self.render(node.target)}` bằng phép `{op}=` với `{self.render(node.value)}`.")
        self.generic_visit(node)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:  # noqa: N802
        self.add(node, "assignment", f"Gán `{self.render(node.value)}` cho `{self.render(node.target)}` ngay trong biểu thức.")
        self.generic_visit(node)

    def visit_Delete(self, node: ast.Delete) -> None:  # noqa: N802
        self.add(node, "delete", f"Xóa `{', '.join(self.render(t) for t in node.targets)}`.")
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:  # noqa: N802
        self.add(node, "import", f"Nhập module `{', '.join(a.name + (f' as {a.asname}' if a.asname else '') for a in node.names)}`.")

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:  # noqa: N802
        names = ", ".join(a.name + (f" as {a.asname}" if a.asname else "") for a in node.names)
        self.add(node, "import", f"Nhập `{names}` từ module `{'.' * node.level}{node.module or ''}`.")

    def visit_Global(self, node: ast.Global) -> None:  # noqa: N802
        self.add(node, "scope", f"Khai báo biến toàn cục `{', '.join(node.names)}`.")

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:  # noqa: N802
        self.add(node, "scope", f"Khai báo biến nonlocal `{', '.join(node.names)}`.")

    def visit_Break(self, node: ast.Break) -> None:  # noqa: N802
        self.add(node, "flow", "Thoát khỏi vòng lặp gần nhất.")

    def visit_Continue(self, node: ast.Continue) -> None:  # noqa: N802
        self.add(node, "flow", "Bỏ qua phần còn lại của lần lặp hiện tại.")

    def visit_Await(self, node: ast.Await) -> None:  # noqa: N802
        self.add(node, "await", f"Chờ `{self.render(node.value)}` hoàn tất.")
        self.generic_visit(node)

    def visit_Yield(self, node: ast.Yield) -> None:  # noqa: N802
        self.add(node, "yield", f"Sinh ra giá trị `{self.render(node.value)}`." if node.value else "Sinh ra giá trị rỗng.")
        self.generic_visit(node)

    def visit_YieldFrom(self, node: ast.YieldFrom) -> None:  # noqa: N802
        self.add(node, "yield", f"Sinh ra lần lượt các giá trị từ `{self.render(node.value)}`.")
        self.generic_visit(node)

    def visit_Lambda(self, node: ast.Lambda) -> None:  # noqa: N802
        self.add(node, "lambda", f"Khai báo hàm ẩn danh `{self.render(node)}`.")
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:  # noqa: N802
        self.add(node, "condition", f"Biểu thức điều kiện: lấy `{self.render(node.body)}` nếu `{self.render(node.test)}` đúng, ngược lại lấy `{self.render(node.orelse)}`.")
        self.generic_visit(node)

    def _comprehension(self, node: ast.AST, label: str) -> None:
        parts = []
        for gen in node.generators:
            part = f"với mỗi `{self.render(gen.target)}` trong `{self.render(gen.iter)}`"
            if gen.ifs:
                part += " thỏa " + " và ".join(f"`{self.render(c)}`" for c in gen.ifs)
            parts.append(part)
        element = f"`{self.render(node.key)}: {self.render(node.value)}`" if isinstance(node, ast.DictComp) else f"`{self.render(node.elt)}`"
        self.add(node, "comprehension", f"Tạo {label} gồm {element}, {'; '.join(parts)}.")
        self.generic_visit(node)

    def visit_ListComp(self, node: ast.ListComp) -> None:  # noqa: N802
        self._comprehension(node, "danh sách")

    def visit_SetComp(self, node: ast.SetComp) -> None:  # noqa: N802
        self._comprehension(node, "tập hợp")

    def visit_DictComp(self, node: ast.DictComp) -> None:  # noqa: N802
        self._comprehension(node, "từ điển")

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:  # noqa: N802
        self._comprehension(node, "bộ sinh giá trị")

    def visit_Match(self, node: ast.Match) -> None:  # noqa: N802
        self.add(node, "condition", f"So khớp `{self.render(node.subject)}` lần lượt với các mẫu `case`.")
        for case in node.cases:
            guard = f" và điều kiện `{self.render(case.guard)}` đúng" if case.guard else ""
            self.add(case.pattern, "condition", f"Nếu khớp mẫu `{self.render(case.pattern)}`{guard}, thực hiện nhánh này.")
        self.generic_visit(node)

    def finalize(self, tree: ast.Module) -> dict[str, Any]:
        """Attach hierarchy (parent_id) and report syntax the grammar does not describe."""
        containers = {"function", "class", "condition", "loop", "context"}
        for index, item in enumerate(self.items):
            enclosing = [c for c in self.items[:index] if c["kind"] in containers and c["line"] <= item["line"] and c["end_line"] >= item["end_line"] and not (c["line"] == item["line"] and c["kind"] == item["kind"])]
            item["parent_id"] = min(enclosing, key=lambda c: c["end_line"] - c["line"])["id"] if enclosing else None
        unsupported = []
        total = described = 0
        for node in ast.walk(tree):
            if not isinstance(node, ast.stmt) or isinstance(node, (ast.Pass, ast.Expr)):
                continue
            total += 1
            if hasattr(self, f"visit_{type(node).__name__}"):
                described += 1
            else:
                unsupported.append({"path": self.path, "line": node.lineno, "node": type(node).__name__})
        return {"statements": total, "described": described, "unsupported": unsupported}

    def render(self, node: ast.AST | None) -> str:
        if node is None:
            return ""
        try:
            return ast.unparse(node)
        except (AttributeError, ValueError):
            return ast.dump(node, include_attributes=False)


def module_name(path: str) -> str:
    parts = path[:-3].split("/")
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def import_table(path: str, tree: ast.Module) -> dict[str, tuple[str, str | None]]:
    """name -> (module, original name or None for a module alias); relative imports resolve against the file's package."""
    package = module_name(path).split(".")[:-1] if not path.endswith("__init__.py") else module_name(path).split(".")
    table: dict[str, tuple[str, str | None]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                table[(a.asname or a.name).split(".")[0]] = (a.name if a.asname else a.name.split(".")[0], None)
        elif isinstance(node, ast.ImportFrom):
            base = package[:len(package) - node.level + 1] if node.level else []
            module = ".".join([*base, *([node.module] if node.module else [])])
            for a in node.names:
                table[a.asname or a.name] = (module, a.name)
    return table


def resolve_call_edges(parsed: list[tuple[str, str, ast.Module, "LiterateVisitor"]], functions: dict[str, list[tuple[str, ast.AST]]]) -> list[dict[str, Any]]:
    """Cross-function call edges. Prefers same-file definitions, then the imported module; falls back to a unique name elsewhere."""
    edges: list[dict[str, Any]] = []
    modules = {module_name(p) for p, _, _, _ in parsed}
    for path, _, tree, _ in parsed:
        table = import_table(path, tree)
        table = {k: ((f"{m}.{o}" if o and f"{m}.{o}" in modules else m), None if o and f"{m}.{o}" in modules else o) for k, (m, o) in table.items()}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            module = symbol = None
            if isinstance(node.func, ast.Name):
                symbol = node.func.id
                imported = table.get(symbol)
                module, symbol = (imported[0], imported[1]) if imported and imported[1] else (None, symbol)
            elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id in table and table[node.func.value.id][1] is None:
                module, symbol = table[node.func.value.id][0], node.func.attr
            candidates = functions.get(symbol or "", [])
            if not candidates:
                continue
            same_file = [c for c in candidates if c[0] == path] if module is None and isinstance(node.func, ast.Name) else []
            by_import = [c for c in candidates if module and module_name(c[0]) == module]
            if same_file:
                chosen, how = same_file, "same_file"
            elif by_import:
                chosen, how = by_import, "import"
            elif module is None and isinstance(node.func, ast.Name) and len(candidates) == 1:
                chosen, how = candidates, "name_only"
            else:
                continue
            for target_path, target in chosen:
                edges.append({"from_path": path, "line": node.lineno, "to_path": target_path, "to_line": target.lineno, "symbol": symbol, "resolution": how})
    return edges


def describe_source(payload: dict[str, Any], imported: dict[str, Any] | None) -> dict[str, Any]:
    """FR-02 metadata. Verified commits come from GitHub PRs or GitLab MRs. Internal callers may supply unverified SHAs."""
    values = {key: payload.get(key, "") for key in ("repository", "base_commit", "head_commit", "acceptance_criteria")}
    if not all(isinstance(v, str) for v in values.values()):
        raise ValueError("Thông tin nguồn (repository, commit, tiêu chí) phải là chuỗi.")
    values = {k: v.strip() for k, v in values.items()}
    for key, limit in TEXT_LIMITS.items():
        if len(values[key]) > limit:
            raise ValueError(f"{key} vượt giới hạn {limit} ký tự.")
    if imported:
        info = {**imported["source"]}
        for key in ("repository", "base_commit", "head_commit"):
            if values[key] and imported["kind"] in IMPORTED_KINDS and key != "repository" and values[key] != info[key] and not info[key].startswith(values[key].lower()):
                raise ValueError(f"{key} không khớp snapshot đã nhập.")
        return {**info, "acceptance_criteria": values["acceptance_criteria"], "manual_repository": values["repository"] or None}
    for key in ("base_commit", "head_commit"):
        if values[key] and not snapshot.SHA_RE.match(values[key]):
            raise ValueError(f"{key} thủ công phải là mã băm commit 7–40 ký tự hex.")
    return {"repository": values["repository"] or None, "base_commit": values["base_commit"] or None, "head_commit": values["head_commit"] or None,
            "snapshot_kind": "manual_upload", "commit_verified": False, "acceptance_criteria": values["acceptance_criteria"]}


IMPORTED_KINDS = frozenset({"github_pr", "gitlab_mr"})


def store_snapshot(result: dict[str, Any]) -> dict[str, Any]:
    result["id"] = str(uuid.uuid4())
    result["sha256"] = hashlib.sha256(json.dumps(result["files"], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    with LOCK:
        while len(SNAPSHOTS) >= MAX_SNAPSHOTS:
            SNAPSHOTS.pop(next(iter(SNAPSHOTS)))
        SNAPSHOTS[result["id"]] = result
    return result


def analyze_pr(payload: dict[str, Any]) -> dict[str, Any]:
    if "files" in payload:
        raise ValueError("Hãy phân tích snapshot PR đã tải từ server.")
    with LOCK:
        imported = SNAPSHOTS.get(str(payload.get("snapshot_id", "")))
    if not imported or imported["kind"] not in IMPORTED_KINDS | {"sample_pr"}:
        raise ValueError("Cần tải pull request GitHub, merge request GitLab hoặc PR mẫu trước khi phân tích.")
    inputs = {key: payload[key] for key in (
        "prompt", "prompt_source", "ai_generated_files", "acceptance_criteria", "allow_external_ai", "target_pythons", "glossary",
    ) if key in payload}
    return analyze({
        **inputs, "snapshot_id": imported["id"], "files": imported["files"], "title": imported["title"],
    })


def analyze(payload: dict[str, Any], *, persist: bool = True) -> dict[str, Any]:
    prompt = str(payload.get("prompt", "")).strip()
    prompt_source = str(payload.get("prompt_source", "original"))
    allow_external_ai = payload.get("allow_external_ai", False)
    ai_generated_files = payload.get("ai_generated_files", [])
    title = str(payload.get("title", "Untitled PR"))[:160]
    glossary = parse_glossary(payload.get("glossary"))
    files = payload.get("files")
    if not isinstance(files, list) or not files:
        raise ValueError("Cần cung cấp ít nhất một tệp .py hoặc .ts.")
    if len(files) > MAX_FILES:
        raise ValueError(f"Một phiên tối đa {MAX_FILES} tệp trong prototype.")
    if prompt_source not in {"original", "reconstructed", "unavailable"}:
        raise ValueError("Nguồn prompt không hợp lệ.")
    if not isinstance(allow_external_ai, bool):
        raise ValueError("Lựa chọn gửi dữ liệu ra dịch vụ AI không hợp lệ.")
    if not isinstance(ai_generated_files, list) or not all(isinstance(path, str) for path in ai_generated_files):
        raise ValueError("Danh sách AI-generated files không hợp lệ.")
    target_pythons = apikb.target_pythons(payload.get("target_pythons"))

    imported = SNAPSHOTS.get(str(payload["snapshot_id"])) if payload.get("snapshot_id") else None
    if payload.get("snapshot_id") and not imported:
        raise ValueError("Không tìm thấy snapshot đã nhập; hãy nhập lại.")
    source_info = describe_source(payload, imported)
    criteria = source_info.pop("acceptance_criteria")

    parsed: list[tuple[str, str, ast.Module, LiterateVisitor]] = []
    skipped: list[dict[str, Any]] = []
    coverage: list[dict[str, Any]] = []
    typescript_files = []
    total_chars = 0
    seen_paths: set[str] = set()
    for entry in files:
        if not isinstance(entry, dict):
            raise ValueError("Định dạng tệp không hợp lệ.")
        path = snapshot.normalize_path(str(entry.get("path", "")))
        source = entry.get("content", "")
        if not isinstance(source, str):
            raise ValueError(f"Nội dung không hợp lệ: {path}")
        if not path.endswith((".py", ".ts")):
            skipped.append({"path": path, "status": "skipped", "reason": "not_python", "detail": snapshot.REASONS["not_python"]})
            continue
        if imported and next((f["content"] for f in imported["files"] if f["path"] == path), None) != source:
            raise ValueError(f"Tệp {path} khác với snapshot đã nhập; hãy nhập lại snapshot.")
        if path in seen_paths:
            raise ValueError(f"Tệp bị lặp: {path}")
        seen_paths.add(path)
        if len(source) > MAX_FILE_CHARS:
            raise ValueError(f"Tệp vượt giới hạn {MAX_FILE_CHARS:,} ký tự: {path}")
        total_chars += len(source)
        if total_chars > MAX_TOTAL_CHARS:
            raise ValueError(f"Snapshot vượt giới hạn {MAX_TOTAL_CHARS:,} ký tự.")
        if path.endswith(".ts"):
            typescript_files.append({"path": path, "content": source})
            continue
        try:
            tree = ast.parse(source, filename=path)
        except (SyntaxError, ValueError, RecursionError) as exc:
            raise ValueError(f"Không phân tích được {path}: {exc}") from exc
        visitor = LiterateVisitor(path, source)
        visitor.visit(tree)
        coverage.append(visitor.finalize(tree))
        parsed.append((path, source, tree, visitor))

    if not parsed and not typescript_files:
        raise ValueError("Cần cung cấp ít nhất một tệp .py hoặc .ts.")
    statements = [item for _, _, _, visitor in parsed for item in visitor.items]
    if typescript_files:
        parser = Path(__file__).with_name("parse-typescript.cjs")
        try:
            result = subprocess.run(["node", str(parser)], input=json.dumps(typescript_files),
                                    text=True, capture_output=True, timeout=15, check=True)
        except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            raise ValueError("Không chạy được parser TypeScript. Kiểm tra Node.js, chạy npm ci trong thư mục Code và kiểm tra giới hạn phân tích.") from exc
        description = json.loads(result.stdout)
        if "error" in description:
            raise ValueError(description["error"])
        statements.extend(description.pop("items"))
        coverage.append(description)
    changed_lines = imported["changed_lines"] if imported else {}
    normalized_scope = {snapshot.normalize_path(path) for path in ai_generated_files}
    reviewed_files = [{"path": path, "content": source} for path, source, _, _ in parsed] + typescript_files
    known_paths = {file["path"] for file in reviewed_files}
    if not normalized_scope or not normalized_scope.issubset(known_paths):
        raise ValueError("Hãy chọn ít nhất một file AI-generated có trong snapshot.")
    for item in statements:
        item["ai_generated_scope"] = item["path"] in normalized_scope
        ranges = changed_lines.get(item["path"])
        item["in_diff"] = None if not imported or item["path"] in source_info.get("patch_unavailable", []) or not imported["diff"] else any(item["line"] <= end and item["end_line"] >= start for start, end in ranges or [])

    functions: dict[str, list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]] = {}
    for path, _, _, visitor in parsed:
        for name, node in visitor.function_defs:
            functions.setdefault(name, []).append((path, node))

    call_edges = resolve_call_edges(parsed, functions)

    requirements_text = prompt + (f"\n{criteria}" if criteria else "")
    requirements = [line.strip(" -*\t") for line in requirements_text.splitlines() if line.strip()]
    if not requirements:
        requirements = ["Chưa cung cấp prompt/yêu cầu nguồn; cần reviewer bổ sung tiêu chí trước khi tạo trace links."]

    links: list[dict[str, Any]] = []
    if prompt_source != "unavailable" and requirements_text.strip():
        for index, requirement in enumerate(requirements):
            mapped = glossary_words(requirement, glossary)
            req_words = words(requirement) | mapped
            candidates = []
            for statement in statements:
                if not statement["ai_generated_scope"]:
                    continue
                doc_words = words(statement["text"])
                overlap = req_words & doc_words
                score = round(len(overlap) / max(len(req_words | doc_words), 1), 3)
                if score > 0:
                    candidates.append((score, statement, sorted(overlap)))
            candidates.sort(key=lambda item: item[0], reverse=True)
            for score, statement, overlap in candidates[:3]:
                links.append({
                    "id": f"trace-{index + 1}-{statement['id']}",
                    "requirement_index": index,
                    "requirement": requirement,
                    "statement_id": statement["id"],
                    "path": statement["path"],
                    "line": statement["line"],
                    "score": score,
                    "overlap_terms": overlap,
                    "glossary_terms": sorted(mapped & set(overlap)),
                    "method": "lexical_candidate",
                    "status": "needs_review",
                })

    linked_req = {link["requirement_index"] for link in links}
    linked_statement = {link["statement_id"] for link in links}
    findings = []
    for index, requirement in enumerate(requirements):
        if index not in linked_req:
            findings.append({
                "id": f"finding-requirement-{index + 1}",
                "kind": "untraced_requirement",
                "severity": "review",
                "question": f"Chưa thấy mệnh đề mã có liên kết từ yêu cầu: “{requirement}” — hành vi này nằm ở đâu trong thay đổi?",
                "requirement_index": index,
                "statement_id": None,
                "validation": {"status": "pending", "note": ""},
            })
    for statement in statements:
        if statement["ai_generated_scope"] and statement["id"] not in linked_statement and statement["kind"] in {"condition", "assertion", "exception", "return"}:
            findings.append({
                "id": f"finding-untraced-{statement['id']}",
                "kind": "untraced_behavior",
                "severity": "review",
                "question": f"Mệnh đề mã này chưa có yêu cầu truy vết: {statement['text']} — đây có phải hành vi dự kiến không?",
                "requirement_index": None,
                "statement_id": statement["id"],
                "validation": {"status": "pending", "note": ""},
            })

    api_checks = apikb.verify_review_files([{"path": path, "content": source} for path, source, _, _ in parsed], sorted(normalized_scope), target_pythons)
    review_id = str(uuid.uuid4())
    review = {
        "api_checks": api_checks,
        "target_pythons": target_pythons,
        "external_ai_consent": allow_external_ai,
        "grammar_coverage": {
            "statements": sum(c["statements"] for c in coverage), "described": sum(c["described"] for c in coverage),
            "unsupported": [u for c in coverage for u in c["unsupported"]],
            "note": "Câu lệnh không có quy tắc dịch được liệt kê tại unsupported; Pass và biểu thức đơn thuần không tính.",
        },
        "id": review_id,
        "title": title,
        "prompt": prompt,
        "acceptance_criteria": criteria,
        "glossary_entries": len(glossary),
        "requirements_text": requirements_text,
        "source": source_info,
        "manifest": imported["manifest"] if imported else [*({"path": f["path"], "status": "accepted", "reason": None, "detail": ""} for f in reviewed_files), *skipped],
        "diff": imported["diff"] if imported else {},
        "changed_lines": changed_lines,
        "prompt_source": prompt_source,
        "ai_generated_files": sorted(normalized_scope),
        "files": reviewed_files,
        "statements": statements,
        "trace_links": links,
        "findings": findings,
        "call_edges": call_edges,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "crosshair": {"status": "not_run", "reason": "Chưa chạy: cần reviewer xác nhận mệnh đề, phê duyệt kiểm tra rồi chạy (xem verifier.py về giới hạn cô lập)."},
    }
    snapshot_text = json.dumps({"prompt": prompt, "files": sorted(review["files"], key=lambda item: item["path"]), "scope": sorted(normalized_scope)}, sort_keys=True, ensure_ascii=False)
    review["snapshot_sha256"] = hashlib.sha256(snapshot_text.encode("utf-8")).hexdigest()
    review["source"]["snapshot_sha256"] = review["snapshot_sha256"]
    review["validation_history"] = []
    review["requirements_sha256"] = repair_tools.requirements_hash(review)
    review["root_review_id"] = review_id
    review["repair_round"] = 0
    review["max_repair_rounds"] = repair_round_limit()
    review["children"] = []
    review["analysis_mode"] = "local_heuristic"
    review["vlp"] = {"model": configured_model(), "note": "Chưa gửi nội dung sang mô hình; trace links chỉ là heuristic cục bộ."}
    if allow_external_ai:
        if not prompt.strip() and prompt_source != "unavailable":
            raise ValueError("Hãy nhập yêu cầu hoặc chọn nguồn yêu cầu là không có trước khi phân tích bằng AI.")
        review = run_vlp(review)
    if persist:
        with LOCK:
            REVIEWS[review_id] = review
    return public_review(review)


def public_review(review: dict[str, Any]) -> dict[str, Any]:
    return copy.deepcopy(review)


class Handler(BaseHTTPRequestHandler):
    server_version = "CodeTrustPrototype/0.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        # Avoid logging request bodies or query strings that could contain source code.
        print(f"{self.address_string()} {self.command} {self.path.split('?')[0]}")

    def respond(self, status: int, value: Any) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Content-Length không hợp lệ.") from exc
        if length <= 0 or length > MAX_BODY:
            raise ValueError(f"Payload phải trong khoảng 1–{MAX_BODY:,} byte.")
        try:
            value = json.loads(self.rfile.read(length))
        except json.JSONDecodeError as exc:
            raise ValueError("JSON không hợp lệ.") from exc
        if not isinstance(value, dict):
            raise ValueError("Body cần là một JSON object.")
        return value

    def trusted_request(self, content_types: tuple[str, ...] = ()) -> bool:
        """Block DNS rebinding (Host) and cross-site requests (Origin, simple-request content types) to the loopback server."""
        host = self.headers.get("Host", "")
        if urlparse(f"//{host}").hostname not in LOCAL_HOSTS:
            return False
        origin = self.headers.get("Origin")
        if origin is not None and urlparse(origin).netloc != host:
            return False
        return not content_types or self.headers.get("Content-Type", "").split(";")[0].strip().lower() in content_types

    def do_GET(self) -> None:  # noqa: N802
        if not self.trusted_request():
            self.respond(403, {"error": "Yêu cầu bị từ chối: chỉ nhận từ giao diện cục bộ."})
            return
        route = urlparse(self.path).path
        if route == "/api/health":
            self.respond(200, {"status": "ok", "scope": "local-demo-only", "crosshair": "available" if verifier.crosshair_command() else "not-installed",
                                "llm": {"host": urlparse(vlp.base_url()).hostname, "local": vlp.endpoint_is_local(), "model": configured_model()},
                                "api_kb": {"entries": len(apikb.load_kb()["entries"]), "target_pythons": apikb.load_kb()["target_pythons"],
                                           "default_pythons": apikb.target_pythons(), "verified_with": sorted(apikb.load_kb().get("verified_with", {}), key=apikb._vkey)}})
            return
        if route in {"/api/sample", "/api/sample/figure3", "/api/sample/repair"}:
            self.respond(200, sample_pr_snapshot(route))
            return
        match = REVIEW_ROUTE.fullmatch(route)
        if match and match[2] is None:
            review_id = match[1]
            with LOCK:
                review = REVIEWS.get(review_id)
            if review:
                self.respond(200, public_review(review))
            else:
                self.respond(404, {"error": "Không tìm thấy phiên."})
            return
        if route in {"/", "/index.html"}:
            self.serve_static("index.html", "text/html; charset=utf-8")
            return
        if route in {"/app.js", "/styles.css"}:
            content_type = "text/javascript; charset=utf-8" if route.endswith(".js") else "text/css; charset=utf-8"
            self.serve_static(route.lstrip("/"), content_type)
            return
        self.respond(404, {"error": "Không tìm thấy tài nguyên."})

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if not self.trusted_request(("application/json",)):
            self.respond(403, {"error": "Yêu cầu bị từ chối: chỉ nhận từ giao diện cục bộ với đúng loại nội dung."})
            return
        try:
            payload = self.read_json()
            if route == "/api/snapshots/github-pr":
                result = github_pr.import_pr(str(payload.get("pr", "")).strip(), str(payload.get("repository", "")).strip())
                self.respond(201, store_snapshot(result))
                return
            if route == "/api/snapshots/gitlab-mr":
                result = gitlab_pr.import_mr(str(payload.get("mr", "")).strip(), str(payload.get("project", "")).strip())
                self.respond(201, store_snapshot(result))
                return
            if route == "/api/reviews/analyze":
                self.respond(201, analyze_pr(payload))
                return
            match = REVIEW_ROUTE.fullmatch(route)
            if match:
                review_id, action = match.groups()
                if action == "checks/run":
                    approved = payload.get("approved_check_ids")
                    if not isinstance(approved, list):
                        raise ValueError("Cần danh sách approved_check_ids.")
                    self.respond(200, run_checks(review_id, [str(item) for item in approved]))
                    return

                actions = {
                    "validation": (200, self.save_validation),
                    "checks/contract": (201, add_contract),
                    "checks/suggest_contract": (200, suggest_contract_for),
                    "checks/suggest_local_contract": (200, suggest_local_contract_for),
                    "repair/propose": (201, propose_repair_for),
                    "repair/apply": (201, apply_repair),
                    "repair/reject": (200, reject_repair),
                }
                if action == "checks/propose":
                    self.respond(200, propose_checks(review_id))
                    return
                if action in actions:
                    status, handler = actions[action]
                    self.respond(status, handler(review_id, payload))
                    return
            self.respond(404, {"error": "Không tìm thấy API."})
        except ValueError as exc:
            self.respond(400, {"error": str(exc)})
        except VLPError as exc:
            self.respond(502, {"error": str(exc)})
        except Exception as exc:
            print(f"Unhandled CodeTrust request error: {type(exc).__name__}", file=sys.stderr)
            traceback.print_tb(exc.__traceback__, file=sys.stderr)
            self.respond(500, {"error": "Lỗi xử lý yêu cầu; nội dung mã không được ghi vào log."})

    def do_DELETE(self) -> None:  # noqa: N802
        if not self.trusted_request():
            self.respond(403, {"error": "Yêu cầu bị từ chối: chỉ nhận từ giao diện cục bộ."})
            return
        route = urlparse(self.path).path
        match = REVIEW_ROUTE.fullmatch(route)
        if match and match[2] is None:
            review_id = match[1]
            with LOCK:
                existed = REVIEWS.pop(review_id, None) is not None
            self.respond(200 if existed else 404, {"deleted": existed})
            return
        self.respond(404, {"error": "Không tìm thấy API."})

    def save_validation(self, review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        item_id = str(payload.get("item_id", ""))
        status = str(payload.get("status", ""))
        allowed = {"confirmed", "edited", "rejected", "unclear"}
        with LOCK:
            review = REVIEWS.get(review_id)
            if not review:
                raise ValueError("Không tìm thấy phiên.")
            item = next((entry for entry in review["statements"] if entry["id"] == item_id), None)
            if not item:
                link = next((entry for entry in review["trace_links"] if entry["id"] == item_id), None)
                item = link or next((entry for entry in review["findings"] if entry["id"] == item_id), None)
                if not item:
                    raise ValueError("Không tìm thấy mệnh đề, trace link hoặc finding.")
            if status not in allowed:
                raise ValueError("Trạng thái xác nhận không hợp lệ.")
            previous = copy.deepcopy(item.get("validation", {"status": "pending", "note": ""}))
            previous_text = item.get("revised_text")
            if status == "edited":
                revised = str(payload.get("text", "")).strip()
                if not revised or len(revised) > 2_000:
                    raise ValueError("Bản sửa phải có từ 1 đến 2.000 ký tự.")
                item["revised_text"] = revised
            if status != "edited":
                item.pop("revised_text", None)
            item["validation"] = {"status": status, "note": str(payload.get("note", ""))[:500]}
            review.setdefault("validation_history", []).append({
                "sequence": len(review.get("validation_history", [])) + 1,
                "at": datetime.now(timezone.utc).isoformat(),
                "snapshot_sha256": review.get("snapshot_sha256"),
                "item_id": item_id, "before": previous,
                "after": copy.deepcopy(item["validation"]),
                "previous_text": previous_text, "revised_text": item.get("revised_text"),
            })
            invalidate_checks(review)
            return {"ok": True, "item_id": item_id, "validation": item["validation"]}

    def serve_static(self, filename: str, content_type: str) -> None:
        root = Path(__file__).parent / "static"
        file_path = root / filename
        try:
            body = file_path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:")
        self.end_headers()
        self.wfile.write(body)


def invalidate_checks(review: dict[str, Any]) -> None:
    review.pop("derived_checks", None)
    review["crosshair"] = {"status": "not_run", "reason": "Nội dung rà soát đã thay đổi; cần chuẩn bị và phê duyệt lại kiểm tra."}
    repair_tools.refresh_goals(review)
    for proposal in review.get("repairs", []):
        if proposal["status"] == "proposed":
            proposal["status"] = "stale"


def propose_checks(review_id: str) -> dict[str, Any]:
    with LOCK:
        review = REVIEWS.get(review_id)
        if not review:
            raise ValueError("Không tìm thấy phiên.")
        checks = []
        for statement in review["statements"]:
            status = statement["validation"]["status"]
            if statement["kind"] != "assertion" or status not in {"confirmed", "edited"}:
                continue
            check = {
                "id": f"check-{statement['id']}",
                "kind": "existing_assertion",
                "path": statement["path"],
                "line": statement["line"],
                "function": _statement_target(statement),
                "property": statement.get("revised_text", statement["text"]),
                "source_statement": statement["id"],
                "status": "awaiting_reviewer_approval",
            }
            if status == "edited":
                check["status"] = "needs_formalization"
                check["reason"] = "Bản sửa là ngôn ngữ tự nhiên; chưa tự động chuyển thành thuộc tính nên không chạy trên assert gốc."
            elif not check["function"]:
                check["status"] = "unsupported"
                check["reason"] = "Assertion không nằm trong hàm hoặc phương thức lớp cấp module; worker prototype chưa hỗ trợ."
            checks.append(check)
        for contract in review.get("contracts", []):
            statement = next(x for x in review["statements"] if x["id"] == contract["source_statement"])
            if statement["validation"]["status"] == "confirmed":
                checks.append({**contract, "status": "awaiting_reviewer_approval"})
        review["derived_checks"] = checks
        review["crosshair"] = {"status": "not_run", "reason": "Các kiểm tra đang chờ reviewer phê duyệt trước khi chạy CrossHair."}
        repair_tools.refresh_goals(review)
        return {"checks": checks, "crosshair": review["crosshair"]}

def add_contract(review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    raises = payload.get("raises", [])
    if not isinstance(raises, list):
        raise ValueError("raises phải là danh sách.")
    contract = verifier.validate_contract(str(payload.get("pre", "")), str(payload.get("post", "")), [str(x) for x in raises])
    with LOCK:
        review = REVIEWS.get(review_id)
        if not review:
            raise ValueError("Không tìm thấy phiên.")
        statement = next((x for x in review["statements"] if x["id"] == str(payload.get("statement_id", ""))), None)
        target = _statement_target(statement) if statement else None
        if not statement or statement["validation"]["status"] != "confirmed":
            raise ValueError("Hợp đồng phải gắn với một mệnh đề đã được xác nhận nguyên văn.")
        if not target:
            raise ValueError("Mệnh đề phải nằm trong hàm hoặc phương thức lớp cấp module.")
        goal = None
        if payload.get("goal_id"):
            goal = next((g for g in review.get("required_checks", []) if g["id"] == payload["goal_id"]), None)
            if not goal or goal["path"] != statement["path"] or goal["function"] != target:
                raise ValueError("Mục tiêu cũ không thuộc hàm của mệnh đề đã chọn.")
            if goal["kind"] == "contract" and contract != goal["contract"]:
                raise ValueError("Cần giữ hợp đồng gốc để so sánh cùng mục tiêu kiểm chứng.")
        contracts = [c for c in review.setdefault("contracts", []) if c["source_statement"] != statement["id"]]
        contracts.append({
            "id": f"contract-{statement['id']}", "kind": "contract", "path": statement["path"],
            "line": statement["line"], "function": target,
            "property": f"pre: {contract['pre'] or 'True'}; post: {contract['post']}",
            "contract": contract, "source_statement": statement["id"],
            "goal_id": goal["id"] if goal else None,
        })
        review["contracts"] = contracts
        if goal and goal["kind"] == "existing_assertion":
            goal["formalized_contract"] = contract
            goal["reformulated"] = True
        invalidate_checks(review)
        return {"contract": contracts[-1]}


def _statement_target(statement: dict[str, Any]) -> str | None:
    if not statement["path"].endswith(".py"):
        return None
    fn_name = statement.get("function_context")
    cls_name = statement.get("class_context")
    if not fn_name or not str(fn_name).isidentifier():
        return None
    if cls_name:
        if "." in str(cls_name) or not str(cls_name).isidentifier():
            return None
        return f"{cls_name}.{fn_name}"
    return str(fn_name)


def find_function_node(source: str, target: str) -> ast.FunctionDef | None:
    body = ast.parse(source).body
    if "." not in target:
        return next((n for n in body if isinstance(n, ast.FunctionDef) and n.name == target), None)
    cls_name, fn_name = target.split(".", 1)
    cls_node = next((n for n in body if isinstance(n, ast.ClassDef) and n.name == cls_name), None)
    if cls_node is None:
        return None
    return next((n for n in cls_node.body if isinstance(n, ast.FunctionDef) and n.name == fn_name), None)


def get_review(review_id: str) -> dict[str, Any]:
    review = REVIEWS.get(review_id)
    if not review:
        raise ValueError("Không tìm thấy phiên.")
    return review


def require_consent(review: dict[str, Any]) -> None:
    if not review.get("external_ai_consent"):
        raise ValueError("Phiên này chưa được đồng ý gửi dữ liệu tới dịch vụ AI; hãy phân tích lại với lựa chọn gửi dữ liệu.")


def _confirmed_top_level_function(review: dict[str, Any], statement_id: str) -> tuple[dict[str, Any], ast.FunctionDef, str]:
    statement = next((x for x in review["statements"] if x["id"] == statement_id), None)
    if not statement or statement["validation"]["status"] != "confirmed":
        raise ValueError("Chỉ đề xuất hợp đồng cho mệnh đề đã được xác nhận nguyên văn.")
    target = _statement_target(statement)
    if not target:
        raise ValueError("Mệnh đề phải nằm trong hàm hoặc phương thức lớp cấp module.")
    source = next(f["content"] for f in review["files"] if f["path"] == statement["path"])
    node = find_function_node(source, target)
    if node is None:
        raise ValueError("Không tìm thấy hàm hoặc phương thức lớp chứa mệnh đề.")
    return statement, node, ast.get_source_segment(source, node) or ""


def suggest_local_contract_for(review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Local AST-based contract draft: requires no external AI and is never saved automatically."""
    with LOCK:
        review = get_review(review_id)
        statement, node, function_source = _confirmed_top_level_function(review, str(payload.get("statement_id", "")))
        start_line = node.lineno
    draft = verifier.suggest_local_contract(function_source, statement, start_line)
    return {
        "statement_id": statement["id"],
        "valid": True,
        "source": "local_ast",
        "contract": draft["contract"],
        "rationale": draft["rationale_vi"],
        "status": "draft_not_saved",
    }


def suggest_contract_for(review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Draft only: nothing is saved or run until the reviewer submits it through /checks/contract and approves the check."""
    with LOCK:
        review = get_review(review_id)
        require_consent(review)
        statement, _, function_source = _confirmed_top_level_function(review, str(payload.get("statement_id", "")))
        prompt, text = review["prompt"], statement["text"]
    draft = suggest_contract(prompt, function_source, text)
    try:
        contract = verifier.validate_contract(str(draft["pre"]), str(draft["post"]), [str(x) for x in draft["raises"]])
    except ValueError as exc:
        return {"statement_id": statement["id"], "valid": False, "error": str(exc), "draft": draft, "status": "draft_not_saved"}
    return {"statement_id": statement["id"], "valid": True, "contract": contract, "rationale": draft["rationale_vi"], "status": "draft_not_saved"}


def repair_round_limit() -> int:
    try:
        return max(1, min(20, int(os.environ.get("CODETRUST_MAX_REPAIR_ROUNDS", "3"))))
    except ValueError:
        return 3


def repair_event(review: dict, proposal: dict, event: str) -> None:
    review.setdefault("repair_history", []).append({
        "at": datetime.now(timezone.utc).isoformat(), "repair_id": proposal["id"],
        "event": event, "snapshot_sha256": review["snapshot_sha256"],
    })


def propose_repair_for(review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Generate a preview only. The model receives user evidence, never evaluator labels."""
    with LOCK:
        review = get_review(review_id)
        consent = payload.get("allow_external_ai", review.get("external_ai_consent", False))
        if not isinstance(consent, bool) or not consent:
            raise ValueError("Cần đồng ý gửi yêu cầu và ngữ cảnh sửa đến mô hình cho lần đề xuất này.")
        if review.get("repair_round", 0) >= review.get("max_repair_rounds", repair_round_limit()):
            raise ValueError("Đã đạt giới hạn số vòng sửa; hãy dừng và rà soát thủ công.")
        keys = [k for k in ("check_id", "finding_id", "statement_id") if payload.get(k)]
        if len(keys) != 1:
            raise ValueError("Chọn đúng một nguồn sửa: kiểm tra, finding hoặc mệnh đề.")
        note = payload.get("reviewer_note", "")
        if not isinstance(note, str) or len(note) > 2000:
            raise ValueError("Ghi chú reviewer tối đa 2.000 ký tự.")
        source_kind = keys[0]
        source_id = str(payload[source_kind])
        statement = None
        if source_kind == "check_id":
            check = next((c for c in review.get("derived_checks", []) if c["id"] == source_id), None)
            result = (check or {}).get("result", {})
            if not check or result.get("status") != "counterexample" or result.get("snapshot_sha256") != review["snapshot_sha256"]:
                raise ValueError("Cần phản ví dụ của kiểm tra hiện hành trên đúng snapshot.")
            path, function = check["path"], check["function"]
            evidence = {"kind": "counterexample", "property": check["property"], "contract": check.get("contract"),
                        "result": {k: result.get(k) for k in ("call", "violation", "assertion_line")}}
        elif source_kind == "finding_id":
            finding = next((f for f in review["findings"] if f["id"] == source_id), None)
            if not finding or finding.get("validation", {}).get("status") != "confirmed":
                raise ValueError("Finding phải được reviewer xác nhận trước khi đề xuất sửa.")
            statement = next((s for s in review["statements"] if s["id"] == finding.get("statement_id")), None)
            path = statement["path"] if statement else str(payload.get("path", ""))
            function = _statement_target(statement) if statement else str(payload.get("function", ""))
            evidence = {"kind": "confirmed_mismatch", "mismatch_type": finding["kind"], "question": finding["question"],
                        "evidence": finding.get("evidence"), "reviewer_note": finding["validation"].get("note", "")}
        else:
            statement = next((s for s in review["statements"] if s["id"] == source_id), None)
            if not statement or statement["validation"]["status"] != "edited":
                raise ValueError("Hãy chỉnh mô tả hành vi mong muốn trước khi đề xuất sửa từ mệnh đề.")
            path, function = statement["path"], _statement_target(statement)
            evidence = {"kind": "edited_statement", "original_statement": statement["text"],
                        "revised_statement": statement["revised_text"], "reviewer_note": statement["validation"].get("note", "")}
        if statement and statement.get("class_context"):
            raise ValueError("Vòng sửa hiện chỉ hỗ trợ hàm cấp module, chưa hỗ trợ phương thức lớp.")
        if not path.endswith(".py"):
            raise ValueError("Vòng sửa S08 hiện chỉ hỗ trợ Python (.py); TypeScript chỉ được phân tích và rà soát.")
        if path not in review["ai_generated_files"]:
            raise ValueError("Chỉ sửa hàm trong file thuộc phạm vi AI-generated.")
        source = next(f["content"] for f in review["files"] if f["path"] == path)
        if source_kind == "statement_id" and not function and statement["kind"] == "function":
            # The function declaration itself has no function_context.
            tree = ast.parse(source)
            function = next((n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.lineno == statement["line"]), None)
        node = repair_tools.function_node(source, function or "")
        function_source = repair_tools.function_source(source, node)
        evidence.update({"reviewer_instruction": note, "acceptance_criteria": review.get("acceptance_criteria", ""),
                         "prompt_source": review["prompt_source"]})
        current = repair_tools.fingerprint(review)
        files, prompt = copy.deepcopy(review["files"]), review["prompt"]
        # Import context supplies names, without executing or sending unrelated file bodies.
        evidence["imports"] = [ast.get_source_segment(source, n) for n in ast.parse(source).body if isinstance(n, (ast.Import, ast.ImportFrom))]
        provenance = {"model": configured_model(), "endpoint_host": urlparse(vlp.base_url()).hostname,
                      "prompt_version": repair_tools.PROMPT_VERSION, "consent": True}
    draft = propose_repair(prompt, function_source, evidence)
    proposed = repair_tools.candidate(files, path, function, draft.get("revised_function"), MAX_FILE_CHARS, MAX_TOTAL_CHARS)
    with LOCK:
        if REVIEWS.get(review_id) is not review or repair_tools.fingerprint(review) != current:
            raise ValueError("Nội dung rà soát đã đổi trong lúc chờ mô hình; hãy đề xuất lại.")
        proposal = {"id": str(uuid.uuid4()), "path": path, "function": function,
                    "source_kind": source_kind, "source_id": source_id, "evidence": evidence,
                    "base_snapshot_sha256": review["snapshot_sha256"], "input_fingerprint": current,
                    "requirements_sha256": repair_tools.requirements_hash(review),
                    "explanation": str(draft.get("explanation_vi", ""))[:4000],
                    "created_at": datetime.now(timezone.utc).isoformat(), "provenance": provenance,
                    "status": "proposed", **proposed}
        review.setdefault("repairs", []).append(proposal)
        repair_event(review, proposal, "proposed")
        return copy.deepcopy(proposal)


def find_repair(review: dict, repair_id: str) -> dict:
    proposal = next((p for p in review.get("repairs", []) if p["id"] == repair_id), None)
    if not proposal:
        raise ValueError("Không tìm thấy đề xuất sửa.")
    return proposal


def reject_repair(review_id: str, payload: dict) -> dict:
    reason = payload.get("reason", "")
    if not isinstance(reason, str) or len(reason) > 2000:
        raise ValueError("Lý do bác bỏ tối đa 2.000 ký tự.")
    with LOCK:
        review = get_review(review_id)
        proposal = find_repair(review, str(payload.get("repair_id", "")))
        if proposal["status"] not in {"proposed", "stale"}:
            raise ValueError("Chỉ bác bỏ đề xuất chưa áp dụng.")
        proposal.update(status="rejected", rejection_reason=reason)
        repair_event(review, proposal, "rejected")
        return copy.deepcopy(proposal)


def apply_repair(review_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Publish one child atomically, with no model calls or execution. Retry is idempotent."""
    with LOCK:
        review = get_review(review_id)
        proposal = find_repair(review, str(payload.get("repair_id", "")))
        if payload.get("approved") is not True:
            raise ValueError("Cần reviewer phê duyệt bản sửa (approved=true).")
        if payload.get("expected_snapshot_sha256") != proposal["base_snapshot_sha256"]:
            raise ValueError("Snapshot không khớp bản preview; hãy tải lại phiên.")
        if proposal["status"] == "applied":
            return public_review(get_review(proposal["child_review_id"]))
        if proposal["status"] != "proposed":
            raise ValueError("Đề xuất không còn chờ duyệt; hãy tải lại hoặc tạo đề xuất mới.")
        if repair_tools.fingerprint(review) != proposal["input_fingerprint"]:
            proposal["status"] = "stale"
            raise ValueError("Bằng chứng đã thay đổi sau preview; hãy đề xuất lại.")
        if review.get("repair_round", 0) >= review.get("max_repair_rounds", repair_round_limit()):
            raise ValueError("Đã đạt giới hạn số vòng sửa.")
        if repair_tools.digest(proposal["candidate_files"]) != proposal["candidate_sha256"]:
            raise ValueError("Candidate không khớp nội dung preview.")
        frozen = copy.deepcopy(review)
        goals = repair_tools.goals(frozen, proposal["path"], proposal["function"])
        base = {k: frozen[k] for k in ("title", "prompt", "prompt_source", "ai_generated_files", "acceptance_criteria")}
        base["target_pythons"] = frozen.get("target_pythons")
        files = copy.deepcopy(proposal["candidate_files"])
        proposal["status"] = "applying"
    try:
        child = analyze({**base, "files": files, "allow_external_ai": False}, persist=False)
        child["source"] = {**copy.deepcopy(frozen["source"]), "snapshot_kind": "repair", "commit_verified": False,
                           "origin_commit_verified": frozen["source"].get("origin_commit_verified", frozen["source"].get("commit_verified", False)),
                           "modified_from_commit": frozen["source"].get("head_commit"), "snapshot_sha256": child["snapshot_sha256"]}
        child["manifest"] = [{"path": f["path"], "status": "accepted", "reason": None, "detail": "",
                              "chars": len(f["content"]), "sha256": hashlib.sha256(f["content"].encode()).hexdigest()} for f in files]
        child["source_manifest"] = copy.deepcopy(frozen.get("source_manifest", frozen.get("manifest", [])))
        child["source_diff"] = copy.deepcopy(frozen.get("source_diff", frozen.get("diff", {})))
        child["diff"] = child["repair_diff"] = {proposal["path"]: proposal["diff"]}
        child["diff_base"] = {"kind": "parent_review", "review_id": review_id, "snapshot_sha256": frozen["snapshot_sha256"]}
        child["changed_lines"] = {proposal["path"]: snapshot.parse_changed_lines(proposal["diff"])}
        for statement in child["statements"]:
            statement["in_diff"] = any(statement["line"] <= end and statement["end_line"] >= start
                                       for start, end in child["changed_lines"].get(statement["path"], []))
        child.update({"parent_review_id": review_id, "root_review_id": frozen.get("root_review_id", review_id),
                      "repair_round": frozen.get("repair_round", 0) + 1, "max_repair_rounds": frozen["max_repair_rounds"],
                      "required_checks": goals, "repair_of": {"review_id": review_id, "repair_id": proposal["id"]}})
        repair_tools.refresh_goals(child)
        with LOCK:
            if REVIEWS.get(review_id) is not review or repair_tools.fingerprint(review) != proposal["input_fingerprint"]:
                raise ValueError("Phiên/bằng chứng đã đổi trong lúc áp dụng; hãy đề xuất lại.")
            REVIEWS[child["id"]] = child
            review.setdefault("children", []).append({"id": child["id"], "repair_id": proposal["id"],
                                                      "snapshot_sha256": child["snapshot_sha256"], "round": child["repair_round"]})
            proposal.update(status="applied", child_review_id=child["id"])
            repair_event(review, proposal, "applied")
            return public_review(child)
    except Exception:
        with LOCK:
            if proposal["status"] == "applying":
                proposal["status"] = "proposed" if REVIEWS.get(review_id) is review and repair_tools.fingerprint(review) == proposal["input_fingerprint"] else "stale"
        raise


def run_checks(review_id: str, approved: list[str]) -> dict[str, Any]:
    with LOCK:
        review = REVIEWS.get(review_id)
        if not review:
            raise ValueError("Không tìm thấy phiên.")
        checks = review.get("derived_checks")
        if checks is None:
            raise ValueError("Hãy đề xuất kiểm tra sau lần xác nhận mới nhất trước khi chạy.")
        todo = [c for c in checks if c["id"] in approved and c["status"] in {"awaiting_reviewer_approval", "approved"}]
        files = copy.deepcopy(review["files"])
    if not todo:
        raise ValueError("Chưa có kiểm tra nào được phê duyệt và đủ điều kiện chạy.")
    results = {c["id"]: verifier.run_check(files, c["path"], c["function"], c["line"], c.get("contract")) for c in todo}
    with LOCK:
        if REVIEWS.get(review_id) is not review or review.get("derived_checks") is not checks:
            raise ValueError("Xác nhận đã thay đổi trong lúc chạy; hãy đề xuất lại kiểm tra.")
        for c in todo:
            c["status"] = "approved"
            c["result"] = {**results[c["id"]], "snapshot_sha256": review["snapshot_sha256"],
                           "requirements_sha256": repair_tools.requirements_hash(review),
                           "property_sha256": repair_tools.digest(c.get("contract") or c["property"])}
        outcomes = {c["result"]["status"] for c in checks if "result" in c}
        review["crosshair"] = {
            "status": "ran", "outcomes": sorted(outcomes),
            "snapshot_sha256": review["snapshot_sha256"],
            "validation_sequence": len(review.get("validation_history", [])),
        }
        repair_tools.refresh_goals(review)
        return copy.deepcopy({"checks": checks, "crosshair": review["crosshair"],
                              "required_checks": review.get("required_checks", []),
                              "repair_verification": review.get("repair_verification")})


def figure3_payload() -> dict[str, Any]:
    fixture = Path(__file__).parent / "reproduction" / "figure3.py"
    source = fixture.read_text(encoding="utf-8")
    tree = ast.parse(source)
    buggy = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "buggy_copy")
    path = "figure3.py"
    return {
        "title": "Hình 3 · Xung đột tên khi sao chép",
        "prompt_source": "original",
        "prompt": "Copy the source file to the output folder. Rename the new copy if its name conflicts.",
        "ai_generated_files": [path],
        "files": [{"path": path, "content": ast.get_source_segment(source, buggy) + "\n"}],
    }


def sample_payload() -> dict[str, Any]:
    return {
        "title": "PR #42 — Validate order total before saving",
        "prompt_source": "original",
        "ai_generated_files": ["src/services/orders.py", "src/repositories/orders.py"],
        "prompt": "Reject an order when the total is zero or negative.\nSave valid orders through the repository and return the saved order.",
        "files": [
            {"path": "src/services/orders.py", "content": "from src.repositories.orders import save_order\n\ndef create_order(order):\n    if order.total <= 0:\n        raise ValueError('Order total must be positive')\n    return save_order(order)\n"},
            {"path": "src/repositories/orders.py", "content": "def save_order(order):\n    order.status = 'created'\n    return order\n"},
            {"path": "src/models/order.py", "content": "class Order:\n    def __init__(self, total):\n        self.total = total\n        self.status = 'new'\n"},
        ],
    }


def sample_pr_snapshot(route: str) -> dict[str, Any]:
    if route == "/api/sample/figure3":
        payload = figure3_payload()
    elif route == "/api/sample/repair":
        payload = {"title": "Vòng sửa · Chặn giá trị trong khoảng", "prompt_source": "original",
                   "prompt": "Return x clamped to the interval [0, hi]. Assume hi >= 0.",
                   "acceptance_criteria": "With hi >= 0, the result must satisfy 0 <= result <= hi.",
                   "ai_generated_files": ["clamp.py"], "files": [{"path": "clamp.py", "content":
                       "def clamp(x: int, hi: int) -> int:\n    if x < 0:\n        return 0\n    return x\n"}]}
    else:
        payload = sample_payload()
    changed = payload["ai_generated_files"]
    files, manifest = snapshot.build_manifest([
        {"path": file["path"], "data": file["content"].encode("utf-8"),
         "role": "changed" if file["path"] in changed else "context"}
        for file in payload["files"]
    ])
    return store_snapshot({
        **payload, "kind": "sample_pr", "files": files, "manifest": manifest,
        "changed_files": changed, "diff": {}, "changed_lines": {},
        "source": {"repository": None, "base_commit": None, "head_commit": None,
                   "snapshot_kind": "sample_pr", "commit_verified": False},
    })


def main() -> None:
    vlp.load_local_env()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"CodeTrust local demo: http://{HOST}:{PORT}")
    print("Local-only prototype. Do not bind to a public interface or submit company source code.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
