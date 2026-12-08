"""Chỉ số hiện trạng review từ GitHub, chạy khi BKplusSoft cấp quyền đọc kho.

Dùng: python3 docs/asis_metrics.py OWNER/REPO [--since 2026-11-01] > asis_metrics.json
Cần `gh` đã đăng nhập. Chỉ đọc metadata (thời điểm, trạng thái review, số comment), không tải mã.
"""
import argparse, json, statistics, subprocess
from datetime import datetime

def gh(path):
    out = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out.replace("][", ","))

def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("--since", default="1970-01-01")
    a = ap.parse_args()
    rows = []
    for pr in gh(f"repos/{a.repo}/pulls?state=all&per_page=100"):
        if pr["created_at"] < a.since: continue
        rev = gh(f"repos/{a.repo}/pulls/{pr['number']}/reviews?per_page=100")
        first = min((ts(r["submitted_at"]) for r in rev if r.get("submitted_at")), default=None)
        approve = min((ts(r["submitted_at"]) for r in rev if r["state"] == "APPROVED"), default=None)
        created = ts(pr["created_at"])
        rows.append({"number": pr["number"], "created_at": pr["created_at"], "merged": bool(pr.get("merged_at")),
                     "reviews": len(rev), "changes_requested": sum(r["state"] == "CHANGES_REQUESTED" for r in rev),
                     "hours_to_first_review": first and round((first - created).total_seconds() / 3600, 2),
                     "hours_to_approve": approve and round((approve - created).total_seconds() / 3600, 2)})
    def med(k):
        v = [r[k] for r in rows if r[k] is not None]; return {"n": len(v), "median": statistics.median(v) if v else None}
    print(json.dumps({"repo": a.repo, "since": a.since, "n_prs": len(rows), "merged": sum(r["merged"] for r in rows),
                      "hours_to_first_review": med("hours_to_first_review"), "hours_to_approve": med("hours_to_approve"),
                      "reviews_per_pr": med("reviews"), "rows": rows}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
