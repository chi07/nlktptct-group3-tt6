# Phiếu khảo sát định lượng hiện trạng review tại BKplusSoft

**Trạng thái:** Sẵn sàng gửi, chưa có câu trả lời. Dùng cùng [bộ phỏng vấn](../Industrial_Evaluation/Survey/asis_interviews.md). Mỗi người trả lời một lần, khoảng 7 phút, ẩn danh theo bí danh vai trò.

Có thể chép nguyên bảng dưới vào Google Forms hoặc Microsoft Forms. Cột "Mã" dùng làm tên cột khi xuất CSV.

| Mã | Câu hỏi | Kiểu trả lời |
|---|---|---|
| S1 | Vai trò chính của anh/chị | Chọn một: tác giả PR / reviewer / tech lead / BA / khác |
| S2 | Số năm kinh nghiệm phát triển phần mềm | Số |
| S3 | Trong 4 tuần qua, anh/chị review khoảng bao nhiêu PR? | Số |
| S4 | Thời gian chủ động trung bình cho một PR cỡ 20–50 dòng (phút) | Số |
| S5 | Tỷ lệ PR anh/chị review có mã do công cụ AI sinh | 0% / 1–25% / 26–50% / 51–75% / >75% / không biết |
| S6 | Tiêu chí chấp nhận thường nằm ở đâu | Chọn nhiều: ticket / mô tả PR / checklist / trao đổi miệng / không có |
| S7 | "Tôi dễ tìm ra dòng mã thực hiện từng tiêu chí chấp nhận" | Likert 1–5 |
| S8 | "Với mã AI sinh, tôi tin rằng test hiện có đủ để bắt lỗi điều kiện biên" | Likert 1–5 |
| S9 | Trong 4 tuần qua, bao nhiêu lần anh/chị phải hỏi lại tác giả vì thiếu ngữ cảnh? | Số |
| S10 | Trong 3 tháng qua, có lỗi nào lọt qua review liên quan đến quyền hoặc điều kiện biên không? Mô tả ngắn | Văn bản |
| S11 | Chính sách cho phép gửi mã nội bộ tới mô hình bên ngoài | Có / không / không biết |
| S12 | Thời gian tối đa sẵn sàng thêm cho mỗi PR nếu công cụ chỉ ra dòng mã theo tiêu chí (phút) | Số |

## Cách tổng hợp

- Báo n theo vai trò. Với S3, S4, S9, S12 báo trung vị và khoảng tứ phân vị. Với S7, S8 báo phân bố 1–5, không lấy trung bình.
- So S4 với số đo `review_seconds` của chế độ A trong pilot để kiểm tra độ lệch giữa tự báo cáo và đo thật.
- Số liệu GitHub (thời gian tới review đầu, số vòng) lấy bằng `docs/asis_metrics.py` khi được cấp quyền đọc kho.
