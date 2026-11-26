# CodeTrust — Phần cải tiến so với VLP

**Thời lượng đề xuất:** 5 slide, 4–5 phút. Dùng hai sơ đồ làm hình chính của slide 1 và bảng so sánh làm lời dẫn. Dành nhiều thời gian nhất cho slide 3.

## Slide 1 — Bốn điểm CodeTrust mở rộng từ VLP

> **Đóng góp chính:** CodeTrust giữ lại lịch sử từng vòng sửa và gắn kết quả kiểm chứng với đúng phiên bản mã. Người rà soát có thể xem bản sửa và chạy lại cùng thuộc tính để đối chiếu trước–sau.

| Bài báo gốc làm gì | CodeTrust cải tiến gì | Giá trị khi rà soát PR |
|---|---|---|
| Dùng phản hồi và phản ví dụ để sửa mã rồi cập nhật mô tả (§IV-A, §IV-D). | Cho reviewer **xem diff, áp dụng hoặc bác bỏ**. Khi áp dụng, tạo phiên con, giữ phiên gốc và yêu cầu xác nhận, phê duyệt lại. | Xem được bản sửa đã thay đổi gì và đối chiếu kết quả của cùng thuộc tính giữa hai phiên. |
| Sinh mã Python từ yêu cầu rồi chuyển mã thành mô tả hành vi để rà soát (§IV-A, Hình 3). | Áp dụng bước mô tả hành vi và đối chiếu yêu cầu lên **PR GitHub có sẵn**. Lưu SHA base/head và gắn mệnh đề với diff. | Biết đang rà bản mã nào và mệnh đề nào liên quan đến thay đổi. |
| Chuyển mã Python thành mô tả hành vi (§IV-B). | Bổ sung phân tích AST **TypeScript** và dùng chung giao diện diff, truy vết và xác nhận. | Rà soát được PR ở cả hai ngôn ngữ. CrossHair và đề xuất sửa hiện dành cho Python. |
| Dùng mô hình để truy vết ngữ nghĩa và phát hiện sai lệch (§IV-C, §V-A). | Bổ sung **chế độ AST và gợi ý theo từ khóa chạy cục bộ**. Khi bật mô hình, giao diện hiển thị đích gửi. | Có thể bắt đầu rà soát mà không cần gọi mô hình. Chất lượng gợi ý giữa hai chế độ còn cần đo. |

**Câu chốt:** “Nhóm giữ vòng xác nhận, sửa và kiểm chứng của VLP, rồi đưa nó vào PR GitHub. Điểm nổi bật là mỗi quyết định, bản sửa và kết quả kiểm chứng đều gắn với đúng phiên bản mã.”

### Hai pipeline để đặt cạnh nhau trên slide 1

#### VLP trong bài báo

```mermaid
flowchart LR
    A["Yêu cầu người dùng"] --> B["LLM sinh mã Python và assertion"]
    B --> C["Trích mô tả hành vi"]
    C --> D["Truy vết yêu cầu và phát hiện sai lệch"]
    D --> E["Người dùng rà soát và xác nhận"]
    E -->|Có phản hồi cần sửa| F["LLM sửa mã"]
    F --> C
    E -->|Đã xác nhận| G["Kiểm tra API và thuộc tính bằng CrossHair"]
    G -->|Có lỗi hoặc phản ví dụ| F
    G -->|Đạt trong phạm vi kiểm tra| H["Kết quả kiểm chứng"]
```

*Nguồn: [VLP, §IV-A–D và Hình 3](papers/2607.02333v1.pdf).*

#### CodeTrust

```mermaid
flowchart LR
    A["PR GitHub và yêu cầu"] --> B["Snapshot PR: SHA base/head và diff"]
    B --> C["AST Python hoặc TypeScript → mô tả hành vi"]
    C --> D["Đối chiếu yêu cầu: từ khóa hoặc mô hình"]
    D --> E["Người rà soát xác nhận hoặc chỉnh mô tả"]
    E -->|Có phản hồi cần sửa| F["Đề xuất bản sửa Python"]
    F --> G{"Xem diff và quyết định"}
    G -->|Bác bỏ| E
    G -->|Áp dụng| H["Tạo phiên con, giữ liên kết về phiên gốc"]
    H -->|Trích lại mô tả, xác nhận lại| C
    E -->|Phê duyệt thuộc tính Python| I["Chạy CrossHair"]
    I -->|Có phản ví dụ| F
    I --> J["Lưu kết quả theo phiên bản mã"]
    classDef improvement fill:#ede9fe,stroke:#6d28d9,color:#241453
    class B,G,H,J improvement
```

**Các ô tím là điểm CodeTrust bổ sung.** Khi có bản sửa, giữ nguyên thuộc tính cần kiểm tra và chạy lại trên phiên con để đối chiếu hai kết quả. Kiểm tra API tĩnh cho Python được thực hiện khi phân tích PR.

## Slide 2 — Rà soát theo diff trên Python và TypeScript

- **Từ mã Python sinh trong VLP (§IV-A–B) → rà soát PR Python và TypeScript.** Lưu SHA base/head. Đánh dấu mệnh đề giao với dòng thay đổi và cho reviewer chọn phạm vi mã AI.
- Dùng AST để mô tả hành vi. Chế độ mặc định phân tích cục bộ và gợi ý liên kết theo từ khóa.
- **Hình minh họa:** đặt diff cạnh mệnh đề tương ứng trong CodeTrust.

| PR demo | Tệp phân tích | Mệnh đề sinh ra | Mệnh đề liên quan đến diff |
|---|---:|---:|---:|
| Python #1 | 3 | 41 | 32 |
| TypeScript #1 | 3 | 34 | 27 |

*Hai PR thật cho thấy phạm vi phân tích và đánh dấu diff trên hai ngôn ngữ. Nguồn: [ghi chú triển khai](docs/implement_notes.md).*

## Slide 3 — Cải tiến chính: đối chiếu trước–sau trên cùng thuộc tính

- **Từ vòng sửa theo phản hồi trong VLP (§IV-A, §IV-D) → vòng sửa có lịch sử theo từng phiên mã.** Reviewer xem diff, quyết định áp dụng hoặc bác bỏ. Khi áp dụng, CodeTrust tạo phiên con và giữ liên kết về phiên gốc.
- Reviewer xác nhận lại mệnh đề và phê duyệt chạy cùng hợp đồng trên bản mã mới.

| Phiên | Cùng một hợp đồng | Kết quả CrossHair |
|---|---|---|
| Trước sửa | Với `hi >= 0`, kết quả phải nằm trong `[0, hi]` | Phản ví dụ `clamp(1, 0)` trả `1`, vượt cận trên |
| Sau sửa | Chạy lại hợp đồng trên phiên con | Duyệt hết đường đi trong giới hạn phân tích |

**Điểm cần chỉ trên slide:** Hai phiên có bản mã khác nhau và cùng hợp đồng. Người rà soát nhìn được diff, phản ví dụ trước sửa và kết quả kiểm tra lại sau sửa.

*CrossHair chạy thật. Bản sửa trong lượt kiểm thử do mô hình giả lập cung cấp. Đây là đối chiếu trước–sau trên cùng thuộc tính. Nguồn: [ghi chú triển khai](docs/implement_notes.md).*

## Slide 4 — Kiểm tra ca biên trên TypeScript

- **Từ mô tả hành vi Python trong VLP (§IV-B) → mô tả hành vi TypeScript trong CodeTrust.** Yêu cầu chặn tổng đơn hàng bằng 0 hoặc âm. Điều kiện `order.total < 0` bỏ sót trường hợp bằng 0.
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
