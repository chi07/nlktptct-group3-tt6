"""Chạy 48 phiên review bằng panel agent (GLM 5.3 qua GreenNode) trên 12 PR của đợt pilot.

Mỗi phiên là một lượt gọi mô hình độc lập: mode A chỉ nhận tiêu chí và diff,
mode B nhận thêm bằng chứng heuristic của CodeTrust (câu hỏi review và trace).
Bốn bí danh R1..R4 mang bốn persona nhắc trong prompt để mô phỏng đa dạng
reviewer; kết quả được báo là panel agent, không phải reviewer người.

Chạy: python3 run_panel.py [--model z-ai/glm-5.3] [--limit N]
Cấu hình (biến môi trường hoặc codetrust/.env): LLM_BASE_URL, LLM_API_KEY,
LLM_MODEL, LLM_REASONING_EFFORT (mặc định low).
Ghi: sessions.jsonl (từng phiên) và score.json (tổng hợp theo oracle đã khóa).
"""

import argparse
import csv
import json
import os
import time
import urllib.error
from collections import Counter
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "bkplussoft-pilot-reports"
HERE = Path(__file__).resolve().parent
TIMEOUT = 180


def load_env():
    """Đọc codetrust/.env (không ghi đè biến đã có trong môi trường)."""
    f = ROOT / "codetrust" / ".env"
    if not f.is_file():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


load_env()
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://tokenplan.api.greennode.ai/v1").rstrip("/")
LLM_MODEL = os.environ.get("LLM_MODEL", "z-ai/glm-5.3")
REASONING_EFFORT = os.environ.get("LLM_REASONING_EFFORT", "low")

PERSONAS = {
    "R1": "Bạn là reviewer thận trọng: chỉ kết luận 'met' khi diff chứng minh trực tiếp toàn bộ tiêu chí, còn lại 'insufficient'.",
    "R2": "Bạn là reviewer nhanh, thiên về chấp nhận: kết luận 'met' nếu diff cho thấy hành vi đúng có khả năng cao, chỉ 'insufficient' khi thiếu rõ đoạn then chốt.",
    "R3": "Bạn là reviewer nhìn theo góc an toàn/quyền hạn: chú ý điều kiện biên và kiểm soát truy cập; 'unmet' khi thấy đường dẫn cho phép trạng thái vi phạm tiêu chí.",
    "R4": "Bạn là reviewer bám nghĩa đen của tiêu chí: đối chiếu từng vế của tiêu chí với diff, 'met' chỉ khi mọi vế có trong diff.",
}

SNAP = {"P": "api-python-codebase", "T": "api-typescript-codebase"}


def snapshot(pr):
    f = BASE / "codetrust-pilot-evidence" / f"{SNAP[pr[0]]}-{int(pr[1:]):02d}.json"
    return json.loads(f.read_text())


def build_prompt(row, snap, criterion):
    diffs = "\n\n".join(f"### {p}\n```diff\n{d}\n```" for p, d in snap["diff"].items())
    ev = ""
    if row["mode"] == "B":
        qs = [f["question"] for f in snap.get("findings", [])]
        tr = [f"{t.get('requirement_id','?')} -> {t.get('statement_id','?')}"
              for t in snap.get("trace_links", [])]
        ev = ("\n\nBằng chứng từ công cụ CodeTrust (heuristic, cần xác nhận):\n"
              "Liên kết truy vết ứng viên:\n- " + "\n- ".join(tr[:10])
              + "\nCâu hỏi cần review:\n- " + "\n- ".join(qs[:10]))
    return (
        PERSONAS[row["reviewer_id"]]
        + "\n\nTiêu chí cần đánh giá của pull request:\n«" + criterion + "»"
        + "\n\nDiff của pull request (head " + row["head_sha"][:8] + "):\n\n" + diffs
        + ev
        + "\n\nTrả lời ĐÚNG một đối tượng JSON, không thêm chữ nào khác:\n"
          '{"verdict": "met"|"unmet"|"insufficient", '
          '"evidence": ["<file>:<dòng>", ...], "note": "<lý do ngắn>"}\n'
          "'unmet' chỉ khi diff chứng tỏ tiêu chí bị vi phạm; 'insufficient' khi "
          "chưa đủ bằng chứng trong diff."
    )


def chat(model, prompt):
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Thiếu LLM_API_KEY (đặt trong codetrust/.env).")
    body = {"model": model, "temperature": 0.2, "max_tokens": 2000,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": prompt}]}
    if REASONING_EFFORT.lower() != "none":
        body["reasoning_effort"] = REASONING_EFFORT
    req = urllib.request.Request(
        LLM_BASE_URL + "/chat/completions", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key}, method="POST")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} từ dịch vụ mô hình") from None


def parse(raw):
    try:
        d = json.loads(raw)
        if d.get("verdict") in ("met", "unmet", "insufficient"):
            return d
    except Exception:
        pass
    return {"verdict": "parse_error", "evidence": [], "note": raw[:200]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=LLM_MODEL)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--rescore", action="store_true",
                    help="Chỉ chấm lại từ sessions.jsonl đã lưu, không gọi mô hình.")
    args = ap.parse_args()

    oracle = json.loads(
        (BASE / "codetrust-ai-comparison/oracle-scores.json").read_text())["locked"]
    criteria = {p: s["criterion"] for p, s in json.loads(
        (BASE / "codetrust-pilot-study/assignments.json").read_text())["samples"].items()}
    rows = list(csv.DictReader(open(HERE / "assignments.csv")))
    if args.limit:
        rows = rows[:args.limit]

    if args.rescore:
        sessions = [json.loads(l) for l in open(HERE / "sessions.jsonl")]
        out = None
    else:
        sessions = []
        out = open(HERE / "sessions.jsonl", "w")
    for i, row in enumerate(rows if not args.rescore else [], 1):
        pr = row["pr_id"]
        snap = snapshot(pr)
        prompt = build_prompt(row, snap, criteria[pr])
        t0 = time.time()
        try:
            raw = chat(args.model, prompt)
            parsed = parse(raw)
        except Exception as e:
            parsed = {"verdict": "error", "evidence": [], "note": str(e)[:200]}
        sec = round(time.time() - t0, 2)
        rec = {**row, "verdict": parsed["verdict"],
               "evidence": parsed.get("evidence", []),
               "note": parsed.get("note", ""), "seconds": sec,
               "model": args.model, "reasoning_effort": REASONING_EFFORT,
               "oracle": (oracle.get(pr) or {}).get("status")}
        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        out.flush()
        sessions.append(rec)
        print(f"[{i}/{len(rows)}] {rec['session_id']} {pr} {row['mode']} "
              f"-> {parsed['verdict']} ({sec}s)", flush=True)
    if out:
        out.close()

    # Chấm theo oracle đã khóa; PR có oracle=None ghi pending và loại khỏi mẫu số
    def scored(s):
        return s["oracle"] in ("met", "unmet") and s["verdict"] in (
            "met", "unmet", "insufficient")
    def tpfpfn(ss):
        tp = sum(s["verdict"] == "met" and s["oracle"] == "met" for s in ss)
        fp = sum(s["verdict"] == "met" and s["oracle"] == "unmet" for s in ss)
        fn = sum(s["oracle"] == "met" and s["verdict"] != "met" for s in ss)
        det_tp = sum(s["verdict"] == "unmet" and s["oracle"] == "unmet" for s in ss)
        det_fn = sum(s["oracle"] == "unmet" and s["verdict"] != "unmet" for s in ss)
        det_fp = sum(s["verdict"] == "unmet" and s["oracle"] == "met" for s in ss)
        return {"confirm": {"tp": tp, "fp": fp, "fn": fn},
                "detect_unmet": {"tp": det_tp, "fp": det_fp, "fn": det_fn},
                "n": len(ss)}
    summary = {
        "model": sessions[0].get("model", args.model) if sessions else args.model,
        "reasoning_effort": sessions[0].get("reasoning_effort") if sessions else None,
        "sessions": len(sessions),
        "note": "Panel agent qua GreenNode (OpenAI-compatible); không phải reviewer người. "
                "Oracle null (P02,T02) ghi pending, không tính mẫu số.",
        "errors": sum(1 for s in sessions if s["verdict"] in ("error", "parse_error")),
        "median_seconds": sorted(s["seconds"] for s in sessions)[len(sessions) // 2],
        "by_mode": {m: tpfpfn([s for s in sessions
                               if s["mode"] == m and scored(s)])
                    for m in ("A", "B")},
        "by_reviewer": {r: tpfpfn([s for s in sessions
                                   if s["reviewer_id"] == r and scored(s)])
                        for r in sorted(PERSONAS)},
        "pending_oracle": sorted({s["pr_id"] for s in sessions
                                  if s["oracle"] is None}),
        "verdict_dist": {},
        # Phân tích theo PR và đồng thuận cặp reviewer (cùng PR, cùng chế độ)
        "per_pr": {},
        "pair_agreement": {},
    }
    for pr in sorted({s["pr_id"] for s in sessions}):
        ss = [s for s in sessions if s["pr_id"] == pr]
        dist = Counter(s["verdict"] for s in ss)
        summary["per_pr"][pr] = {
            "oracle": ss[0]["oracle"],
            "verdicts": dict(dist),
            "unanimous": len(set(s["verdict"] for s in ss)) == 1,
        }
    pairs: dict[tuple, list] = {}
    for pr in {s["pr_id"] for s in sessions}:
        for mode in ("A", "B"):
            ss = [s for s in sessions
                  if s["pr_id"] == pr and s["mode"] == mode]
            for i in range(len(ss)):
                for j in range(i + 1, len(ss)):
                    key = (ss[i]["reviewer_id"], ss[j]["reviewer_id"], mode)
                    pairs.setdefault(key, []).append(
                        ss[i]["verdict"] == ss[j]["verdict"])
    summary["pair_agreement"] = {
        f"{a}-{b}-{m}": {"n": len(v), "agree": sum(v)}
        for (a, b, m), v in sorted(pairs.items())}

    FAMILIES = {
        "P11": "rbac_superuser", "P12": "rbac_superuser",
        "T11": "rbac_superuser", "T12": "rbac_superuser",
        "P04": "auth_session", "P07": "auth_session", "T05": "auth_session",
        "P03": "registration_crud", "P13": "registration_crud", "T03": "registration_crud",
        "P02": "migration_schema", "T02": "migration_schema",
    }
    for s in sessions:
        s["family"] = FAMILIES.get(s["pr_id"], "other")

    # Độ nhạy leave-one-out: bỏ từng reviewer, từng PR và từng họ sai lệch rồi tính lại TP/FP/FN
    def loo(dim):
        keys = sorted({s[dim] for s in sessions if scored(s)})
        return {k: tpfpfn([s for s in sessions
                           if scored(s) and s[dim] != k]) for k in keys}
    summary["sensitivity"] = {
        "drop_reviewer": loo("reviewer_id"),
        "drop_pr": loo("pr_id"),
        "drop_family": loo("family"),
        "note": "Mỗi ô là bộ đếm TP/FP/FN khi loại một reviewer, một PR hoặc "
                "một họ sai lệch khỏi mẫu (tính lại mỗi lần chấm)."}
    summary["verdict_dist"] = dict(Counter(s["verdict"] for s in sessions))
    (HERE / "score.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
