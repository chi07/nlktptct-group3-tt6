# Demo CodeTrust — Python

PR: https://github.com/chi07/codetrust-python-demo/pull/1
-> Tải PR

## Tiêu chí chấp nhận (mở Tùy chọn)

```text
total <= 0 raises ValueError.
Rejected orders are not passed to the repository and do not appear in saved_orders.
total > 0 is persisted exactly once.
A successfully saved order has status created and is returned to the caller.
```

## Yêu cầu ban đầu hoặc tiêu chí nghiệm thu

```text
Update the Python order service so it rejects an order when its total is zero or negative by raising ValueError before persisting anything.
For a valid order, persist it through OrderRepository, mark its status as created, and return the saved order.
Add tests for invalid and valid totals.
```

## Chạy phân tích

Để trống checkbox **Phân tích bằng mô hình**, rồi bấm **Phân tích PR**.

Khi xem kết quả, đối chiếu điều kiện chặn tổng tiền với yêu cầu tổng phải lớn hơn 0. Ca minh họa cần chú ý là `total = 0`.

## Đề xuất sửa mã

1. Trong **Mô tả hành vi dễ đọc**, mở mệnh đề điều kiện trong `create_order()` và bấm **Chỉnh sửa**. Dán nội dung sau.

   ```text
   Reject an order when its total is zero or negative by raising ValueError before saving it. Preserve the existing behavior for positive totals.
   ```

2. Trong **Đề xuất sửa mã**, chọn **Mô tả đã chỉnh** làm **Nguồn phản hồi**. Tính năng này cần mô hình đã cấu hình và checkbox đồng ý riêng cho lần đề xuất. Bấm **Tạo đề xuất sửa**.
3. Xem diff. Điểm cần kiểm tra là điều kiện chặn phải bao gồm `total = 0`. Chọn **Áp dụng vào phiên mới** hoặc **Bác bỏ đề xuất**. Phiên mới chỉ tồn tại trong CodeTrust. PR trên GitHub cần được cập nhật riêng nếu muốn đưa bản sửa lên kho.

**Nếu thầy hỏi đề xuất dựa vào đâu** — Nguồn sửa có thể là mô tả đã chỉnh, câu hỏi đã xác nhận hoặc phản ví dụ từ CrossHair. Bản hiện tại tạo diff cho một hàm Python đồng bộ cấp module. Người rà soát quyết định có áp dụng và xác nhận lại trên phiên mới.

## Kiểm chứng nội dung đã xác nhận

Mở [mẫu vòng sửa](http://127.0.0.1:8000/?sample=repair) rồi bấm **Phân tích PR** để demo CrossHair với hàm `clamp(x, hi)` độc lập. PR đơn hàng chỉ tải các tệp thay đổi, nên có thể thiếu module được import khi kiểm chứng động. Máy chạy demo cần CrossHair. Có thể cài bằng `python3 -m pip install -r codetrust/requirements-verifier.txt` trong cùng môi trường Python dùng để chạy CodeTrust.

1. Mở nhóm `clamp()` trong **Mô tả hành vi dễ đọc** và bấm **Xác nhận** ở mệnh đề trả về trong thân hàm.
2. Trong **Kiểm chứng nội dung đã xác nhận**, chọn mệnh đề đó và điền hợp đồng.

   | Ô | Nội dung |
   |---|---|
   | Tiền điều kiện | `hi >= 0` |
   | Hậu điều kiện | `0 <= __return__ <= hi` |
   | Ngoại lệ được phép | Để trống |

3. Bấm **Thêm hợp đồng**, tích **Phê duyệt chạy** cho kiểm tra mới, rồi bấm **Chạy kiểm tra đã phê duyệt** và xác nhận hộp thoại. Kết quả mẫu là phản ví dụ `clamp(1, 0)` trả về `1`, vượt cận trên `0`.
4. Nếu có mô hình được phép dùng, chọn phản ví dụ này làm nguồn đề xuất sửa. Sau khi áp dụng, mở phiên mới, xác nhận lại mệnh đề, điền lại hợp đồng gốc và phê duyệt chạy lại cùng thuộc tính.

**Nếu thầy hỏi đã chứng minh đúng chưa** — Xác nhận mô tả là quyết định của người rà soát. CrossHair kiểm tra một thuộc tính cụ thể trong giới hạn phân tích. Phản ví dụ chỉ ra đầu vào vi phạm thuộc tính. Kết quả không tìm thấy phản ví dụ chưa đủ để kết luận toàn bộ chương trình đúng. Bước CrossHair chạy cục bộ và thực thi mã mẫu được tin cậy.
