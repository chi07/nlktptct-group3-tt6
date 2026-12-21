"""Nộp kết quả sàng lọc CodeTrust lên GitHub dưới dạng pull request reviews.

Đọc oracle đã phân xử và kết quả replay, rồi gửi:
  - REQUEST_CHANGES cho PR có oracle 'unmet' (thiếu bảo đảm điều kiện superuser)
  - COMMENT cho PR 'met' (kèm vị trí bằng chứng) hoặc 'pending' (yêu cầu bổ sung)
Ghi kết quả từng lần gọi vào review-submit.json.

Cách chạy:
  GITHUB_TOKEN=... python3 submit_reviews.py            # gửi thật
  GITHUB_TOKEN=... python3 submit_reviews.py --dry-run  # chỉ in nội dung
"""

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REPOS = {"P": "api-python-codebase", "T": "api-typescript-codebase"}


def load():
    oracle = json.loads((BASE / "codetrust-ai-comparison/oracle-scores.json").read_text())
    follow = json.loads((BASE / "operation-evidence/followup-replay.json").read_text())
    assign = json.loads((BASE / "codetrust-pilot-study/assignments.json").read_text())
    return oracle["locked"], follow, assign["samples"]


def build(pr, locked, follow, samples):
    decision = {r["pr"]: r for r in follow["rows"]}.get(pr, {})
    status = decision.get("decision")
    crit = samples.get(pr, {}).get("criterion", "tiêu chí đại diện của PR")
    head = decision.get("head", "")[:8]
    loc = locked.get(pr, {})
    locs = ", ".join(f"{p}:{ln}" for p, ln in loc.get("locations", [])[:6])
    header = (f"[CodeTrust automated triage — AI reviewer panel]\n\n"
              f"Tiêu chí: {crit}\n\nĐối chiếu ở head `{head}`.\n\n")
    if status == "unmet":
        body = header + (
            "Kết quả đối chiếu: **không đạt** — cần sửa trước khi duyệt.\n\n"
            "Điều kiện chỉ-superuser mới được thao tác chưa được bảo đảm trên mọi "
            "trạng thái mà schema cho phép: trình kiểm tra quyền chấp nhận tên "
            "permission `superuser` như một permission thường, và schema không "
            "cấm tên đó. Cần làm rõ hoặc bổ sung bằng chứng sửa.\n\n"
            f"Bằng chứng oracle: {locs}."
        )
        # Tài khoản đo là tác giả PR nên GitHub không cho REQUEST_CHANGES;
        # kết luận chặn được ghi trong nội dung review COMMENT.
        return "COMMENT", body
    if status == "met":
        body = header + (
            "Kết quả đối chiếu: **đạt** — bằng chứng xác minh được tại đúng head.\n\n"
            f"Vị trí bằng chứng: {locs}."
        )
        return "COMMENT", body
    body = header + (
        "Kết quả đối chiếu: **thiếu bằng chứng** — cần mã hoặc ca kiểm thử ở đúng "
        "head SHA để kết luận tiêu chí."
    )
    return "COMMENT", body


def post(token, repo, number, event, body):
    url = f"https://api.github.com/repos/BKplusSoftInc/{repo}/pulls/{number}/reviews"
    data = json.dumps({"event": event, "body": body}).encode()
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="chỉ gửi một PR, ví dụ P11")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token and not args.dry_run:
        sys.exit("Thiếu GITHUB_TOKEN")
    locked, follow, samples = load()
    results = {}
    for r in follow["rows"]:
        pr = r["pr"]
        if args.only and pr != args.only:
            continue
        event, body = build(pr, locked, follow, samples)
        repo, num = REPOS[pr[0]], int(pr[1:])
        if args.dry_run:
            results[pr] = {"event": event, "preview": body[:120]}
            continue
        code, resp = post(token, repo, num, event, body)
        results[pr] = {"repo": repo, "number": num, "event": event,
                       "http": code,
                       "review_id": resp.get("id") if isinstance(resp, dict) else None,
                       "error": None if isinstance(resp, dict) else resp}
        print(pr, event, code)
    out = BASE / "operation-evidence/review-submit.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    ok = sum(1 for v in results.values() if v.get("http") in (200, 201))
    print(f"submitted {ok}/{len(results)} -> {out}")


if __name__ == "__main__":
    main()
