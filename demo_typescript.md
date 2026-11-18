# Demo CodeTrust — TypeScript

PR: https://github.com/chi07/codetrust-typescript-demo/pull/1
-> Tải PR

## Tiêu chí chấp nhận (mở Tùy chọn)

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

Để trống checkbox **Phân tích bằng mô hình**, rồi bấm **Phân tích PR**.

Khi xem kết quả, đối chiếu điều kiện chặn tổng tiền với yêu cầu tổng phải lớn hơn 0. Ca minh họa cần chú ý là `total = 0`.

## Đề xuất sửa mã

Trong **Mô tả hành vi dễ đọc**, đối chiếu điều kiện `order.total < 0` với yêu cầu `total <= 0`. Có thể **Chỉnh sửa** mệnh đề và lưu nội dung sau làm phản hồi rà soát.

```text
Reject an order when its total is zero or negative by raising RangeError before saving it.
```

**Nếu thầy hỏi vì sao nút tạo đề xuất bị khóa** — Bản hiện tại chỉ tạo diff cho hàm Python đồng bộ cấp module. Với TypeScript, trình diễn phát hiện và ghi nhận sai lệch. Bản sửa ví dụ là đổi điều kiện thành `order.total <= 0` trong PR.

## Kiểm chứng nội dung đã xác nhận

**Xác nhận** hoặc **Chỉnh sửa** lưu quyết định của người rà soát. Để kiểm chứng ca biên bằng test, dán đoạn sau vào cuối `tests/order-service.test.ts` trong repo demo, rồi chạy `node --test`.

```ts
test('rejects a zero total before persisting it', () => {
  const order: Order = { total: 0, status: 'draft' };
  const repository = new OrderRepository();

  assert.throws(() => createOrder(order, repository), RangeError);
  assert.deepEqual(repository.savedOrders, []);
});
```

Test dự kiến thất bại trên PR hiện tại và đạt khi điều kiện được sửa thành `order.total <= 0`.

**Nếu thầy hỏi có chạy CrossHair cho TypeScript không** — CrossHair trong bản này chỉ chạy assertion hoặc hợp đồng pre/post cho Python. Để trình diễn bước đó trên giao diện, dùng mẫu vòng sửa theo [guide Python](demo_python.md#kiểm-chứng-nội-dung-đã-xác-nhận).
