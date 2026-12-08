"""Chạy 48 phiên review bằng panel agent (Ollama cục bộ) trên 12 PR của đợt pilot.

Mỗi phiên là một lượt gọi mô hình độc lập: mode A chỉ nhận tiêu chí và diff,
mode B nhận thêm bằng chứng heuristic của CodeTrust (câu hỏi review và trace).
Bốn bí danh R1..R4 mang bốn persona nhắc trong prompt để mô phỏng đa dạng
reviewer; kết quả được báo là panel agent, không phải reviewer người.

Chạy: python3 run_panel.py [--model qwen3.6:latest] [--limit N]
Ghi: sessions.jsonl (từng phiên) và score.json (tổng hợp theo oracle đã khóa).
"""

import argparse
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "bkpussoft-pilot-reports"
HERE = Path(__file__).resolve().parent
OLLAMA = "http://localhost:11434/api/chat"
TIMEOUT = 180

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
    data = json.dumps({
        "model": model, "stream": False, "format": "json",
        "options": {"temperature": 0.2, "num_ctx": 8192},
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(OLLAMA, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read())["message"]["content"]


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
    ap.add_argument("--model", default="qwen3.6:latest")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    oracle = json.loads(
        (BASE / "codetrust-ai-comparison/oracle-scores.json").read_text())["locked"]
    criteria = {p: s["criterion"] for p, s in json.loads(
        (BASE / "codetrust-pilot-study/assignments.json").read_text())["samples"].items()}
    rows = list(csv.DictReader(open(HERE / "assignments.csv")))
    if args.limit:
        rows = rows[:args.limit]

    out = open(HERE / "sessions.jsonl", "w")
    sessions = []
    for i, row in enumerate(rows, 1):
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
               "model": args.model,
               "oracle": (oracle.get(pr) or {}).get("status")}
        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        out.flush()
        sessions.append(rec)
        print(f"[{i}/{len(rows)}] {rec['session_id']} {pr} {row['mode']} "
              f"-> {parsed['verdict']} ({sec}s)", flush=True)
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
        "model": args.model, "sessions": len(sessions),
        "note": "Panel agent qua Ollama; không phải reviewer người. "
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
    }
    from collections import Counter
    summary["verdict_dist"] = dict(Counter(s["verdict"] for s in sessions))
    (HERE / "score.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
