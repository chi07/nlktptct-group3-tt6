"""RQ3, vế thứ hai: hợp đồng đã phát hiện lỗi có được chạy lại đúng như cũ trên bản sửa không?

Đi qua đúng luồng của CodeTrust (server.py) cho 10 PR lệch ngưỡng của PR100:
  phiên cha -> xác nhận mệnh đề return -> hợp đồng -> CrossHair (phản ví dụ)
  -> đề xuất sửa từ kiểm tra có phản ví dụ -> reviewer duyệt -> phiên con
  -> xác nhận lại mệnh đề -> gắn lại hợp đồng với goal cũ (server từ chối nếu hợp đồng khác)
  -> CrossHair trên phiên con.

Mỗi ca chạy hai bản sửa:
  - "correct": thay ngưỡng sai bằng ngưỡng của yêu cầu;
  - "wrong": dùng so sánh chặt với đúng ngưỡng (`>` thay cho `>=`), một bản sửa sai có chủ đích.
Nội dung bản sửa được tạo bằng quy tắc cố định, không gọi LLM: phép đo này kiểm tra cơ chế
tái kiểm trên phiên con, không đo khả năng sinh bản sửa.

Chạy từ thư mục gốc kho:
  PYTHONPATH=codetrust <python có crosshair-tool==0.0.113> Experiments/rq3_repair/run_repair_recheck.py
"""
import json
import re
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Code"))
import server  # noqa: E402
import verifier  # noqa: E402

PR100 = ROOT / "Experiments/pr100"
OUT = Path(__file__).with_name("results.json")
handler = server.Handler.__new__(server.Handler)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def contract_check(review_id):
    checks = server.propose_checks(review_id)["checks"]
    return next(c for c in checks if c["kind"] == "contract")


def confirm_return(review):
    statement = next(s for s in review["statements"] if s["kind"] == "return" and s.get("function", "apply") == "apply")
    handler.save_validation(review["id"], {"item_id": statement["id"], "status": "confirmed"})
    return statement


def run_case(case, minimum, path, content, variant):
    post = f"__return__ == (quantity >= {minimum})"
    parent = server.analyze({"prompt": case["prompt"], "files": [{"path": path, "content": content}],
                             "ai_generated_files": [path], "allow_external_ai": False})
    stmt = confirm_return(parent)
    server.add_contract(parent["id"], {"statement_id": stmt["id"], "pre": "", "post": post})
    check = contract_check(parent["id"])
    t0 = perf_counter()
    before = server.run_checks(parent["id"], [check["id"]])["checks"][0]["result"]
    t_before = perf_counter() - t0

    op = ">=" if variant == "correct" else ">"
    revised = f"def apply(quantity: int):\n    return quantity {op} {minimum}"
    # Đề xuất sửa phải xuất phát từ kiểm tra có phản ví dụ; nội dung bản sửa đến từ quy tắc cố định.
    with patch.object(server, "propose_repair", return_value={"revised_function": revised,
                                                               "explanation_vi": f"rule-based ({variant})"}):
        proposal = server.propose_repair_for(parent["id"], {"check_id": check["id"], "allow_external_ai": True})
    child = server.apply_repair(parent["id"], {"repair_id": proposal["id"], "approved": True,
                                               "expected_snapshot_sha256": parent["snapshot_sha256"]})
    # Phiên con nhận lại các nghĩa vụ kiểm chứng (goal) từ phiên cha, gồm hợp đồng đã phát hiện lỗi.
    goal = next(g for g in server.REVIEWS[child["id"]]["required_checks"] if g["kind"] == "contract")
    child_stmt = confirm_return(child)
    # Thử nới lỏng hợp đồng trên phiên con: server phải từ chối khi gắn với goal cũ.
    try:
        server.add_contract(child["id"], {"statement_id": child_stmt["id"], "goal_id": goal["id"], "pre": "", "post": "True"})
        loosen_refused = False
    except ValueError:
        loosen_refused = True
    server.add_contract(child["id"], {"statement_id": child_stmt["id"], "goal_id": goal["id"], "pre": "", "post": post})
    child_check = contract_check(child["id"])
    t0 = perf_counter()
    rechecked = server.run_checks(child["id"], [child_check["id"]])
    t_after = perf_counter() - t0
    after = rechecked["checks"][0]["result"]
    same_contract = child_check["contract"] == check["contract"]
    return {
        "id": case["id"], "variant": variant, "postcondition": post,
        "parent_review": parent["id"], "parent_snapshot": parent["snapshot_sha256"],
        "child_review": child["id"], "child_snapshot": child["snapshot_sha256"],
        "child_parent_link": server.REVIEWS[child["id"]].get("parent_review_id") == parent["id"],
        "same_contract": same_contract, "loosened_contract_refused": loosen_refused, "goal_id": goal["id"],
        "before": {"status": before["status"], "call": before.get("call"), "seconds": round(t_before, 3)},
        "after": {"status": after["status"], "call": after.get("call"), "seconds": round(t_after, 3)},
        "repair_verification": rechecked.get("repair_verification", {}).get("status"),
        "revised_function": revised,
    }


def main():
    if not verifier.crosshair_command():
        sys.exit("Cần crosshair-tool==0.0.113 trong môi trường Python đang chạy.")
    saved = json.loads((PR100 / "crosshair.json").read_text())
    buggy = [r for r in saved["rows"] if r["result"]["status"] == "counterexample"]
    manifest = {c["id"]: c for c in json.loads((PR100 / "manifest.json").read_text())}
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "clone"
        subprocess.run(["git", "clone", "--quiet", str(PR100 / "pr100.bundle"), str(repo)], check=True)
        for row in buggy:
            case = manifest[row["id"]]
            minimum = int(re.fullmatch(r"Return whether quantity is at least (\d+) for the \w+\.", case["prompt"])[1])
            path = f'{case["family"]}/service.py'
            content = git(repo, "show", f'{case["head"]}:{path}')
            for variant in ("correct", "wrong"):
                result = run_case(case, minimum, path, content, variant)
                rows.append(result)
                print(result["id"], variant, result["before"]["status"], "->", result["after"]["status"],
                      "| same contract:", result["same_contract"])
    summary = {variant: dict(Counter((r["before"]["status"], r["after"]["status"]) for r in rows if r["variant"] == variant))
               for variant in ("correct", "wrong")}
    summary = {k: {f"{a} -> {b}": n for (a, b), n in v.items()} for k, v in summary.items()}
    out = {
        "tool": "crosshair", "crosshair_version": "0.0.113", "python": sys.version.split()[0],
        "cases": len(buggy), "runs": len(rows),
        "all_same_contract": all(r["same_contract"] for r in rows),
        "all_child_linked": all(r["child_parent_link"] for r in rows),
        "all_loosening_refused": all(r["loosened_contract_refused"] for r in rows),
        "summary": summary,
        "median_recheck_seconds": statistics.median(r["after"]["seconds"] for r in rows),
        "rows": rows,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
