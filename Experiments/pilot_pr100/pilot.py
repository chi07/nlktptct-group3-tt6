"""Human A/B pilot on 12 PR100 cases, for reviewers outside BKplusSoft.

  build   <kit> RV1 RV2 [RV3 RV4]   lock the PR set, schedule, criteria and oracle
  session <kit> <session_id>        run one timed session; the tool records all timestamps
  score   <kit>                     verify the lock, assemble sessions.csv, run the locked scorer

PRs come from the team's synthetic PR100 corpus, so no company code is involved.
The oracle stays in <kit>/coordinator and is never read by `session`.
"""
import argparse
import os
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Code"), str(ROOT / "Experiments")]
CORPUS = Path(os.environ.get("PILOT_CORPUS", ROOT / "Experiments/pr100")).resolve()
CAP = 900
# Fixed before any participant: 3 threshold defects, 3 threshold clean, 3 other defects, 3 other clean.
SELECTION = {"pr-006": "threshold", "pr-036": "threshold", "pr-066": "threshold",
             "pr-019": "threshold", "pr-049": "threshold", "pr-079": "threshold",
             "pr-024": "logic", "pr-057": "logic", "pr-085": "logic",
             "pr-098": "logic", "pr-040": "logic", "pr-090": "logic"}
LOCKED = ["prs.csv", "schedule.csv", "criteria.csv", "oracle.csv"]
SESSION_FIELDS = ["session_id", "criterion_id", "pr_id", "head_sha", "reviewer_id", "mode", "order",
                  "session_status", "locate_seconds", "evidence_path", "evidence_line", "verdict",
                  "decision_before_check", "decision_after_check", "verifier_status"]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_csv(path, rows, fields=None):
    with open(path, "w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def clone(dest):
    subprocess.run(["git", "clone", "-q", str(next(CORPUS.glob("*.bundle"))), str(dest)], check=True)
    return dest


def build(kit, reviewers):
    from prepare_human_pilot import assignments
    manifest = {r["id"]: r for r in json.loads((CORPUS / "manifest.json").read_text())}
    oracle = {r["id"]: r for r in json.loads((CORPUS / "oracle.json").read_text())}
    coordinator = kit / "coordinator"
    coordinator.mkdir(parents=True, exist_ok=False)
    prs, criteria, truth = [], [], []
    locked_at = now()
    grouped = {r["id"]: r["group"] for r in manifest.values() if r.get("group")}
    for pr_id, group in (grouped or SELECTION).items():
        case, label = manifest[pr_id], oracle[pr_id]
        targets = [t for t in label["trace_targets"] if t[0] == 0]
        path = targets[0][1]
        prs.append({"pr_id": pr_id, "base_sha": case["base"], "head_sha": case["head"],
                    "ticket_ref": pr_id, "language": "Python", "difficulty": group})
        criteria.append({"pr_id": pr_id, "head_sha": case["head"], "criterion_id": "c1", "base_sha": case["base"],
                         "requirement_source": f"{CORPUS.name} manifest prompt", "assignment_group": group,
                         "criterion": case["prompt"], "branch": case["branch"]})
        truth.append({"pr_id": pr_id, "head_sha": case["head"], "criterion_id": "c1", "evidence_path": path,
                      "evidence_lines": ",".join(str(t[2]) for t in targets if t[1] == path),
                      "locked_at": locked_at, "adjudicated_label": "unmet" if label["kind"] else "met",
                      "defect_kind": label["kind"] or ""})
    write_csv(coordinator / "prs.csv", prs)
    write_csv(coordinator / "schedule.csv", assignments(prs, reviewers))
    write_csv(coordinator / "criteria.csv", criteria)
    write_csv(coordinator / "oracle.csv", truth)
    lock = {name: sha256(coordinator / name) for name in LOCKED}
    lock["pilot.py"] = sha256(__file__)
    lock["score_human_pilot.py"] = sha256(ROOT / "Experiments/score_human_pilot.py")
    lock["locked_at"] = locked_at
    (coordinator / "LOCK.json").write_text(json.dumps(lock, indent=2) + "\n")
    (kit / "logs").mkdir()
    print(f"Locked {len(prs)} PRs for {len(reviewers)} reviewers. Commit {coordinator}/LOCK.json before the first session.")


def ask(prompt, allowed=None):
    while True:
        answer = input(prompt).strip()
        if allowed is None or answer in allowed:
            return answer
        print(f"  Chọn một trong: {', '.join(sorted(allowed))}")


def codetrust_view(repo, case, criterion):
    import server
    from benchmark.pr_run import load_snapshot
    imported = load_snapshot(repo, {"id": case["pr_id"], "title": "pilot", "base": case["base_sha"], "head": case["head_sha"]})
    review = server.analyze_pr({"snapshot_id": imported["id"], "prompt": criterion, "prompt_source": "original",
                                "allow_external_ai": False, "ai_generated_files": [f["path"] for f in imported["files"]]})
    print("\n--- CodeTrust (chạy cục bộ) ---")
    for link in review["trace_links"]:
        print(f"  Liên kết gợi ý: {link['path']}:{link['line']}  (score {link['score']}, từ chung {', '.join(link['overlap_terms'])})")
    for finding in review["findings"][:5]:
        print(f"  Câu hỏi: {finding['question']}")
    for statement in review["statements"]:
        if statement.get("ai_generated_scope") and statement.get("in_diff"):
            print(f"  {statement['path']}:{statement['line']}  {statement['text']}")


def run_contract(workspace, path, changed):
    import verifier
    while not (workspace / path).is_file():
        path = ask(f"  Tệp cần kiểm ({', '.join(changed)}): ", set(changed))
    function = ask("  Tên hàm cần kiểm (Enter để bỏ qua): ")
    post = function and ask("  Hậu điều kiện, ví dụ __return__ == (quantity >= 1): ")
    if not post:
        return "not_run"
    try:
        contract = verifier.validate_contract("", post, [])
    except ValueError as error:
        print(f"  Hợp đồng không hợp lệ: {error}")
        return "invalid_contract"
    content = (workspace / path).read_text(encoding="utf-8")
    result = verifier.run_check([{"path": path, "content": content}], path, function, contract=contract)
    print(f"  CrossHair: {result['status']} {result.get('call') or ''}")
    return result["status"]


def session(kit, session_id):
    log_path = kit / "logs" / f"{session_id}.json"
    if log_path.exists():
        raise SystemExit(f"{session_id} đã có log; không chạy lại.")
    plan = {r["session_id"]: r for r in read_csv(kit / "coordinator/schedule.csv")}[session_id]
    criterion = {r["pr_id"]: r for r in read_csv(kit / "coordinator/criteria.csv")}[plan["pr_id"]]
    events = [{"event": "opened", "at": now()}]
    with tempfile.TemporaryDirectory() as tmp:
        repo = clone(Path(tmp) / "repo")
        subprocess.run(["git", "-C", str(repo), "checkout", "-q", plan["head_sha"]], check=True)
        workspace = kit / "workspace" / session_id
        workspace.mkdir(parents=True, exist_ok=True)
        changed = subprocess.check_output(["git", "-C", str(repo), "diff", "--name-only", plan["base_sha"], plan["head_sha"]], text=True).split()
        for path in changed:
            (workspace / path).parent.mkdir(parents=True, exist_ok=True)
            (workspace / path).write_text((repo / path).read_text(encoding="utf-8"), encoding="utf-8")
        (workspace / "PR.diff").write_text(subprocess.check_output(["git", "-C", str(repo), "diff", plan["base_sha"], plan["head_sha"]], text=True), encoding="utf-8")
        print(f"\nPhiên {session_id} · chế độ {plan['mode']} · {plan['pr_id']}")
        print(f"Tiêu chí: {criterion['criterion']}")
        print(f"Mã và diff: {workspace}")
        ask("Nhấn Enter khi sẵn sàng; đồng hồ bắt đầu ngay sau đó. ")
        start = time.monotonic()
        events.append({"event": "start", "at": now()})
        if plan["mode"] == "B":
            codetrust_view(repo, plan, criterion["criterion"])
            events.append({"event": "codetrust_shown", "at": now(), "t": round(time.monotonic() - start, 3)})
        location = ask("\nDòng thể hiện tiêu chí, dạng path:line (Enter nếu không tìm được): ")
        locate_seconds = round(time.monotonic() - start, 3)
        events.append({"event": "located", "at": now(), "t": locate_seconds, "value": location})
        before = after = status = ""
        verdict = ask("Kết luận (met/unmet/abstain): ", {"met", "unmet", "abstain"})
        if plan["mode"] == "B":
            before = verdict
            status = run_contract(workspace, location.split(":")[0] if ":" in location else changed[0], changed)
            events.append({"event": "verifier", "at": now(), "t": round(time.monotonic() - start, 3), "status": status})
            if status != "not_run":
                verdict = after = ask("Kết luận sau khi kiểm (met/unmet/abstain): ", {"met", "unmet", "abstain"})
            else:
                before = ""
        total = round(time.monotonic() - start, 3)
        events.append({"event": "closed", "at": now(), "t": total})
    path, _, line = location.partition(":")
    timed_out = total > CAP
    row = {**{k: plan[k] for k in ("session_id", "pr_id", "head_sha", "reviewer_id", "mode", "order")},
           "criterion_id": "c1", "session_status": "timeout" if timed_out else "complete",
           "locate_seconds": "" if timed_out or not line.strip().isdigit() else str(min(locate_seconds, CAP)),
           "evidence_path": path.strip() if line.strip().isdigit() else "",
           "evidence_line": line.strip() if line.strip().isdigit() else "",
           "verdict": verdict, "decision_before_check": before, "decision_after_check": after,
           "verifier_status": status}
    log_path.write_text(json.dumps({"row": row, "events": events, "tool": "pilot.py", "tool_sha256": sha256(__file__)},
                                   ensure_ascii=False, indent=2) + "\n")
    print(f"Đã ghi {log_path}")


def score(kit):
    from score_human_pilot import score as locked_score
    coordinator = kit / "coordinator"
    lock = json.loads((coordinator / "LOCK.json").read_text())
    for name in LOCKED:
        if sha256(coordinator / name) != lock[name]:
            raise SystemExit(f"{name} đã thay đổi sau khi khóa.")
    if sha256(ROOT / "Experiments/score_human_pilot.py") != lock["score_human_pilot.py"]:
        raise SystemExit("Bộ chấm đã thay đổi sau khi khóa.")
    schedule = read_csv(coordinator / "schedule.csv")
    logs = {p.stem: json.loads(p.read_text()) for p in sorted((kit / "logs").glob("*.json"))}
    rows = []
    for plan in schedule:
        if plan["session_id"] in logs:
            rows.append(logs[plan["session_id"]]["row"])
        else:
            rows.append({**{k: plan[k] for k in ("session_id", "pr_id", "head_sha", "reviewer_id", "mode", "order")},
                         **{k: "" for k in SESSION_FIELDS}, "session_id": plan["session_id"], "pr_id": plan["pr_id"],
                         "head_sha": plan["head_sha"], "reviewer_id": plan["reviewer_id"], "mode": plan["mode"],
                         "order": plan["order"], "criterion_id": "c1", "session_status": "absent"})
    write_csv(kit / "sessions.csv", rows, SESSION_FIELDS)
    result = locked_score(schedule, rows, read_csv(coordinator / "oracle.csv"), read_csv(coordinator / "criteria.csv"))
    result["log_sha256"] = {sid: sha256(kit / "logs" / f"{sid}.json") for sid in logs}
    (kit / "result.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("session_status", "criterion_counts", "rq1_reduction", "rq3_n", "rq3_minimum_sample_met")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["build", "session", "score"])
    parser.add_argument("kit", type=Path)
    parser.add_argument("args", nargs="*")
    a = parser.parse_args()
    if a.command == "build":
        build(a.kit, a.args)
    elif a.command == "session":
        session(a.kit, a.args[0])
    else:
        score(a.kit)
