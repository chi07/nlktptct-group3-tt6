"""Offline evidence audit; prints JSON and never calls a model or writes inputs."""
import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "codetrust"))
from benchmark.oracle import ORACLE
from benchmark.run import score_case


def read(name):
    return json.loads((ROOT / name).read_text())


def csv_rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    llm = {}
    for name in ("benchmark_llm_llama3_local.json", "benchmark_llm_qwen3.6_local.json",
                 "s03_groq_qwen3.8-27b_addons.json"):
        data = read("reports/" + name)
        stats = {kind: dict(tp=0, fp=0, fn=0, localized=0) for kind in data["per_kind"]}
        dedup = Counter()
        from benchmark.cases import CASES
        cases = {case["id"]: case for case in CASES}
        for row in data["cases"]:
            labels = row["found"]
            score_case(stats, cases[row["id"]], [{"kind": label} for label in labels])
            truth = ORACLE[row["id"]]
            positive = truth["label"] == "positive"
            kinds = set(labels)
            dedup["tp"] += int(positive and truth["kind"] in kinds)
            dedup["fn"] += int(positive and truth["kind"] not in kinds)
            dedup["fp"] += len(kinds - {truth["kind"]}) if positive else len(kinds)
        for kind in stats:
            for key in ("tp", "fp", "fn"):
                assert stats[kind][key] == data["per_kind"][kind][key], (name, kind, key)
        total = {key: sum(item[key] for item in stats.values()) for key in ("tp", "fp", "fn")}
        llm[name] = {"n": len(data["cases"]), "stored_protocol_recomputed": total,
                     "diagnostic_case_kind_dedup_only": dict(dedup),
                     "note": "Diagnostic is a different protocol, not a replacement of published results.",
                     "scoring_version": data["scoring_version"]}

    sessions = [json.loads(line) for line in (ROOT / "reports/agent_panel/sessions.jsonl").read_text().splitlines()]
    panel = {}
    for mode in ("A", "B"):
        rows = [row for row in sessions if row["mode"] == mode]
        valid = [row for row in rows if row["oracle"] is not None]
        met = [row for row in valid if row["oracle"] == "met"]
        unmet = [row for row in valid if row["oracle"] == "unmet"]
        panel[mode] = {"assigned": len(rows), "scorable": len(valid),
                       "correct_verdicts": sum(row["verdict"] == row["oracle"] for row in valid),
                       "met_sessions": len(met), "confirmed_met": sum(row["verdict"] == "met" for row in met),
                       "unmet_sessions": len(unmet), "detected_unmet": sum(row["verdict"] == "unmet" for row in unmet)}
    for pr in {row["pr_id"] for row in sessions}:
        rows = [row for row in sessions if row["pr_id"] == pr]
        assert len(rows) == 4 and Counter(row["mode"] for row in rows) == {"A": 2, "B": 2}
        assert len({row["head_sha"] for row in rows}) == 1
    panel["median_model_seconds"] = statistics.median(row["seconds"] for row in sessions)
    panel["stored_median_model_seconds"] = read("reports/agent_panel/score.json")["median_seconds"]
    panel["middle_pair_model_seconds"] = sorted(row["seconds"] for row in sessions)[23:25]

    survey = csv_rows("docs/asis_data/survey.csv")
    interviews = csv_rows("docs/asis_data/interviews.csv")
    decisions = csv_rows("bkpussoft-pilot-reports/operation-evidence/decision-log.csv")
    catalog = read("bkpussoft-pilot-reports/codetrust-pilot-evidence/catalog.json")["rows"]
    assert {row["head_sha"] for row in decisions} == {row["head"] for row in catalog}
    pilot = {"catalog_prs": len(catalog), "statements": sum(row["statements"] for row in catalog),
             "trace_links": sum(row["links"] for row in catalog),
             "findings": sum(row["findings"] for row in catalog),
             "median_import_analysis_seconds": statistics.median(row["seconds"] for row in catalog),
             "decision_log_prs": len(decisions), "stored_reviews": sum(int(row["n_reviews"]) for row in decisions),
             "review_events": dict(Counter(row["review_event"] for row in decisions)),
             "submitted_dates_utc": sorted({date[:10] for row in decisions for date in row["review_submitted_at"].split(";")}),
             "old_snapshot_reviews": read("bkpussoft-pilot-reports/operation-evidence/followup-replay.json")["github_submitted_reviews"]}
    output = {
        "head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "python": platform.python_version(), "platform": platform.platform(),
        "llm": llm, "panel": panel, "pilot": pilot,
        "survey": {"forms": len(survey), "roles": dict(Counter(row["S1"] for row in survey)),
                   "S04_median_minutes": statistics.median(float(row["S4"]) for row in survey if row["S4"]),
                   "S06_ticket": sum("Ticket" in row["S6"] for row in survey),
                   "S10_yes": [row["respondent_id"] for row in survey if row["S10"].startswith("Có")],
                   "interview_rows": len(interviews), "interview_sessions": len({row["interview_id"] for row in interviews}),
                   "interview_people": sorted({row["alias"] for row in interviews}),
                   "interview_ticket_notes_are_self_reported": True},
    }
    important = ["papers/2607.02333v1.pdf", "output/report.pdf", "output/slides.pdf",
                 "output/latex/report.tex", "output/latex/slides.tex", "codetrust/server.py", "codetrust/vlp.py",
                 "codetrust/verifier.py", "codetrust/benchmark/run.py", "codetrust/benchmark/run_resumable.py",
                 "docs/asis_data/survey.csv", "docs/asis_data/interviews.csv", "docs/asis_data/process_steps.csv",
                 "output/Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx",
                 "output/02_Mau_quy_trinh_hien_tai_da_dien.docx"]
    output["input_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in important}
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
