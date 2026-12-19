# Chạy thử CodeTrust V1.0

Các kịch bản dùng dữ liệu mẫu có sẵn. Xem [INSTALL.md](INSTALL.md) để khởi động máy chủ. Với PR GitHub mới, nhập URL trong giao diện, chọn tệp cần rà soát, nhập tiêu chí nguyên văn từ ticket được phép dùng rồi chọn phân tích. Với MR GitLab, dùng API cục bộ `POST /api/snapshots/gitlab-mr` với JSON chứa `mr` và `project`, sau đó gửi `snapshot_id` và tiêu chí tới `POST /api/reviews/analyze` theo [SRS](docs/srs.md). Lưu head SHA cùng kết quả. Vị trí và câu hỏi là gợi ý cho người duyệt xác nhận.

| Kịch bản | Thao tác | Đầu ra và tiêu chí đạt |
|---|---|---|
| **1. PR Python thông thường** | Mở [PR mẫu](http://127.0.0.1:8000/?sample=pr), chọn phân tích. Đối chiếu yêu cầu tổng tiền dương với đoạn kiểm tra và câu lệnh lưu đơn. | Danh sách mệnh đề Python có tệp và dòng. Chỉ ra được điều kiện `order.total <= 0` và nhánh báo lỗi trước thao tác lưu. Xuất JSON để xem nguồn tiêu chí và vị trí. |
| **2. Biên xung đột tên tệp, VLP Hình 3** | Chạy lệnh dưới đây. Mẫu web là [Hình 3](http://127.0.0.1:8000/?sample=figure3). | Đích trống cho một bản sao và giữ nguồn. Khi tên đích đã có, mô hình lỗi làm mất nguồn, ghi đè đích rồi phát sinh `KeyError`. Bản làm rõ giữ nguồn và các đích cũ, tạo `target_2` khi cả `target` và `target_1` đã có. |
| **3. Verifier thiếu khả năng thực thi** | Chạy bằng một venv Python sạch chỉ có thư viện chuẩn. Mở [mẫu sửa](http://127.0.0.1:8000/?sample=repair), phân tích, xác nhận mệnh đề và yêu cầu kiểm tra đã duyệt. | Đọc trạng thái verifier và lý do thiếu CrossHair, hoặc lỗi môi trường tương ứng. Reviewer ghi chưa kết luận và kiểm tra thủ công. HTTP 200 chỉ xác nhận API trả kết quả. |

```sh
(cd codetrust && ../.venv/bin/python -m unittest discover -s tests -p test_figure3.py -v)
```

Trong ca 2, client và server phân tích Python thực. Fixture mô phỏng trạng thái tệp bằng dictionary theo VLP tr. 5, Hình 3. Quy tắc hậu tố do nhóm ghi rõ như một cách làm rõ yêu cầu. Bản sửa và kỳ vọng đối chứng nằm ở fixture/bộ test, payload phân tích chỉ lấy hàm lỗi và yêu cầu ban đầu.

Ở máy có CrossHair, mẫu sửa dùng hợp đồng `pre: hi >= 0` và `post: __return__ <= hi`. Đọc [log nghiệm thu](reports/acceptance/README.md) để phân biệt phản ví dụ, đã duyệt hết đường đi và kết quả trong giới hạn. Replay dữ liệu LLM và chấm chỉ số bằng [REPRODUCE.md](REPRODUCE.md).

## Thử dữ liệu mới ngay tại buổi bảo vệ

Chạy `make demo` từ gốc. Đích b và b_1 đã tồn tại. Bản lỗi ghi đè b, mất a và trả target null. Bản làm rõ tạo b_2 và giữ nguyên cả ba tệp. Đổi dữ liệu tùy ý bằng lệnh sau.

```sh
(cd codetrust && ../.venv/bin/python -m reproduction.figure3 --source thu --destination luu --files '{"thu":"mới","luu":"cũ","luu_2":"giữ"}')
```

Kết quả mong đợi là luu_1. Xóa hai khóa luu và luu_2 để thử ca không xung đột, cả hai bản đều đạt. Tên nguồn phải tồn tại và khác tên đích. Mỗi bản chạy trên bản sao riêng của bảng tên trong bộ nhớ. Hợp đồng yêu cầu giữ nguyên mọi mục cũ và thêm đúng một bản sao. Quy tắc hậu tố là giả định của nhóm khi làm rõ Hình 3. Lệnh này không thao tác với tệp thật và không gửi dữ liệu đi.
