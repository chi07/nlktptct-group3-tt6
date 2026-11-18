# CodeTrust · Tái tạo Verifiable Literate Programming

CodeTrust hỗ trợ rà soát mã Python do AI sinh bằng cách đối chiếu yêu cầu với mô tả hành vi được trích từ mã nguồn. Dự án tái tạo một phần phương pháp VLP và cung cấp ca xung đột tên tệp phỏng theo Hình 3.

## Rà soát pull request GitHub

- Dán URL `https://github.com/owner/repo/pull/42` hoặc điền `owner/repo` vào ô kho mã và nhập số PR. Chọn **Tải pull request**, đánh dấu các tệp do AI tạo rồi chọn **Phân tích PR**.
- Với repo private, sao chép `codetrust/.env.example` thành `codetrust/.env` và điền `CODETRUST_GITHUB_TOKEN`. Dùng fine-grained PAT giới hạn đúng repo, với quyền đọc **Pull requests** và **Contents**. Từ thư mục gốc, chạy `set -a; source codetrust/.env; set +a` trong Bash/Zsh trước khi chạy `make run` để token có sẵn ngay từ lần nhập PR đầu tiên.
- CodeTrust ghi SHA base/head và phân tích cục bộ các tệp Python hoặc TypeScript thay đổi. PR body được giữ ngoài prompt phân tích. Nếu có yêu cầu gốc, nhập vào ô yêu cầu và chọn đúng nguồn trước khi chạy.
- **Rà soát bản mới nhất** tạo phiên mới khi SHA đổi. Dùng danh sách phiên trong tab hiện tại để mở lại kết quả cũ trong lúc server còn chạy. Giới hạn nhập 100 tệp thay đổi mỗi PR và áp dụng giới hạn snapshot hiện có.

Hướng dẫn điền form có sẵn cho [demo Python](demo_python.md) và [demo TypeScript](demo_typescript.md).

## Rà soát TypeScript

Cài Node.js và chạy `npm ci --prefix codetrust` từ thư mục gốc. CodeTrust nhận tệp `.ts` từ pull request GitHub. Parser trích mô tả và vị trí từ AST, hỗ trợ luồng truy vết và xác nhận hiện có. CrossHair và kiểm tra API thư viện chuẩn vẫn dành cho Python.

## Chạy ứng dụng

Máy cần Python 3.10 trở lên và Make. Từ thư mục chứa README này, chạy:

```sh
make run
```

Mở [CodeTrust](http://127.0.0.1:8000), chọn **Tải ví dụ Hình 3**, **Tải PR mẫu** hoặc **Tải mẫu vòng sửa**, rồi chọn **Phân tích PR**. Chế độ phân tích cục bộ sử dụng thư viện chuẩn Python và chạy được khi thiếu API key. Dùng `Ctrl+C` để dừng. Chạy bộ kiểm thử bằng `make test`. Make tự dùng `.venv/bin/python` ở gốc nếu có; có thể chỉ định interpreter qua `PYTHON`.

CrossHair là phụ thuộc tùy chọn để kiểm tra thuộc tính. Từ gốc tạo môi trường và cài bằng `python3 -m venv .venv`, rồi `.venv/bin/python -m pip install -r codetrust/requirements-verifier.txt`. Thiếu CrossHair trả trạng thái `error`, không coi là kiểm tra đạt. Đánh giá detector trên corpus: `cd codetrust && python3 -m benchmark.run --detector null`. Cổng mặc định là 8000; nếu đang bận có thể chạy `CODETRUST_PORT=8011 make run`.

Repo nhóm chứa ứng dụng. Mã minh họa nhiều tệp được duy trì trong hai repo GitHub riêng. Clone repo rồi chạy `make run` từ thư mục gốc. Xem [hướng dẫn CodeTrust](codetrust/README.md) để cấu hình phân tích LLM tùy chọn.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| [requirements.md](requirements.md), [plan.md](plan.md) | Yêu cầu và checklist nghiệm thu |
| [AGENTS.md](AGENTS.md), [CONTEXT.md](CONTEXT.md) | Hướng dẫn làm việc và trạng thái bàn giao |
| [docs/](docs/) | Đặc tả, ghi chú triển khai, [ma trận truy vết](docs/traceability.md) và hướng dẫn tiểu luận |
| [papers/](papers/) | Bài báo VLP và tài liệu nghiên cứu |
| `reports/`, `assets/` | Kết quả thực nghiệm và tài sản minh họa khi phát sinh |
| `codetrust/` | Máy chủ Python, pipeline VLP, giao diện, ca tái tạo và kiểm thử |
| [Demo Python](https://github.com/chi07/codetrust-python-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-python-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |
| [Demo TypeScript](https://github.com/chi07/codetrust-typescript-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-typescript-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |
