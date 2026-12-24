"""Kiểm tra và chấm các tệp ket_qua_*.json đặt trong Industrial_Evaluation/Pilot/human-review/ketqua/ (bản gốc, không sửa).

Run: .venv/bin/python Industrial_Evaluation/Pilot/human-review/collect.py
Ghi received/checks.json (cờ bất thường theo phiên) và received/result.json (bộ chấm đã khóa).
Mốc giờ lấy từ sự kiện trình duyệt, không từ số người tham gia tự khai.
"""
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__import__("os").environ.get("HUMAN_REVIEW_OUT", Path(__file__).resolve().parent))
sys.path[:0] = [str(ROOT / "Experiments/pilot_pr100"), str(ROOT / "Experiments")]
import pilot  # noqa: E402
from score_human_pilot import score  # noqa: E402

MIN_SECONDS = 10
AWAY_FLAG_SECONDS = 20
UNIFORM_SPREAD_SECONDS = 2


def sha256_text(text):
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chain_ok(events):
    previous = "0" * 64
    for event in events:
        body = {k: v for k, v in event.items() if k != "hash"}
        if body.get("prev") != previous or sha256_text(json.dumps(body, ensure_ascii=False, separators=(",", ":"))) != event["hash"]:
            return False
        previous = event["hash"]
    return True


def when(event):
    return datetime.fromisoformat(event["at"].replace("Z", "+00:00"))


def sessions_from(events):
    result, current = {}, None
    for event in events:
        sid = event.get("session_id")
        if event["event"] == "start":
            current = result.setdefault(sid, {"start": when(event), "away": 0.0, "reloads": 0, "starts": 0})
            current["starts"] += 1
            current["away_since"] = None
        elif event["event"] == "page_load" and current and "end" not in current:
            current["reloads"] += 1
        elif current and sid in result and "end" not in result[sid]:
            s = result[sid]
            if event["event"] in ("hidden", "blur") and s.get("away_since") is None:
                s["away_since"] = when(event)
            elif event["event"] in ("visible", "focus") and s.get("away_since") is not None:
                s["away"] += (when(event) - s["away_since"]).total_seconds()
                s["away_since"] = None
            elif event["event"] == "locate":
                s["locate"], s["evidence"] = when(event), event["value"]
            elif event["event"] == "verdict":
                s["verdict"] = event["value"]
            elif event["event"] == "end":
                s["end"] = when(event)
    return result


def main():
    coordinator = HERE / "coordinator" / "kit" / "coordinator"
    kit_id = (HERE / "coordinator" / "kit_id.txt").read_text().strip()
    lock = json.loads((coordinator / "LOCK.json").read_text())
    for name in pilot.LOCKED:
        if pilot.sha256(coordinator / name) != lock[name]:
            raise SystemExit(f"{name} đã thay đổi sau khi khóa.")
    schedule = pilot.read_csv(coordinator / "schedule.csv")
    checks, observed = {}, {}
    for path in sorted((HERE / "ketqua").glob("ket_qua_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        alias = data["kit"]["alias"]
        file_flags = []
        if data["kit"]["kit_id"] != kit_id:
            file_flags.append("kit_id_mismatch")
        if not chain_ok(data["events"]):
            file_flags.append("hash_chain_broken")
        parsed = sessions_from(data["events"])
        starts = sorted(s["start"] for s in parsed.values())
        gaps = [(b - a).total_seconds() for a, b in zip(starts, starts[1:])]
        if len(gaps) >= 4 and statistics.pstdev(gaps) < UNIFORM_SPREAD_SECONDS:
            file_flags.append("uniform_session_gaps")
        checks[alias] = {"file": path.name, "flags": file_flags, "sessions": {}}
        for sid, s in parsed.items():
            flags = []
            total = (s["end"] - s["start"]).total_seconds() if "end" in s else None
            if total is None:
                flags.append("not_finished")
            elif total < MIN_SECONDS:
                flags.append("too_fast")
            if s["away"] > AWAY_FLAG_SECONDS:
                flags.append("left_page")
            if s["reloads"] or s["starts"] > 1:
                flags.append("reloaded")
            answer = data["answers"].get(sid, {})
            if answer and (answer.get("verdict") != s.get("verdict") or answer.get("evidence") != s.get("evidence")):
                flags.append("answer_differs_from_events")
            locate = (s["locate"] - s["start"]).total_seconds() if "locate" in s else None
            checks[alias]["sessions"][sid] = {"total_seconds": total, "locate_seconds": locate, "away_seconds": round(s["away"], 1), "flags": flags}
            observed[sid] = (s, locate, total, file_flags + flags)
    rows = []
    for plan in schedule:
        base = {k: plan[k] for k in ("session_id", "pr_id", "head_sha", "reviewer_id", "mode", "order")}
        base.update(criterion_id="c1", decision_before_check="", decision_after_check="", verifier_status="")
        if plan["session_id"] not in observed or observed[plan["session_id"]][2] is None:
            rows.append({**base, "session_status": "absent", "locate_seconds": "", "evidence_path": "", "evidence_line": "", "verdict": ""})
            continue
        s, locate, total, flags = observed[plan["session_id"]]
        path, _, line = (s.get("evidence") or "").partition(":")
        timed_out = total > pilot.CAP
        rows.append({**base, "session_status": "timeout" if timed_out else "complete",
                     "locate_seconds": "" if timed_out or not line else f"{locate:.3f}",
                     "evidence_path": path if line else "", "evidence_line": line, "verdict": s.get("verdict", "abstain")})
    received = HERE / "received"
    pilot.write_csv(received / "sessions.csv", rows, pilot.SESSION_FIELDS)
    result = score(schedule, rows, pilot.read_csv(coordinator / "oracle.csv"), pilot.read_csv(coordinator / "criteria.csv"))
    result["flagged_sessions"] = sorted(sid for sid, v in observed.items() if v[3])
    (received / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2, default=str) + "\n")
    (received / "result.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"files": {a: c["flags"] for a, c in checks.items()}, "flagged_sessions": result["flagged_sessions"],
                      "session_status": result["session_status"], "criterion_counts": result["criterion_counts"],
                      "rq1_reduction": result["rq1_reduction"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
