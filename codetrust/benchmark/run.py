"""Score a detector on the corpus. Usage: python -m benchmark.run --detector null|local|llm [--allow-external-ai]."""

import argparse
import json
import sys
from pathlib import Path

from benchmark.cases import CASES
from benchmark.oracle import ORACLE

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vlp import VLPError
KINDS = sorted({item["kind"] for item in ORACLE.values()})
SCORING_VERSION = "s03-predicted-kind-fp-v2"


def marker_line(case, marker):
    for number, line in enumerate(case["files"][0]["content"].splitlines(), 1):
        if marker in line:
            return number
    raise ValueError(marker)


def score_case(stats, case, found):
    """One TP/FN per positive case; each false finding belongs to its predicted kind.

    Keep the original finding-level FP unit, including repeated false findings.
    Oracle labels are read here by the evaluator, never added to detector inputs.
    """
    truth = ORACLE[case["id"]]
    kind = truth["kind"]
    positive = truth["label"] == "positive"
    hits = [f for f in found if f["kind"] == kind] if positive else []
    if positive:
        if hits:
            stats[kind]["tp"] += 1
            target = marker_line(case, truth["marker"])
            stats[kind]["localized"] += any(f.get("line") == target for f in hits)
        else:
            stats[kind]["fn"] += 1
    for finding in found:
        if not positive or finding["kind"] != kind:
            stats[finding["kind"]]["fp"] += 1


def evaluate(detector, cases=CASES):
    """detector(payload) -> [{'kind': str, 'line': int | None}]. Payload is a deep copy without labels."""
    stats = {kind: {"tp": 0, "fp": 0, "fn": 0, "localized": 0} for kind in KINDS}
    rows = []
    for case in cases:
        truth = ORACLE[case["id"]]
        try:
            found, error = detector(json.loads(json.dumps(case))), None
        except (VLPError, ValueError) as exc:
            found, error = [], str(exc)
        kind = truth["kind"]
        score_case(stats, case, found)
        rows.append({"id": case["id"], "label": truth["label"], "kind": kind, "found": [f["kind"] for f in found], **({"error": error} if error else {})})
    for item in stats.values():
        item["precision"] = item["tp"] / (item["tp"] + item["fp"]) if item["tp"] + item["fp"] else None
        item["recall"] = item["tp"] / (item["tp"] + item["fn"]) if item["tp"] + item["fn"] else None
    return {"scoring_version": SCORING_VERSION, "per_kind": stats, "cases": rows,
            "errors": sum("error" in row for row in rows)}


def null_detector(payload):
    return []


def llm_detector(payload):
    import server
    review = server.analyze({**payload, "allow_external_ai": True})
    lines = {item["id"]: item["line"] for item in review["statements"]}
    return [{"kind": f["kind"], "line": lines.get(f.get("statement_id"))} for f in review.get("findings", [])]


LOCAL_KIND = {"untraced_requirement": "missing_steps", "untraced_behavior": "redundant_steps"}


def local_detector(payload):
    """Lexical-overlap baseline (no external service): unlinked prompt line -> missing_steps, unlinked behavior -> redundant_steps."""
    import server
    review = server.analyze({**payload, "allow_external_ai": False})
    lines = {item["id"]: item["line"] for item in review["statements"]}
    return [{"kind": LOCAL_KIND[f["kind"]], "line": lines.get(f.get("statement_id"))} for f in review["findings"] if f["kind"] in LOCAL_KIND]


DETECTORS = {"null": null_detector, "local": local_detector, "llm": llm_detector}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--detector", choices=sorted(DETECTORS), default="null")
    parser.add_argument("--allow-external-ai", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()
    import vlp
    if args.detector == "llm" and not args.allow_external_ai and not vlp.endpoint_is_local():
        sys.exit("Detector llm gửi prompt/mã corpus tới dịch vụ ngoài; cần --allow-external-ai (hoặc trỏ OPENAI_BASE_URL tới endpoint loopback).")
    result = evaluate(DETECTORS[args.detector])
    result["detector"] = args.detector
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
