"""Validate pinned oracle evidence and score independent reviewer decisions."""

from collections import Counter
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
REPO_ROOT = Path(os.environ.get("CODETRUST_REPO_ROOT", WORKSPACE))
REVIEW_FILES = {"A": "review-A.json", "B": "review-B.json", "C*": "review-C-star.json"}


def read(path):
    return json.loads(path.read_text())


def index(path, samples):
    rows = read(path)
    records = {row["pr"]: row for row in rows}
    if len(rows) != len(samples) or set(records) != set(samples):
        raise ValueError(f"Unexpected PR coverage in {path}")
    for pr, row in records.items():
        if row["head"] != samples[pr]["head"]:
            raise ValueError(f"Unexpected head for {pr} in {path}")
    return records


def evidence_locations(row, repo):
    locations = set()
    for item in row["evidence"]:
        code = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT / repo), "show", f"{row['head']}:{item['path']}"], text=True
        )
        line = item["line"]
        if type(line) is not int or not 1 <= line <= len(code.splitlines()) or not item["note"]:
            raise ValueError(f"Invalid oracle evidence for {row['pr']}")
        locations.add((item["path"], line))
    if not locations:
        raise ValueError(f"Empty oracle evidence for {row['pr']}")
    return locations


def divide(a, b):
    return a / b if b else None


def main():
    samples = read(WORKSPACE / "codetrust-pilot-study/assignments.json")["samples"]
    first = index(ROOT / "oracle-r1.json", samples)
    second = index(ROOT / "oracle-r2.json", samples)
    decision_path = ROOT / "oracle-adjudication.json"
    decisions = {row["pr"]: row for row in read(decision_path)} if decision_path.exists() else {}
    locked = {}
    open_items = []
    agreement = 0
    for pr, sample in samples.items():
        repo = "api-python-codebase" if pr.startswith("P") else "api-typescript-codebase"
        labels = first[pr], second[pr]
        locations = evidence_locations(labels[0], repo) | evidence_locations(labels[1], repo)
        statuses = {row["status"] for row in labels}
        agreement += len(statuses) == 1
        if len(statuses) == 1 and labels[0]["status"] in {"met", "unmet"}:
            outcome = labels[0]["status"]
        elif pr in decisions and decisions[pr]["status"] in {"met", "unmet"}:
            if decisions[pr]["head"] != sample["head"]:
                raise ValueError(f"Stale adjudication {pr}")
            locations = evidence_locations(decisions[pr], repo)
            outcome = decisions[pr]["status"]
        else:
            open_items.append(pr)
            continue
        locked[pr] = {"head": sample["head"], "status": outcome, "locations": sorted(locations)}

    output = {}
    for mode, file in REVIEW_FILES.items():
        records = index(ROOT / file, samples)
        counts = Counter()
        for pr, oracle in locked.items():
            record = records[pr]
            actual, prediction = oracle["status"], record["status"]
            counts["exact_trace_hits"] += (record["trace_path"], record["trace_line"]) in map(tuple, oracle["locations"])
            counts["decided"] += prediction in {"met", "unmet"}
            counts["correct_decisions"] += actual == prediction
            if prediction == "met":
                counts["tp" if actual == "met" else "fp"] += 1
            elif actual == "met":
                counts["fn"] += 1
            elif prediction == "unmet":
                counts["tn"] += 1
        tp, fp, fn = (counts[key] for key in ("tp", "fp", "fn"))
        defect_tp = counts["tn"]
        defect_fp = sum(records[pr]["status"] == "unmet" and oracle["status"] == "met"
                        for pr, oracle in locked.items())
        defect_fn = sum(oracle["status"] == "unmet" and records[pr]["status"] != "unmet"
                        for pr, oracle in locked.items())
        output[mode] = {**{key: counts[key] for key in ("tp", "fp", "fn", "tn", "decided",
                                                       "correct_decisions", "exact_trace_hits")},
                        "precision": divide(tp, tp + fp), "recall": divide(tp, tp + fn),
                        "f1": divide(2 * tp, 2 * tp + fp + fn),
                        "unavailable": sum(r["status"] == "unavailable" for r in records.values()),
                        "defect_detection": {"tp": defect_tp, "fp": defect_fp, "fn": defect_fn,
                                             "precision": divide(defect_tp, defect_tp + defect_fp),
                                             "recall": divide(defect_tp, defect_tp + defect_fn),
                                             "f1": divide(2 * defect_tp, 2 * defect_tp + defect_fp + defect_fn)}}
    result = {"total_prs": len(samples), "raw_agreement": agreement, "locked": locked,
              "open_prs": open_items, "oracle_outcomes": dict(Counter(r["status"] for r in locked.values())),
              "modes": output}
    (ROOT / "oracle-scores.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "locked"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
