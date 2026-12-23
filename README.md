# CodeTrust · Tái tạo Verifiable Literate Programming

CodeTrust hỗ trợ rà soát mã Python do AI sinh bằng cách đối chiếu yêu cầu với mô tả hành vi được trích từ mã nguồn. Dự án tái tạo một phần phương pháp VLP và cung cấp ca xung đột tên tệp phỏng theo Hình 3.

Sau khi [cài đặt](INSTALL.md), chạy `make demo` để thấy ca mất tệp nguồn và `make reproduce` để đối chiếu các bảng chính ngoại tuyến. Xem [cách nhập dữ liệu mới](USAGE.md) và [giải trình hai đợt](REVIEW_RESPONSE.md).

## Hồ sơ bàn giao IT5440

| Hạng mục | Đường dẫn |
|---|---|
| Cài đặt, chạy thử, tái lập | [INSTALL](INSTALL.md), [USAGE](USAGE.md), [REPRODUCE](REPRODUCE.md) |
| Bài báo | [Paper](Paper/README.md) |
| Công cụ | [Code](Code/USER_GUIDE.md) |
| Gói thực nghiệm | [Experiments](Experiments/README.md) |
| Khảo sát, AS-IS/TO-BE, pilot và xác nhận | [Industrial_Evaluation](Industrial_Evaluation/PILOT_GUIDE.md) |
| Tài liệu tham khảo | [Reference](Reference/README.md) |
| Báo cáo và phụ lục | [Report](Report/Tai_lieu_bo_sung/README.md) |
| Slide tiến độ và bảo vệ | [Presentation](Presentation/README.md) |
| Giải trình và hướng nghiên cứu | [Giải trình](REVIEW_RESPONSE.md), [phiếu chốt bản nộp](docs/submission_it5440.md), [Research Blueprint](Research/BLUEPRINT.md) |
| Thành viên và AI | [Bảy thành viên và hiện vật](CONTRIBUTIONS.md), [khai báo sử dụng AI](AI_USAGE.md) |

Nhóm 03 · **TT6 CodeTrust** · Học phần IT5440. Nhóm phối hợp với BKplusSoft để khảo sát việc đối chiếu tiêu chí chấp nhận và hành vi của mã do AI sinh khi rà soát PR. Pipeline trích mệnh đề từ AST, xếp hạng liên kết tiêu chí–diff, đợi người duyệt xác nhận và chạy kiểm tra API/hợp đồng Python. Phiên sau sửa giữ cùng mục tiêu kiểm chứng.

| RQ | Bằng chứng chính |
|---|---|
| RQ1 · Định vị | PR100 khớp dòng P 36,4%, R 50,0%. Baseline từ khóa trên diff đạt P 52,0%, R 81,25%. |
| RQ2 · Sai lệch | Heuristic PR100 phát hiện 0/70. |
| RQ3 · Kiểm chứng | API giữ riêng phát hiện 308/568 lỗi. CrossHair tìm đủ 10 lỗi ngưỡng khi có hợp đồng, không báo nhầm trên 10 bản sạch. |

Chưa có dữ liệu xác thực để đo tác động lên thời gian và quyết định của người rà soát. Biên bản 23/12 ghi dùng thử có hỗ trợ trên mẫu của nhóm. Bộ CSV RV dùng thử bộ chấm. Panel A/B với agent đo khả thi kỹ thuật trên kho thử.

## Rà soát pull request GitHub

- Dán URL `https://github.com/owner/repo/pull/42` hoặc điền `owner/repo` vào ô kho mã và nhập số PR. Chọn **Tải pull request**, đánh dấu các tệp do AI tạo rồi chọn **Phân tích PR**.
- Với repo private, sao chép `Code/.env.example` thành `Code/.env` và điền `CODETRUST_GITHUB_TOKEN`. Dùng fine-grained PAT giới hạn đúng repo, với quyền đọc **Pull requests** và **Contents**. Chạy `make run` từ thư mục gốc để ứng dụng tự đọc token lúc khởi động.
- CodeTrust ghi SHA base/head và phân tích cục bộ các tệp Python hoặc TypeScript thay đổi. PR body được giữ ngoài prompt phân tích. Nếu có yêu cầu gốc, nhập vào ô yêu cầu và chọn đúng nguồn trước khi chạy.
- **Rà soát bản mới nhất** tạo phiên mới khi SHA đổi. Dùng danh sách phiên trong tab hiện tại để mở lại kết quả cũ trong lúc server còn chạy. Giới hạn nhập 100 tệp thay đổi mỗi PR và áp dụng giới hạn snapshot hiện có.

Hướng dẫn điền form có sẵn cho [demo Python](demo_python.md) và [demo TypeScript](demo_typescript.md).

## Rà soát TypeScript

Cài Node.js và chạy `(cd Code && npm ci)` từ thư mục gốc. CodeTrust nhận tệp `.ts` từ pull request GitHub. Parser trích mô tả và vị trí từ AST, hỗ trợ luồng truy vết và xác nhận hiện có. CrossHair và kiểm tra API thư viện chuẩn vẫn dành cho Python.

## Chạy ứng dụng

Máy cần Python 3.10 trở lên và Make. Từ thư mục chứa README này, chạy:

```sh
make run
```

Mở [CodeTrust](http://127.0.0.1:8000) để tải PR GitHub. Để chạy offline, mở [PR mẫu](http://127.0.0.1:8000/?sample=pr) hoặc [mẫu vòng sửa](http://127.0.0.1:8000/?sample=repair), rồi chọn **Phân tích PR**. Chế độ phân tích cục bộ sử dụng thư viện chuẩn Python và chạy được khi thiếu API key. Dùng `Ctrl+C` để dừng. Chạy bộ kiểm thử bằng `make test`. Make tự dùng `.venv/bin/python` ở gốc nếu có; có thể chỉ định interpreter qua `PYTHON`.

CrossHair là phụ thuộc tùy chọn để kiểm tra thuộc tính. Từ gốc tạo môi trường và cài bằng `python3 -m venv .venv`, rồi `.venv/bin/python -m pip install -r Code/requirements-verifier.txt`. Thiếu CrossHair trả trạng thái `error`, không coi là kiểm tra đạt. Đánh giá detector trên corpus: `cd Code && python3 -m benchmark.run --detector null`. Cổng mặc định là 8000; nếu đang bận có thể chạy `CODETRUST_PORT=8011 make run`.

Repo nhóm chứa ứng dụng. Mã minh họa nhiều tệp được duy trì trong hai repo GitHub riêng. Clone repo rồi chạy `make run` từ thư mục gốc. Xem [hướng dẫn CodeTrust](Code/USER_GUIDE.md) để cấu hình phân tích LLM tùy chọn.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| [requirements.md](requirements.md), [plan.md](plan.md) | Yêu cầu và checklist nghiệm thu |
| [AGENTS.md](AGENTS.md), [CONTEXT.md](CONTEXT.md) | Hướng dẫn làm việc và trạng thái bàn giao |
| [docs/](docs/) | Đặc tả, ghi chú triển khai, [ma trận truy vết](docs/traceability.md) và hướng dẫn tiểu luận |
| [Paper/Supplementary/](Paper/Supplementary/) | Bài báo VLP và tài liệu nghiên cứu |
| `Experiments/` | Kết quả thực nghiệm |
| `Code/` | Máy chủ Python, pipeline VLP, giao diện, ca tái tạo và kiểm thử |
| [Demo Python](https://github.com/chi07/codetrust-python-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-python-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |
| [Demo TypeScript](https://github.com/chi07/codetrust-typescript-demo) | [So sánh nhánh demo với main](https://github.com/chi07/codetrust-typescript-demo/compare/main...codex%2Fpositive-total-validation?expand=1) |

## Triết lý và phương pháp

Nhóm áp dụng Design Science Research trong hệ hình thực dụng. Công cụ được thiết kế để hỗ trợ một quyết định của reviewer và được đánh giá theo khả năng tạo bằng chứng cho quyết định đó. Theo Peffers và cộng sự, nhóm đi từ xác định vấn đề (khung phỏng vấn hiện trạng), mục tiêu (ba RQ), thiết kế (chuyển VLP sang diff và SHA), trình diễn (demo Python và TypeScript), đánh giá (PR100, S03 và S06), đến truyền đạt (báo cáo và slide). Phiếu BKplusSoft xác nhận một phần hồ sơ hiện trạng. [Phương pháp DSR](https://doi.org/10.2753/MIS0742-1222240302)

Lớp đánh giá định lượng theo hướng thực chứng, với giả thuyết có thể bị bác bỏ, định nghĩa TP/FP/FN và oracle giữ riêng. Khoảng tin cậy sẽ xét tính phụ thuộc giữa lượt review của một người và giữa các lượt dùng cùng PR. Với CrossHair, phạm vi kết luận gắn với hợp đồng, giả định đầu vào và giới hạn chạy. Phân tích chủ đề phỏng vấn sẽ giúp giải thích tình huống sử dụng, mức nhiễu và chi phí vận hành.

## Đóng góp có bằng chứng

1. **C1, RQ1/RQ2.** Chuyển truy vết theo ý định sang thay đổi PR. Mệnh đề gắn với SHA base/head và vùng diff. Demo và PR100 cung cấp ca đối chiếu để kiểm tra liên kết.
2. **C2, RQ3.** Kiểm tra API Python theo phiên bản. S06 dùng oracle chạy thật, tập held-out và ablation. Kết quả khảo sát CPython đã bác bỏ sáu dữ kiện soạn tay trước khi chốt 186 mục.
3. **C3, RQ3.** Lưu phiên sửa và xác nhận lại để chạy cùng hợp đồng trên mã mới. Ca clamp minh họa phản ví dụ trước sửa và trạng thái `confirmed_all_paths` sau sửa. PR100 bổ sung ca ngưỡng để đo checker trên nhiều SHA.
4. **C4, RQ1/RQ2.** S05 tách tiêu chí “mã liên quan đến hành vi này” khỏi “mã triển khai đúng”. Judge hỏi câu thứ hai có thể bỏ liên kết chính tới mã lỗi. Đây là quan sát thiết kế, cần so sánh hai cách hỏi trên cùng corpus để ước lượng ảnh hưởng.
5. **C5, cả ba RQ.** Đóng gói bộ tái lập 100 cặp Git, nhãn chấm đích, kết quả thô theo SHA và giao thức chuyển sang pilot có người tham gia.
