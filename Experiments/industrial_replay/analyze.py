"""Compare B03 routing policies on archived AI reviews without calling a model."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PILOT = ROOT / "Industrial_Evaluation/codetrust-ai-comparison"
PANEL = ROOT / "Experiments/agent_panel/sessions.jsonl"


def read(path):
    return json.loads(path.read_text())


def score(all_prs, fast_route, oracle):
    follow_up = sorted(set(all_prs) - set(fast_route))
    labels = Counter(oracle.get(pr, {}).get("status", "pending") for pr in fast_route)
    return {
        "pr_count": len(all_prs),
        "fast_route": sorted(fast_route),
        "follow_up": len(follow_up),
        "met_in_fast_route": labels["met"],
        "unmet_in_fast_route": labels["unmet"],
        "pending_in_fast_route": labels["pending"],
        "unmet_in_follow_up": sum(
            oracle.get(pr, {}).get("status") == "unmet" for pr in follow_up
        ),
        "max_overhead_share_of_full_check": round(len(fast_route) / len(all_prs), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    oracle = read(PILOT / "oracle-scores.json")["locked"]
    triage = read(PILOT / "triage-replay.json")["rows"]
    heads = {row["pr"]: row["head"] for row in triage}
    if len(heads) != len(triage) or any(heads[pr] != item["head"] for pr, item in oracle.items()):
        raise ValueError("Archived triage and oracle differ by PR or SHA")
    reviews = {}
    for mode, filename in {"A": "review-A.json", "B": "review-B.json", "C*": "review-C-star.json"}.items():
        raw = read(PILOT / filename)
        if {row["pr"]: row["head"] for row in raw} != heads or len(raw) != len(heads):
            raise ValueError(f"Review {mode} differs by PR or SHA")
        reviews[mode] = {row["pr"]: row["status"] for row in raw}

    panel = defaultdict(list)
    for line in PANEL.read_text().splitlines():
        row = json.loads(line)
        pr = row["pr_id"]
        if heads[pr] != row["head_sha"]:
            raise ValueError(f"Panel head differs for {pr}")
        panel[pr].append(row)
    if len(panel) != 12 or any(
        Counter(row["mode"] for row in rows) != {"A": 2, "B": 2}
        or len({row["session_id"] for row in rows}) != 4
        or len({row["reviewer_id"] for row in rows}) != 4
        for rows in panel.values()
    ):
        raise ValueError("Expected four panel sessions per PR, two per mode")

    supported = [pr for pr in heads if all(items[pr] == "met" for items in reviews.values())]
    if set(supported) != {row["pr"] for row in triage if row["action"] == "criterion_supported"}:
        raise ValueError("Unanimous route differs from the archived routing replay")
    result = {
        "three_agent_runs": {
            "check_all": score(heads, [], oracle),
            **{mode: score(heads, [pr for pr in heads if items[pr] == "met"], oracle)
               for mode, items in reviews.items()},
            "unanimous": score(heads, supported, oracle),
        },
        "four_session_panel": {
            "check_all": score(panel, [], oracle),
            "unanimous": score(panel, [
                pr for pr, rows in panel.items() if all(row["verdict"] == "met" for row in rows)
            ], oracle),
        },
    }
    output = json.dumps(result, indent=2) + "\n"
    reference = HERE / "results.json"
    if args.check:
        if result != read(reference):
            raise SystemExit("Archived industrial replay results differ")
    else:
        reference.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    main()
