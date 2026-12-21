"""Check the quantity acceptance criterion on 20 synthetic PRs with CrossHair."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import statistics
import tempfile
from time import perf_counter

from benchmark.pr_corpus import git, write_json
import verifier


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    args = parser.parse_args()
    corpus = args.corpus.resolve()
    cases = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "clone"
        git(Path(tmp), "clone", "--quiet", str(corpus / "pr100.bundle"), str(repo))
        for case in cases:
            match = re.fullmatch(r"Return whether quantity is at least (\d+) for the \w+\.", case["prompt"])
            if not match:
                continue
            minimum = int(match[1])
            path = f'{case["family"]}/service.py'
            content = git(repo, "show", f'{case["head"]}:{path}')
            post = f"__return__ == (quantity >= {minimum})"
            contract = verifier.validate_contract("", post, [])
            start = perf_counter()
            result = verifier.run_check([{"path": path, "content": content}], path, "apply", contract=contract)
            rows.append({"id": case["id"], "head": case["head"], "postcondition": post,
                         "elapsed_seconds": round(perf_counter() - start, 4), "result": result})
    assert len(rows) == 20
    write_json(corpus / "crosshair.json", {
        "status_counts": dict(Counter(row["result"]["status"] for row in rows)),
        "median_seconds": statistics.median(row["elapsed_seconds"] for row in rows),
        "rows": rows,
    })


if __name__ == "__main__":
    main()
