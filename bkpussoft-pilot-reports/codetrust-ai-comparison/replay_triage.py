"""Replay the proposed AI-only triage policy against the saved pilot reviews."""

from collections import Counter
import json
from pathlib import Path

from score_oracle import REVIEW_FILES, ROOT, WORKSPACE, index, read


def main():
    samples = read(WORKSPACE / "codetrust-pilot-study/assignments.json")["samples"]
    reviews = {mode: index(ROOT / file, samples) for mode, file in REVIEW_FILES.items()}
    oracle = read(ROOT / "oracle-scores.json")["locked"]
    rows = []
    for pr, sample in sorted(samples.items()):
        verdicts = {mode: records[pr]["status"] for mode, records in reviews.items()}
        if "unmet" in verdicts.values():
            action = "request_correction_evidence"
        elif set(verdicts.values()) == {"met"}:
            action = "criterion_supported"
        else:
            action = "collect_additional_evidence"
        rows.append({"pr": pr, "head": sample["head"], "verdicts": verdicts,
                     "action": action, "oracle": oracle.get(pr, {}).get("status")})
    output = {"actions": dict(Counter(row["action"] for row in rows)), "rows": rows}
    (ROOT / "triage-replay.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(output["actions"]))


if __name__ == "__main__":
    main()
