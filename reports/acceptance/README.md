# Log nghiệm thu đầu-cuối qua API (TC3)

`run_acceptance.py` chạy luồng reviewer trên API HTTP thật của prototype
(spawn `codetrust/server.py` cục bộ, không AI ngoài), ghi từng request/response
vào `acceptance-log-*.json` và bản đọc được `acceptance-log-*.md`.

Ba kịch bản đã chạy (10/12/2026), mỗi log ghi phiên bản môi trường trong `env`:

| Log | Đối tượng | Kết quả |
|---|---|---|
| `acceptance-log-sample.*` | PR mẫu `clamp.py` (`GET /api/sample/repair`), hợp đồng `post: __return__ <= hi` | `counterexample` (159,6 ms), rồi đi tiếp **vòng sửa đầy đủ**: `repair/propose` (LLM cục bộ qwen3.6) → `repair/apply` → phiên con → xác nhận lại → chạy lại kiểm tra. Kiểm tra lại trên snapshot mới **vẫn `counterexample`** (352,9 ms) — phiên con bắt được bản sửa chưa đủ |
| `acceptance-log-github-pr11.*` | PR #11 `BKplusSoftInc/api-python-codebase` (P11, nhập từ GitHub, 64 mệnh đề), hợp đồng trên `name()` | `error` — CrossHair kết thúc bất thường vì `name()` phụ thuộc `core`, `endpoints.user_crud` không có trong snapshot 2 tệp |
| `acceptance-log-ts-pr11.*` | PR #11 `BKplusSoftInc/api-typescript-codebase` (T11) | Nhập + phân tích chạy được; gắn hợp đồng vào mệnh đề `.ts` bị từ chối ("phải nằm trong hàm cấp module") — kiểm chứng CrossHair chỉ hỗ trợ Python |

Phân loại kết quả kiểm tra theo phản biện: `counterexample`/`confirmed` là kết quả
kiểm chứng; `error` ở đây là **lỗi môi trường** (thiếu module phụ thuộc), không
phải `timeout` hay ca ngoài phạm vi — phù hợp giới hạn đã ghi trong
`reports/bkplus_crosshair/README.md` (cần stub cho CSDL).

Chạy lại:

```bash
# PR GitHub Python (cần token đọc kho)
CODETRUST_GITHUB_TOKEN=... python3 reports/acceptance/run_acceptance.py
# PR GitHub TypeScript
CODETRUST_GITHUB_TOKEN=... ACCEPT_REPO=BKplusSoftInc/api-typescript-codebase \
  ACCEPT_PR=11 python3 reports/acceptance/run_acceptance.py
# PR mẫu, không cần mạng
ACCEPT_MODE=sample python3 reports/acceptance/run_acceptance.py
```

Biến môi trường: `ACCEPT_PR`, `ACCEPT_REPO`, `ACCEPT_CRITERION`,
`CODETRUST_ACCEPT_PORT`.
