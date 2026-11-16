"""Local API knowledge base and static API-usage verifier (VLP section IV-D, API checks).

Only calls that resolve unambiguously (via imports) to a knowledge-base entry are checked.
Unresolved calls get lexical top-3 candidates and are left unchecked; selecting among candidates
(the paper's LLM step) is not implemented.
"""

from __future__ import annotations

import ast
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

KB_PATH = Path(__file__).parent / "apikb" / "python_stdlib.json"
OPEN_MODE = re.compile(r"^(?=[^rwxa]*[rwxa][^rwxa]*$)[rwxabt+]*$")


@lru_cache(maxsize=1)
def load_kb() -> dict[str, Any]:
    return json.loads(KB_PATH.read_text(encoding="utf-8"))


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 1}


def retrieve(query: str, k: int = 3) -> list[dict[str, Any]]:
    """Lexical top-k candidates; score is the Jaccard overlap of query and entry text."""
    q = _tokens(query)
    scored = []
    for entry in load_kb()["entries"]:
        doc = _tokens(" ".join([entry["qualname"].replace(".", " "), entry["description"]]))
        score = len(q & doc) / len(q | doc) if q | doc else 0.0
        if score > 0:
            scored.append({"kb_id": entry["id"], "qualname": entry["qualname"], "score": round(score, 4), "source_url": entry["source_url"]})
    return sorted(scored, key=lambda x: (-x["score"], x["kb_id"]))[:k]


def _qualname(node: ast.expr, aliases: dict[str, str], shadowed: set[str]) -> str | None:
    """Resolve imported names and un-shadowed builtins; anything else (local objects, methods) is unresolved."""
    if isinstance(node, ast.Name):
        if node.id in aliases:
            return aliases[node.id]
        return None if node.id in shadowed else node.id
    if isinstance(node, ast.Attribute) and isinstance(node.value, (ast.Name, ast.Attribute)):
        base = node.value
        while isinstance(base, ast.Attribute):
            base = base.value
        if not isinstance(base, ast.Name) or base.id not in aliases:
            return None
        parent = _qualname(node.value, aliases, shadowed)
        return f"{parent}.{node.attr}" if parent else None
    return None


def _aliases(tree: ast.Module) -> dict[str, str]:
    result: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                result[(a.asname or a.name).split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for a in node.names:
                result[a.asname or a.name] = f"{node.module}.{a.name}"
    return result


def _shadowed(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
    return names


def _literal(node: ast.expr | None) -> Any:
    try:
        return ast.literal_eval(node) if node is not None else None
    except (ValueError, TypeError, SyntaxError):
        return None


def _arg(call: ast.Call, index: int, name: str | None) -> ast.expr | None:
    if index < len(call.args) and not isinstance(call.args[index], ast.Starred):
        return call.args[index]
    return next((k.value for k in call.keywords if k.arg == name), None)


def _check_rule(rule: dict[str, Any], call: ast.Call) -> bool:
    """Return True when the call provably violates the documented rule."""
    kind = rule["kind"]
    if kind == "ordered_args":
        left, right = (_literal(_arg(call, i, ["a", "b"][n])) for n, i in enumerate(rule["indexes"]))
        return isinstance(left, (int, float)) and isinstance(right, (int, float)) and left > right
    value = _literal(_arg(call, rule["index"], rule["arg"]))
    if value is None:
        return False
    if kind == "open_mode":
        return isinstance(value, str) and not (OPEN_MODE.match(value) and not ("t" in value and "b" in value))
    if kind == "int_range":
        return isinstance(value, int) and value not in rule.get("also_allowed", []) and not rule["min"] <= value <= rule["max"]
    if kind == "nonzero":
        return isinstance(value, (int, float)) and value == 0
    if kind == "non_negative":
        return isinstance(value, (int, float)) and value < 0
    return False


def verify_file(path: str, source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    aliases, shadowed = _aliases(tree), _shadowed(tree)
    entries = {e["qualname"]: e for e in load_kb()["entries"]}
    violations, checked, unresolved = [], 0, []
    for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
        name = _qualname(call.func, aliases, shadowed)
        entry = entries.get(name) if name else None
        text = ast.get_source_segment(source, call) or ""
        if not entry:
            candidates = retrieve(name.replace(".", " ") if name else (ast.unparse(call.func)), 3)
            if candidates and not name:
                unresolved.append({"path": path, "line": call.lineno, "call": text[:120], "candidates": candidates, "status": "candidate_unselected"})
            continue
        checked += 1
        problems = []
        positional = len(call.args)
        has_star = any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords)
        if not has_star:
            total = positional + len(call.keywords)
            if positional > entry["max_args"] or total < entry["min_args"]:
                problems.append(f"{entry['qualname']}: số đối số không khớp chữ ký {entry['signature']}")
            if entry["keywords"] is not None:
                problems += [f"{entry['qualname']}: không có đối số từ khóa `{k.arg}`" for k in call.keywords if k.arg not in entry["keywords"]]
        problems += [r["message"] for r in entry["rules"] if _check_rule(r, call)]
        for message in problems:
            violations.append({"path": path, "line": call.lineno, "call": text[:120], "kb_id": entry["id"], "message": message,
                               "source_url": entry["source_url"], "status": "violation"})
    return {"violations": violations, "checked_calls": checked, "unresolved": unresolved}


def verify_review_files(files: list[dict[str, str]], scope: list[str]) -> dict[str, Any]:
    kb = load_kb()
    out = {"kb": kb["name"], "kb_doc_version": kb["doc_version"], "entries": len(kb["entries"]),
           "violations": [], "checked_calls": 0, "unresolved": [],
           "note": "Chỉ kiểm tra lời gọi phân giải được tới mục KB; lời gọi khác chưa được kiểm tra. Bước chọn ứng viên bằng LLM chưa triển khai."}
    for file in files:
        if file["path"] in scope:
            part = verify_file(file["path"], file["content"])
            out["violations"] += part["violations"]
            out["unresolved"] += part["unresolved"]
            out["checked_calls"] += part["checked_calls"]
    return out
