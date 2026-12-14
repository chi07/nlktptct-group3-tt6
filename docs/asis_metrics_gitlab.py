"""Chỉ số hiện trạng review từ GitLab (API v4), để tính lại baseline 28 MR khi BKplusSoft cấp quyền đọc.

Dùng:
    CODETRUST_GITLAB_TOKEN=... python3 docs/asis_metrics_gitlab.py \
        --base https://gitlab.company.local --project nhom/du-an \
        --since 2026-10-01 --until 2026-11-15 > asis_metrics_gitlab.json

Chỉ đọc metadata của merge request và ghi chú (thời điểm, tác giả, sự kiện approve). Không tải mã.
Mốc "review đầu" là lần sớm nhất trong: ghi chú không phải hệ thống của người khác tác giả, hoặc
sự kiện approve. Mốc "approve" là sự kiện approve đầu tiên. Thời gian tính bằng giờ, gồm cả chờ.
Tứ phân vị dùng phương pháp exclusive của Python, như baseline trong báo cáo.
"""
import argparse
import json
import os
import statistics
import sys
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import quote, urlencode

APPROVAL_BODIES = ("approved this merge request",)


def ts(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")) if text else None


def hours(start, end):
    return round((end - start).total_seconds() / 3600, 2) if start and end else None


def mr_row(mr, notes):
    """One MR plus its notes -> timing row. Pure function, unit-tested without network."""
    created = ts(mr["created_at"])
    author = (mr.get("author") or {}).get("id")
    approvals = [ts(n["created_at"]) for n in notes
                 if n.get("system") and n.get("body", "").strip().lower().startswith(APPROVAL_BODIES)]
    comments = [ts(n["created_at"]) for n in notes
                if not n.get("system") and (n.get("author") or {}).get("id") != author]
    first_review = min(approvals + comments, default=None)
    approved = min(approvals, default=None)
    return {"iid": mr["iid"], "created_at": mr["created_at"], "state": mr.get("state"),
            "merged": mr.get("state") == "merged", "review_notes": len(comments), "approvals": len(approvals),
            "hours_to_first_review": hours(created, first_review), "hours_to_approve": hours(created, approved)}


def summary(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return {"n": 0, "median": None, "q1": None, "q3": None}
    q1, _, q3 = statistics.quantiles(values, n=4, method="exclusive") if len(values) >= 2 else (values[0],) * 3
    return {"n": len(values), "median": statistics.median(values), "q1": round(q1, 2), "q3": round(q3, 2)}


def summarize(rows):
    return {"n_mrs": len(rows), "merged": sum(r["merged"] for r in rows),
            "hours_to_first_review": summary(r["hours_to_first_review"] for r in rows),
            "hours_to_approve": summary(r["hours_to_approve"] for r in rows)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default=os.environ.get("CODETRUST_GITLAB_URL", "https://gitlab.com"))
    ap.add_argument("--project", required=True, help="nhóm/dự án hoặc mã số dự án")
    ap.add_argument("--since", default="1970-01-01")
    ap.add_argument("--until", default="9999-12-31")
    ap.add_argument("--limit", type=int, default=500, help="số MR tối đa")
    a = ap.parse_args()
    token = os.environ.get("CODETRUST_GITLAB_TOKEN", "").strip()
    root = f"{a.base.rstrip('/')}/api/v4/projects/{quote(a.project, safe='')}"

    def get(path, **params):
        headers = {"User-Agent": "CodeTrust", **({"PRIVATE-TOKEN": token} if token else {})}
        items, page = [], 1
        while True:
            query = urlencode({**params, "per_page": 100, "page": page})
            try:
                with urllib.request.urlopen(urllib.request.Request(f"{root}{path}?{query}", headers=headers), timeout=30) as r:
                    batch = json.load(r)
            except urllib.error.HTTPError as exc:
                hint = " Cần CODETRUST_GITLAB_TOKEN có quyền read_api (gitlab.com chặn notes khi không có token)." if exc.code in (401, 403) else ""
                sys.exit(f"GitLab trả HTTP {exc.code} cho {path}.{hint}")
            items.extend(batch)
            if len(batch) < 100 or len(items) >= a.limit:
                return items

    mrs = get("/merge_requests", state="all", created_after=f"{a.since}T00:00:00Z",
              created_before=f"{a.until}T23:59:59Z", order_by="created_at", sort="asc")[:a.limit]
    rows = [mr_row(mr, get(f"/merge_requests/{mr['iid']}/notes", sort="asc", order_by="created_at")) for mr in mrs]
    print(json.dumps({"base": a.base, "project": a.project, "since": a.since, "until": a.until,
                      **summarize(rows), "rows": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.exit(main())
