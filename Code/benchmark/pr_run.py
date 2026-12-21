"""Build and evaluate 100 synthetic PRs. Run from the repository root:
PYTHONPATH=codetrust python3 -m benchmark.pr_run Experiments/pr100
"""

import argparse
from collections import Counter
from pathlib import Path
import platform
import statistics
import tempfile
from time import perf_counter

import server
import snapshot
from benchmark.pr_corpus import build, git, write_json
from benchmark.pr_oracle import KINDS, annotate
from benchmark.run import LOCAL_KIND


def load_snapshot(repo, case):
    base, head = case["base"], case["head"]
    assert git(repo, "rev-parse", f"{head}^").strip() == base
    paths = git(repo, "diff", "--name-only", base, head).splitlines()
    files, manifest = snapshot.build_manifest([
        {"path": path, "role": "changed", "data": git(repo, "show", f"{head}:{path}").encode("utf-8")}
        for path in paths
    ])
    patches = {path: git(repo, "diff", "--no-ext-diff", base, head, "--", path) for path in paths}
    return server.store_snapshot({
        "kind": "sample_pr", "title": f'{case["id"]} {case["title"]}',
        "files": files, "manifest": manifest, "diff": patches,
        "changed_lines": {path: snapshot.parse_changed_lines(patch) for path, patch in patches.items()},
        "source": {"repository": "codetrust-pr100", "base_commit": base, "head_commit": head,
                   "snapshot_kind": "local_git", "commit_verified": True, "patch_unavailable": []},
    })


def metrics(tp, fp, fn):
    return {"tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None,
            "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None}


def evaluate(repo, cases):
    rows = []
    oracle = []
    trace = Counter()
    totals = {kind: Counter() for kind in KINDS}
    for case in cases:
        imported = load_snapshot(repo, case)
        payload = {
            "snapshot_id": imported["id"], "prompt": case["prompt"],
            "prompt_source": "original", "allow_external_ai": False,
            "ai_generated_files": [file["path"] for file in imported["files"]],
        }
        start = perf_counter()
        review = server.analyze_pr(payload)
        elapsed_ms = round(1000 * (perf_counter() - start), 3)
        expected, links = annotate(case["id"], imported["files"])
        oracle.append({"id": case["id"], "kind": expected, "trace_targets": sorted(links)})
        predicted = {LOCAL_KIND[f["kind"]] for f in review["findings"] if f["kind"] in LOCAL_KIND}
        found = {(link["requirement_index"], link["path"], link["line"]) for link in review["trace_links"]}
        trace.update({"tp": len(found & links), "fp": len(found - links), "fn": len(links - found)})
        for kind, counts in totals.items():
            if kind in predicted:
                counts["tp" if kind == expected else "fp"] += 1
            elif kind == expected:
                counts["fn"] += 1
        rows.append({"id": case["id"], "snapshot_sha256": review["snapshot_sha256"],
                     "predicted": sorted(predicted), "trace_links": sorted(found),
                     "elapsed_ms": elapsed_ms, "files": len(payload["ai_generated_files"]),
                     "in_diff": sum(item["in_diff"] is True for item in review["statements"]),
                     "api_checks": review["api_checks"], "crosshair": review["crosshair"]["status"]})
        with server.LOCK:
            server.REVIEWS.pop(review["id"], None)
            server.SNAPSHOTS.pop(imported["id"], None)
    return {
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "git": git(repo, "--version").strip()},
        "n": len(rows), "detector": "local_heuristic",
        "trace": metrics(trace["tp"], trace["fp"], trace["fn"]),
        "mismatch": metrics(*(sum(c[key] for c in totals.values()) for key in ("tp", "fp", "fn"))),
        "per_kind": {kind: metrics(c["tp"], c["fp"], c["fn"]) for kind, c in totals.items()},
        "median_analysis_ms": statistics.median(row["elapsed_ms"] for row in rows),
        "rows": rows,
    }, oracle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "git"
        cases = build(repo)
        result, oracle = evaluate(repo, cases)
        git(repo, "bundle", "create", str(output / "pr100.bundle"), "--branches", "HEAD")
        git(repo, "bundle", "verify", str(output / "pr100.bundle"))
    write_json(output / "manifest.json", cases)
    write_json(output / "oracle.json", oracle)
    write_json(output / "local.json", result)


if __name__ == "__main__":
    main()
