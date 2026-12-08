"""Prepare and score the BKplusSoft reviewer study using local JSON records."""

import argparse
from datetime import datetime
import json
from pathlib import Path
from statistics import median


GROUPS = {
    "X": ("P03", "T05", "P13", "P01", "T02", "P06", "T08", "P10", "T11", "T12", "P15"),
    "Y": ("T03", "P07", "T14", "T01", "P02", "T04", "P08", "T09", "P11", "P12", "T16"),
    "Z": ("P04", "T07", "P14", "P05", "T06", "P09", "T10", "T13", "T15", "P16"),
}
DESIGN = (
    ("XA", "YB", "ZC"),
    ("XA", "YC", "ZB"),
    ("YB", "ZA", "XC"),
    ("ZB", "XC", "YA"),
    ("YC", "ZA", "XB"),
    ("ZC", "XB", "YA"),
)
CRITERIA = {
    "P03": "Đăng ký hợp lệ trả 201 và tạo tài khoản chưa kích hoạt.",
    "T03": "Đăng ký trùng địa chỉ email đã chuẩn hóa trả 409.",
    "P04": "Tài khoản chưa kích hoạt, đã ban hoặc sai mật khẩu nhận 401 khi đăng nhập.",
    "T05": "Token hiện tại bị thu hồi sau khi đăng xuất thành công.",
    "P07": "Đổi mật khẩu hợp lệ thu hồi mọi session đang có của tài khoản.",
    "T07": "Mật khẩu hiện tại sai trả 403 và giữ nguyên mật khẩu đang dùng.",
    "P13": "Gán lại cùng một role cho user vẫn trả 204 và danh sách chỉ có một mục.",
    "P14": "Gỡ permission khỏi role làm quyền tương ứng mất hiệu lực.",
    "T14": "Gán permission không tồn tại vào role trả 404.",
}

FEATURE_CRITERIA = {
    1: "GET /health trả 200 khi khởi động API và cấu hình PostgreSQL chạy theo hướng dẫn.",
    2: "Migration tạo bảng định danh và quan hệ có ràng buộc. Session liên kết user và credential được lưu dưới dạng hash.",
    3: "Đăng ký hợp lệ trả 201 và tạo tài khoản chưa kích hoạt. Email trùng bị từ chối.",
    4: "Đăng nhập bằng tài khoản hợp lệ tạo token có thời hạn. Tài khoản chưa kích hoạt hoặc bị ban nhận 401.",
    5: "Đăng xuất thu hồi session hiện tại và token đó không còn truy cập được API.",
    6: "GET /v1/me trả hồ sơ của token hợp lệ, không có password hash. Thiếu token nhận 401.",
    7: "Đổi mật khẩu cần mật khẩu hiện tại hợp lệ và thu hồi các session cũ.",
    8: "CRUD user kiểm tra quyền theo hành động và bảo vệ tài khoản superuser khỏi cập nhật hoặc xóa qua endpoint.",
    9: "Người có quyền có thể kích hoạt hoặc vô hiệu hóa user. Vô hiệu hóa làm session cũ mất hiệu lực.",
    10: "Người có quyền có thể ban hoặc bỏ ban user. Ban làm session cũ mất hiệu lực và chặn đăng nhập.",
    11: "Danh mục role hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa role.",
    12: "Danh mục permission hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa permission.",
    13: "Superuser có thể gán và gỡ role của user. Gán lặp không tạo bản ghi trùng.",
    14: "Superuser có thể gán và gỡ permission của role. Tác động được phản ánh khi tính quyền.",
    15: "GET /v1/me/permissions trả danh sách quyền hiện tại không trùng và trạng thái superuser.",
    16: "Bootstrap tạo một tài khoản quản trị hoạt động từ biến môi trường và email đã tồn tại bị từ chối.",
}



def read(path):
    return json.loads(Path(path).read_text())


def write_new(path, value):
    with path.open("x", encoding="utf-8") as output:
        json.dump(value, output, ensure_ascii=False, indent=2)
        output.write("\n")


def prepare(catalog, destination):
    rows = {f"{'P' if row['repo'] == 'api-python-codebase' else 'T'}{row['number']:02}": row
            for row in catalog["rows"]}
    selected = [pr for ids in GROUPS.values() for pr in ids]
    if len(selected) != len(set(selected)) or set(selected) != set(rows):
        raise ValueError("Study groups must cover every catalog PR exactly once.")
    assignments = []
    samples = {}
    for group, ids in GROUPS.items():
        for pr in ids:
            row = rows[pr]
            samples[pr] = {"set": group, "base": row["base"], "head": row["head"],
                           "url": row["url"], "criterion": CRITERIA.get(pr, FEATURE_CRITERIA[row["number"]])}
    for reviewer, turns in enumerate(DESIGN, 1):
        for turn, (group, mode) in enumerate(turns, 1):
            for pr in GROUPS[group]:
                assignments.append({"reviewer": f"R{reviewer:02}", "turn": turn, "mode": mode, "pr": pr,
                                    "head": samples[pr]["head"], "status": "planned",
                                    "started_at": None, "ended_at": None, "active_seconds": None,
                                    "decision": None, "exclusion_reason": None, "trace": None, "findings": []})
    destination.mkdir(parents=True, exist_ok=False)
    write_new(destination / "assignments.json", {
        "window_seconds": 900, "design_status": "draft", "samples": samples, "sessions": assignments,
    })
    private = destination / "oracle-private"
    private.mkdir(mode=0o700)
    write_new(private / "oracle.json", {
        pr: {"head": sample["head"], "status": "draft", "labels": [],
             "adjudicator": None, "evidence": None, "cases": []}
        for pr, sample in samples.items()
    })
    print(f"{len(samples)} PR, {len(assignments)} phiên dự kiến.")


def ratio(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else None


def oracle_cases(row, head):
    if row.get("head") != head:
        raise ValueError("Oracle head SHA differs from the assigned snapshot.")
    if row.get("status") != "locked":
        return None
    labels = row["labels"]
    if (len(labels) != 2 or len({label["labeler"] for label in labels}) != 2
            or not all(label["labeler"] and label["label"] for label in labels)
            or not row["adjudicator"] or not row["evidence"]):
        raise ValueError("Locked oracle requires two independent labels, adjudicator and evidence.")
    cases = row["cases"]
    ids = {case["id"] for case in cases}
    if len(ids) != len(cases) or any(not all(case.get(k) for k in ("id", "behavior", "path", "evidence"))
                                    for case in cases):
        raise ValueError("Locked oracle cases require unique IDs, behavior, file and evidence.")
    return ids


def session_duration(session):
    start = datetime.fromisoformat(session["started_at"])
    end = datetime.fromisoformat(session["ended_at"])
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Session timestamps require a timezone.")
    active = session["active_seconds"]
    elapsed = (end - start).total_seconds()
    if not isinstance(active, (float, int)) or isinstance(active, bool) or not 0 <= active <= elapsed:
        raise ValueError("Invalid active session time.")
    return active


def tally(session, expected):
    seen = set()
    fp = 0
    for finding in session["findings"]:
        outcome = finding["outcome"]
        if outcome not in {"matched", "false_positive", "duplicate", "unscored"}:
            raise ValueError("Unknown finding outcome.")
        if outcome == "unscored":
            return None
        if outcome == "false_positive":
            fp += 1
        elif finding["oracle_id"] not in expected:
            raise ValueError("Unknown oracle case in session finding.")
        elif outcome == "matched":
            if finding["oracle_id"] in seen:
                raise ValueError("Label repeated matches as duplicate.")
            seen.add(finding["oracle_id"])
    return len(seen), fp, len(expected - seen)


def summarize(study, oracle):
    samples = study["samples"]
    if set(oracle) != set(samples):
        raise ValueError("Oracle and study must refer to the same selected PRs.")
    eligible = {pr: oracle_cases(oracle[pr], sample["head"]) for pr, sample in samples.items()}
    groups = {mode: {"planned": 0, "completed": 0, "timed_out": 0, "excluded": 0,
                     "scored": 0, "times": [], "counts": [0, 0, 0],
                     "trace_correct": 0, "trace_total": 0, "trace_seconds": []} for mode in "ABC"}
    seen = set()
    reviewer_times = {}
    for session in study["sessions"]:
        pr = session["pr"]
        key = session["reviewer"], pr
        if key in seen or session["head"] != samples[pr]["head"]:
            raise ValueError("Duplicate assignment or mismatched session head SHA.")
        seen.add(key)
        group = groups[session["mode"]]
        group["planned"] += 1
        status = session["status"]
        if status == "planned":
            continue
        if status == "excluded":
            if not session["exclusion_reason"]:
                raise ValueError("Excluded sessions require a reason.")
            group["excluded"] += 1
            continue
        if status not in {"completed", "timed_out"} or not session["decision"]:
            raise ValueError("Observed sessions require a supported status and a decision.")
        group[status] += 1
        active = session_duration(session)
        group["times"].append(active)
        if status == "completed":
            reviewer_times.setdefault((session["reviewer"], session["mode"]), []).append(active)
        trace = session.get("trace")
        if trace is not None:
            correct, total, seconds = trace["correct"], trace["total"], trace["seconds"]
            if not (type(correct) is int and type(total) is int and 0 <= correct <= total
                    and type(seconds) in (float, int) and 0 <= seconds <= active):
                raise ValueError("Invalid trace counts or time.")
            group["trace_correct"] += correct
            group["trace_total"] += total
            group["trace_seconds"].append(seconds)
        counts = tally(session, eligible[pr]) if eligible[pr] is not None else None
        if counts is not None:
            group["scored"] += 1
            group["counts"] = [a + b for a, b in zip(group["counts"], counts)]

    for group in groups.values():
        tp, fp, fn = group.pop("counts")
        times = group.pop("times")
        trace_seconds = group.pop("trace_seconds")
        group.update(trace_accuracy=ratio(group["trace_correct"], group["trace_total"]),
                     median_trace_seconds=median(trace_seconds) if trace_seconds else None)
        group.update(tp=tp if group["scored"] else None, fp=fp if group["scored"] else None,
                     fn=fn if group["scored"] else None, precision=ratio(tp, tp + fp),
                     recall=ratio(tp, tp + fn), f1=ratio(2 * tp, 2 * tp + fp + fn),
                     median_active_seconds=median(times) if times else None)
    comparisons = {}
    for mode in "BC":
        deltas = []
        for reviewer in {session["reviewer"] for session in study["sessions"]}:
            baseline = reviewer_times.get((reviewer, "A"), [])
            observed = reviewer_times.get((reviewer, mode), [])
            planned_a = sum(s["reviewer"] == reviewer and s["mode"] == "A" for s in study["sessions"])
            planned_mode = sum(s["reviewer"] == reviewer and s["mode"] == mode for s in study["sessions"])
            if baseline and observed and len(baseline) == planned_a and len(observed) == planned_mode:
                deltas.append(median(observed) - median(baseline))
        comparisons[f"{mode}_minus_A"] = {"reviewer_pairs": len(deltas),
                                             "median_delta_seconds": median(deltas) if deltas else None}
    return {"mode_results": groups, "paired_active_time": comparisons,
            "locked_oracles": sum(cases is not None for cases in eligible.values()),
            "selected_prs": len(samples)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    init = sub.add_parser("prepare")
    init.add_argument("catalog", type=Path)
    init.add_argument("destination", type=Path)
    score = sub.add_parser("score")
    score.add_argument("study", type=Path)
    score.add_argument("oracle", type=Path)
    args = cli.parse_args()
    if args.command == "prepare":
        prepare(read(args.catalog), args.destination)
    else:
        print(json.dumps(summarize(read(args.study), read(args.oracle)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
