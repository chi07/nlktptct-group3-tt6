# Bảng phân loại trạng thái kiểm chứng và nghiệm thu CodeTrust (Verifier Status Taxonomy)

Bảng chuẩn hóa cấu trúc báo cáo trạng thái kiểm chứng nhằm tách bạch rõ ràng giữa:
(1) Mã trạng thái API HTTP của máy chủ;
(2) Trạng thái thô từ log và nhóm nguyên nhân được mã hóa sau khi chạy;
(3) Nguyên nhân kỹ thuật; và
(4) Diễn giải hành động cho reviewer trong quy trình rà soát PR.

## 1. Chuẩn hóa các trạng thái kiểm chứng tại tầng Verifier

| STT | Nhóm kết quả | Phân tầng xử lý | Nguyên nhân kỹ thuật | Mẫu số xác thực trong hồ sơ | Diễn giải hành động cho Reviewer |
|---|---|---|---|---|---|
| **1** | `counterexample` | SMT Verifier | Solver Z3 tìm thấy bộ giá trị đầu vào thỏa tiền điều kiện nhưng vi phạm hậu điều kiện | **14 lượt:**<br>• 10 ca PR100 (lỗi ngưỡng)<br>• 2 ca Pilot (P11 create/delete role)<br>• 1 ca Pilot (P12 permission)<br>• 1 ca Acceptance (`clamp.py` bản gốc) | **Lỗi chắc chắn:** Reviewer từ chối PR hoặc yêu cầu tác giả sửa mã theo phản ví dụ cụ thể. |
| **2** | `confirmed_all_paths` | SMT Verifier | Solver duyệt cạn toàn bộ không gian đường đi thực thi trong hàm mà không phát sinh vi phạm | **12 ca:**<br>• 10 ca đối chứng sạch trong PR100 (hàm số học nhỏ, biến đơn giản)<br>• 1 ca Pilot (P04 đăng nhập, 0,28 s, chạy lại bằng `recheck_v2.py`)<br>• 1 ca Acceptance (`clamp.py` phiên con sau bản sửa GLM 5.3) | **Đạt thuộc tính:** Reviewer phê duyệt mệnh đề hành vi đã được hình thức hóa. |
| **3** | `no_counterexample` | SMT Verifier | Quá trình tìm kiếm kết thúc mà chưa tìm thấy vi phạm nhưng cũng chưa duyệt hết đường đi | **0 ca** sau lượt chạy lại 08/12/2026. Bộ chạy cũ (`build_and_run.py`) gộp P04 và P08 vào trạng thái này; `recheck_v2.py` dùng `--report_all` để tách P04 (`confirmed_all_paths`) và P08 (`timeout`). | **Chưa thấy lỗi trong phạm vi kiểm tra:** Không khẳng định đúng cạn; cần reviewer kiểm tra thêm logic CSDL. |
| **4** | `timeout` | Worker Wrapper | Tiến trình CrossHair hết giới hạn thời gian mỗi điều kiện mà chưa có kết luận | **1 ca:** P08 xóa user, hết thời gian ở cả 10 s (10,25 s) và 60 s (60,24 s) ([results_v2.json](../bkplus_crosshair/results_v2.json)). Đường timeout của verifier còn được kiểm bằng một kiểm thử hồi quy đặt wall=0 trong `codetrust/tests/test_verifier.py` | **Chưa kết luận:** Cần tăng giới hạn thời gian chạy hoặc chia nhỏ hàm phức tạp. |
| **5** | `unsupported` | Static Pre-check | Cú pháp, ngôn ngữ (.ts) hoặc cấu trúc mã nằm ngoài phạm vi thực thi ký hiệu | Một lượt T11 bị API từ chối (HTTP 400). Có 16 PR TypeScript ngoài phạm vi. | **Ngoài phạm vi kiểm chứng:** Chuyển sang công cụ phân tích tĩnh hoặc rà soát thủ công. |
| **6** | `dependency_error` | Runtime Environment | Thiếu module phụ thuộc, CSDL hoặc ngữ cảnh ngoài diff khiến việc import/thực thi lỗi | Một lượt P11 có trạng thái error. 12 tiêu chí Python chưa hình thức hóa được ghi riêng ngoài mẫu chạy. | **Lỗi môi trường/Thiếu ngữ cảnh:** Bổ sung mock/stub CSDL hoặc chuyển sang integration test. |
| **7** | `output_error` | Model Provider | Mô hình LLM sinh hợp đồng hoặc mã sửa sai cú pháp, không parse được JSON/AST | **0 ca với GLM 5.3:**<br>• 0/21 ca LLM-21 (cả hai cấu hình)<br>• 0/48 phiên panel agent<br>• 0/1 đề xuất sửa `clamp.py` | **Lỗi mô hình:** Yêu cầu mô hình sinh lại hoặc reviewer tự nhập tay hợp đồng. |

## 2. Đối chiếu mã phản hồi HTTP tại tầng API (reports/acceptance/)

Tại tầng giao tiếp HTTP API (`codetrust/server.py`), các trạng thái trên được đóng gói thành các mã HTTP tương ứng:

- **HTTP 200 / 201:** Luồng nghiệp vụ thành công.
  - Nhập snapshot PR (`POST /api/snapshots/github-pr` hoặc `GET /api/sample/repair`): trả HTTP 200/201.
  - Phân tích PR (`POST /api/reviews/analyze`): trả HTTP 201.
  - Gắn hợp đồng Python (`POST /api/reviews/{id}/checks/contract`): trả HTTP 201.
  - Chạy kiểm tra CrossHair (`POST /api/reviews/{id}/checks/run`): trả HTTP 200 kèm đối tượng JSON chứa kết quả thô (`counterexample`, `no_counterexample`, `error`).
- **HTTP 400 (Client Error):** Yêu cầu vi phạm quy tắc nghiệp vụ hoặc phạm vi hỗ trợ.
  - Gắn hợp đồng trên mã TypeScript (T11): trả HTTP 400 kèm thông báo *"Mệnh đề phải nằm trong hàm hoặc phương thức lớp cấp module"* (do parser TypeScript không gắn context hàm cho hợp đồng Python PEP 316).
  - Áp dụng đề xuất sửa khi snapshot bị thay đổi hoặc không có ID: trả HTTP 400.
- **HTTP 502 (Bad Gateway):** Lỗi kết nối mô hình LLM bên ngoài (ví dụ hết quota hoặc mất kết nối tới GreenNode).

## 3. Ý nghĩa thực tế và kết luận nghiệm thu

1. **Minh bạch hóa mẫu số:** Phân biệt rõ ràng giữa 12 ca `confirmed_all_paths` (10 ca PR100 đối chứng, P04, 1 ca phiên con `clamp.py`) với 1 ca `timeout` (P08, ở cả 10 s và 60 s). Bản trước ghi P04 và P08 là `no_counterexample` vì bộ chạy cũ gộp hết thời gian vào nhóm không phản ví dụ; P08 không được tính là không có lỗi. Lượt tái kiểm trên bản sửa (`reports/rq3_repair/`, `results_v2.json`) là phép đo riêng và không cộng vào các mẫu số trên.
2. **Minh chứng giá trị phiên con:** Thời lượng đo toàn bộ lời gọi HTTP. Trên kịch bản `clamp.py` với hợp đồng `pre: hi >= 0; post: __return__ <= hi`, bước `run_checks` ban đầu trả về `counterexample` sau **155,3 ms**. GLM 5.3 (GreenNode, reasoning low) đề xuất bản sửa trong 1,4 s; sau khi áp dụng tạo phiên con, bước `run_child` chạy lại đúng hợp đồng đó mất **164,2 ms** và trả về `confirmed_all_paths`. Lượt chạy ngày 10/12 dùng hợp đồng thiếu `pre: hi >= 0`, nên cả bản sửa đúng cũng có phản ví dụ `clamp(-1, -1)`; kết luận "phiên con bắt được bản sửa chưa đủ" của lượt đó không còn dùng. Đối chứng riêng trong `clamp-contracts.json` (`check_clamp.py`) cho thấy phản ví dụ trên bản sửa khi bỏ tiền điều kiện có hi âm, nằm ngoài miền yêu cầu; vì vậy phải kiểm tra tiền điều kiện trước khi kết luận. Số đếm ở bảng trên chỉ áp dụng cho các lượt gốc; các phép đối chứng và nghiệm thu trình duyệt báo riêng.
