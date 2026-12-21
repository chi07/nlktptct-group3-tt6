"""Recalculate submission counts using saved evidence only."""

from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median, quantiles
import re
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
LITERATURE = ROOT / "Reference/Literature_Review"
PILOT = ROOT / "Industrial_Evaluation"
COMPARISON = PILOT / "codetrust-ai-comparison"
OPERATION = PILOT / "operation-evidence"


def read(path):
    return json.loads(path.read_text())


def normalized_title(title):
    text = unicodedata.normalize("NFKC", title).casefold()
    return re.sub(r"[^\w]+", " ", text).strip()


def literature_counts():
    files = [read(LITERATURE / "raw" / f"Q{number}.json") for number in range(1, 10)]
    hits = [item for record in files for source in ("arxiv_top", "openalex_top")
            for item in record[source]]
    deduplicated = {normalized_title(item[1]) for item in hits}
    with (LITERATURE / "included.csv").open(newline="") as manifest:
        included = list(csv.DictReader(manifest))
    database = [row for row in included if row["source"] == "database"]
    for row in database:
        assert normalized_title(row["title"]) in deduplicated, row["key"]
    assert len({normalized_title(row["title"]) for row in included}) == len(included)
    # Round 2 (14/12/2026): Q10-Q11 on hybrid analysis, screened separately.
    second = [read(LITERATURE / "raw" / f"Q{number}.json") for number in (10, 11)]
    second_hits = [item for record in second for source in ("arxiv_top", "openalex_top")
                   for item in record[source]]
    second_titles = {normalized_title(item[1]) for item in second_hits}
    for row in included:
        if row["source"] == "database-q10q11":
            assert normalized_title(row["title"]) in second_titles, row["key"]
    # Round 3 (16/12/2026): Q1-Q11 restricted to IEEE and ACM records in OpenAlex.
    venue = [read(LITERATURE / "raw" / f"venue_Q{number}.json") for number in range(1, 12)]
    venue_hits = [item for record in venue for source in ("ieee_top", "acm_top") for item in record[source]]
    venue_titles = {normalized_title(item[1]) for item in venue_hits}
    with (LITERATURE / "venue_screening.csv").open(newline="") as sheet:
        venue_screening = list(csv.DictReader(sheet))
    venue_kept = {row["key"] for row in venue_screening if row["abstract_decision"] == "include"}
    for row in included:
        if row["source"] == "database-venue":
            assert normalized_title(row["title"]) in venue_titles, row["key"]
            assert row["key"] in venue_kept, row["key"]
    assert venue_kept == {row["key"] for row in included if row["source"] == "database-venue"}
    return {
        "round3_ieee_acm": {
            "reported_hits_by_query": sum(row["ieee_total"] + row["acm_total"] for row in venue),
            "saved_hits": len(venue_hits),
            "new_vs_rounds_1_2": len(venue_screening),
            "kept_after_title": sum(row["title_decision"] == "include" for row in venue_screening),
            "kept_after_abstract": len(venue_kept),
        },
        "reported_hits_by_query": sum(row["openalex_total"] + row["arxiv_total"] for row in files),
        "saved_hits": len(hits),
        "unique_normalized_titles": len(deduplicated),
        "included_sources": dict(Counter(row["source"] for row in included)),
        "round2_q10_q11": {
            "reported_hits_by_query": sum(row["openalex_total"] + row["arxiv_total"] for row in second),
            "saved_hits": len(second_hits),
            "unique_normalized_titles": len(second_titles),
            "new_vs_round1": len(second_titles - deduplicated),
        },
    }


def pilot_counts():
    github = {
        f"{prefix}{row['number']:02}": row
        for language, prefix in (("python", "P"), ("typescript", "T"))
        for row in read(OPERATION / f"github-{language}.json")
    }
    triage = {row["pr"]: row for row in read(COMPARISON / "triage-replay.json")["rows"]}
    catalog = read(PILOT / "codetrust-pilot-evidence/catalog.json")["rows"]
    oracle = read(COMPARISON / "oracle-scores.json")["locked"]
    followup = read(OPERATION / "followup-replay.json")
    rows = followup["rows"]
    assert len(github) == len(triage) == len(catalog) == 32
    assert set(github) == set(triage)
    assert all(row["head"] == github[pr]["headRefOid"] for pr, row in triage.items())
    assert {row["head"] for row in catalog} == {row["head"] for row in triage.values()}
    assert len(rows) == len({row["pr"] for row in rows})
    assert {row["pr"] for row in rows} == {
        pr for pr, row in triage.items() if row["action"] == "collect_additional_evidence"
    }
    for row in rows:
        pr = row["pr"]
        assert row["head"] == triage[pr]["head"]
        assert row["decision"] == oracle.get(pr, {}).get("status", "pending")
    times = [row["verification_ms"] for row in rows if row["decision"] != "pending"]
    assert followup["followup"] == dict(Counter(row["decision"] for row in rows))
    assert followup["verification_ms"]["median"] == median(times)
    assert followup["verification_ms"]["p75"] == quantiles(times, n=4, method="inclusive")[2]

    reviews = {
        mode: {row["pr"]: row for row in read(COMPARISON / filename)}
        for mode, filename in {"A": "review-A.json", "B": "review-B.json",
                                "C*": "review-C-star.json"}.items()
    }
    for mode, records in reviews.items():
        assert set(records) == set(triage), mode
        assert all(records[pr]["head"] == row["head"] for pr, row in triage.items()), mode
        for pr, row in triage.items():
            assert records[pr]["status"] == row["verdicts"][mode], pr
    met = {pr for pr, row in oracle.items() if row["status"] == "met"}
    unmet = {pr for pr, row in oracle.items() if row["status"] == "unmet"}
    assert all(pr in triage and row["head"] == triage[pr]["head"] for pr, row in oracle.items())
    per_mode = {
        mode: {
            "confirmed_met": sum(records[pr]["status"] == "met" for pr in met),
            "detected_unmet": sum(records[pr]["status"] == "unmet" for pr in unmet),
        } for mode, records in reviews.items()
    }
    paired = {
        mode: dict(Counter(
            (("yes" if reviews["A"][pr]["status"] == "met" else "no") + "/" +
             ("yes" if reviews[mode][pr]["status"] == "met" else "no")) for pr in sorted(met)
        )) for mode in ("B", "C*")
    }
    location_matches = {
        mode: {
            pr for pr, row in oracle.items()
            if [records[pr]["trace_path"], records[pr]["trace_line"]] in row["locations"]
        }
        for mode, records in reviews.items()
    }
    paired_locations = {
        mode: {
            "both": len(location_matches["A"] & location_matches[mode]),
            "a_only": sorted(location_matches["A"] - location_matches[mode]),
            "other_only": sorted(location_matches[mode] - location_matches["A"]),
            "neither": len(set(oracle) - (location_matches["A"] | location_matches[mode])),
        }
        for mode in ("B", "C*")
    }
    # The pinned GitHub snapshot predates the 08/12 submission round, so reviews
    # are counted from the decision log and cross-checked with the submit log.
    with (OPERATION / "decision-log.csv").open(newline="") as handle:
        decisions = list(csv.DictReader(handle))
    submit_log = read(OPERATION / "review-submit.json")
    assert {row["pr"] for row in decisions} == set(triage)
    assert all(row["head_sha"] == triage[row["pr"]]["head"] for row in decisions)
    review_ids = [rid for row in decisions for rid in row["review_ids"].split(";") if rid]
    assert len(review_ids) == len(set(review_ids))
    assert len(review_ids) == sum(int(row["n_reviews"]) for row in decisions)
    assert all(entry["http"] == 200 and entry["error"] is None for entry in submit_log.values())
    assert {str(entry["review_id"]) for entry in submit_log.values()} <= set(review_ids)
    return {
        "pinned_prs": len(github),
        "github_states": dict(Counter(row["state"] for row in github.values())),
        "reviews_in_pinned_snapshot": sum(len(row["reviews"]) for row in github.values()),
        "submitted_reviews": len(review_ids),
        "submitted_review_events": dict(Counter(row["review_event"] for row in decisions)),
        "submitted_via_submit_log": len(submit_log),
        "merged": sum(row["mergedAt"] is not None for row in github.values()),
        "followup": followup["followup"],
        "confirmed_oracle_met": len(met),
        "confirmed_oracle_unmet": len(unmet),
        "per_mode": per_mode,
        "paired_confirmation_A_vs_mode": paired,
        "paired_location_A_vs_mode": paired_locations,
        "catalog_by_language": {
            prefix: {
                "prs": sum(pr.startswith(prefix) for pr in github),
                "scorable": sum(pr.startswith(prefix) for pr in oracle),
                "location_matches": {
                    mode: sum(pr.startswith(prefix) for pr in matches)
                    for mode, matches in location_matches.items()
                },
            }
            for prefix in ("P", "T")
        },
    }


def pr100_counts():
    corpus = ROOT / "Experiments/pr100"
    oracle = {row["id"]: row for row in read(corpus / "oracle.json")}
    families = {row["id"]: row["family"] for row in read(corpus / "manifest.json")}
    local_results = read(corpus / "local.json")
    measured = {row["id"]: row for row in local_results["rows"]}
    assert set(oracle) == set(families) == set(measured)
    by_family = {}
    for pr, row in oracle.items():
        expected = {tuple(link) for link in row["trace_targets"]}
        predicted = {tuple(link) for link in measured[pr]["trace_links"]}
        counts = by_family.setdefault(families[pr], Counter())
        counts.update(tp=len(expected & predicted), fp=len(predicted - expected),
                      fn=len(expected - predicted))

    total = sum(by_family.values(), Counter())
    assert all(total[key] == local_results["trace"][key] for key in ("tp", "fp", "fn"))
    leave_one_out = [total - counts for counts in by_family.values()]
    precision = [counts["tp"] / (counts["tp"] + counts["fp"]) for counts in leave_one_out]
    recall = [counts["tp"] / (counts["tp"] + counts["fn"]) for counts in leave_one_out]
    return {
        "trace_by_family": by_family,
        "leave_one_family_out_precision": [min(precision), max(precision)],
        "leave_one_family_out_recall": [min(recall), max(recall)],
    }


if __name__ == "__main__":
    print(json.dumps({"literature": literature_counts(), "pilot": pilot_counts(),
                      "pr100": pr100_counts()}, indent=2))
