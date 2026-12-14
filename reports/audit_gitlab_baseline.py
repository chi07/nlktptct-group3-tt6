"""Recalculate elapsed hours from the local anonymized event extract."""
import csv
from datetime import datetime
from pathlib import Path
from statistics import quantiles

source = Path(__file__).resolve().parents[1] / "docs/asis_data/gitlab_baseline_prs.csv"


def timestamp(value):
    return datetime.strptime("2026 " + value, "%Y %d/%m %H:%M")


def summarize(rows, event, duration):
    hours = []
    for row in rows:
        if "hotfix" in row["note"].lower() or row[event] == "-":
            continue
        elapsed = timestamp(row[event]) - timestamp(row["opened_at"])
        value = elapsed.total_seconds() / 3600
        if value < 0 or abs(value - float(row[duration])) > 0.005:
            raise ValueError(f"{row['pr_alias']} inconsistent {event}")
        hours.append(value)
    print(event, len(hours), [round(x, 3) for x in quantiles(hours, method="inclusive")])


if __name__ == "__main__":
    with source.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    if len({row["pr_alias"] for row in records}) != len(records):
        raise ValueError("Duplicate PR alias")
    print("PR count", len(records))
    summarize(records, "first_review_at", "hours_to_review")
    summarize(records, "approved_at", "hours_to_approve")
