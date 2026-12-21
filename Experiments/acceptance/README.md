# Log nghiệm thu đầu-cuối qua API (TC3)

`run_acceptance.py` chạy luồng reviewer trên API HTTP thật của prototype
(spawn `Code/server.py` cục bộ; chỉ bước đề xuất sửa gọi GLM 5.3 qua GreenNode, reasoning low), ghi từng request/response
vào `acceptance-log-*.json` và bản đọc được `acceptance-log-*.md`.

Ba kịch bản đã chạy (PR #11: 10/12/2026; `clamp.py`: chạy lại 14/12/2026 với GLM 5.3), mỗi log ghi phiên bản môi trường trong `env` và cấu hình mô hình trong `llm`:

| Log | Đối tượng | Kết quả |
|---|---|---|
| `acceptance-log-sample.*` | PR mẫu `clamp.py` (`GET /api/sample/repair`), hợp đồng `pre: hi >= 0; post: __return__ <= hi` | `counterexample` (155,3 ms), rồi đi tiếp **vòng sửa đầy đủ**: `repair/propose` (GLM 5.3, 1,4 s) → `repair/apply` → phiên con → xác nhận lại → chạy lại kiểm tra. Kiểm tra lại trên snapshot mới trả **`confirmed_all_paths`** (164,2 ms) |
| `acceptance-log-github-pr11.*` | PR #11 `BKplusSoftInc/api-python-codebase` (P11, nhập từ GitHub, 64 mệnh đề), hợp đồng trên `name()` | `error` — CrossHair kết thúc bất thường vì `name()` phụ thuộc `core`, `endpoints.user_crud` không có trong snapshot 2 tệp |
| `acceptance-log-ts-pr11.*` | PR #11 `BKplusSoftInc/api-typescript-codebase` (T11) | Nhập + phân tích chạy được; gắn hợp đồng vào mệnh đề `.ts` bị từ chối ("phải nằm trong hàm cấp module") — kiểm chứng CrossHair chỉ hỗ trợ Python |

Phân loại kết quả kiểm tra theo phản biện: `counterexample`/`confirmed` là kết quả
kiểm chứng; `error` ở đây là **lỗi môi trường** (thiếu module phụ thuộc), không
phải `timeout` hay ca ngoài phạm vi — phù hợp giới hạn đã ghi trong
`Experiments/bkplus_crosshair/README.md` (cần stub cho CSDL).

Ghi chú về hợp đồng `clamp.py`: lượt chạy 10/12 dùng `post: __return__ <= hi` không có
`pre: hi >= 0`, nên cả bản sửa đúng cũng có phản ví dụ `clamp(-1, -1) -> 0`. Kết luận
"phiên con bắt được bản sửa chưa đủ" của lượt đó là hệ quả của hợp đồng thiếu; đã thay bằng
lượt 14/12 với tiền điều kiện đúng đặc tả.

Ở chế độ `github`, mã PR BKplusSoft chỉ được gửi tới mô hình ngoài khi đặt
`ACCEPT_ALLOW_EXTERNAL_AI=1` (chính sách EV-07); mặc định bước sửa được ghi `repair_skipped`.

Chạy lại:

```bash
# PR GitHub Python (cần token đọc kho)
CODETRUST_GITHUB_TOKEN=... python3 Experiments/acceptance/run_acceptance.py
# PR GitHub TypeScript
CODETRUST_GITHUB_TOKEN=... ACCEPT_REPO=BKplusSoftInc/api-typescript-codebase \
  ACCEPT_PR=11 python3 Experiments/acceptance/run_acceptance.py
# PR mẫu, không cần mạng
ACCEPT_MODE=sample python3 Experiments/acceptance/run_acceptance.py
```

Biến môi trường: `ACCEPT_PR`, `ACCEPT_REPO`, `ACCEPT_CRITERION`,
`CODETRUST_ACCEPT_PORT`.

## Đối chứng ngày 14/12/2026

Từ gốc dự án, chạy `PYTHONPATH=codetrust Code/.venv/bin/python Experiments/acceptance/check_clamp.py`. So sánh với `clamp-contracts.json` theo snapshot, hợp đồng và trạng thái. Script kiểm tra hai SHA với `browser/evidence.json`. Phản ví dụ ở phiên con khi bỏ tiền điều kiện có hi âm, vượt miền yêu cầu. Giữ hi ≥ 0 thì bản sửa đạt kiểm tra khoảng giá trị.

Kịch bản `Code/tests/browser_repair.cjs` nhận CODETRUST_PYTHON (đường dẫn tuyệt đối tới Python có CrossHair), CODETRUST_CHROME (trình duyệt), CODETRUST_PLAYWRIGHT (module Playwright) và CODETRUST_BROWSER_OUTPUT (thư mục mới). Chạy bằng Node. Mô hình giả lập trả đề xuất cố định. Log lưu đường dẫn ảnh tương đối. Nhãn repo/PR mặc định của log HTTP sample là metadata cấu hình, đầu vào thực là mẫu clamp.
