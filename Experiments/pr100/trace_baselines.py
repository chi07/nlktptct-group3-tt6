"""Compare the local AST ranker with text-only rankers on the frozen PR100 bundle."""

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "Code"))

import server
from benchmark.pr_run import load_snapshot, metrics


def text_rank(requirements, snapshot, changed_only):
    candidates = []
    for file in snapshot["files"]:
        ranges = snapshot["changed_lines"][file["path"]]
        for number, line in enumerate(file["content"].splitlines(), 1):
            if changed_only and not any(start <= number <= end for start, end in ranges):
                continue
            terms = server.words(line)
            if terms:
                candidates.append((file["path"], number, terms))

    predictions = []
    for index, requirement in enumerate(requirements):
        terms = server.words(requirement)
        ranked = []
        for path, number, line_terms in candidates:
            overlap = len(terms & line_terms)
            if overlap:
                score = round(overlap / len(terms | line_terms), 3)
                ranked.append((score, path, number))
        ranked.sort(key=lambda item: item[0], reverse=True)
        predictions.extend((index, path, number) for _, path, number in ranked[:3])
    return predictions


def predict(repo, cases):
    rows = []
    for case in cases:
        imported = load_snapshot(repo, case)
        review = server.analyze_pr({
            "snapshot_id": imported["id"],
            "prompt": case["prompt"],
            "prompt_source": "original",
            "allow_external_ai": False,
            "ai_generated_files": [file["path"] for file in imported["files"]],
        })
        requirements = [line.strip(" -*\t") for line in case["prompt"].splitlines() if line.strip()]
        rows.append({
            "id": case["id"],
            "head": case["head"],
            "predictions": {
                "diff_text": text_rank(requirements, imported, changed_only=True),
                "full_file_text": text_rank(requirements, imported, changed_only=False),
                "codetrust": [
                    (link["requirement_index"], link["path"], link["line"])
                    for link in review["trace_links"]
                ],
            },
        })
        with server.LOCK:
            server.REVIEWS.pop(review["id"])
            server.SNAPSHOTS.pop(imported["id"])
    return rows


def score(rows, oracle):
    targets = {row["id"]: set(map(tuple, row["trace_targets"])) for row in oracle}
    if len(rows) != len(oracle) or len(targets) != len(oracle) or set(targets) != {row["id"] for row in rows}:
        raise ValueError("PR identifiers differ between predictions and the oracle")

    counts = {name: Counter() for name in rows[0]["predictions"]}
    complete = Counter()
    for row in rows:
        expected = targets[row["id"]]
        row["matches"] = {}
        for name, predictions in row["predictions"].items():
            predicted = set(predictions)
            tp, fp, fn = len(predicted & expected), len(predicted - expected), len(expected - predicted)
            counts[name].update(tp=tp, fp=fp, fn=fn)
            complete[name] += bool(expected) and fn == 0
            row["matches"][name] = {"tp": tp, "fp": fp, "fn": fn}
    return {
        name: {**metrics(counter["tp"], counter["fp"], counter["fn"]), "complete_prs": complete[name]}
        for name, counter in counts.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cases = json.loads((HERE / "manifest.json").read_text())
    with TemporaryDirectory() as temp:
        repo = Path(temp) / "git"
        subprocess.run(["git", "clone", "--quiet", str(HERE / "pr100.bundle"), str(repo)], check=True)
        rows = predict(repo, cases)
    oracle = json.loads((HERE / "oracle.json").read_text())
    result = {"n": len(rows), "summary": score(rows, oracle), "rows": rows}
    # Normalize tuples to JSON arrays for comparison with the archived artifact.
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    reference = HERE / "trace_baselines.json"
    if args.check:
        if json.loads(output) != json.loads(reference.read_text()):
            raise SystemExit("PR100 trace results differ from the archived artifact")
    else:
        reference.write_text(output)
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
