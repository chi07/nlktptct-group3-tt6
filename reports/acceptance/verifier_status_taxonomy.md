# Bảng phân loại trạng thái kiểm chứng và nghiệm thu CodeTrust (Verifier Status Taxonomy)

Bảng chuẩn hóa cấu trúc báo cáo trạng thái kiểm chứng nhằm tách bạch rõ ràng giữa:
(1) Mã trạng thái API HTTP của máy chủ;
(2) Trạng thái thô (*Raw Status*) do công cụ kiểm chứng CrossHair/SMT trả về;
(3) Nguyên nhân kỹ thuật; và
(4) Diễn giải hành động cho reviewer trong quy trình rà soát PR.

## 1. Chuẩn hóa các trạng thái kiểm chứng tại tầng Verifier

| STT | Trạng thái thô (*Raw Status*) | Phân tầng xử lý | Nguyên nhân kỹ thuật | Mẫu số xác thực trong hồ sơ | Diễn giải hành động cho Reviewer |
|---|---|---|---|---|---|
| **1** | `counterexample` | SMT Verifier | Solver Z3 tìm thấy bộ giá trị đầu vào thỏa tiền điều kiện nhưng vi phạm hậu điều kiện | **14 lượt:**<br>• 10 ca PR100 (lỗi ngưỡng)<br>• 2 ca Pilot (P11 create/delete role)<br>• 1 ca Pilot (P12 permission)<br>• 2 ca Acceptance (`clamp.py` bản gốc & phiên con) | **Lỗi chắc chắn:** Reviewer từ chối PR hoặc yêu cầu tác giả sửa mã theo phản ví dụ cụ thể. |
| **2** | `confirmed_all_paths` | SMT Verifier | Solver duyệt cạn toàn bộ không gian đường đi thực thi trong hàm mà không phát sinh vi phạm | **10 ca:**<br>• 10 ca đối chứng sạch trong PR100 (hàm số học nhỏ, biến đơn giản) | **Đạt thuộc tính:** Reviewer phê duyệt mệnh đề hành vi đã được hình thức hóa. |
| **3** | `no_counterexample` | SMT Verifier | Quá trình tìm kiếm kết thúc hoặc chạm giới hạn thời gian (10s) mà chưa tìm thấy vi phạm | **2 ca:**<br>• P04 đăng nhập (0,25s)<br>• P08 xóa user (10,22s, chạm ngưỡng timeout 10s) | **Chưa thấy lỗi trong phạm vi kiểm tra:** Không khẳng định đúng cạn; cần reviewer kiểm tra thêm logic CSDL. |
| **4** | `timeout` | Worker Wrapper | Tiến trình CrossHair bị ngắt cưỡng bức bởi cơ chế timeout (đặt 10 giây/hàm) | **1 ca:** Ghi nhận ở P08 (thuộc nhóm `no_counterexample` có cảnh báo timeout) | **Chưa kết luận:** Cần tăng giới hạn thời gian chạy hoặc chia nhỏ hàm phức tạp. |
| **5** | `unsupported` | Static Pre-check | Cú pháp, ngôn ngữ (.ts) hoặc cấu trúc mã nằm ngoài phạm vi thực thi ký hiệu | **17 ca:**<br>• 16 PR TypeScript trong pilot<br>• 1 ca Acceptance T11 (bị từ chối tại API) | **Ngoài phạm vi kiểm chứng:** Chuyển sang công cụ phân tích tĩnh hoặc rà soát thủ công. |
| **6** | `dependency_error` | Runtime Environment | Thiếu module phụ thuộc, CSDL hoặc ngữ cảnh ngoài diff khiến việc import/thực thi lỗi | **13 ca:**<br>• 1 ca Acceptance P11 (thiếu `core`, `user_crud`)<br>• 12 ca Pilot Python phụ thuộc CSDL | **Lỗi môi trường/Thiếu ngữ cảnh:** Bổ sung mock/stub CSDL hoặc chuyển sang integration test. |
| **7** | `output_error` | Model Provider | Mô hình LLM sinh hợp đồng hoặc mã sửa sai cú pháp, không parse được JSON/AST | **21 ca:**<br>• 21 lượt ở nhánh C (Llama 3, pilot cũ)<br>• 0 ca ở nhánh qwen3.6 | **Lỗi mô hình:** Yêu cầu mô hình sinh lại hoặc reviewer tự nhập tay hợp đồng. |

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
- **HTTP 502 (Bad Gateway):** Lỗi kết nối mô hình LLM bên ngoài (ví dụ hết quota hoặc mất kết nối Ollama).

## 3. Ý nghĩa thực tế và kết luận nghiệm thu

1. **Minh bạch hóa mẫu số:** Phân biệt rõ ràng giữa 10 ca `confirmed_all_paths` (PR100 đối chứng) với 2 ca `no_counterexample` (pilot P04/P08). Với P08, việc chạy 10,22s chạm ngưỡng timeout 10s được ghi nhận là `no_counterexample (timeout)`, không đánh đồng với việc đã duyệt hết đường đi.
2. **Minh chứng giá trị phiên con:** Trên kịch bản `clamp.py`, bước `run_checks` ban đầu trả về `counterexample` sau **159,6 ms**. Sau khi mô hình qwen3.6 đề xuất bản sửa và áp dụng tạo phiên con, bước `run_child` chạy lại kiểm tra trên cùng hợp đồng `__return__ <= hi` mất **352,9 ms** và tiếp tục trả về `counterexample`. Điều này chứng minh phiên con kiểm soát được chất lượng bản sửa, ngăn chặn việc nghiệm thu giả tạo khi mã sửa chưa triệt để.
