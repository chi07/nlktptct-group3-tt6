# CodeTrust · Tái tạo Verifiable Literate Programming

CodeTrust hỗ trợ rà soát mã Python do AI sinh bằng cách đối chiếu yêu cầu với mô tả hành vi được trích từ mã nguồn. Dự án tái tạo một phần phương pháp VLP và cung cấp ca xung đột tên tệp phỏng theo Hình 3.

## Chạy ứng dụng

Máy cần Python 3.10 trở lên và Make. Từ thư mục chứa README này, chạy:

```sh
make run
```

Mở [CodeTrust](http://127.0.0.1:8000), chọn **Tải ví dụ Hình 3**, **Tải PR mẫu** hoặc **Tải mẫu vòng sửa**, rồi chọn **Phân tích thay đổi**. Chế độ phân tích cục bộ sử dụng thư viện chuẩn Python và chạy được khi thiếu API key. Dùng `Ctrl+C` để dừng. Chạy bộ kiểm thử bằng `make test`. Make tự dùng `.venv/bin/python` ở gốc nếu có; có thể chỉ định interpreter qua `PYTHON`.

CrossHair là phụ thuộc tùy chọn để kiểm tra thuộc tính. Từ gốc tạo môi trường và cài bằng `python3 -m venv .venv`, rồi `.venv/bin/python -m pip install -r codetrust/requirements-verifier.txt`. Thiếu CrossHair trả trạng thái `error`, không coi là kiểm tra đạt. Đánh giá detector trên corpus: `cd codetrust && python3 -m benchmark.run --detector null`. Cổng mặc định là 8000; nếu đang bận có thể chạy `CODETRUST_PORT=8011 make run`.

Repo nhóm chứa cả ứng dụng và mã minh họa. Clone repo rồi chạy `make run` từ thư mục gốc. Xem [hướng dẫn CodeTrust](codetrust/README.md) để cấu hình phân tích LLM tùy chọn.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| [requirements.md](requirements.md), [plan.md](plan.md) | Yêu cầu và checklist nghiệm thu |
| [AGENTS.md](AGENTS.md), [CONTEXT.md](CONTEXT.md) | Hướng dẫn làm việc và trạng thái bàn giao |
| [docs/](docs/) | Đặc tả, ghi chú triển khai, [ma trận truy vết](docs/traceability.md) và hướng dẫn tiểu luận |
| [papers/](papers/) | Bài báo VLP và tài liệu nghiên cứu |
| `reports/`, `assets/` | Kết quả thực nghiệm và tài sản minh họa khi phát sinh |
| `codetrust/` | Máy chủ Python, pipeline VLP, giao diện, ca tái tạo và kiểm thử |
| `demo-repo/` | Mã Python dùng làm dữ liệu minh họa |
