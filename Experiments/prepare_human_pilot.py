"""Generate the locked A/B assignment from approved PR metadata.

Full design: 4 reviewers x 12 PRs (48 sessions, each PR twice in A and twice in B).
Minimum design: 2 reviewers x 12 PRs (24 sessions, each PR once in A and once in B).
No reviewer sees a PR twice; block order is counterbalanced (AB/BA).
"""

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def assignments(rows, reviewers):
    if len(reviewers) not in (2, 4) or len(set(reviewers)) != len(reviewers) or not all(reviewers):
        raise ValueError("Provide two or four distinct reviewer aliases.")
    if len(rows) != 12 or len({row["pr_id"] for row in rows}) != 12:
        raise ValueError("Provide exactly 12 distinct PR IDs.")
    strata = defaultdict(list)
    for row in rows:
        if not all(row[field].strip() for field in ("pr_id", "ticket_ref", "language", "difficulty")):
            raise ValueError("PR ID, ticket reference, language and difficulty are required.")
        if any(not re.fullmatch(r"[a-f0-9]{40}", row[field]) for field in ("base_sha", "head_sha")):
            raise ValueError(f"{row['pr_id']}: expected full lowercase Git SHAs.")
        if row["base_sha"] == row["head_sha"]:
            raise ValueError(f"{row['pr_id']}: base and head must differ.")
        strata[row["language"], row["difficulty"]].append(row)

    ordered = [row for key in sorted(strata)
               for row in sorted(strata[key], key=lambda record: record["pr_id"])]
    blocks = (ordered[::2], ordered[1::2])
    designs = (((0, "A"), (1, "B")), ((1, "B"), (0, "A")),
               ((1, "A"), (0, "B")), ((0, "B"), (1, "A")))
    if len(reviewers) == 2:  # one A and one B per PR, orders AB and BA
        designs = (designs[0], designs[3])
    result = []
    for reviewer, design in zip(reviewers, designs):
        order = 0
        for block, mode in design:
            for row in blocks[block]:
                order += 1
                result.append({
                    "session_id": f"{reviewer}-{order:02}",
                    "reviewer_id": reviewer,
                    "order": order,
                    "mode": mode,
                    **{field: row[field] for field in ("pr_id", "base_sha", "head_sha", "ticket_ref")},
                })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr_csv", type=Path)
    parser.add_argument("reviewers", nargs="+", help="two or four reviewer aliases")
    args = parser.parse_args()
    try:
        with args.pr_csv.open(encoding="utf-8-sig", newline="") as source:
            rows = assignments(list(csv.DictReader(source)), args.reviewers)
    except (OSError, ValueError, KeyError, AttributeError) as error:
        parser.error(str(error))
    pairing = Counter((row["pr_id"], row["mode"]) for row in rows)
    if len(pairing) != 24 or set(pairing.values()) != {len(args.reviewers) // 2}:
        raise RuntimeError("Assignment failed the per-PR balance check.")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
