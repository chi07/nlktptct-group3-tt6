#!/usr/bin/env python3
"""Tính chỉ số từ CSV bằng Python 3, không cần cài thư viện.

Chạy: python3 Codetrust_RQ3/tinh_ket_qua.py
Đối chiếu JSON đã lưu: python3 Codetrust_RQ3/tinh_ket_qua.py --check

CSV đi kèm là đầu vào của kịch bản giả định. Script phân tích đầu vào,
không chạy review, verifier hoặc CI và không sinh lịch hay nhật ký phiên.
"""

import argparse
import csv
import json
import zipfile
from xml.etree import ElementTree
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean, median


def read_csv(folder, name):
    with (folder / f"{name}.csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def criterion_key(row):
    return row["pr_id"], row["head_sha"], row["criterion_id"]


def index_unique(rows, key, name):
    index = {key(row): row for row in rows}
    if len(index) != len(rows):
        raise ValueError(f"{name} có khóa trùng")
    return index


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def calculate(folder):
    prs = index_unique(read_csv(folder, "prs"), lambda row: row["pr_id"], "prs")
    assignments = index_unique(read_csv(folder, "phan_cong"), lambda row: row["session_id"], "phan_cong")
    criteria = index_unique(read_csv(folder, "criteria"), criterion_key, "criteria")
    oracle = index_unique(read_csv(folder, "oracle"), criterion_key, "oracle")
    verifier = index_unique(
        read_csv(folder, "verifier"), lambda row: (row["session_id"], criterion_key(row)), "verifier"
    )
    contracted = {key for _, key in verifier}
    sessions = index_unique(
        read_csv(folder, "sessions"), lambda row: (row["session_id"], criterion_key(row)), "sessions"
    )
    if criteria.keys() != oracle.keys() or not contracted <= oracle.keys():
        raise ValueError("criteria, oracle và verifier không khớp khóa tiêu chí")
    expected = {
        (sid, key)
        for sid, assignment in assignments.items()
        for key in criteria
        if key[:2] == (assignment["pr_id"], assignment["head_sha"])
    }
    if sessions.keys() != expected or {sid for sid, _ in expected} != assignments.keys():
        raise ValueError("Nhật ký phiên không khớp tiêu chí và lịch phân công")

    for key, criterion in criteria.items():
        pr = prs[key[0]]
        if (key[1], criterion["base_sha"], criterion["requirement_source"]) != (
            pr["head_sha"], pr["base_sha"], pr["ticket_ref"]
        ):
            raise ValueError(f"Thông tin PR không khớp: {key}")

    session_meta = {}
    for (sid, key), row in sessions.items():
        assignment = assignments[sid]
        pr = prs[key[0]]
        if any(row[field] != assignment[field] for field in ("reviewer_id", "mode", "order", "started_at")):
            raise ValueError(f"Nhật ký không khớp phân công: {sid}")
        if any(assignment[field] != pr[field] for field in ("base_sha", "ticket_ref")):
            raise ValueError(f"Phân công không khớp PR: {sid}")
        start = datetime.fromisoformat(row["started_at"])
        end = datetime.fromisoformat(row["ended_at"])
        locked = datetime.fromisoformat(oracle[key]["locked_at"])
        if locked >= start or end - start != timedelta(seconds=int(row["review_seconds"])):
            raise ValueError(f"Mốc thời gian thiếu nhất quán: {sid}, {key}")
        if row["locate_seconds"] and not 0 < int(row["locate_seconds"]) <= int(row["review_seconds"]):
            raise ValueError(f"Thời lượng định vị thiếu nhất quán: {sid}, {key}")
        metadata = (row["session_status"], start, end, row["reviewer_id"])
        if session_meta.setdefault(sid, metadata) != metadata:
            raise ValueError(f"Các dòng cùng phiên có thông tin khác nhau: {sid}")

    def truth(row):
        return oracle[criterion_key(row)]["adjudicated_label"]

    def located(row):
        reference = oracle[criterion_key(row)]
        return bool(reference["evidence_path"] and row["locate_seconds"]) and (
            row["evidence_path"], row["evidence_line"]
        ) == (reference["evidence_path"], reference["evidence_lines"])

    branch_rows = {
        mode: [row for row in sessions.values() if row["mode"] == mode] for mode in ("A", "B")
    }
    counts = {}
    positive = {}
    per_reviewer = {}
    penalized = {}

    for mode, rows in branch_rows.items():
        eligible = [row for row in rows if truth(row) != "pending"]
        positive[mode] = [row for row in eligible if truth(row) == "unmet"]
        negatives = [row for row in eligible if truth(row) == "met"]
        correct = sum(located(row) for row in eligible)
        errors = sum(row["location_status"] == "tool_error" for row in eligible)
        tp = sum(row["verdict"] == "unmet" for row in positive[mode])
        fp = sum(row["verdict"] == "unmet" for row in negatives)
        counts[mode] = dict(
            started=len(rows), eligible=len(eligible), pending_oracle_attempts=len(rows) - len(eligible),
            tool_errors=errors, located=correct, tp=tp, fp=fp, fn=len(positive[mode]) - tp,
            tn=sum(row["verdict"] == "met" for row in negatives),
            abstain=sum(row["verdict"] == "pending" for row in eligible),
            location_accuracy=rate(correct, len(eligible) - errors),
            accuracy_with_errors=rate(correct, len(eligible)),
            precision=rate(tp, tp + fp), recall=rate(tp, len(positive[mode])),
        )

    for reviewer in dict.fromkeys(row["reviewer_id"] for row in assignments.values()):
        rows_by_mode = [
            [row for row in rows if row["reviewer_id"] == reviewer and truth(row) != "pending"]
            for rows in branch_rows.values()
        ]
        times = [[int(row["locate_seconds"]) for row in rows if located(row)] for rows in rows_by_mode]
        if all(times):
            a, b = map(median, times)
            per_reviewer[reviewer] = (a - b) / a
        if all(rows_by_mode):
            a, b = [
                median(int(row["locate_seconds"]) if located(row) else 900 for row in rows)
                for rows in rows_by_mode
            ]
            penalized[reviewer] = (a - b) / a

    def recall(rows):
        return rate(sum(row["verdict"] == "unmet" for row in rows), len(rows))

    drop_family = {
        family: {
            mode: recall([row for row in rows if criteria[criterion_key(row)]["assignment_group"] != family])
            for mode, rows in positive.items()
        }
        for family in dict.fromkeys(row["assignment_group"] for row in criteria.values())
    }
    paired = []
    for pr_id in prs:
        a, b = [recall([row for row in rows if row["pr_id"] == pr_id]) for rows in positive.values()]
        if a is not None and b is not None:
            paired.append(b - a)

    expected_verifier = {
        (sid, key) for (sid, key), row in sessions.items()
        if row["mode"] == "B" and key in contracted
    }
    if verifier.keys() != expected_verifier:
        raise ValueError("verifier thiếu hoặc thừa bản ghi cho phiên B")
    fields = ("verifier_status", "decision_before_check", "decision_after_check", "verifier_seconds")
    for session_key, reference in verifier.items():
        row = sessions[session_key]
        if any(row[field] != reference[field] for field in fields):
            raise ValueError(f"verifier không khớp nhật ký phiên: {session_key}")
    first_b = {}
    for row in sorted(branch_rows["B"], key=lambda row: datetime.fromisoformat(row["started_at"])):
        key = criterion_key(row)
        if key in contracted:
            first_b.setdefault(key, row)
    statuses, distinct, turns = Counter(), Counter(), Counter()
    incomplete = 0

    def decision_change(row):
        before, after = row["decision_before_check"], row["decision_after_check"]
        if {before, after} <= {"met", "unmet"} and row["verifier_status"] in {"counterexample", "no_counterexample_found"}:
            if row["verdict"] != after:
                raise ValueError(f"Phán quyết không khớp quyết định sau: {row['session_id']}")
            if before == after:
                return "unchanged"
            return "corrected" if after == truth(row) else "worsened"
        return None

    for row in first_b.values():
        statuses[row["verifier_status"]] += 1
        change = decision_change(row)
        if change:
            distinct[change] += 1
        elif row["verifier_status"] in {"counterexample", "no_counterexample_found"}:
            incomplete += 1
    for row in branch_rows["B"]:
        change = decision_change(row)
        if change:
            turns[change] += 1

    first_labels = Counter(row["labeler_1"] for row in oracle.values())
    second_labels = Counter(row["labeler_2"] for row in oracle.values())
    agreed = sum(row["labeler_1"] == row["labeler_2"] for row in oracle.values())
    total = len(oracle)
    observed = rate(agreed, total)
    chance = rate(sum(n * second_labels[label] for label, n in first_labels.items()), total ** 2)

    return dict(
        rq1_drop_reviewer={
            reviewer: median(values) if (values := [v for k, v in per_reviewer.items() if k != reviewer]) else None
            for reviewer in per_reviewer
        },
        rq2_recall_drop_family=drop_family,
        session_status=Counter(metadata[0] for metadata in session_meta.values()),
        pending_criteria=sum(row["adjudicated_label"] == "pending" for row in oracle.values()),
        oracle_agreement=dict(
            total=total, agreed=agreed, labeler_1=first_labels, labeler_2=second_labels,
            observed=observed, expected=chance,
            cohen_kappa=rate(observed - chance, 1 - chance) if chance is not None else None,
        ),
        criterion_counts=counts,
        rq1_reduction=dict(by_reviewer=per_reviewer, median=median(per_reviewer.values()) if per_reviewer else None),
        rq1_penalized=dict(by_reviewer=penalized, median=median(penalized.values()) if penalized else None),
        rq2_paired_prs=len(paired), rq2_mean_recall_delta=mean(paired) if paired else None,
        rq3_status=statuses, verifier_status_all_b=Counter(row["verifier_status"] for row in verifier.values()),
        rq3_incomplete_pairs=incomplete, rq3_turns=turns, rq3_distinct=distinct,
        rq3_n=sum(distinct.values()), rq3_minimum_sample_met=sum(distinct.values()) >= 10,
    )


def check_report(path, folder, result):
    with zipfile.ZipFile(path) as document:
        xml = ElementTree.fromstring(document.read("word/document.xml"))
    paragraphs = [
        "".join(node.text or "" for node in p.findall(".//{*}t"))
        for p in xml.findall(".//{*}p")
    ]
    def pct(value):
        return f"{value:.1%}".replace(".", ",")

    def require(fragment, paragraph):
        if fragment not in paragraphs[paragraph]:
            raise ValueError(f"Báo cáo lệch CSV: đoạn {paragraph + 1} thiếu {fragment!r}")

    a, b = (result["criterion_counts"][mode] for mode in ("A", "B"))
    for index, branch in ((66, a), (73, b)):
        for offset, field in enumerate(("tp", "fp", "fn", "tn")):
            if paragraphs[index + offset] != str(branch[field]):
                raise ValueError(f"Báo cáo lệch CSV ở ô {field}")
        require(pct(branch["recall"]), index + 4)
        require(pct(branch["precision"]), index + 5)
        require(f'{branch["located"]}/{branch["eligible"]}', 9)
    require(pct(result["rq1_reduction"]["median"]), 9)
    for value in (min(result["rq1_drop_reviewer"].values()), max(result["rq1_drop_reviewer"].values())):
        require(pct(value), 56)
    for index in (38, 42, 46, 50):
        reviewer = paragraphs[index]
        require(pct(result["rq1_reduction"]["by_reviewer"][reviewer]), index + 3)
    for reviewer in ("labeler_1", "labeler_2"):
        labels = result["oracle_agreement"][reviewer]
        require(", ".join(str(labels[label]) for label in ("met", "unmet", "pending")), 29)
    delta = f'{100 * (b["recall"] - a["recall"]):.1f}'.replace(".", ",")
    require(f"{delta} điểm phần trăm", 81)
    agreement = result["oracle_agreement"]
    require(f'{agreement["agreed"]}/{agreement["total"]}', 29)
    require(f'{agreement["cohen_kappa"]:.2f}'.replace(".", ","), 30)
    require(f'{result["rq3_n"]} tiêu chí', 175)
    require(f'{result["rq3_status"].get("no_counterexample_found", 0)} ca', 168)
    require(f'{result["rq3_status"].get("tool_error", 0)} lỗi verifier', 171)
    for field, label in (("corrected", "lượt đổi đúng"), ("unchanged", "lượt giữ nguyên")):
        require(f'{result["rq3_distinct"].get(field, 0)} {label}', 175)
    require(f'{result["verifier_status_all_b"].get("not_run", 0)} lượt B còn lại', 175)
    sample_id = paragraphs[125].split(",")[0]
    sample = next(
        row for row in read_csv(folder, "sessions")
        if row["session_id"] == sample_id and row["decision_after_check"]
    )
    require(f'{sample["locate_seconds"]} giây', 102)
    require(f'{sample["locate_seconds"]} giây', 127)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Đối chiếu với JSON đã lưu")
    mode.add_argument("--write", action="store_true", help="Ghi lại JSON từ CSV")
    parser.add_argument("--report-docx", type=Path, help="Kèm bản Word gốc khi kiểm tra")
    args = parser.parse_args()
    if args.report_docx and not args.check:
        parser.error("--report-docx cần --check")
    folder = Path(__file__).resolve().parent / "ket_qua"
    output = folder / "ket_qua_pilot.json"
    result = calculate(folder)
    if args.check:
        if json.loads(output.read_text(encoding="utf-8")) != result:
            parser.exit(1, "JSON đã lưu khác kết quả tính từ CSV.\n")
        if args.report_docx:
            check_report(args.report_docx, folder, result)
        print("JSON đã lưu khớp kết quả tính từ CSV.")
    elif args.write:
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
