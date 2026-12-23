"""Recompute the four evidence checks from the frozen TT6 submission."""
import argparse
import csv
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from verify_submission_evidence import normalized_title

ROOT = Path(__file__).resolve().parents[1]


def records(path):
    with (ROOT / path).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def search_depth():
    ranks = defaultdict(dict)
    for path in sorted((ROOT / "Reference/Literature_Review/raw").glob("Q*.json")):
        query = json.loads(path.read_text())
        for source in ("arxiv_top", "openalex_top"):
            for rank, (_, title, *_) in enumerate(query[source], 1):
                by_source = ranks[normalized_title(title)]
                by_source[source] = min(rank, by_source.get(source, rank))
    selected = records("Reference/Literature_Review/included.csv")
    keys = {normalized_title(r["title"]): r["key"] for r in selected if r["source"] != "snowballing"}
    for depth in (5, 10, 15, 20, 25):
        pool = {title for title, sources in ranks.items() if min(sources.values()) <= depth}
        print("Top", depth, "titles", len(pool), "retained", len(pool & keys.keys()),
              "missing", sorted(keys[t] for t in keys.keys() - pool))
    print("Sources of retained titles", Counter(tuple(sorted(ranks[t])) for t in keys))


def screening():
    rows = records("Reference/Literature_Review/screening_reconciliation.csv")
    print("Screening", Counter((r["round1"], r["round2"], r["final"]) for r in rows))
    additions = [r["record_id"] for r in rows if r["round1"] == "exclude" and r["final"] == "include"]
    print("Added", additions)


def worksheet(book, number):
    # The supplied workbook stores text inline. Preserve empty cells by column.
    sheet = ElementTree.fromstring(book.read(f"xl/worksheets/sheet{number}.xml"))
    for row in sheet.findall(".//{*}row"):
        if int(row.get("r")) > 4:
            yield {cell.get("r")[0]: "".join(cell.itertext()) for cell in row}


def survey():
    with ZipFile(ROOT / "Industrial_Evaluation/Survey/Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx") as book:
        forms = list(worksheet(book, 2))
        events = list(worksheet(book, 4))
    print("S5", Counter(r["G"] for r in forms), "S6 ticket", sum("Ticket" in r["H"] for r in forms))
    print("S10", [r["A"] for r in forms if r["L"].startswith("Có")])
    print("S11", Counter(r["M"].split(" (")[0] for r in forms))
    for column in "FIJKN":
        values = [float(r[column]) for r in forms if r.get(column)]
        print(column, len(values), statistics.quantiles(values, n=4))
    for label, roles in (("review", {"Tech lead", "Reviewer"}), ("author", {"Tác giả PR"})):
        group = [r for r in forms if r["C"] in roles]
        print(label, len(group), "S04/S07/S09 medians",
              [statistics.median(float(r[c]) for r in group) for c in "FIK"])
    for column in "FIK":
        values = [float(r[column]) for r in forms if r.get(column)]
        medians = [statistics.median(values[:i] + values[i+1:]) for i in range(len(values))]
        print("Drop one respondent", column, min(medians), max(medians))
    opened = {}
    for row in events:
        time = datetime.fromisoformat(row["E"])
        key = row["A"]
        if row["D"] == "Mở PR":
            opened[key] = time
        else:
            print(key, row["D"], round((time - opened[key]).total_seconds() / 3600, 3), "h")


def panel():
    pairs = defaultdict(list)
    with (ROOT / "Experiments/agent_panel/sessions.jsonl").open() as stream:
        for session in map(json.loads, stream):
            pairs[session["pr_id"]].append(session)
    differences = []
    for pr, rows in sorted(pairs.items()):
        if (len({r["reviewer_id"] for r in rows}) != 4
                or len({(r["head_sha"], r["oracle"]) for r in rows}) != 1
                or Counter(r["mode"] for r in rows) != {"A": 2, "B": 2}):
            raise ValueError(f"Unpaired panel data for {pr}")
        label = rows[0]["oracle"]
        if label is None:
            continue
        correct = Counter(r["mode"] for r in rows if r["verdict"] == label)
        differences.append((correct["B"] - correct["A"]) / 2)
        print(pr, label, correct["A"], correct["B"])
    print("Mean B-A", statistics.mean(differences))
    sensitivity = [statistics.mean(differences[:i] + differences[i+1:]) for i in range(len(differences))]
    print("Leave one PR out", min(sensitivity), max(sensitivity))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-survey", action="store_true", help="audit the locally retained survey workbook")
    args = parser.parse_args()
    search_depth()
    screening()
    if args.local_survey:
        try:
            survey()
        except FileNotFoundError:
            parser.error("The original survey workbook is required for --local-survey.")
    panel()
