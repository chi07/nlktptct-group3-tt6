# CodeTrust — Đưa VLP vào quy trình rà soát pull request

CodeTrust áp dụng một phần Verifiable Literate Programming (VLP). Phương pháp được kế thừa gồm trích mô tả hành vi từ mã, đối chiếu với yêu cầu, xác nhận của người rà soát, sửa mã và kiểm chứng thuộc tính. Bài báo trình bày vòng này trên mã Python sinh từ yêu cầu (§IV-A–D). CodeTrust đưa vòng rà soát vào PR GitHub có sẵn và **gắn từng quyết định, bản sửa và kết quả kiểm chứng với đúng phiên bản mã**. Đây là cải tiến về quy trình và khả năng truy vết. Hiệu quả phát hiện lỗi so với VLP gốc còn cần thực nghiệm đối chứng.

## Những điểm nổi bật so với bài báo gốc

| Phần mở rộng | Bài báo gốc làm gì → CodeTrust cải tiến gì | Bằng chứng hiện có |
|---|---|---|
| **Rà soát PR GitHub theo bản mã cụ thể** | VLP bắt đầu từ yêu cầu và sinh mã Python (§IV-A, Hình 3). CodeTrust bắt đầu từ PR có sẵn, lưu SHA base/head, hiển thị diff, đánh dấu mệnh đề giao với dòng thay đổi và cho reviewer chọn tệp do AI tạo. | Đã nhập hai PR demo thật, mỗi PR có ba tệp. Phân tích cục bộ tạo 41 mệnh đề Python và 34 mệnh đề TypeScript. |
| **Theo dõi quyết định qua các vòng sửa** | VLP đưa phản hồi và phản ví dụ vào vòng sửa (§IV-A, §IV-D). CodeTrust lưu diff đề xuất, quyết định áp dụng hoặc bác bỏ, liên kết phiên cha–con và trạng thái xác nhận. Reviewer xác nhận và phê duyệt lại trên phiên con. Nếu thuộc tính cũ bị thay đổi hoặc mất, phiên mới đánh dấu mục tiêu cần diễn đạt lại. | Kiểm thử Chrome với mô hình giả và CrossHair thật ghi nhận phản ví dụ `clamp(1, 0)` trước sửa. Sau khi áp dụng và chạy lại cùng hợp đồng, CrossHair duyệt hết đường đi trong giới hạn. |
| **Mở rộng mô tả hành vi sang TypeScript** | Bộ chuyển đổi trong bài báo tập trung vào Python (§IV-B). CodeTrust bổ sung bộ phân tích AST TypeScript để dùng chung luồng xem diff, truy vết và xác nhận. | PR TypeScript có thể được rà soát trên giao diện. Ca `total = 0` đã được kiểm tra bằng `node --test`. Đề xuất sửa tự động và CrossHair hiện hỗ trợ Python. |
| **Phân tích cục bộ mặc định** | Bài báo đánh giá pipeline VLP với mô hình gọi qua API (§V-A). CodeTrust có chế độ AST và gợi ý liên kết theo từ khóa để rà soát khi chưa dùng mô hình. Giao diện hiển thị đích gửi khi bật mô hình và yêu cầu đồng ý riêng cho đề xuất sửa. | Hai PR demo đã chạy ở chế độ cục bộ. Chế độ từ khóa có phạm vi hẹp hơn pipeline truy vết ngữ nghĩa và phát hiện sai lệch ở §IV-C, Bảng II. |

## Hướng cải tiến ưu tiên

1. **Ưu tiên diff nhưng giữ ngữ cảnh cần thiết.** Xếp hạng mệnh đề theo dòng thay đổi, bổ sung định nghĩa và lời gọi liên quan ngoài diff. So sánh với cách quét hiện tại trên cùng PR bằng recall sai lệch, thời gian rà soát và số mệnh đề phải đọc.
2. **Đóng vòng kiểm chứng TypeScript.** Dùng phản hồi của reviewer để soạn test ca biên, yêu cầu duyệt trước khi chạy và gắn kết quả với snapshot. Đo tỷ lệ test thất bại trên mã lỗi và đạt sau bản sửa, đồng thời kiểm tra hồi quy.
3. **Đo tác động của từng đóng góp.** Theo thiết kế đánh giá và ablation ở §V, so sánh rà soát diff thủ công, CodeTrust cục bộ và CodeTrust có mô hình trên cùng tập PR và tiêu chí. Giữ oracle tách khỏi payload. Báo cáo precision/recall, thời gian và chi phí theo từng chế độ.

Các kết quả hiện có xác nhận luồng hoạt động trên những ca đã thử. Đánh giá đối chứng với VLP gốc và nghiên cứu người dùng vẫn là phần việc tiếp theo.

[Bài báo gốc](papers/2607.02333v1.pdf) · [Bằng chứng triển khai](docs/implement_notes.md) · [Ma trận truy vết](docs/traceability.md) · [Demo Python](demo_python.md) · [Demo TypeScript](demo_typescript.md)
