# CodeTrust · Tái tạo Verifiable Literate Programming

CodeTrust hỗ trợ rà soát mã Python do AI sinh bằng cách đối chiếu yêu cầu với mô tả hành vi được trích từ mã nguồn. Dự án tái tạo một phần phương pháp VLP và cung cấp ca xung đột tên tệp phỏng theo Hình 3.

Sau khi [cài đặt](INSTALL.md), chạy `make demo` để thấy ca mất tệp nguồn và `make reproduce` để đối chiếu các bảng chính ngoại tuyến. Xem [cách nhập dữ liệu mới](USAGE.md) và [giải trình hai đợt](REVIEW_RESPONSE.md).

## Hồ sơ bàn giao IT5440

| Hạng mục | Đường dẫn |
|---|---|
| Cài đặt, chạy thử, tái lập | [INSTALL](INSTALL.md), [USAGE](USAGE.md), [REPRODUCE](REPRODUCE.md) |
| Báo cáo, bài báo và slide | [Báo cáo](output/report.pdf), [bài báo tiếng Anh](output/paper.pdf), [slide](output/slides.pdf), [nguồn LaTeX và hình](output/latex/) |
| Nghiên cứu và giải trình | [Bảng giải trình](REVIEW_RESPONSE.md), [phiếu chốt bản nộp](docs/submission_it5440.md), [Research Blueprint](Research/BLUEPRINT.md), [nguồn tài liệu](docs/lit_search/) |
| Công cụ và thực nghiệm | [Mã, kiểm thử và cấu hình](codetrust/), [dữ liệu, bảng và script](reports/), [giao thức pilot](docs/preregistration_2026-12-14.md) |
| Hồ sơ doanh nghiệp | [Khảo sát và nguồn gốc](docs/asis_data/provenance.md), [xác nhận và phạm vi](docs/asis_data/confirmation_2026-12-15.md), [pilot A/B](bkplussoft-pilot-reports/codetrust-human-review/Codetrust_RQ3/) |
| Thành viên và AI | [Bảy thành viên và hiện vật](CONTRIBUTIONS.md), [khai báo sử dụng AI](AI_USAGE.md) |

Nhóm 03 · **TT6 CodeTrust** · Học phần IT5440. Nhóm phối hợp với BKplusSoft để khảo sát việc đối chiếu tiêu chí chấp nhận và hành vi của mã do AI sinh khi rà soát PR. Pipeline trích mệnh đề từ AST, xếp hạng liên kết tiêu chí–diff, đợi người duyệt xác nhận và chạy kiểm tra API/hợp đồng Python. Phiên sau sửa giữ cùng mục tiêu kiểm chứng.

| RQ | Bằng chứng chính |
|---|---|
| RQ1 · Định vị | PR100 P 36,4%, R 50,0% theo dòng chính xác. Pilot người báo giảm trung vị 30,1% thời gian tới vị trí đúng. |
| RQ2 · Sai lệch | Heuristic PR100 phát hiện 0/70. Pilot người tăng recall 4,2 điểm phần trăm, dưới ngưỡng đã khóa. |
| RQ3 · Kiểm chứng | API giữ riêng phát hiện 308/568 lỗi. Trong pilot người, verifier đổi đúng 2/11 quyết định đủ điều kiện. |

Pilot A/B được tái tính từ CSV công ty cung cấp (4 reviewer, 12 PR và 48 phiên). Việc đối chiếu độc lập log gốc còn mở. Panel agent và số công bố của VLP có phạm vi riêng. Parser hỗ trợ Python và TypeScript; kiểm tra API và CrossHair tập trung vào Python. Trạng thái live phụ thuộc dịch vụ và quyền sử dụng dữ liệu. Replay hoạt động với kết quả đã lưu.

## Rà soát pull request GitHub

- Dán URL `https://github.com/owner/repo/pull/42` hoặc điền `owner/repo` vào ô kho mã và nhập số PR. Chọn **Tải pull request**, đánh dấu các tệp do AI tạo rồi chọn **Phân tích PR**.
- Với repo private, sao chép `codetrust/.env.example` thành `codetrust/.env` và điền `CODETRUST_GITHUB_TOKEN`. Dùng fine-grained PAT giới hạn đúng repo, với quyền đọc **Pull requests** và **Contents**. Chạy `make run` từ thư mục gốc để ứng dụng tự đọc token lúc khởi động.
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

Mở [CodeTrust](http://127.0.0.1:8000) để tải PR GitHub. Để chạy offline, mở [PR mẫu](http://127.0.0.1:8000/?sample=pr) hoặc [mẫu vòng sửa](http://127.0.0.1:8000/?sample=repair), rồi chọn **Phân tích PR**. Chế độ phân tích cục bộ sử dụng thư viện chuẩn Python và chạy được khi thiếu API key. Dùng `Ctrl+C` để dừng. Chạy bộ kiểm thử bằng `make test`. Make tự dùng `.venv/bin/python` ở gốc nếu có; có thể chỉ định interpreter qua `PYTHON`.

CrossHair là phụ thuộc tùy chọn để kiểm tra thuộc tính. Từ gốc tạo môi trường và cài bằng `python3 -m venv .venv`, rồi `.venv/bin/python -m pip install -r codetrust/requirements-verifier.txt`. Thiếu CrossHair trả trạng thái `error`, không coi là kiểm tra đạt. Đánh giá detector trên corpus: `cd codetrust && python3 -m benchmark.run --detector null`. Cổng mặc định là 8000; nếu đang bận có thể chạy `CODETRUST_PORT=8011 make run`.

Repo nhóm chứa ứng dụng. Mã minh họa nhiều tệp được duy trì trong hai repo GitHub riêng. Clone repo rồi chạy `make run` từ thư mục gốc. Xem [hướng dẫn CodeTrust](codetrust/README.md) để cấu hình phân tích LLM tùy chọn.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| [requirements.md](requirements.md), [plan.md](plan.md) | Yêu cầu và checklist nghiệm thu |
| [AGENTS.md](AGENTS.md), [CONTEXT.md](CONTEXT.md) | Hướng dẫn làm việc và trạng thái bàn giao |
| [docs/](docs/) | Đặc tả, ghi chú triển khai, [ma trận truy vết](docs/traceability.md) và hướng dẫn tiểu luận |
| [papers/](papers/) | Bài báo VLP và tài liệu nghiên cứu |
| `reports/` | Kết quả thực nghiệm |
| `codetrust/` | Máy chủ Python, pipeline VLP, giao diện, ca tái tạo và kiểm thử |
| [Demo Python](https://github.com/chi07/codetrust-python-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-python-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |
| [Demo TypeScript](https://github.com/chi07/codetrust-typescript-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-typescript-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |
