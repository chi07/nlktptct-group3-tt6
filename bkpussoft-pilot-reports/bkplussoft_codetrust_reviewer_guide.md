# Hướng dẫn review PR trong pilot CodeTrust tại BKplusSoft

Pilot đo khả năng tìm đúng đoạn mã triển khai yêu cầu, phát hiện sai lệch và thời gian review khi dùng ba cách làm. Mỗi người nhận một mã từ **R01 đến R06**, review **32 PR khác nhau** qua 3 lượt. Mỗi PR có tối đa **15 phút**, tương đương tối đa 480 phút review chủ động cho cả đợt. Điều phối viên sẽ gửi mã reviewer, cách truy cập công cụ và kênh nộp kết quả.

## 1. Tìm lượt review của bạn

Làm theo thứ tự lượt trong hàng mang mã của bạn. Ví dụ, **X/A** nghĩa là review cả ba PR của bộ X bằng chế độ A. Trong mỗi bộ, đi theo thứ tự trong bảng. Có thể chia mỗi lượt thành nhiều buổi. Mỗi PR chỉ được ghi thành một phiên.

| Mã reviewer | Lượt 1 | Lượt 2 | Lượt 3 |
|---|---|---|---|
| R01 | X/A | Y/B | Z/C |
| R02 | X/A | Y/C | Z/B |
| R03 | Y/B | Z/A | X/C |
| R04 | Z/B | X/C | Y/A |
| R05 | Y/C | Z/A | X/B |
| R06 | Z/C | X/B | Y/A |

| Bộ | PR | Tiêu chí dự kiến |
|---|---|---|
| X | [P03](https://github.com/BKplusSoftInc/api-python-codebase/pull/3) | Đăng ký hợp lệ trả 201 và tạo tài khoản chưa kích hoạt. |
| X | [T05](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/5) | Token hiện tại bị thu hồi sau khi đăng xuất thành công. |
| X | [P13](https://github.com/BKplusSoftInc/api-python-codebase/pull/13) | Gán lại cùng một role cho user vẫn trả 204 và danh sách chỉ có một mục. |
| X | [P01](https://github.com/BKplusSoftInc/api-python-codebase/pull/1) | GET /health trả 200 khi khởi động API và cấu hình PostgreSQL chạy theo hướng dẫn. |
| X | [T02](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/2) | Migration tạo bảng định danh và quan hệ có ràng buộc. Session liên kết user và credential được lưu dưới dạng hash. |
| X | [P06](https://github.com/BKplusSoftInc/api-python-codebase/pull/6) | GET /v1/me trả hồ sơ của token hợp lệ, không có password hash. Thiếu token nhận 401. |
| X | [T08](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/8) | CRUD user kiểm tra quyền theo hành động và bảo vệ tài khoản superuser khỏi cập nhật hoặc xóa qua endpoint. |
| X | [P10](https://github.com/BKplusSoftInc/api-python-codebase/pull/10) | Người có quyền có thể ban hoặc bỏ ban user. Ban làm session cũ mất hiệu lực và chặn đăng nhập. |
| X | [T11](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/11) | Danh mục role hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa role. |
| X | [T12](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/12) | Danh mục permission hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa permission. |
| X | [P15](https://github.com/BKplusSoftInc/api-python-codebase/pull/15) | GET /v1/me/permissions trả danh sách quyền hiện tại không trùng và trạng thái superuser. |
| Y | [T03](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/3) | Đăng ký trùng địa chỉ email đã chuẩn hóa trả 409. |
| Y | [P07](https://github.com/BKplusSoftInc/api-python-codebase/pull/7) | Đổi mật khẩu hợp lệ thu hồi mọi session đang có của tài khoản. |
| Y | [T14](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/14) | Gán permission không tồn tại vào role trả 404. |
| Y | [T01](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/1) | GET /health trả 200 khi khởi động API và cấu hình PostgreSQL chạy theo hướng dẫn. |
| Y | [P02](https://github.com/BKplusSoftInc/api-python-codebase/pull/2) | Migration tạo bảng định danh và quan hệ có ràng buộc. Session liên kết user và credential được lưu dưới dạng hash. |
| Y | [T04](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/4) | Đăng nhập bằng tài khoản hợp lệ tạo token có thời hạn. Tài khoản chưa kích hoạt hoặc bị ban nhận 401. |
| Y | [P08](https://github.com/BKplusSoftInc/api-python-codebase/pull/8) | CRUD user kiểm tra quyền theo hành động và bảo vệ tài khoản superuser khỏi cập nhật hoặc xóa qua endpoint. |
| Y | [T09](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/9) | Người có quyền có thể kích hoạt hoặc vô hiệu hóa user. Vô hiệu hóa làm session cũ mất hiệu lực. |
| Y | [P11](https://github.com/BKplusSoftInc/api-python-codebase/pull/11) | Danh mục role hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa role. |
| Y | [P12](https://github.com/BKplusSoftInc/api-python-codebase/pull/12) | Danh mục permission hỗ trợ đọc theo quyền và chỉ superuser được tạo, sửa hoặc xóa permission. |
| Y | [T16](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/16) | Bootstrap tạo một tài khoản quản trị hoạt động từ biến môi trường và email đã tồn tại bị từ chối. |
| Z | [P04](https://github.com/BKplusSoftInc/api-python-codebase/pull/4) | Tài khoản chưa kích hoạt, đã ban hoặc sai mật khẩu nhận 401 khi đăng nhập. |
| Z | [T07](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/7) | Mật khẩu hiện tại sai trả 403 và giữ nguyên mật khẩu đang dùng. |
| Z | [P14](https://github.com/BKplusSoftInc/api-python-codebase/pull/14) | Gỡ permission khỏi role làm quyền tương ứng mất hiệu lực. |
| Z | [P05](https://github.com/BKplusSoftInc/api-python-codebase/pull/5) | Đăng xuất thu hồi session hiện tại và token đó không còn truy cập được API. |
| Z | [T06](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/6) | GET /v1/me trả hồ sơ của token hợp lệ, không có password hash. Thiếu token nhận 401. |
| Z | [P09](https://github.com/BKplusSoftInc/api-python-codebase/pull/9) | Người có quyền có thể kích hoạt hoặc vô hiệu hóa user. Vô hiệu hóa làm session cũ mất hiệu lực. |
| Z | [T10](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/10) | Người có quyền có thể ban hoặc bỏ ban user. Ban làm session cũ mất hiệu lực và chặn đăng nhập. |
| Z | [T13](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/13) | Superuser có thể gán và gỡ role của user. Gán lặp không tạo bản ghi trùng. |
| Z | [T15](https://github.com/BKplusSoftInc/api-typescript-codebase/pull/15) | GET /v1/me/permissions trả danh sách quyền hiện tại không trùng và trạng thái superuser. |
| Z | [P16](https://github.com/BKplusSoftInc/api-python-codebase/pull/16) | Bootstrap tạo một tài khoản quản trị hoạt động từ biến môi trường và email đã tồn tại bị từ chối. |

## 2. Dùng công cụ theo chế độ được giao

| Chế độ | Cách review |
|---|---|
| **A** | Đọc tiêu chí và **Files changed** trên GitHub. Dùng công cụ review thường ngày, với CodeTrust tắt trong phiên này. |
| **B** | Dùng cùng tiêu chí và diff, mở thêm CodeTrust với phân tích cục bộ. Để tùy chọn gửi nội dung tới mô hình ở trạng thái tắt. |
| **C** | Dùng cùng tiêu chí và diff, mở thêm CodeTrust với mô hình và endpoint do điều phối viên xác nhận. Nếu cấu hình chưa sẵn sàng, ghi lỗi hệ thống để điều phối viên xử lý. |

Ở B và C, dán URL vào CodeTrust, chọn **Tải pull request**, đối chiếu SHA với phiếu phiên và chọn phạm vi tệp AI do điều phối viên cung cấp, rồi bấm **Phân tích PR**. Dùng liên kết và câu hỏi của CodeTrust để định vị đoạn mã. Kiểm tra từng nhận xét với diff hoặc ca thử trước khi ghi là phát hiện. Nếu GitHub hoặc CodeTrust hiển thị SHA khác phiếu phiên, ghi lại và báo điều phối viên trước khi tiếp tục.

## 3. Review từng PR

1. **Bắt đầu tính giờ** khi mở tiêu chí và bắt đầu đọc PR. Ghi giờ bắt đầu. Ghi riêng thời gian gián đoạn hoặc lỗi hệ thống để tính thời gian review chủ động.
2. **Định vị phần triển khai.** Với từng tiêu chí trên phiếu, ghi tệp, dòng hoặc khoảng dòng và hành vi đọc được. Nếu chưa tìm thấy, ghi rõ tiêu chí đó. Ghi số giây đã dùng để định vị.
3. **Ghi phát hiện có bằng chứng.** Mô tả hành vi mong đợi, hành vi quan sát được và tệp/dòng liên quan. Nếu đã chạy thử, ghi đầu vào, bước thử và kết quả. Nếu chỉ đọc diff, ghi nguồn là “đọc mã”.
4. **Chốt quyết định.** Chọn **Approve** nếu đủ căn cứ, **Yêu cầu sửa** nếu thấy thay đổi cần thiết, hoặc **Hết giờ** khi tới giới hạn. Giữ và nộp phần đã làm khi hết giờ. Ghi quyết định trong phiếu pilot.
5. **Nộp theo mã reviewer.** Gửi phiếu riêng cho điều phối viên qua kênh được chỉ định. Giữ nhận xét riêng đến khi các phiên hoàn tất để các reviewer có thể đánh giá độc lập.

## 4. Mẫu nộp cho mỗi PR

```text
Mã reviewer:
PR ID / URL:
Head SHA:
Lượt / chế độ:
Giờ bắt đầu / kết thúc (kèm múi giờ):
Thời gian review chủ động (giây):
Thời gian định vị (giây):

Tiêu chí 1:
Tệp và dòng / chưa định vị:
Hành vi quan sát được:

Phát hiện 1 (lặp lại nếu có, ghi “không ghi nhận” nếu trống):
- Hành vi mong đợi:
- Hành vi quan sát được:
- Vị trí và bằng chứng:
- Nguồn: đọc mã / kiểm thử / CodeTrust rồi xác minh

Quyết định: Approve / Yêu cầu sửa / Hết giờ
Gián đoạn, lỗi công cụ hoặc lý do phiên bị loại trừ:
```

## 5. Phản hồi sau mỗi chế độ

Chấm từ **1 đến 5** cho ba câu dưới đây, với **1 = hoàn toàn không đồng ý** và **5 = hoàn toàn đồng ý**.

- Tôi xác định được dòng mã triển khai tiêu chí.
- Tôi hiểu lý do cần sửa khi có vấn đề.
- Tôi tự tin vào quyết định review của mình.

Ghi thêm **một điều hữu ích, một trở ngại và một đề xuất cải tiến**. Điều phối viên sẽ đối chiếu phiếu với bộ đáp án chuẩn sau đợt review. Reviewer chỉ cần ghi quan sát và bằng chứng.
