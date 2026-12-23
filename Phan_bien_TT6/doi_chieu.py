"""Đối chiếu chỉ đọc trên bản làm việc. Chạy từ gốc kho."""
import csv
import json
import sys
from collections import Counter
from datetime import datetime
from itertools import permutations
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "Experiments"))
from prepare_human_pilot import assignments
from score_human_pilot import score

folder = root / "Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/ket_qua"


def read(name):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


prs, plan, sessions, oracle, criteria = map(read, ["prs", "phan_cong", "sessions", "oracle", "criteria"])
by_id = {r["session_id"]: r for r in plan}
reviewers = sorted({r["reviewer_id"] for r in plan})


def differences(order):
    for expected in assignments(prs, order):
        sid = expected["session_id"]
        actual = by_id[sid]
        delta = {k: (str(v), actual[k]) for k, v in expected.items() if str(v) != actual[k]}
        if delta:
            yield sid, delta


options = [(len(list(differences(order))), order) for order in permutations(reviewers)]
count, best = min(options)
print("Số hoán vị, số phiên khác ít nhất, một thứ tự đạt mức đó", len(options), count, best)
for sid, delta in differences(best):
    print(sid, "kỳ vọng / CSV", sorted(delta), delta.get("pr_id"))
print("Số dòng, phiên, dòng khác giờ lịch", len(sessions), len(by_id),
      sum(r["started_at"] != by_id[r["session_id"]]["started_at"] for r in sessions))
print("Trạng thái phiên", Counter({sid: next(r["session_status"] for r in sessions if r["session_id"] == sid) for sid in by_id}.values()))
gaps = Counter()
for pr in prs:
    p = pr["pr_id"]
    times = sorted(datetime.fromisoformat(r["locked_at"]) for r in oracle if r["pr_id"] == p)
    gaps.update((b-a).total_seconds() for a, b in zip(times, times[1:]))
    rows = [r for r in sessions if r["pr_id"] == p and r["mode"] == "B" and r["criterion_id"] == "AC-LIMIT"]
    early = min(rows, key=lambda r: datetime.fromisoformat(r["started_at"]))
    primary = min(rows, key=lambda r: (int(r["order"]), r["reviewer_id"]))
    print(p, "theo giờ / đăng ký", [(r["session_id"], r["verifier_status"]) for r in (early, primary)])
print("Khoảng khóa trong PR (giây)", gaps)
try:
    score(plan, sessions, oracle, criteria)
except ValueError as exc:
    print("CSV gốc", exc)
for field in ("verdict", "decision_before_check", "decision_after_check"):
    pending = [r for r in sessions if r[field] == "pending"]
    print(field, "pending", len(pending))
    for row in pending:
        row[field] = "abstain"
print(json.dumps(score(plan, sessions, oracle, criteria), ensure_ascii=False, indent=2))
