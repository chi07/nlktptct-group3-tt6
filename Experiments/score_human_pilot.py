"""Offline scoring after the human pilot closes. Never imports the model pipeline."""
import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from statistics import median


def require(condition, message):
    if not condition:
        raise ValueError(message)


def index(rows, fields):
    result = {}
    for row in rows:
        key = tuple(row[f].strip() for f in fields)
        require(all(key) and key not in result, f"Missing or duplicate key: {key}")
        result[key] = row
    return result


def ratio(a, b):
    return a / b if b else None


def reductions(samples, reviewers):
    values = {}
    for reviewer in reviewers:
        a, b = (samples[reviewer, mode] for mode in "AB")
        if a and b and median(a) > 0:
            values[reviewer] = 1 - median(b) / median(a)
    return {"by_reviewer": values, "median": median(values.values()) if values else None}


def score(schedule, sessions, oracle, criteria):
    plan = index(schedule, ["session_id"])
    observed = index(sessions, ["session_id", "criterion_id"])
    keys = ["pr_id", "head_sha", "criterion_id"]
    truth = index(oracle, keys)
    catalog = index(criteria, keys)
    require(set(catalog) == set(truth), "Criterion manifest and oracle differ")
    for key, c in catalog.items():
        require(c["requirement_source"].strip() and c["assignment_group"].strip(),
                f"Missing source or error family for {key}")
    reviewers = sorted({r["reviewer_id"] for r in schedule})
    prs = {(r["pr_id"], r["head_sha"]) for r in schedule}
    require(len(reviewers) in (2, 4) and len(prs) == len({p for p, _ in prs}) == 12,
            "Expected 2 or 4 reviewers and 12 distinct PRs at fixed SHAs")
    n = len(reviewers)
    require({k[:2] for k in truth} == prs, "Oracle and schedule PR/SHA sets differ")
    require(Counter((r["reviewer_id"], r["mode"]) for r in schedule)
            == Counter({(r, m): 6 for r in reviewers for m in "AB"}), "Unbalanced reviewers")
    require(len({(r["reviewer_id"], r["pr_id"]) for r in schedule}) == 12 * n,
            "Repeated reviewer on a PR")
    require(len({(r["reviewer_id"], int(r["order"])) for r in schedule
                 if 1 <= int(r["order"]) <= 12}) == 12 * n, "Invalid session order")
    require(Counter((r["pr_id"], r["mode"]) for r in schedule)
            == Counter({(p, m): n // 2 for p, _ in prs for m in "AB"}), "Unbalanced PRs")
    for ref in plan.values():
        require(all(ref["base_sha"] == c["base_sha"] for k, c in catalog.items()
                    if k[0] == ref["pr_id"]), "Wrong base SHA")
    expected = {(sid, c) for (sid,), r in plan.items() for p, h, c in truth
                if (p, h) == (r["pr_id"], r["head_sha"])}
    require(set(observed) == expected, "Missing or unexpected rows. Record absences explicitly.")
    lines = {}
    for key, t in truth.items():
        require(re.fullmatch("[0-9a-f]{40}", key[1]) and t["locked_at"].strip()
                and t["adjudicated_label"] in {"met", "unmet", "pending"}, f"Invalid oracle {key}")
        if t["adjudicated_label"] != "pending":
            lines[key] = {int(n) for n in t["evidence_lines"].split(",")}
            require(min(lines[key]) > 0 and t["evidence_path"].strip(), f"Missing evidence {key}")

    # Lock selection using assignments only. Never replace a missing B pair with a later one.
    primary = {p: min((int(r["order"]), r["reviewer_id"]) for r in schedule
                      if r["pr_id"] == p and r["mode"] == "B") for p, _ in prs}
    counts = {m: Counter() for m in "AB"}
    times, penalized = defaultdict(list), defaultdict(list)
    status, decisions, first = {}, [], []
    verifier_counts, missing = Counter(), Counter()
    by_pr, by_family = defaultdict(list), defaultdict(list)
    for (sid, _), row in observed.items():
        ref = plan[sid,]
        require(all(row[f] == ref[f] for f in ("pr_id", "head_sha", "reviewer_id", "mode"))
                and int(row["order"]) == int(ref["order"]), f"Assignment mismatch {sid}")
        key = tuple(row[f] for f in keys)
        t = truth[key]
        label = t["adjudicated_label"]
        mode, reviewer = row["mode"], row["reviewer_id"]
        s = row["session_status"]
        require(s in {"complete", "timeout", "tool_error", "absent"}
                and status.setdefault(sid, s) == s, f"Inconsistent status {sid}")
        if s == "absent" or label == "pending":
            continue
        n = counts[mode]
        n["started"] += 1
        if s == "tool_error":
            if mode == "B":
                verifier_counts[row["verifier_status"] or "tool_error"] += 1
            n["tool_errors"] += 1
            penalized[reviewer, mode].append(900)
            continue
        n["eligible"] += 1
        verdict = row["verdict"] if s == "complete" else "abstain"
        require(verdict in {"met", "unmet", "abstain"}, f"Invalid verdict {sid}")
        require(s != "complete" or (not row["evidence_path"] and not row["evidence_line"])
                or (row["evidence_path"].strip() and int(row["evidence_line"]) > 0),
                f"Incomplete location {sid}")
        correct = (s == "complete" and row["evidence_path"] == t["evidence_path"]
                   and row["evidence_line"].isdigit() and int(row["evidence_line"]) in lines[key])
        seconds = 900
        if correct:
            seconds = float(row["locate_seconds"])
            require(math.isfinite(seconds) and 0 <= seconds <= 900, f"Invalid time {sid}")
            times[reviewer, mode].append(seconds)
            n["located"] += 1
        penalized[reviewer, mode].append(seconds)
        n["abstain"] += verdict == "abstain"
        if label == "unmet":
            n["tp" if verdict == "unmet" else "fn"] += 1
            by_pr[key[0], mode].append(verdict == "unmet")
            by_family[catalog[key]["assignment_group"], mode].append(verdict == "unmet")
        elif verdict == "unmet":
            n["fp"] += 1
        before, after = row["decision_before_check"], row["decision_after_check"]
        if mode == "A":
            require(not before and not after, f"Verifier decision in A {sid}")
            continue
        check = row["verifier_status"] or "not_run"
        verifier_counts[check] += 1
        allowed = {"met", "unmet", "abstain", ""}
        require(before in allowed and after in allowed, f"Unknown decision {sid}")
        if s != "complete" or check not in {"counterexample", "confirmed_all_paths",
                                            "no_counterexample_found"}:
            continue
        if before not in {"met", "unmet"} or after not in {"met", "unmet"}:
            missing["incomplete_pairs"] += 1
            continue
        require(verdict == after, f"Final decision differs from verdict {sid}")
        change = "unchanged" if before == after else ("corrected" if after == label else "worsened")
        decisions.append(change)
        if (int(row["order"]), reviewer) == primary[key[0]]:
            first.append(change)

    modes = {}
    for m, n in counts.items():
        modes[m] = {k: n[k] for k in ("started", "eligible", "tool_errors", "located",
                                      "tp", "fp", "fn", "abstain")}
        modes[m].update(location_accuracy=ratio(n["located"], n["eligible"]),
                        accuracy_with_errors=ratio(n["located"], n["started"]),
                        precision=ratio(n["tp"], n["tp"] + n["fp"]),
                        recall=ratio(n["tp"], n["tp"] + n["fn"]))
    paired = [p for p, _ in sorted(prs) if by_pr[p, "A"] and by_pr[p, "B"]]
    differences = [sum(by_pr[p, "B"])/len(by_pr[p, "B"]) -
                   sum(by_pr[p, "A"])/len(by_pr[p, "A"]) for p in paired]
    sensitivity = {}
    for family in sorted({f for f, _ in by_family}):
        remaining = {m: [x for (f, branch), values in by_family.items()
                         if f != family and m == branch for x in values] for m in "AB"}
        sensitivity[family] = {m: ratio(sum(v), len(v)) for m, v in remaining.items()}
    return {"rq1_drop_reviewer": {r: reductions(times, [x for x in reviewers if x != r])["median"]
                                  for r in reviewers},
            "rq2_recall_drop_family": sensitivity,
            "session_status": Counter(status.values()), "pending_criteria": len(truth)-len(lines),
            "criterion_counts": modes, "rq1_reduction": reductions(times, reviewers),
            "rq1_penalized": reductions(penalized, reviewers),
            "rq2_paired_prs": len(paired), "rq2_mean_recall_delta": ratio(sum(differences), len(paired)),
            "rq3_status": verifier_counts, "rq3_incomplete_pairs": missing["incomplete_pairs"],
            "rq3_turns": Counter(decisions), "rq3_distinct": Counter(first),
            "rq3_n": len(first), "rq3_minimum_sample_met": len(first) >= 10}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("schedule", "sessions", "oracle", "criteria"):
        parser.add_argument(name, type=argparse.FileType("r", encoding="utf-8-sig"))
    args = parser.parse_args()
    try:
        result = score(*(list(csv.DictReader(f)) for f in (args.schedule, args.sessions, args.oracle, args.criteria)))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
