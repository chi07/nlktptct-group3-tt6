"""
# Demo CodeTrust — TypeScript

1. Nếu chưa có PR, mở trang so sánh và bấm **Create pull request**. Tiêu đề có thể dùng `Validate order totals before saving`. [Mở trang so sánh](https://github.com/chi07/codetrust-typescript-demo/compare/main...codex%2Fpositive-total-validation?expand=1)
2. Dán URL thực tế dạng `https://github.com/chi07/codetrust-typescript-demo/pull/<số-PR>` vào **Pull request GitHub**. Để trống **Kho GitHub** khi dùng URL đầy đủ. Nếu chỉ nhập số PR, điền `chi07/codetrust-typescript-demo` vào **Kho GitHub**.
3. Bấm **Tải pull request**, giữ cả 3 tệp được chọn và đặt **Nguồn yêu cầu** là **Yêu cầu ban đầu cho AI**.

## Dán vào ô Tiêu chí chấp nhận

```text
total <= 0 raises RangeError.
Rejected orders are not passed to the repository and do not appear in savedOrders.
total > 0 is persisted exactly once.
A successfully saved order has status created and is returned to the caller.
```

## Dán vào ô Yêu cầu ban đầu hoặc tiêu chí nghiệm thu

```text
Update the TypeScript order service so it rejects an order when its total is zero or negative by raising RangeError before persisting anything.
For a valid order, persist it through OrderRepository, mark its status as created, and return the saved order.
Add tests for invalid and valid totals.
```

## Chạy phân tích

Để trống checkbox gửi dữ liệu đến OpenAI API, rồi bấm **Phân tích PR**.

Khi xem kết quả, đối chiếu điều kiện chặn tổng tiền với yêu cầu tổng phải lớn hơn 0. Ca minh họa cần chú ý là `total = 0`.
"""
