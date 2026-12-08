# Log nghiệm thu đầu-cuối qua API (TC3)

`run_acceptance.py` chạy luồng reviewer trên API HTTP thật của prototype
(spawn `codetrust/server.py` cục bộ, không AI ngoài), ghi từng request/response
vào `acceptance-log-*.json` và bản đọc được `acceptance-log-*.md`.

Hai kịch bản đã chạy (10/12/2026):

| Log | Đối tượng | Kết quả |
|---|---|---|
| `acceptance-log-sample.*` | PR mẫu `clamp.py` (`GET /api/sample/repair`), hợp đồng `post: __return__ <= hi` | `counterexample` — CrossHair tìm ra vi phạm (230 ms) |
| `acceptance-log-github-pr11.*` | PR #11 `BKplusSoftInc/api-python-codebase` (P11, nhập từ GitHub, 64 mệnh đề), hợp đồng trên `name()` | `error` — CrossHair kết thúc bất thường vì `name()` phụ thuộc `core`, `endpoints.user_crud` không có trong snapshot 2 tệp |

Phân loại kết quả kiểm tra theo phản biện: `counterexample`/`confirmed` là kết quả
kiểm chứng; `error` ở đây là **lỗi môi trường** (thiếu module phụ thuộc), không
phải `timeout` hay ca ngoài phạm vi — phù hợp giới hạn đã ghi trong
`reports/bkplus_crosshair/README.md` (cần stub cho CSDL).

Chạy lại:

```bash
# PR GitHub (cần token đọc kho)
CODETRUST_GITHUB_TOKEN=... python3 reports/acceptance/run_acceptance.py
# PR mẫu, không cần mạng
ACCEPT_MODE=sample python3 reports/acceptance/run_acceptance.py
```

Biến môi trường: `ACCEPT_PR`, `ACCEPT_REPO`, `ACCEPT_CRITERION`,
`CODETRUST_ACCEPT_PORT`.
