"""Local API knowledge base and static API-usage verifier (VLP section IV-C/IV-D, API checks; step S06).

The KB (apikb/python_stdlib.json) records, for each Python standard-library API, its parameters in every
supported Python version, when it was added/deprecated/removed, documented value rules, exceptions and
pitfalls. apikb_versions.py checks those facts against real interpreters. This module uses the KB to:

* check calls that resolve unambiguously (via imports) to a KB entry, for every target Python version:
  availability, argument binding against that version's signature, removed/added parameters and
  documented value rules -> ``violations`` (would fail at run time);
* report deprecated APIs/parameters, resources opened without ``with``/``close()`` and discarded results
  of pure functions -> ``warnings`` (works today, but is a defect or will break);
* flag references to and imports of APIs/modules that do not exist in a target version;
* record resolved standard-library calls that the KB does not cover -> ``kb_misses`` (coverage and the
  list of entries to add next);
* give unresolved calls lexical top-3 candidates (``unresolved``); selecting among them is S05's LLM step.
"""

from __future__ import annotations

import ast
import builtins
import codecs
import json
import os
import re
import sys
import warnings
from functools import lru_cache
from pathlib import Path
from typing import Any

KB_PATH = Path(__file__).parent / "apikb" / "python_stdlib.json"
OPEN_MODE = re.compile(r"^(?=[^rwxa]*[rwxa][^rwxa]*$)[rwxabt+]*$")
DEFAULT_PYTHONS = ("3.10", "3.11", "3.12", "3.13")
CLEANUP_METHODS = {"close", "wait", "communicate", "kill", "terminate", "cleanup", "__exit__", "release", "shutdown"}
STDLIB = set(getattr(sys, "stdlib_module_names", ())) | {"builtins"}


@lru_cache(maxsize=8)
def _load(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_kb(path: str | Path | None = None) -> dict[str, Any]:
    return _load(str(path or KB_PATH))


def _vkey(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in str(version).split("."))


def target_pythons(value: Any = None, kb: dict[str, Any] | None = None) -> list[str]:
    """Validate the requested target versions; default: CODETRUST_TARGET_PYTHONS or the KB's targets."""
    supported = list((kb or load_kb()).get("target_pythons") or DEFAULT_PYTHONS)
    if value is None:
        env = os.environ.get("CODETRUST_TARGET_PYTHONS", "").strip()
        value = [v.strip() for v in env.split(",") if v.strip()] if env else supported
    if isinstance(value, str):
        value = [v.strip() for v in value.split(",") if v.strip()]
    if not isinstance(value, list) or not value or not all(isinstance(v, str) for v in value):
        raise ValueError("Phiên bản Python đích phải là danh sách như [\"3.10\", \"3.12\"].")
    unknown = [v for v in value if v not in supported]
    if unknown:
        raise ValueError(f"Phiên bản Python đích chưa được hỗ trợ: {', '.join(unknown)}. Hỗ trợ: {', '.join(supported)}.")
    return sorted(set(value), key=_vkey)


def _entries(kb: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {e["qualname"]: e for e in kb["entries"]}


def available(entry: dict[str, Any], version: str) -> bool:
    if entry.get("added_in") and _vkey(version) < _vkey(entry["added_in"]):
        return False
    return not (entry.get("removed_in") and _vkey(version) >= _vkey(entry["removed_in"]))


def _params_for(entry: dict[str, Any], version: str) -> list[dict[str, Any]] | None:
    if entry.get("signature_source") == "manual" or entry.get("params") is None:
        return None
    if entry.get("shapes") and version in entry["shapes"]:
        return [{"name": n, "kind": k, "required": r} for n, k, r in entry["shapes"][version]]
    return [p for p in entry["params"] if (not p.get("added_in") or _vkey(version) >= _vkey(p["added_in"]))
            and (not p.get("removed_in") or _vkey(version) < _vkey(p["removed_in"]))]


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 1}


def retrieve(query: str, k: int = 3, kb: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Lexical top-k candidates; score is the Jaccard overlap of query and entry text."""
    q = _tokens(query)
    scored = []
    for entry in (kb or load_kb())["entries"]:
        doc = _tokens(" ".join([entry["qualname"].replace(".", " "), entry["description"]]))
        score = len(q & doc) / len(q | doc) if q | doc else 0.0
        if score > 0:
            scored.append({"kb_id": entry["id"], "qualname": entry["qualname"], "score": round(score, 4), "source_url": entry["source_url"]})
    return sorted(scored, key=lambda x: (-x["score"], x["kb_id"]))[:k]


def lookup(qualname: str, pythons: list[str] | None = None, kb: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """KB record for one API plus its status in each target version (interface for S05/S08)."""
    kb = kb or load_kb()
    entry = _entries(kb).get(qualname)
    if not entry:
        return None
    versions = target_pythons(pythons, kb)
    keep = ("id", "qualname", "kind", "description", "signature", "raises", "pitfalls", "source_url",
            "added_in", "deprecated_in", "removed_in", "verified")
    return {**{k: entry[k] for k in keep if k in entry},
            "pythons": {v: {"available": available(entry, v),
                            "deprecated": bool(entry.get("deprecated_in")) and _vkey(v) >= _vkey(entry["deprecated_in"]) and available(entry, v),
                            "keywords": [p["name"] for p in (_params_for(entry, v) or []) if p["kind"] in ("pos_or_kw", "kw_only")]}
                        for v in versions}}


def alternatives(qualname: str, k: int = 3, kb: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Top-k alternatives: curated ones first, then lexical neighbours (VLP: docstring + 3 similar APIs)."""
    kb = kb or load_kb()
    entries = _entries(kb)
    entry = entries.get(qualname)
    out: list[dict[str, Any]] = []
    for name in (entry or {}).get("alternatives", []):
        alt = entries.get(name)
        out.append({"qualname": name, "kb_id": alt["id"] if alt else None, "source": "curated",
                    "description": alt["description"] if alt else None})
    query = f"{qualname.replace('.', ' ')} {entry['description']}" if entry else qualname.replace(".", " ")
    for cand in retrieve(query, k + 1, kb):
        if cand["qualname"] != qualname and all(o["qualname"] != cand["qualname"] for o in out):
            out.append({"qualname": cand["qualname"], "kb_id": cand["kb_id"], "source": "lexical", "score": cand["score"],
                        "description": entries[cand["qualname"]]["description"]})
    return out[:k]


# --------------------------------------------------------------------------- name resolution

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


def _is_stdlib(qualname: str) -> bool:
    root = qualname.split(".")[0]
    return root in STDLIB if "." in qualname else hasattr(builtins, qualname)


def _is_exception_class(qualname: str) -> bool:
    """Builtin exception constructors take arbitrary arguments; there is nothing to check, so they are not KB misses."""
    obj = getattr(builtins, qualname, None) if "." not in qualname else None
    return isinstance(obj, type) and issubclass(obj, BaseException)


# --------------------------------------------------------------------------- rules

def _literal(node: ast.expr | None) -> Any:
    try:
        return ast.literal_eval(node) if node is not None else None
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return None


def _arg(call: ast.Call, index: int, name: str | None) -> ast.expr | None:
    if index < len(call.args) and not any(isinstance(a, ast.Starred) for a in call.args[:index + 1]):
        return call.args[index]
    return next((k.value for k in call.keywords if k.arg == name), None)


def _check_rule(rule: dict[str, Any], call: ast.Call) -> bool:
    """Return True when the call provably violates the documented rule."""
    kind = rule["kind"]
    if kind == "ordered_args":
        left, right = (_literal(_arg(call, i, ["a", "b"][n])) for n, i in enumerate(rule["indexes"]))
        return isinstance(left, (int, float)) and isinstance(right, (int, float)) and left > right
    if kind == "positional_deprecated":
        return rule["index"] < len(call.args) and not any(isinstance(a, ast.Starred) for a in call.args)
    node = _arg(call, rule["index"], rule["arg"])
    if kind == "min_len":
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)) and not any(isinstance(x, ast.Starred) for x in node.elts):
            return len(node.elts) < rule["min"]
        if isinstance(node, ast.Dict):
            return None not in node.keys and len(node.keys) < rule["min"]
        value = _literal(node)
        return isinstance(value, str) and len(value) < rule["min"]
    value = _literal(node)
    if value is None or isinstance(value, bool):
        return False
    if kind == "open_mode":
        return isinstance(value, str) and not (OPEN_MODE.match(value) and not ("t" in value and "b" in value))
    if kind == "int_range":
        return isinstance(value, int) and value not in rule.get("also_allowed", []) and not rule["min"] <= value <= rule["max"]
    if kind == "nonzero":
        return isinstance(value, (int, float)) and value == 0
    if kind == "non_negative":
        return isinstance(value, (int, float)) and value < 0
    if kind == "positive":
        return isinstance(value, (int, float)) and value <= 0
    if kind == "int_type":
        return isinstance(value, float)
    if kind == "choices":
        return isinstance(value, str) and value not in rule["values"]
    if kind == "log_base":
        return isinstance(value, (int, float)) and (value <= 0 or value == 1)
    if kind == "codec":
        if not isinstance(value, str):
            return False
        try:
            codecs.lookup(value)
            return False
        except LookupError:
            return True
    if kind == "regex":
        if not isinstance(value, (str, bytes)):
            return False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                re.compile(value)
            return False
        except (re.error, RecursionError, OverflowError):
            return True
    return False


def _var_kw_names(entry: dict[str, Any], version: str, call: ast.Call) -> set[str] | None:
    """Names a ``**kwargs`` parameter really accepts, when the KB knows them; None = anything goes."""
    if any(k.arg in entry.get("var_kw_unless", []) for k in call.keywords):
        return None
    if "var_kw_names" in entry:
        return set(entry["var_kw_names"])
    target = _entries(load_kb()).get(entry.get("var_kw_from", ""))
    if target is not None:
        return {p["name"] for p in (_params_for(target, version) or []) if p["kind"] in ("pos_or_kw", "kw_only")}
    return None


def _bind(call: ast.Call, params: list[dict[str, Any]], entry: dict[str, Any], version: str) -> list[tuple[str, str]]:
    """Bind the call's arguments to one version's parameter list; return (category, message) problems."""
    q = entry["qualname"]
    star = any(isinstance(a, ast.Starred) for a in call.args)
    dstar = any(k.arg is None for k in call.keywords)
    problems: list[tuple[str, str]] = []
    positional = [p for p in params if p["kind"] in ("pos_only", "pos_or_kw")]
    by_name = {p["name"]: p for p in params}
    var_pos = any(p["kind"] == "var_pos" for p in params)
    var_kw = any(p["kind"] == "var_kw" for p in params)
    filled: set[str] = set()
    every = {p["name"]: p for p in entry["params"]}
    if not star:
        if len(call.args) > len(positional) and not var_pos:
            union = [p for p in entry["params"] if p["kind"] in ("pos_only", "pos_or_kw")]
            gone = [p for p in union[len(positional):len(call.args)] if p.get("removed_in") and _vkey(version) >= _vkey(p["removed_in"])]
            if gone and len(union) >= len(call.args):
                problems += [("param_version", f"{q}: tham số `{p['name']}` đã bị xóa từ Python {p['removed_in']}") for p in gone]
            else:
                problems.append(("signature", f"{q}: nhận tối đa {len(positional)} đối số vị trí, lời gọi truyền {len(call.args)}"))
        filled = {p["name"] for p in positional[:len(call.args)]}
    for kw in call.keywords:
        if kw.arg is None:
            continue
        p = by_name.get(kw.arg)
        known = every.get(kw.arg)
        if p is None or p["kind"] == "pos_only":
            if known and known.get("removed_in") and _vkey(version) >= _vkey(known["removed_in"]):
                problems.append(("param_version", f"{q}: tham số `{kw.arg}` đã bị xóa từ Python {known['removed_in']}"))
            elif known and known.get("added_in") and _vkey(version) < _vkey(known["added_in"]):
                problems.append(("param_version", f"{q}: tham số `{kw.arg}` chỉ có từ Python {known['added_in']}"))
            elif p is not None:
                problems.append(("signature", f"{q}: `{p['name']}` chỉ truyền được theo vị trí"))
            elif not var_kw:
                problems.append(("signature", f"{q}: không có đối số từ khóa `{kw.arg}`"))
            else:
                accepted = _var_kw_names(entry, version, call)
                if accepted is not None and kw.arg not in accepted and kw.arg not in (entry.get("removed_params") or {}):
                    problems.append(("signature", f"{q}: không có đối số từ khóa `{kw.arg}`"))
        elif kw.arg in filled:
            problems.append(("signature", f"{q}: `{kw.arg}` được truyền hai lần (vị trí và từ khóa)"))
        else:
            filled.add(kw.arg)
    typo = any(c == "signature" and "không có đối số từ khóa" in m for c, m in problems)
    if entry.get("requires_args") and not call.args and not dstar and not any(k.arg == "args" for k in call.keywords):
        problems.append(("signature", f"{q}: thiếu lệnh cần chạy (`args`)"))
    if not star and not dstar and not typo:
        missing = [p["name"] for p in params if p["required"] and p["name"] not in filled]
        if missing:
            problems.append(("signature", f"{q}: thiếu đối số bắt buộc {', '.join(f'`{m}`' for m in missing)}"))
    return problems


def _legacy_arity(call: ast.Call, entry: dict[str, Any]) -> list[tuple[str, str]]:
    problems: list[tuple[str, str]] = []
    if any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords):
        return problems
    positional = len(call.args)
    if positional > entry["max_args"] or positional + len(call.keywords) < entry["min_args"]:
        problems.append(("signature", f"{entry['qualname']}: số đối số không khớp chữ ký {entry['signature']}"))
    if entry.get("keywords") is not None:
        problems += [("signature", f"{entry['qualname']}: không có đối số từ khóa `{k.arg}`") for k in call.keywords if k.arg not in entry["keywords"]]
    return problems


def _version_problems(call: ast.Call, entry: dict[str, Any], version: str) -> list[tuple[str, str]]:
    q = entry["qualname"]
    if not available(entry, version):
        if entry.get("removed_in") and _vkey(version) >= _vkey(entry["removed_in"]):
            return [("unavailable_api", f"{q} đã bị xóa từ Python {entry['removed_in']}")]
        return [("unavailable_api", f"{q} chỉ có từ Python {entry['added_in']}")]
    problems: list[tuple[str, str]] = []
    params = _params_for(entry, version)
    if params is not None:
        problems += _bind(call, params, entry, version)
    elif "min_args" in entry:
        problems += _legacy_arity(call, entry)
        for name, since in (entry.get("added_params") or {}).items():
            if _vkey(version) < _vkey(since) and any(k.arg == name for k in call.keywords):
                problems.append(("param_version", f"{q}: tham số `{name}` chỉ có từ Python {since}"))
    for name, since in (entry.get("removed_params") or {}).items():
        if _vkey(version) >= _vkey(since) and any(k.arg == name for k in call.keywords):
            problems.append(("param_version", f"{q}: tham số `{name}` đã bị xóa từ Python {since}"))
    for rule in entry["rules"]:
        if rule["kind"] == "positional_deprecated":
            continue
        if rule.get("since") and _vkey(version) < _vkey(rule["since"]):
            continue
        if _check_rule(rule, call):
            problems.append(("value_rule", rule["message"]))
    return list(dict.fromkeys(problems))


def _version_warnings(call: ast.Call, entry: dict[str, Any], version: str) -> list[tuple[str, str]]:
    if not available(entry, version):
        return []
    q, out = entry["qualname"], []
    if entry.get("deprecated_in") and _vkey(version) >= _vkey(entry["deprecated_in"]):
        out.append(("deprecated", f"{q} bị deprecated từ Python {entry['deprecated_in']}"))
    positional = [p["name"] for p in (_params_for(entry, version) or []) if p["kind"] in ("pos_only", "pos_or_kw")]
    for name, since in (entry.get("deprecated_params") or {}).items():
        index = positional.index(name) if name in positional else None
        value = call.args[index] if index is not None and index < len(call.args) else next((k.value for k in call.keywords if k.arg == name), None)
        passes = value is not None and not (isinstance(value, ast.Constant) and value.value is None)
        if _vkey(version) >= _vkey(since) and passes:
            out.append(("deprecated", f"{q}: tham số `{name}` bị deprecated từ Python {since}"))
    for rule in entry["rules"]:
        if rule["kind"] == "positional_deprecated" and _vkey(version) >= _vkey(rule["since"]) and _check_rule(rule, call):
            out.append(("deprecated", rule["message"]))
    return out


def _group(per_version: dict[str, list[tuple[str, str]]], pythons: list[str]) -> list[tuple[str, str, list[str]]]:
    seen: dict[tuple[str, str], list[str]] = {}
    for v in pythons:
        for item in per_version.get(v, []):
            seen.setdefault(item, []).append(v)
    out = []
    for (category, message), versions in seen.items():
        if versions != pythons:
            message = f"{message} (Python {', '.join(versions)})"
        out.append((category, message, versions))
    return out


# --------------------------------------------------------------------------- resource / result checks

def _parents(tree: ast.AST) -> dict[ast.AST, ast.AST]:
    return {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}


def _scope(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> ast.AST:
    while node in parents:
        node = parents[node]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.Module)):
            return node
    return node


def _name_is_managed(name: str, scope: ast.AST) -> bool:
    for node in ast.walk(scope):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in CLEANUP_METHODS \
                and isinstance(node.func.value, ast.Name) and node.func.value.id == name:
            return True
        if isinstance(node, ast.withitem) and isinstance(node.context_expr, ast.Name) and node.context_expr.id == name:
            return True
        if isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)) and node.value is not None and any(
                isinstance(n, ast.Name) and n.id == name for n in ([node.value] + list(getattr(node.value, "elts", [])))):
            return True
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name) and node.value.id == name \
                and any(isinstance(t, (ast.Attribute, ast.Subscript)) for t in node.targets):
            return True
        if isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)) and \
                (getattr(node.func, "attr", None) or getattr(node.func, "id", None)) in {"closing", "enter_context", "callback", "append", "add"} \
                and any(isinstance(a, ast.Name) and a.id == name for a in node.args):
            return True
    return False


def _resource_warning(call: ast.Call, entry: dict[str, Any], parents: dict[ast.AST, ast.AST]) -> str | None:
    parent = parents.get(call)
    q = entry["qualname"]
    if isinstance(parent, ast.withitem) or isinstance(parent, (ast.Return, ast.Yield, ast.YieldFrom, ast.Await)):
        return None
    if isinstance(parent, (ast.Assign, ast.AnnAssign)):
        targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
        if len(targets) == 1 and isinstance(targets[0], ast.Name):
            if _name_is_managed(targets[0].id, _scope(parent, parents)):
                return None
            return f"{q}: `{targets[0].id}` không được đóng ({entry['cleanup']}()) và không dùng `with`"
        return None
    if isinstance(parent, ast.Expr):
        return f"{q}: tài nguyên được mở rồi bỏ đi, không đóng"
    if isinstance(parent, ast.Attribute):
        return f"{q}: gọi phương thức trực tiếp trên tài nguyên chưa đóng, nên dùng `with`"
    if isinstance(parent, (ast.Call, ast.keyword)):
        return f"{q}: tài nguyên truyền thẳng vào lời gọi khác sẽ không được đóng, nên dùng `with`"
    return None


# --------------------------------------------------------------------------- verifier

def verify_file(path: str, source: str, *, pythons: list[str] | None = None, kb: dict[str, Any] | None = None) -> dict[str, Any]:
    kb = kb or load_kb()
    versions = target_pythons(pythons, kb)
    tree = ast.parse(source)
    aliases, shadowed = _aliases(tree), _shadowed(tree)
    entries = _entries(kb)
    parents = _parents(tree)
    violations: list[dict[str, Any]] = []
    warns: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    misses: list[dict[str, Any]] = []
    checked = 0
    call_funcs: set[ast.AST] = set()

    def add(bucket: list, line: int, text: str, entry: dict[str, Any], category: str, message: str, affected: list[str]) -> None:
        record = {"path": path, "line": line, "call": text[:120], "kb_id": entry["id"], "message": message, "category": category,
                  "pythons": affected, "source_url": entry["source_url"], "status": "violation" if bucket is violations else "warning"}
        if all((r["line"], r["kb_id"], r["message"]) != (line, entry["id"], message) for r in bucket):
            bucket.append(record)

    for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
        call_funcs.add(call.func)
        name = _qualname(call.func, aliases, shadowed)
        entry = entries.get(name) if name else None
        text = ast.get_source_segment(source, call) or ""
        if not entry:
            if name and _is_stdlib(name) and not _is_exception_class(name):
                misses.append({"path": path, "line": call.lineno, "qualname": name})
            if not name:
                candidates = retrieve(ast.unparse(call.func), 3, kb)
                if candidates:
                    unresolved.append({"path": path, "line": call.lineno, "call": text[:120], "candidates": candidates, "status": "candidate_unselected"})
            continue
        checked += 1
        for category, message, affected in _group({v: _version_problems(call, entry, v) for v in versions}, versions):
            add(violations, call.lineno, text, entry, category, message, affected)
        for category, message, affected in _group({v: _version_warnings(call, entry, v) for v in versions}, versions):
            add(warns, call.lineno, text, entry, category, message, affected)
        live = [v for v in versions if available(entry, v)]
        if live and entry.get("cleanup"):
            message = _resource_warning(call, entry, parents)
            if message:
                add(warns, call.lineno, text, entry, "resource", message, live)
        if live and entry.get("return_used") and isinstance(parents.get(call), ast.Expr):
            add(warns, call.lineno, text, entry, "discarded_result", f"{entry['qualname']}: kết quả trả về bị bỏ qua", live)

    # Non-call references (isinstance(x, collections.Mapping), datetime.UTC) and imports.
    def unavailable(entry: dict[str, Any], line: int, text: str) -> None:
        per = {v: _version_problems(ast.Call(func=ast.Name(id="_"), args=[], keywords=[]), {**entry, "params": None,
               "signature_source": "manual", "min_args": 0, "max_args": 99, "keywords": None, "rules": []}, v) for v in versions}
        for category, message, affected in _group(per, versions):
            add(violations, line, text, entry, category, message, affected)
        dep = {v: [("deprecated", f"{entry['qualname']} bị deprecated từ Python {entry['deprecated_in']}")]
               for v in versions if entry.get("deprecated_in") and available(entry, v) and _vkey(v) >= _vkey(entry["deprecated_in"])}
        if entry.get("kind") == "module":
            for category, message, affected in _group(dep, versions):
                add(warns, line, text, entry, category, message, affected)

    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node not in call_funcs and isinstance(node.ctx, ast.Load) and not isinstance(parents.get(node), ast.Attribute):
            name = _qualname(node, aliases, shadowed)
            if name in entries:
                unavailable(entries[name], node.lineno, ast.get_source_segment(source, node) or name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                parts = a.name.split(".")
                for cut in range(len(parts), 0, -1):
                    entry = entries.get(".".join(parts[:cut]))
                    if entry:
                        unavailable(entry, node.lineno, f"import {a.name}")
                        break
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            parts = node.module.split(".")
            hit = next((entries[".".join(parts[:c])] for c in range(len(parts), 0, -1) if ".".join(parts[:c]) in entries), None)
            if hit and hit.get("kind") == "module":
                unavailable(hit, node.lineno, f"from {node.module} import ...")
            for a in node.names:
                entry = entries.get(f"{node.module}.{a.name}")
                if entry:
                    unavailable(entry, node.lineno, f"from {node.module} import {a.name}")
    violations.sort(key=lambda r: (r["line"], r["kb_id"]))
    warns.sort(key=lambda r: (r["line"], r["kb_id"]))
    return {"violations": violations, "warnings": warns, "checked_calls": checked, "unresolved": unresolved,
            "kb_misses": misses, "pythons": versions}


def verify_review_files(files: list[dict[str, str]], scope: list[str], pythons: list[str] | None = None) -> dict[str, Any]:
    kb = load_kb()
    versions = target_pythons(pythons, kb)
    out = {"kb": kb["name"], "kb_doc_version": kb["doc_version"], "entries": len(kb["entries"]),
           "verified_with": sorted(kb.get("verified_with", {}), key=_vkey), "pythons": versions,
           "violations": [], "warnings": [], "checked_calls": 0, "unresolved": [], "kb_misses": [],
           "note": "Kiểm tra API thư viện chuẩn Python theo từng phiên bản đích; lời gọi ngoài KB được liệt kê ở kb_misses."}
    for file in files:
        if file["path"] in scope:
            part = verify_file(file["path"], file["content"], pythons=versions, kb=kb)
            for key in ("violations", "warnings", "unresolved", "kb_misses"):
                out[key] += part[key]
            out["checked_calls"] += part["checked_calls"]
    total = out["checked_calls"] + len(out["kb_misses"])
    out["coverage"] = {"stdlib_calls": total, "in_kb": out["checked_calls"],
                       "ratio": round(out["checked_calls"] / total, 4) if total else None}
    return out
