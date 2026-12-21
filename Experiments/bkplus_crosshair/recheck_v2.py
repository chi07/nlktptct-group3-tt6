"""Lượt kiểm chứng thứ hai trên mã PR Python BKplusSoft (bổ sung cho build_and_run.py).

1. Phân biệt "xác nhận trên mọi đường đi" với "hết thời gian": chạy lại 5 hợp đồng cũ với
   --report_all ở giới hạn 10 giây và 60 giây mỗi điều kiện.
2. Tái kiểm trên bản sửa: thay điều kiện phân quyền trong core.route để scope "superuser"
   chỉ dựa vào cờ superuser của tài khoản, rồi chạy lại ĐÚNG các hợp đồng P11/P12 cũ
   (và P08, P04 để kiểm tra hồi quy).
3. Khả năng phát sinh qua API: hợp đồng trên hàm name() của permissions_crud (P12) kiểm tra
   API công khai có thể tạo permission mang tên "superuser" hay không.

Oracle không được đọc ở đây. Chạy từ thư mục gốc kho:
  <python có crosshair-tool==0.0.113> Experiments/bkplus_crosshair/recheck_v2.py
"""
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_and_run as base  # noqa: E402

OUT = Path(__file__).with_name("results_v2.json")

ORIGINAL_GUARD = '''                if scope and not user["superuser"]:
                    grants = query(db, PERMISSIONS, user["id"]).fetchall()
                    if not any(grant["name"] == scope for grant in grants):
                        fail(403, "Permission denied")'''
FIXED_GUARD = '''                if scope == "superuser" and not user["superuser"]:
                    fail(403, "Permission denied")
                if scope and scope != "superuser" and not user["superuser"]:
                    grants = query(db, PERMISSIONS, user["id"]).fetchall()
                    if not any(grant["name"] == scope for grant in grants):
                        fail(403, "Permission denied")'''

REACH = '''
from typing import Dict
import endpoints.permissions_crud as perms
from fastapi import HTTPException

def p12_public_name_cannot_be_superuser(value: str) -> bool:
    """
    API công khai (POST/PATCH /v1/permissions) không thể lưu permission tên "superuser".
    post: __return__ == False
    """
    try:
        return perms.name({"name": value}) == "superuser"
    except HTTPException:
        return False
'''

CASES = base.CASES + [("P12-reach", "p12_public_name_cannot_be_superuser")]


def build(work: Path, fixed: bool):
    tree = {"core.py": base.files(2)["core.py"], "endpoints/__init__.py": ""}
    for n in (4, 8, 11, 12):
        tree.update({k: v for k, v in base.files(n).items() if k.startswith("endpoints/")})
    if fixed:
        assert ORIGINAL_GUARD in tree["core.py"], "không tìm thấy đoạn phân quyền gốc"
        tree["core.py"] = tree["core.py"].replace(ORIGINAL_GUARD, FIXED_GUARD)
    tree.update(base.STUBS)
    tree["harness.py"] = base.HARNESS + REACH
    for p, c in tree.items():
        (work / p).parent.mkdir(parents=True, exist_ok=True)
        (work / p).write_text(c)


def classify(returncode: int, out: str) -> str:
    if "false when calling" in out or re.search(r"error: .*when calling", out):
        return "counterexample"
    if "Confirmed over all paths" in out:
        return "confirmed_all_paths"
    if "Not confirmed" in out or "I was unable to confirm" in out or "Unable to" in out:
        return "unknown_within_limit"
    if returncode == 0 and not out:
        return "no_counterexample_reported"
    return "error"


def run(work: Path, fn: str, timeout: int):
    cx = Path(sys.executable).with_name("crosshair")
    t = time.time()
    r = subprocess.run([str(cx), "check", f"harness.{fn}", "--analysis_kind=PEP316", "--report_all",
                        f"--per_condition_timeout={timeout}", "--per_path_timeout=2"],
                       cwd=work, capture_output=True, text=True, timeout=timeout * 4 + 60,
                       env={"PYTHONPATH": str(work), "PATH": "/usr/bin:/bin"})
    out = (r.stdout + r.stderr).strip()
    return {"status": classify(r.returncode, out), "elapsed_seconds": round(time.time() - t, 3),
            "crosshair_output": out[:1500]}


def main():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for variant in ("head", "fixed_core_route"):
            work = Path(tmp) / variant
            build(work, fixed=variant == "fixed_core_route")
            for pr, fn in CASES:
                timeouts = (10, 60) if variant == "head" else (10,)
                for limit in timeouts:
                    result = run(work, fn, limit)
                    rows.append({"variant": variant, "pr": pr, "contract": fn, "per_condition_timeout": limit, **result})
                    print(variant, pr, fn, limit, result["status"], result["elapsed_seconds"],
                          result["crosshair_output"][:160].replace("\n", " | "))
    OUT.write_text(json.dumps({
        "tool": "crosshair", "crosshair_version": "0.0.113", "python": sys.version.split()[0],
        "core_source": "snapshot P02 (unchanged in P03..P16 diffs)",
        "fix": {"original": ORIGINAL_GUARD, "fixed": FIXED_GUARD},
        "rows": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
