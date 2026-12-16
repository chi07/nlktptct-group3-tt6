# Gói phối hợp CodeTrust — gửi BKplusSoft

Nhóm 03, học phần IT5440, đề tài TT6. Gói gồm các việc cần công ty thực hiện. **Dữ liệu nội bộ không rời khỏi công ty:** mọi bước tính toán chạy trên máy công ty, chỉ các tệp tổng hợp trong `GUI_LAI/` được gửi lại.

| Thư mục | Ưu tiên | Việc | Người phù hợp | Ước tính |
|---|---|---|---|---|
| `01_P0_pilot_reviewer/` | P0 | Pilot A/B với 2 hoặc 4 reviewer trên 12 PR thật, oracle do 2 kỹ sư gán độc lập | Điều phối viên, reviewer, 2 người gán nhãn, 1 người phân xử | Mỗi reviewer ≤ 3 giờ |
| `02_P0_EV07/` | P0 | Ghi phạm vi EV-07 và quyền gửi diff cho hai kho thử nghiệm | Người có thẩm quyền về dữ liệu | 15 phút |
| `03_P1_baseline_va_cho_lech/` | P1 | Tính lại baseline từ GitLab nội bộ, chọn giá trị C1, C2, PR-101–103 | Tech lead / QA | 30–60 phút |
| `GUI_LAI/` | — | Các tệp gửi lại | | |

Yêu cầu máy: python3 (3.10 trở lên). Pilot nhánh B cần CodeTrust chạy cục bộ (`make run`), nhóm hỗ trợ cài đặt nếu cần, không cần quyền truy cập từ xa.

Hai script chấm và phân công giống hệt bản đã khóa ngày 14/12/2026 (kiểm bằng `cong_cu/SHA256SUMS`). Nhóm không điền sẵn bất kỳ kết quả nào. Ô để trống được hiểu là chưa xác nhận.
