#!/usr/bin/env python3
"""Log nghiệm thu đầu-cuối qua giao diện HTTP của CodeTrust (TC3).

Chạy luồng reviewer thật trên một PR thật của BKplusSoft:
  nhập PR từ GitHub -> phân tích -> xác nhận mệnh đề ->
  đề xuất kiểm tra -> phê duyệt -> chạy CrossHair -> ghi log.

Cần CODETRUST_GITHUB_TOKEN (hoặc GITHUB_TOKEN) có quyền đọc kho.
Không dùng AI ngoài; prompt_source=unavailable vì prompt gốc của PR
Codex không lưu trong snapshot.

Ghi: acceptance-log.json (máy đọc) và acceptance-log.md (người đọc).
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PORT = int(os.environ.get("CODETRUST_ACCEPT_PORT", "8017"))
BASE = f"http://127.0.0.1:{PORT}"
PR = os.environ.get("ACCEPT_PR", "11")
REPO = os.environ.get("ACCEPT_REPO", "BKplusSoftInc/api-python-codebase")
MODE = os.environ.get("ACCEPT_MODE", "github")  # github | sample
CRITERION = os.environ.get(
    "ACCEPT_CRITERION",
    "Role endpoints must enforce permission checks for superuser scope"
    if MODE == "github" else "clamp must bound the value to [0, hi]")
CONTRACT = ({"statement_id": "endpoints/roles_crud.py:8:5",
             "pre": "", "post": "isinstance(__return__, str)", "raises": []}
            if MODE == "github" else
            {"statement_id": None,  # chọn động: mệnh đề đầu trong hàm clamp
             "target_path": "clamp.py",
             "pre": "", "post": "__return__ <= hi", "raises": []})


def call(method, path, payload=None):
    t0 = time.time()
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        BASE + path, data=body, method=method,
        headers={"Content-Type": "application/json",
                 "Origin": BASE, "Host": f"127.0.0.1:{PORT}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            status, data = r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        status, data = e.code, json.loads(e.read())
    return {"method": method, "path": path, "http": status,
            "ms": round((time.time() - t0) * 1000, 1),
            "response": data}


def brief(resp):
    d = resp["response"]
    if resp["http"] >= 400:
        return {"error": d.get("error", "")[:300]}
    keep = {}
    for k in ("id", "review_id", "title", "kind", "status", "verdict",
              "snapshot_sha256", "crosshair", "n_statements", "contract"):
        if k in d:
            keep[k] = d[k]
    if "files" in d:
        keep["files"] = [f["path"] for f in d["files"]][:10]
    if "statements" in d:
        keep["statements"] = [
            {k: s.get(k) for k in ("id", "path", "line", "kind", "text")}
            for s in d["statements"]]
    if "checks" in d:
        keep["checks"] = [
            {k: c.get(k) for k in ("id", "kind", "status", "function")}
            for c in d["checks"]]
        results = []
        for c in d["checks"]:
            r = c.get("result")
            entry = {"id": c["id"],
                     "result": r.get("status") if isinstance(r, dict) else None}
            if isinstance(r, dict):
                for k in ("reason", "detail", "stderr", "error",
                          "counterexample", "timeout_s", "timeout"):
                    if k in r:
                        entry[k] = str(r[k])[:400]
            results.append(entry)
        keep["check_results"] = results
    if "error" in d:
        keep["error"] = str(d["error"])[:300]
    return keep


def main():
    token = (os.environ.get("CODETRUST_GITHUB_TOKEN")
             or os.environ.get("GITHUB_TOKEN", "")).strip()
    env = {**os.environ, "CODETRUST_GITHUB_TOKEN": token,
           "CODETRUST_PORT": str(PORT)}
    proc = subprocess.Popen(
        [sys.executable, "-u", "server.py"], cwd=ROOT / "codetrust",
        env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    log = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "repo": REPO, "pr": PR, "criterion": CRITERION,
           "note": "Luồng nghiệm thu thật qua API cục bộ; không dùng AI ngoài.",
           "steps": []}
    try:
        for _ in range(60):
            try:
                r = call("GET", "/api/health")
                if r["http"] == 200:
                    break
            except Exception:
                pass
            time.sleep(0.5)
        else:
            raise SystemExit("Server không lên sau 30s.")

        # 1. Nhập PR
        if MODE == "sample":
            s = call("GET", "/api/sample/repair")
        else:
            s = call("POST", "/api/snapshots/github-pr",
                     {"pr": PR, "repository": REPO})
        log["steps"].append({"step": "import_pr", **s, "response": brief(s)})
        if s["http"] not in (200, 201):
            raise SystemExit(f"Import lỗi: {s['response']}")
        snap_id = s["response"]["id"]
        snap = s["response"]
        ai_files = snap.get("changed_files") or [
            f["path"] for f in snap.get("files", [])]

        # 2. Phân tích
        s = call("POST", "/api/reviews/analyze", {
            "snapshot_id": snap_id,
            "prompt_source": "original" if MODE == "sample" else "unavailable",
            "prompt": snap.get("prompt", "") if MODE == "sample" else "",
            "acceptance_criteria": CRITERION,
            "allow_external_ai": False,
            "ai_generated_files": ai_files})
        log["steps"].append({"step": "analyze", **s, "response": brief(s)})
        if s["http"] != 201:
            raise SystemExit(f"Analyze lỗi: {s['response']}")
        review = s["response"]
        rid = review["id"]

        # 3. Xác nhận từng mệnh đề như reviewer
        for st in review.get("statements", []):
            s = call("POST", f"/api/reviews/{rid}/validation",
                     {"item_id": st["id"], "status": "confirmed",
                      "note": "acceptance-run"})
            log["steps"].append({
                "step": "validate_statement",
                "statement_id": st["id"], **s, "response": brief(s)})

        # 4. Reviewer viết hợp đồng rồi đề xuất kiểm tra
        stmt = CONTRACT.get("statement_id")
        if stmt is None:
            stmt = [st for st in review.get("statements", [])
                    if st["path"] == CONTRACT["target_path"]
                    and st["kind"] != "function"][0]["id"]
        s = call("POST", f"/api/reviews/{rid}/checks/contract", {
            "statement_id": stmt, "pre": CONTRACT["pre"],
            "post": CONTRACT["post"], "raises": CONTRACT["raises"]})
        log["steps"].append({"step": "add_contract", **s,
                             "response": brief(s)})

        s = call("POST", f"/api/reviews/{rid}/checks/propose", {})
        log["steps"].append({"step": "propose_checks", **s,
                             "response": brief(s)})
        checks = s["response"].get("checks", [])

        # 5. Phê duyệt + chạy
        approved = [c["id"] for c in checks
                    if c["status"] == "awaiting_reviewer_approval"]
        s = call("POST", f"/api/reviews/{rid}/checks/run",
                 {"approved_check_ids": approved})
        log["steps"].append({"step": "run_checks",
                             "approved": approved, **s,
                             "response": brief(s)})

        # 6. Đọc lại phiên cuối
        s = call("GET", f"/api/reviews/{rid}")
        log["steps"].append({"step": "final_state", **s,
                             "response": brief(s)})
        log["review_id"] = rid
        log["crosshair_final"] = s["response"].get("crosshair")
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()

    (HERE / "acceptance-log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=1))
    lines = ["# Log nghiệm thu đầu-cuối CodeTrust", "",
             f"- Thời điểm: {log['at']}",
             f"- Đối tượng: {'PR mẫu `/api/sample/repair` (`clamp.py`)' if MODE == 'sample' else f'PR #{PR} kho `{REPO}`'}, tiêu chí: “{CRITERION}”",
             "- Môi trường: server cục bộ `make run`, không AI ngoài.", "",
             "| Bước | HTTP | ms | Kết quả |", "|---|---:|---:|---|"]
    for s in log["steps"]:
        res = s["response"]
        if "error" in res:
            out = res["error"][:80]
        elif s["step"] == "import_pr":
            out = f"snapshot {res.get('id','')[:8]} ({len(res.get('files',[]))} tệp)"
        elif s["step"] == "analyze":
            out = f"review {res.get('id','')[:8]}, {len(res.get('statements',[]))} mệnh đề"
        elif s["step"] == "validate_statement":
            out = res.get("status", "ok")
        elif s["step"] == "add_contract":
            out = res.get("error") or f"contract cho `{res.get('contract',{}).get('function','?')}`"
        elif s["step"] == "propose_checks":
            out = f"{len(res.get('checks',[]))} kiểm tra"
        elif s["step"] == "run_checks":
            out = "; ".join(f"{c['id']}={c['result']}" for c in res.get("check_results", [])) or "ok"
        else:
            out = res.get("status") or json.dumps(res.get("crosshair", {}), ensure_ascii=False)[:80]
        lines.append(f"| {s['step']} `{s.get('statement_id','')}` "
                     f"| {s['http']} | {s['ms']} | {out} |")
    lines += ["", f"Kết quả CrossHair cuối: `{json.dumps(log.get('crosshair_final'), ensure_ascii=False)}`", ""]
    (HERE / "acceptance-log.md").write_text("\n".join(lines))
    print(json.dumps({s["step"]: s["http"] for s in log["steps"]},
                     ensure_ascii=False))
    print(f"crosshair: {json.dumps(log.get('crosshair_final'), ensure_ascii=False)}")


if __name__ == "__main__":
    main()
