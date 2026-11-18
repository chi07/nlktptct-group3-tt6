# CodeTrust — Phần cải tiến so với VLP

**Thời lượng đề xuất:** 5 slide, 4–5 phút. Dành nhiều thời gian nhất cho slide 3.

## Slide 1 — Từ VLP đến rà soát pull request

- VLP bắt đầu từ yêu cầu, sinh mã Python và dùng mô tả hành vi để hướng dẫn người dùng rà soát (§IV-A, Hình 3).
- CodeTrust bắt đầu từ PR đã có. Mỗi phiên lưu bản mã, quyết định của reviewer và kết quả kiểm chứng tương ứng.
- **Sơ đồ:** Tải PR → Đối chiếu với yêu cầu → Xem diff đề xuất → Áp dụng vào phiên mới → Kiểm chứng lại.

## Slide 2 — Rà soát theo diff trên Python và TypeScript

- Lưu SHA base/head. Đánh dấu mệnh đề giao với dòng thay đổi và cho reviewer chọn phạm vi mã AI.
- Dùng AST để mô tả hành vi. Chế độ mặc định phân tích cục bộ và gợi ý liên kết theo từ khóa.
- **Hình minh họa:** đặt diff cạnh mệnh đề tương ứng trong CodeTrust.

| PR demo | Tệp phân tích | Mệnh đề sinh ra | Mệnh đề liên quan đến diff |
|---|---:|---:|---:|
| Python #1 | 3 | 41 | 32 |
| TypeScript #1 | 3 | 34 | 27 |

*Hai PR thật cho thấy phạm vi phân tích và đánh dấu diff trên hai ngôn ngữ. Nguồn: [ghi chú triển khai](docs/implement_notes.md).*

## Slide 3 — Giữ bằng chứng qua mỗi vòng sửa

- Reviewer xem diff, quyết định áp dụng hoặc bác bỏ. Khi áp dụng, CodeTrust tạo phiên con và giữ liên kết về phiên gốc.
- Reviewer xác nhận lại mệnh đề và phê duyệt chạy cùng hợp đồng trên bản mã mới.

| Phiên | Cùng một hợp đồng | Kết quả CrossHair |
|---|---|---|
| Trước sửa | Với `hi >= 0`, kết quả phải nằm trong `[0, hi]` | Phản ví dụ `clamp(1, 0)` trả `1`, vượt cận trên |
| Sau sửa | Chạy lại hợp đồng trên phiên con | Duyệt hết đường đi trong giới hạn phân tích |

*CrossHair chạy thật. Bản sửa trong lượt kiểm thử do mô hình giả lập cung cấp. Đây là đối chiếu trước–sau trên cùng thuộc tính. Nguồn: [ghi chú triển khai](docs/implement_notes.md).*

## Slide 4 — Kiểm tra ca biên trên TypeScript

- Yêu cầu chặn tổng đơn hàng bằng 0 hoặc âm. Điều kiện `order.total < 0` bỏ sót trường hợp bằng 0.
- Thêm test với `total = 0` để kiểm tra hàm ném `RangeError` và kho vẫn rỗng.
- **Trước sửa:** test ca biên thất bại. **Sau khi đổi sang `<= 0`:** 3/3 test đạt.
- CodeTrust hỗ trợ rà soát TypeScript. Lượt kiểm chứng này chạy bằng `node --test` ngoài CodeTrust.

[Nội dung test trong guide TypeScript](demo_typescript.md)

## Slide 5 — Đo hiệu quả trên cùng một tập PR

- **Ba chế độ đề xuất:** đọc diff thủ công, CodeTrust cục bộ và CodeTrust có mô hình.
- Dùng cùng tập PR và tiêu chí chấm. Giữ đáp án tham chiếu ngoài dữ liệu gửi mô hình.
- Đo tỷ lệ phát hiện đúng, tỷ lệ bỏ sót và thời gian rà soát.
- **Trạng thái:** số liệu hiện có xác nhận phạm vi hỗ trợ và kết quả trước–sau trên các ca demo. So sánh hiệu quả giữa các chế độ và với VLP gốc vẫn cần thực nghiệm đối chứng.

[Bài báo gốc](papers/2607.02333v1.pdf) · [Tổng hợp đóng góp CodeTrust](codetrust.md)
