"""Re-score saved S03 predictions offline, preserving source reports and generation metadata.

python -m benchmark.rescore --out-dir /tmp/s03-rescored reports/s03_*.json
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path

from benchmark.cases import CASES
from benchmark.oracle import ORACLE
from benchmark.run import KINDS, SCORING_VERSION, score_case


def rescore_report(report):
    stats = {kind: {"tp": 0, "fp": 0, "fn": 0, "localized": 0} for kind in KINDS}
    cases = {case["id"]: case for case in CASES}
    preserved_localization = False
    seen = set()
    resumable = "completed" in report
    for row in report["cases"]:
        case_id = row["id"]
        if case_id in seen or case_id not in cases:
            raise ValueError(f"Unknown or repeated case: {case_id}")
        seen.add(case_id)
        truth = ORACLE[case_id]
        if any(row.get(key, truth[key]) != truth[key] for key in ("label", "kind")):
            raise ValueError(f"Oracle metadata differs for {case_id}")
        if resumable and "findings" not in row:
            continue  # Preserve exclusion of provider errors and not_run rows.
        if "findings" in row:
            found = row["findings"]
            if [f["kind"] for f in found] != row["found"]:
                raise ValueError(f"Conflicting saved predictions for {case_id}")
        else:
            found = [{"kind": kind, "line": None} for kind in row["found"]]
            preserved_localization = True
        if any(f["kind"] not in KINDS for f in found):
            raise ValueError(f"Unknown predicted kind for {case_id}")
        score_case(stats, cases[case_id], found)
    for kind, counts in stats.items():
        previous = report["per_kind"][kind]
        if any(counts[key] != previous[key] for key in ("tp", "fn")):
            raise ValueError(f"Saved TP/FN do not match predictions for {kind}")
        if preserved_localization:
            counts["localized"] = previous["localized"]
        if not 0 <= counts["localized"] <= counts["tp"]:
            raise ValueError(f"Invalid saved localization for {kind}")
        counts["precision"] = counts["tp"] / (counts["tp"] + counts["fp"]) if counts["tp"] + counts["fp"] else None
        counts["recall"] = counts["tp"] / (counts["tp"] + counts["fn"]) if counts["tp"] + counts["fn"] else None
    if sum(v["fp"] for v in stats.values()) != sum(v["fp"] for v in report["per_kind"].values()):
        raise ValueError("Total FP changed; this report needs a separate scoring audit")
    result = copy.deepcopy(report)
    result.update(per_kind=stats, scoring_version=SCORING_VERSION)
    result["rescoring"] = {
        "method": "offline_saved_predictions",
        "localization": "preserved_from_source_missing_finding_lines" if preserved_localization else "recomputed_from_saved_lines",
        "fp_unit": "finding; repeated false findings counted separately",
        "tp_fn_unit": "positive case",
        "model_called": False,
    }
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    inputs = args.reports
    if len({p.name for p in inputs}) != len(inputs):
        parser.error("Input report filenames must be distinct")
    # Validate every input before writing anything. Never overwrite input evidence.
    prepared = []
    for path in inputs:
        destination = args.out_dir / path.name
        if path.resolve() == destination.resolve():
            parser.error("Output directory must differ from input report directory")
        raw = path.read_bytes()
        result = rescore_report(json.loads(raw))
        result["rescoring"].update(
            source_name=path.name, source_sha256=hashlib.sha256(raw).hexdigest(),
            scorer_sha256=hashlib.sha256(Path(__file__).with_name("run.py").read_bytes()).hexdigest(),
            rescorer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            corpus_sha256=hashlib.sha256(Path(__file__).with_name("cases.py").read_bytes()).hexdigest(),
            oracle_sha256=hashlib.sha256(Path(__file__).with_name("oracle.py").read_bytes()).hexdigest(),
        )
        prepared.append((destination, result))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for destination, result in prepared:
        destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(destination)


if __name__ == "__main__":
    main()
