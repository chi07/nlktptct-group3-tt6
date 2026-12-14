# Kiểm tra bộ nhập GitLab trên kho thật (14/12/2026)

Kho công khai `inkscape/extensions` trên gitlab.com, không token, chạy từ máy nhóm. Không gửi dữ liệu của nhóm hay BKplusSoft.

| MR | Tệp phân tích | Mục manifest | Dòng thay đổi | Head SHA | Mệnh đề | Mệnh đề giao diff |
|---|---:|---:|---:|---|---:|---:|
| !748 fix broken xml parsing since expat 2.8.5 | 2 | 2 | 3 | `886511ab4a` | 147 | 27 |
| !756 Updating page definitions for Inkscape 1.5 | 7 | 24 | 35 | `6899c5ae83` | 2.535 | 234 |

Hai MR nhập và phân tích cục bộ trong 11,6 giây tổng cộng (`gitlab_pr.import_mr` rồi `server.analyze`, không dùng LLM).

`docs/asis_metrics_gitlab.py`: gitlab.com trả HTTP 401 cho `notes`, `discussions` và `resource_state_events` khi không có token (đã thử 14/12/2026), nên chưa chạy được đầu-cuối trên kho công khai. Cách tính mốc review đầu và approve được kiểm bằng `codetrust/tests/test_gitlab_pr.py`. Trên GitLab nội bộ của BKplusSoft cần token `read_api`.

Tái lập:

```bash
cd codetrust && python3 -c "import server, gitlab_pr; s = server.store_snapshot(gitlab_pr.import_mr('748', 'inkscape/extensions')); print(s['source'])"
CODETRUST_GITLAB_URL=https://gitlab.company.local CODETRUST_GITLAB_TOKEN=... \
  python3 docs/asis_metrics_gitlab.py --base https://gitlab.company.local --project nhom/du-an --since 2026-10-01 --until 2026-11-15
```
