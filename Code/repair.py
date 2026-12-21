"""Pure helpers for VLP review/repair: no imports or execution of submitted code."""
from __future__ import annotations

import ast
import copy
import difflib
import hashlib
import json
from typing import Any

PROMPT_VERSION = "codetrust-repair-2"


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def requirements_hash(review: dict) -> str:
    return digest({k: review.get(k) for k in ("prompt", "prompt_source", "acceptance_criteria")})


def fingerprint(review: dict) -> str:
    # Proposal status/child links deliberately excluded: reserving apply must not invalidate itself.
    return digest({k: review.get(k) for k in (
        "files", "prompt", "prompt_source", "acceptance_criteria", "ai_generated_files",
        "validation_history", "contracts", "derived_checks", "vlp", "required_checks",
    )})


def function_node(source: str, name: str) -> ast.FunctionDef:
    found = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    if not name.isidentifier() or len(found) != 1:
        raise ValueError("Chỉ sửa một hàm đồng bộ cấp module có tên duy nhất; chưa hỗ trợ phương thức/async.")
    return found[0]


def span(node: ast.FunctionDef) -> tuple[int, int]:
    return min([node.lineno, *(d.lineno for d in node.decorator_list)]), node.end_lineno


def function_source(source: str, node: ast.FunctionDef) -> str:
    start, end = span(node)
    return "".join(source.splitlines(keepends=True)[start - 1:end]).rstrip("\r\n")


def header(node: ast.FunctionDef) -> str:
    return ast.dump(ast.FunctionDef(name=node.name, args=node.args, body=[],
        decorator_list=node.decorator_list, returns=node.returns,
        type_comment=node.type_comment), include_attributes=False) + ast.dump(
            ast.Module(body=getattr(node, "type_params", []), type_ignores=[]), include_attributes=False)


def candidate(files: list[dict], path: str, function: str, revised: str,
              max_file: int, max_total: int) -> dict:
    source = next((f["content"] for f in files if f["path"] == path), None)
    if source is None:
        raise ValueError("Không tìm thấy tệp cần sửa.")
    old_node = function_node(source, function)
    if not isinstance(revised, str) or len(revised) > max_file:
        raise ValueError("Bản sửa vượt giới hạn kích thước.")
    revised = revised.strip() + "\n"
    try:
        tree = ast.parse(revised)
    except (SyntaxError, ValueError, RecursionError) as exc:
        raise ValueError("Bản sửa không phải mã Python hợp lệ.") from exc
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        raise ValueError("Bản sửa phải chứa đúng một hàm đồng bộ cấp module.")
    new_node = tree.body[0]
    if header(old_node) != header(new_node):
        raise ValueError("Bản sửa phải giữ nguyên tên, chữ ký, annotations và decorator.")
    start, end = span(old_node)
    lines = source.splitlines(keepends=True)
    updated = "".join(lines[:start - 1]) + revised + "".join(lines[end:])
    if updated.rstrip() == source.rstrip():
        raise ValueError("Bản sửa không thay đổi mã nguồn.")
    if len(updated) > max_file or sum(len(f["content"]) for f in files if f["path"] != path) + len(updated) > max_total:
        raise ValueError("Snapshot sau sửa vượt giới hạn kích thước.")
    ast.parse(updated)
    patched = copy.deepcopy(files)
    next(f for f in patched if f["path"] == path)["content"] = updated
    # Line-based preview remains readable when the original last line has no newline.
    diff = "\n".join(difflib.unified_diff(source.splitlines(), updated.splitlines(),
        fromfile=f"a/{path}", tofile=f"b/{path}", lineterm="")) + "\n"
    return {"original": function_source(source, old_node), "revised": revised.rstrip(),
            "candidate_files": patched, "candidate_sha256": digest(patched), "diff": diff}


def assertion_key(node: ast.Assert) -> str:
    return ast.dump(node.test, include_attributes=False)


def assertion_context(fn: ast.FunctionDef, target: ast.Assert) -> str:
    """Conservative guard against moving an assert behind early returns/conditions.

    Same predicate is insufficient: `if False: assert p` would otherwise look preserved.
    Changed executable prefixes/containers require a reviewer-formalized contract.
    """
    def walk(node: ast.AST, context: list) -> list | None:
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                prefix = []
                for child in value:
                    if isinstance(child, ast.AST):
                        here = context + [(type(node).__name__, field, tuple(prefix))]
                        if child is target:
                            return here
                        found = walk(child, here + ([ast.dump(child, include_attributes=False)] if isinstance(child, (ast.If, ast.Try, ast.For, ast.While, ast.With)) else []))
                        if found is not None:
                            return found
                        prefix.append(ast.dump(child, include_attributes=False))
            elif isinstance(value, ast.AST):
                found = walk(value, context)
                if found is not None:
                    return found
        return None
    return digest(walk(fn, []))


def goals(review: dict, path: str, function: str) -> list[dict]:
    """Retain obligations, including ones a bad patch might delete. Never retain approvals."""
    result = copy.deepcopy(review.get("required_checks", []))
    checks = review.get("derived_checks", [])
    source = next(f["content"] for f in review["files"] if f["path"] == path)
    node = function_node(source, function)
    assertions = {n.lineno: n for n in ast.walk(node) if isinstance(n, ast.Assert)}
    for s in review["statements"]:
        if s["path"] != path or s.get("class_context") or s.get("function_context") != function:
            continue
        if s["kind"] != "assertion" or s["validation"]["status"] not in {"confirmed", "edited"}:
            continue
        old = next((c for c in checks if c.get("source_statement") == s["id"] and c["kind"] == "existing_assertion"), {})
        result.append({"kind": "existing_assertion", "path": path, "function": function,
            "property": s.get("revised_text", s["text"]), "predicate": assertion_key(assertions[s["line"]]),
            "context": assertion_context(node, assertions[s["line"]]),
            "edited": s["validation"]["status"] == "edited", "origin_review_id": review["id"],
            "origin_check_id": old.get("id"), "previous_result": old.get("result"), "contract": None})
    for c in review.get("contracts", []):
        s = next((s for s in review["statements"] if s["id"] == c["source_statement"]), None)
        if c["path"] == path and c["function"] == function and s and s["validation"]["status"] == "confirmed":
            old = next((x for x in checks if x["id"] == c["id"]), {})
            result.append({"kind": "contract", "path": path, "function": function, "property": c["property"],
                "contract": c["contract"], "origin_review_id": review["id"], "origin_check_id": c["id"],
                "previous_result": old.get("result")})
    unique = {}
    for goal in result:
        key = digest({k: goal.get(k) for k in ("kind", "path", "function", "predicate", "contract", "edited", "property", "context")})
        goal.update({"id": f"goal-{key[:16]}", "status": "awaiting_revalidation"})
        goal.pop("statement_id", None)
        goal.pop("current_check_id", None)
        unique[key] = goal
    return list(unique.values())


def refresh_goals(review: dict) -> None:
    """Map by structure, not stale line/statement IDs; only compare identical properties."""
    checks = review.get("derived_checks", [])
    for goal in review.get("required_checks", []):
        goal.pop("current_check_id", None)
        goal.pop("statement_id", None)
        source = next((f["content"] for f in review["files"] if f["path"] == goal["path"]), "")
        try:
            fn = function_node(source, goal["function"])
        except ValueError:
            goal["status"] = "needs_formalization"
            continue
        if goal.get("formalized_contract"):
            matches = [c for c in checks if c.get("goal_id") == goal["id"] and c.get("contract") == goal["formalized_contract"]]
            goal["status"] = "awaiting_revalidation"
        elif goal["kind"] == "contract":
            matches = [c for c in checks if c["kind"] == "contract" and c["path"] == goal["path"]
                       and c["function"] == goal["function"] and c.get("contract") == goal["contract"]]
            goal["status"] = "awaiting_revalidation"
        else:
            nodes = [n for n in ast.walk(fn) if isinstance(n, ast.Assert) and assertion_key(n) == goal["predicate"]
                     and assertion_context(fn, n) == goal.get("context")]
            statements = [s for s in review["statements"] if s["path"] == goal["path"] and s["kind"] == "assertion"
                          and s.get("function_context") == goal["function"] and not s.get("class_context")
                          and any(n.lineno == s["line"] for n in nodes)]
            goal["status"] = "needs_formalization"
            matches = []
            if len(statements) == 1 and not goal.get("edited"):
                s = statements[0]
                goal["statement_id"] = s["id"]
                goal["status"] = "awaiting_revalidation"
                if s["validation"]["status"] == "confirmed":
                    matches = [c for c in checks if c["kind"] == "existing_assertion" and c["source_statement"] == s["id"]]
        if len(matches) == 1:
            check = matches[0]
            goal["current_check_id"] = check["id"]
            goal["status"] = check.get("result", {}).get("status", "awaiting_approval")
    required = review.get("required_checks", [])
    good = {"confirmed_all_paths", "no_counterexample_found"}
    review["repair_verification"] = {"total": len(required), "checked": sum(g["status"] in good for g in required),
        "status": "checked_within_bounds" if required and all(g["status"] in good for g in required) else "review_required",
        "reformulated": sum(bool(g.get("reformulated")) for g in required),
        "note": "Chỉ tổng hợp các mục tiêu được giữ từ phiên trước; không chứng minh toàn bộ mã đúng."}
