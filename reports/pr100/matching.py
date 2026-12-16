"""Post-hoc trace analysis. One predicted line can cover at most one reference."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def matches(predictions, targets, tolerance):
    # Earliest feasible pair for sorted lines in each requirement/file group.
    hits = 0
    for unit, path in {tuple(row[:2]) for row in targets}:
        predicted = sorted(n for u, p, n in predictions if (u, p) == (unit, path))
        expected = sorted(n for u, p, n in targets if (u, p) == (unit, path))
        i = j = 0
        while i < len(predicted) and j < len(expected):
            delta = predicted[i] - expected[j]
            if abs(delta) <= tolerance:
                hits += 1
                i += 1
                j += 1
            elif delta < 0:
                i += 1
            else:
                j += 1
    return hits


def main():
    rows = json.loads((HERE / "local.json").read_text())["rows"]
    gold = json.loads((HERE / "oracle.json").read_text())
    by_id = {r["id"]: r["trace_targets"] for r in gold}
    if len(rows) != 100 or len(gold) != 100 or len(by_id) != 100 or set(by_id) != {r["id"] for r in rows}:
        raise ValueError("Incomplete or duplicate PR identifiers")
    out = []
    for tolerance in range(3):
        triples = [(len(r["trace_links"]), len(by_id[r["id"]]),
                    matches(r["trace_links"], by_id[r["id"]], tolerance)) for r in rows]
        predicted, targets, hits = map(sum, zip(*triples))
        out.append(dict(tolerance=tolerance, predicted=predicted, targets=targets, matched=hits,
                        precision=hits/predicted, recall=hits/targets,
                        complete=sum(h == t for p, t, h in triples),
                        exact_sets=sum(p == t == h for p, t, h in triples),
                        none=sum(h == 0 for p, t, h in triples)))
    (HERE / "matching.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
