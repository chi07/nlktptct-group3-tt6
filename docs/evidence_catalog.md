# Bảng tra cứu minh chứng hiện trạng BKplusSoft (EV-01 – EV-07)

Bảng đối chiếu danh mục minh chứng được cấp phép sử dụng trong tiểu luận theo
xác nhận của Tech lead R01 (đầu mối quy trình REPO-CORE-01, ngày 26/11/2026).
Tất cả dữ liệu đã được ẩn danh mã dự án, tên nhân sự và dữ liệu khách hàng.

| Mã minh chứng | Loại tài liệu | Nguồn / Hệ thống | Mô tả nội dung đã ẩn danh | Bước quy trình gắn kết | Trạng thái xác nhận |
|---|---|---|---|---|---|
| **EV-01** | Ticket yêu cầu kỹ thuật | Jira Software (JIRA-412, JIRA-418, JIRA-509, TICKET-884) | User Story, danh sách Acceptance Criteria (AC) dạng gạch đầu dòng, trạng thái *Ready for Dev*. | Bước 1 (Chốt tiêu chí) | Đã xác nhận (R01, 26/11/2026) |
| **EV-02** | Pull Request mẫu | GitLab nội bộ (PR-101, PR-102, PR-103, PR-104, PR-1042) | Template PR chứa liên kết ticket Jira, tóm tắt thay đổi, checklist tự kiểm tra, head commit SHA. | Bước 2 (Mở PR) | Đã xác nhận (R01, 26/11/2026) |
| **EV-03** | Kết quả CI & Đối chiếu | GitLab CI & Giao diện GitLab Changes | CI pipeline tự động chạy lint và pytest/jest báo xanh; reviewer mở song song Jira và diff để đối chiếu AC. | Bước 3 (Tìm bằng chứng & CI) | Đã xác nhận (R01, 26/11/2026) |
| **EV-04** | Luồng thảo luận bổ sung | GitLab Review Thread & Kênh Slack nội bộ | Comment trực tiếp trên dòng mã (hỏi điều kiện làm tròn thuế, phân quyền role, dữ liệu rỗng); commit sửa bổ sung. | Bước 4 (Yêu cầu sửa / Nhánh lặp) | Đã xác nhận (R01, 26/11/2026) |
| **EV-05** | Bản ghi phê duyệt | GitLab Merge Request Approval | Trạng thái Approve từ Reviewer và Tech lead (quy tắc: 1 approve thường, 2 approve với module core/phân quyền). | Bước 5 (Review lại & Approve) | Đã xác nhận (R01, 26/11/2026) |
| **EV-06** | Bản ghi hợp nhất & Kiểm thử | GitLab Squash & Merge, Staging QA board, Sentry Log | Lịch sử merge vào nhánh develop/staging; kết quả kiểm thử QA hồi quy; log giám sát ngoại lệ Sentry trong 24–48h. | Bước 6 (Merge & Giám sát) | Đã xác nhận (R01, 26/11/2026) |
| **EV-07** | Chính sách bảo mật dữ liệu | Quy định an toàn thông tin nội bộ BKplusSoft | Quy chuẩn an toàn dữ liệu: cấm đưa mã nguồn nội bộ lên các mô hình AI công cộng bên ngoài; yêu cầu on-premise/local. | Toàn quy trình / Ràng buộc RQ3 | Đã xác nhận (R01, 26/11/2026) |

## Ghi chú phạm vi và thời hạn xác nhận

1. **Phạm vi bảo hộ:** Dữ liệu minh chứng EV-01 đến EV-07 chỉ được dùng để phân tích quy trình và đánh giá học thuật trong khuôn khổ đề tài TT6 CodeTrust (học phần IT5440).
2. **Thời điểm xác nhận:** Ngày 26/11/2026 bởi Tech lead R01 (phụ trách REPO-CORE-01), ghi trên phiếu quy trình, không có ảnh chữ ký. Sheet "Quy trinh" của workbook ghi 25/11 (xem `Industrial_Evaluation/AS-IS/provenance.md`, C3).
3. **Cửa sổ quan sát:** Kéo dài từ 10/11/2026 đến hết sprint ngày 04/12/2026.
