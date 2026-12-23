"""Unverified RV scenario only. Exploratory delete-one-PR analysis. No network, no identifiers in output."""
import csv
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[2] / "Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/ket_qua"


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row["pr_id"], row["head_sha"], row["criterion_id"]


def score(rows):
    reductions = []
    for reviewer in sorted({r["reviewer_id"] for r in rows}):
        a, b = [median(int(r["locate_seconds"]) for r in rows
                       if r["reviewer_id"] == reviewer and r["mode"] == mode and r["hit"])
                for mode in "AB"]
        reductions.append(1 - b / a)
    recalls = []
    for mode in "AB":
        positives = [r for r in rows if r["mode"] == mode and r["truth"] == "unmet"]
        recalls.append(sum(r["verdict"] == "unmet" for r in positives) / len(positives))
    return 100 * median(reductions), 100 * (recalls[1] - recalls[0])


def main():
    oracle = {key(r): r for r in read("oracle.csv")}
    rows = []
    for r in read("sessions.csv"):
        ref = oracle[key(r)]
        if ref["adjudicated_label"] != "pending":
            hit = (r["locate_seconds"] and ref["evidence_path"] and
                   r["evidence_path"] == ref["evidence_path"] and
                   r["evidence_line"] == ref["evidence_lines"])
            rows.append(dict(r, truth=ref["adjudicated_label"], hit=hit))
    prs = sorted({r["pr_id"] for r in rows})
    base = score(rows)
    if len(prs) != 12 or len(rows) != 112 or tuple(round(x, 1) for x in base) != (30.1, 4.2):
        raise ValueError("Unexpected cohort or baseline")
    samples = [score([r for r in rows if r["pr_id"] != pr]) for pr in prs]
    for name, full, values, threshold in zip(("RQ1 (%)", "RQ2 (pp)"), base, zip(*samples), (20, 15)):
        print(f"{name}: full={full:.1f}, drop-one PR={min(values):.1f}..{max(values):.1f}, "
              f"at threshold or above={sum(v >= threshold for v in values)}/{len(values)}")


if __name__ == "__main__":
    main()
