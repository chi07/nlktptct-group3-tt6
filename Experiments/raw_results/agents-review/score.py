"""Score the 4-agent panel against the locked PR100 oracle. Agent output only; not human data.
Run: .venv/bin/python Experiments/raw_results/agents-review/score.py   (writes <run>/result.json beside this script)
"""
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path[:0] = [str(ROOT / "Experiments/pilot_pr100"), str(ROOT / "Code")]
import os  # noqa: E402
import pilot  # noqa: E402

RUN = os.environ.get("PILOT_RUN", "pr100")
HERE = BASE / RUN
import verifier  # noqa: E402


def ratio(a, b):
    return round(a / b, 3) if b else None


def kappa(pairs):
    if not pairs:
        return None
    observed = sum(a == b for a, b in pairs) / len(pairs)
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(left[k] * right[k] for k in left) / len(pairs) ** 2
    return None if expected == 1 else round((observed - expected) / (1 - expected), 3)


def main():
    coordinator = HERE / "kit/coordinator"
    lock = json.loads((coordinator / "LOCK.json").read_text())
    for name in pilot.LOCKED:
        if pilot.sha256(coordinator / name) != lock[name]:
            raise SystemExit(f"{name} đã thay đổi sau khi khóa.")
    schedule = pilot.read_csv(coordinator / "schedule.csv")
    truth = {r["pr_id"]: r for r in pilot.read_csv(coordinator / "oracle.csv")}
    sessions, missing = [], []
    with tempfile.TemporaryDirectory() as tmp:
        repo = pilot.clone(Path(tmp) / "repo")
        for row in schedule:
            row = {**row, "base_sha": row["base_sha"]}
            path = HERE / "answers" / row["reviewer_id"] / f"{row['session_id']}.json"
            if not path.is_file():
                missing.append(row["session_id"])
                continue
            answer = json.loads(path.read_text())
            t = truth[row["pr_id"]]
            file, _, line = str(answer.get("evidence", "")).partition(":")
            located = file == t["evidence_path"] and line.strip().isdigit() and int(line) in {int(x) for x in t["evidence_lines"].split(",")}
            status, reason = "", ""
            contract = answer.get("contract") or {}
            if row["mode"] == "B":
                status = "not_run"
                if contract.get("function") and contract.get("post"):
                    target = file if file else t["evidence_path"]
                    try:
                        git = lambda *a: subprocess.check_output(["git", "-C", str(repo), *a], text=True)
                        files = [{"path": p, "content": git("show", f"{row['head_sha']}:{p}")}
                                 for p in git("diff", "--name-only", row["base_sha"], row["head_sha"]).split()]
                        result = verifier.run_check(files, target, contract["function"],
                                                    contract=verifier.validate_contract("", contract["post"], []))
                        status, reason = result["status"], result.get("reason") or ""
                    except (ValueError, subprocess.CalledProcessError):
                        status = "invalid_contract"
            sessions.append({**{k: row[k] for k in ("session_id", "reviewer_id", "mode", "pr_id")},
                             "group": next(r["assignment_group"] for r in pilot.read_csv(coordinator / "criteria.csv") if r["pr_id"] == row["pr_id"]),
                             "oracle": t["adjudicated_label"], "verdict": answer.get("verdict"), "evidence": answer.get("evidence", ""),
                             "located": located, "contract": contract, "verifier_status": status, "verifier_reason": reason})
    modes = {}
    for mode in "AB":
        s = [x for x in sessions if x["mode"] == mode]
        tp = sum(x["verdict"] == "unmet" and x["oracle"] == "unmet" for x in s)
        fp = sum(x["verdict"] == "unmet" and x["oracle"] == "met" for x in s)
        fn = sum(x["verdict"] != "unmet" and x["oracle"] == "unmet" for x in s)
        modes[mode] = {"n": len(s), "located": sum(x["located"] for x in s), "location_accuracy": ratio(sum(x["located"] for x in s), len(s)),
                       "correct_verdict": sum(x["verdict"] == x["oracle"] for x in s), "abstain": sum(x["verdict"] == "abstain" for x in s),
                       "unmet_tp": tp, "unmet_fp": fp, "unmet_fn": fn, "unmet_recall": ratio(tp, tp + fn), "unmet_precision": ratio(tp, tp + fp)}
    by_pr = defaultdict(list)
    for x in sessions:
        by_pr[x["pr_id"], x["mode"]].append(x["verdict"])
    pairs = {m: [tuple(v) for (p, mm), v in sorted(by_pr.items()) if mm == m and len(v) == 2] for m in "AB"}
    verifier_summary = Counter((x["oracle"], x["verifier_status"]) for x in sessions if x["mode"] == "B")
    result = {"note": f"Panel 4 agent AI (Claude, subagent) trên 12 PR tổng hợp {RUN}; không phải reviewer người. Oracle là nhãn tác giả PR100.",
              "sessions": len(sessions), "missing": missing, "by_mode": modes,
              "pair_agreement": {m: {"pairs": len(p), "agree": sum(a == b for a, b in p), "cohen_kappa": kappa(p)} for m, p in pairs.items()},
              "verifier_by_oracle": {f"{o}/{s}": n for (o, s), n in sorted(verifier_summary.items())},
              "rows": sessions}
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("sessions", "missing", "by_mode", "pair_agreement", "verifier_by_oracle")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
