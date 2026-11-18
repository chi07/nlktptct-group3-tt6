# Demo CodeTrust — TypeScript

PR: https://github.com/chi07/codetrust-typescript-demo/pull/1
-> Tải PR

## Tiêu chí chấp nhận

```text
total <= 0 raises RangeError.
Rejected orders are not passed to the repository and do not appear in savedOrders.
total > 0 is persisted exactly once.
A successfully saved order has status created and is returned to the caller.
```

## Yêu cầu ban đầu hoặc tiêu chí nghiệm thu

```text
Update the TypeScript order service so it rejects an order when its total is zero or negative by raising RangeError before persisting anything.
For a valid order, persist it through OrderRepository, mark its status as created, and return the saved order.
Add tests for invalid and valid totals.
```

## Chạy phân tích

Để trống checkbox gửi dữ liệu đến OpenAI API, rồi bấm **Phân tích PR**.

Khi xem kết quả, đối chiếu điều kiện chặn tổng tiền với yêu cầu tổng phải lớn hơn 0. Ca minh họa cần chú ý là `total = 0`.
