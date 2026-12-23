"""Offline diagnostic of the unverified RV scenario. Never changes source CSVs."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from itertools import permutations
from pathlib import Path

from prepare_human_pilot import assignments
from score_human_pilot import score

DATA = (Path(__file__).resolve().parents[1] / "Industrial_Evaluation"
        / "codetrust-human-review" / "Codetrust_RQ3" / "ket_qua")


def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def schedule_distance(prs, schedule):
    """Compare every field emitted by the generator, keyed by session_id."""
    actual = {row["session_id"]: row for row in schedule}
    reviewers = sorted({row["reviewer_id"] for row in schedule})
    if len(actual) != len(schedule) or len(reviewers) not in (2, 4):
        raise ValueError("Duplicate session or unsupported reviewer count")
    distances = []
    for order in permutations(reviewers):
        expected = assignments(prs, order)
        if {r["session_id"] for r in expected} != set(actual):
            raise ValueError("Session IDs differ from the registered generator")
        distances.append(sum(
            any(str(value) != actual[row["session_id"]][key] for key, value in row.items())
            for row in expected
        ))
    return len(distances), min(distances)


def audit():
    prs, plan, sessions, oracle, criteria = [
        read_rows(name + ".csv") for name in ("prs", "phan_cong", "sessions", "oracle", "criteria")
    ]
    orders, distance = schedule_distance(prs, plan)
    raw_error = None
    try:
        score(plan, sessions, oracle, criteria)
    except ValueError as exc:
        raw_error = str(exc)
    # Only reviewer verdicts change. Oracle and verifier decisions stay untouched.
    normalized = [dict(row, verdict="abstain") if row["verdict"] == "pending" else row
                  for row in sessions]
    result = score(plan, normalized, oracle, criteria)
    starts = {row["session_id"]: row["started_at"] for row in plan}
    gaps = Counter()
    differing = []
    primary_status = Counter()
    for pr in prs:
        pid = pr["pr_id"]
        times = sorted(datetime.fromisoformat(r["locked_at"]) for r in oracle if r["pr_id"] == pid)
        gaps.update((b-a).total_seconds() for a, b in zip(times, times[1:]))
        # AC-LIMIT is the contracted criterion in this scenario only.
        rows = [r for r in sessions if r["pr_id"] == pid and r["mode"] == "B"
                and r["criterion_id"] == "AC-LIMIT"]
        primary = min(rows, key=lambda r: (int(r["order"]), r["reviewer_id"]))
        earliest = min(rows, key=lambda r: datetime.fromisoformat(r["started_at"]))
        primary_status[primary["verifier_status"]] += 1
        if primary["session_id"] != earliest["session_id"]:
            differing.append(pid)
    return {
        "scope": "unverified_scenario_only",
        "reviewer_orders": orders, "minimum_schedule_differences": distance,
        "sessions": len(starts), "rows": len(sessions),
        "start_mismatches": sum(r["started_at"] != starts[r["session_id"]] for r in sessions),
        "lock_gap_seconds": {str(g): n for g, n in sorted(gaps.items())},
        "raw_error": raw_error,
        "verdicts_mapped": sum(r["verdict"] == "pending" for r in sessions),
        "tool_errors": {field: sum(r[field] == "tool_error" for r in sessions)
                        for field in ("session_status", "location_status", "verifier_status")},
        "different_primary_prs": differing, "primary_status": primary_status,
        **{key: result[key] for key in ("rq3_distinct", "rq3_n", "rq3_minimum_sample_met")},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the archived scenario diagnostics")
    args = parser.parse_args()
    if not DATA.is_dir():
        parser.error("The original RV CSVs are kept locally and are required for this optional audit.")
    observed = audit()
    print(json.dumps(observed, indent=2))
    if args.check:
        expected = json.loads(Path(__file__).with_name("scenario_audit.json").read_text(encoding="utf-8"))
        if observed != expected:
            raise SystemExit("Scenario differs from archived diagnostics. Review inputs and protocol.")
