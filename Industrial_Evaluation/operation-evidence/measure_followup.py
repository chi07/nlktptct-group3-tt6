"""Verify saved oracle evidence at the pinned commit and summarize GitHub status."""

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median, quantiles
import subprocess
from time import perf_counter

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent


def read(path):
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo_root", type=Path)
    args = parser.parse_args()
    comparison = BUNDLE / "codetrust-ai-comparison"
    triage = read(comparison / "triage-replay.json")["rows"]
    oracle = read(comparison / "oracle-scores.json")["locked"]
    github = {
        f"{prefix}{row['number']:02}": row
        for lang, prefix in (("python", "P"), ("typescript", "T"))
        for row in read(HERE / f"github-{lang}.json")
    }
    assert len(triage) == 32 and set(github) == {row["pr"] for row in triage}
    outcomes = []
    for row in triage:
        pr = row["pr"]
        gh = github[pr]
        if row["head"] != gh["headRefOid"]:
            raise ValueError(f"GitHub head differs from pilot head for {pr}")
        if row["action"] != "collect_additional_evidence":
            continue
        started = perf_counter()
        reference = oracle.get(pr)
        if reference:
            if reference["head"] != row["head"] or not reference["locations"]:
                raise ValueError(f"Missing or stale evidence for {pr}")
            language = "python" if pr.startswith("P") else "typescript"
            repo = args.repo_root / f"api-{language}-codebase"
            for path, line in reference["locations"]:
                code = subprocess.check_output(
                    ["git", "-C", str(repo), "show", f"{row['head']}:{path}"], text=True
                )
                if not 1 <= line <= len(code.splitlines()):
                    raise ValueError(f"Invalid evidence location for {pr}")
        outcomes.append({"pr": pr, "head": row["head"],
                         "decision": reference["status"] if reference else "pending",
                         "verification_ms": round((perf_counter() - started) * 1000, 3)})
    verified = [row["verification_ms"] for row in outcomes if row["decision"] != "pending"]
    result = {"followup": dict(Counter(row["decision"] for row in outcomes)),
              "verification_ms": {"n": len(verified), "median": median(verified),
                                  "p75": quantiles(verified, n=4, method="inclusive")[2]},
              "github_states": dict(Counter(row["state"] for row in github.values())),
              "github_submitted_reviews": sum(len(row["reviews"]) for row in github.values()),
              "github_merged": sum(row["mergedAt"] is not None for row in github.values()),
              "rows": outcomes}
    (HERE / "followup-replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
