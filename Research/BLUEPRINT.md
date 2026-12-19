# Research Blueprint – CodeTrust sau IT5440

## 1. Kết quả kế thừa

Giữ mô hình AST → mệnh đề → truy vết tiêu chí → xác nhận người → kiểm chứng, cùng cơ chế gắn base/head SHA và chạy lại hợp đồng khi tạo phiên con. Giữ PR100, S03x, phép đo API held-out và giao thức A/B làm mốc kỹ thuật. CSV pilot BKplusSoft cho tín hiệu định vị nhanh hơn và hai quyết định được đổi đúng sau verifier. Recall tăng 4,2 điểm phần trăm, dưới ngưỡng đã khóa. Các tín hiệu thuộc mẫu bốn reviewer và 12 PR Python; chúng định hướng nghiên cứu tiếp về tác động theo nhóm PR.

## 2. Hạn chế

Truy vết keyword báo dư, nhất là khi chỉ một câu yêu cầu tương ứng nhiều mệnh đề. Heuristic bỏ toàn bộ lỗi trong phép chấm PR100. S03x dùng dữ liệu tự soạn và chưa đo đầy đủ độ biến thiên theo lượt. CrossHair chỉ bao phủ thuộc tính có thể hình thức hóa trong Python; mô phỏng CSDL làm thay đổi miền trạng thái. Hợp đồng cho P11/P12 được dựng sau khi thấy nhãn. Trên pilot người hiện có, log gốc và SHA nội bộ chưa được đối chiếu độc lập; bốn reviewer chưa đủ để suy rộng sang nhóm hoặc sprint khác.

## 3. Câu hỏi và đóng góp dự kiến

- **RQ-A.** Neo theo đơn vị cú pháp giao diff cải thiện tỷ lệ định vị đúng và thời gian tìm bằng chứng ra sao so với keyword? Đóng góp dự kiến là quy tắc xếp hạng có thể giải thích và phép ghép phân biệt từng liên kết.
- **RQ-B.** Hợp đồng viết mù từ ticket phát hiện được bao nhiêu lỗi trước khi có oracle, và trường hợp nào cần chuyển sang kiểm thử tích hợp? Đóng góp dự kiến là quy trình chọn verifier theo nguồn trạng thái và bộ hợp đồng đánh giá mù.
- **RQ-C.** Tại B03, nên bật gợi ý cho nhóm PR nào để tiết kiệm thời gian khi tính cả kiểm tra báo nhầm? Đóng góp dự kiến là chính sách chọn PR theo rủi ro có số đo về thời gian, độ phủ và chi phí.

## 4. Công cụ và triển khai

Giữ triển khai nội bộ, quyền đọc theo dự án, kích hoạt có chủ đích trên PR có ticket đủ rõ. Với hợp đồng phụ thuộc DB/session, ghi giới hạn rồi chuyển sang CI/staging do công ty quản lý. Thử tích hợp B03 ở chế độ chỉ gợi ý. Tech lead giữ quyết định B05 và lối thoát về quy trình hiện hành nếu verifier hết giờ hoặc thiếu phụ thuộc. Đo riêng giờ cài đặt, thời gian xây hợp đồng, thời gian review chủ động, thời gian chờ và công duy trì KB.

## 5. Thiết kế thực nghiệm bổ sung

Pha đầu đo định vị theo PR và loại thay đổi. So đọc Jira/GitLab/CI với hai cấu hình gợi ý (keyword và neo AST), cùng đầu vào và SHA. Khóa bán kính khớp trước khi chấm và báo cả đúng dòng lẫn dung sai một dòng theo cặp một-một. Pha hai khóa hợp đồng, oracle và tiêu chí đủ điều kiện trước khi mở kết quả. Phân tầng theo họ lỗi, độ khó, có/không có phụ thuộc dữ liệu. Ghi trạng thái không đủ bằng chứng, timeout, lỗi công cụ và nhãn chờ. Báo số đếm với mẫu số, độ nhạy bỏ reviewer và PR, và chi phí theo tuần. Xác định quy mô từ độ biến thiên đo được ở pha đầu. Thiết kế và phạm vi chia sẻ phải được công ty duyệt trước thu thập.

## 6. Định hướng công bố

Xem xét hội nghị về phân tích và công cụ phần mềm như ASE nếu đóng góp trọng tâm là quy trình kiểm chứng kết hợp với bằng chứng tái lập, hoặc venue thực nghiệm phần mềm nếu có nhiều nhóm và sprint. Việc chọn venue phụ thuộc kết quả và hướng dẫn của giảng viên. Chốt đồng tác giả, chia sẻ nội dung doanh nghiệp và mức ẩn danh trước khi đề xuất gửi.

## 7. Nhân lực và tiến độ dự kiến

Tuần 1–2 chốt quyền, câu hỏi và giao thức. Tuần 3–5 hoàn thiện corpus, hợp đồng mù và thử nhỏ. Tuần 6–8 đo qua các sprint và đối chiếu log. Tuần 9–10 tổng hợp và rà bản thảo. Vai trò đề xuất kế thừa [phân công hiện hành](../CONTRIBUTIONS.md). Danh sách thành viên **đăng ký tiếp tục** sẽ do trưởng nhóm thu, chưa có xác nhận nguyện vọng.
