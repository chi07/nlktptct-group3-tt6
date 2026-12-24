# Giải trình góp ý IT5440

Bản này ưu tiên [góp ý cho gói 21/12](GopY_Nhom3_TT6_CodeTrust.docx) và đối chiếu với [phiếu lần 2](DanhGia_Nhom3_TT6_CodeTrust_Lan2.docx). Các biên bản doanh nghiệp được đối chiếu tại chỗ theo phạm vi được duyệt.

## Nội dung chốt theo hai phiếu

Đối với tiêu chí 5, bổ sung [phân tích hồi cứu tại B03](Experiments/industrial_replay/README.md) từ đầu ra đã lưu. B và đồng thuận A/B/C* đưa cùng ba PR sang kiểm nhanh. Trên panel 12 PR chọn từ cùng mẫu, đồng thuận bốn phiên đưa hai tiêu chí có nhãn không đạt vào nhánh này. Kết quả làm rõ lý do giữ xác nhận của reviewer và cho phép tính ngưỡng hòa vốn theo giả định. Bản nộp dùng biên bản hiện có để chứng minh dùng thử có hỗ trợ và giữ số đo hiệu quả với người ở NA.

| Yêu cầu phản biện | Câu trả lời khi bảo vệ | Hiện vật kiểm tra |
|---|---|---|
| Góp ý §2 và §3.1 · Nguồn 48 phiên, giờ, mẫu và bộ chấm | Phiếu 23/12 ghi nhận phiên thực. Mô tả kèm CSV gọi đây là kịch bản và hồ sơ thiếu ánh xạ phiên. Chỉ dùng RV để thử bộ chấm. Replay còn 5 tiêu chí RQ3, dưới ngưỡng 10. | [Giải trình PDF](docs/Giai_trinh_TT6.pdf) và [kết quả replay](Experiments/scenario_audit.json) |
| Lần 2 · AS-IS và quyền dùng dữ liệu | Nhóm lập workbook và phiếu từ nội dung được xác nhận từng phần. C1/C2/C8 đã có lựa chọn trong biên bản 23/12. C7 và nguồn sự kiện QA còn mở. Phạm vi lịch sử GreenNode được ghi theo từng kho. | [Đối chiếu 15/12](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) và [biên bản 23/12](Industrial_Evaluation/Confirmation/BienBan.pdf) tr. 1–4 |
| Góp ý §4–5 · Giá trị ở B03 khi chạy tại chỗ | Giữ tìm kiếm diff làm điểm bắt đầu. Trên PR100, baseline đạt P 52,0%, R 81,25% khi khớp dòng. Mệnh đề AST đạt P 36,4%, R 50,0%. Chú giải đúng giúp trên phép thử 20 hàm. Chú giải lệch cho 0/20 dù vẫn có gợi ý. Reviewer kiểm tra lại dòng và thuật ngữ. | Slide 13 và 21, [đối chứng PR100](Experiments/pr100/trace_baselines.json), [lệnh tái lập](REPRODUCE.md) |
| Lần 2 · Hiệu lực RQ3 và phản hồi doanh nghiệp | Phản ví dụ trên mã kho thử xác nhận điều kiện đã biết với hợp đồng viết sau oracle. Biên bản dùng thử ghi thao tác có hỗ trợ trên mẫu nhóm và nhận xét cần kiểm tra lại gợi ý. Hiệu quả đối với reviewer người vẫn để NA. | [Log CrossHair](Experiments/bkplus_crosshair/results_v2.json), biên bản 23/12 tr. 1–2, mục Industrial Case Study |
| Góp ý §3.4–5 · Phiên bản và đóng góp | Các hiện vật và commit tham chiếu đã có. Từng thành viên xác nhận phần việc của mình. Hai văn bản ghi mốc thời gian khác nhau, nên mốc và tên tag chính thức lấy theo chỉ dẫn học phần đã được xác nhận. | [Bảng phân công](CONTRIBUTIONS.md) và [phiếu chốt](docs/submission_it5440.md) |

Khi bảo vệ, có thể chạy theo thứ tự: `make demo` để xem hành vi khi trùng tên tệp, đối chiếu slide 13 để giải thích baseline, chạy phép thử từ vựng trong REPRODUCE và mở giải trình trang 2 để giải thích vì sao RV chỉ dùng thử bộ chấm. Phần dùng thử tại doanh nghiệp dẫn biên bản đã có. Các câu hỏi còn mở được ghi theo phạm vi có thể kiểm tra tại thời điểm nộp.

Đã đối chiếu bản đánh giá lần 2 lưu nội bộ, gồm bảng so sánh hai lần và câu hỏi ở phần IV. Bản gốc đọc từ lịch sử Git: đợt 1 ngày 07/12, `eddd018:docs/DanhGia_Nhom3_TT6_CodeTrust.docx`; đợt 2, `8d9f6d9:output/Feedback_Prof.docx`. Đối chiếu thêm Hướng dẫn tiểu luận, mục I.4, trang 4–5, từ `5199a12:docs/course/HuongDanTieuLuan 2026.pdf`. Các mục theo thông báo dùng [IT5440_Thong_bao_TT.pdf](IT5440_Thong_bao_TT.pdf). Trạng thái dưới đây phản ánh phạm vi hiện vật có thể kiểm lại.

| Nhận xét | Nội dung xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Đ1 · Thiếu bộ từ khóa, tìm kiếm và tài liệu ngành | Công bố truy vấn, sàng lọc và ma trận liên hệ doanh nghiệp; mở rộng lượt IEEE/ACM trong OpenAlex | [Tìm kiếm](Reference/Literature_Review/), [bài báo §II](Paper/LaTeX/paper.tex) | Có hiện vật; rà độc lập của người còn mở |
| Đ1 · RQ dự thảo, thiếu AS-IS/TO-BE | Ba RQ có đơn vị đo; đối chiếu khảo sát, quy trình sáu bước, điểm chèn B03–B05 | [Báo cáo Chương 1 và 3](Report/Bao_cao_tieu_luan.pdf), [đối chiếu phiếu](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Có quy trình và số liệu; một số trường nguồn còn mở |
| Đ1 · Slide chưa trả lời theo RQ, quá dài phần VLP, nhãn ngôn ngữ chưa rõ | Dẫn kết quả theo RQ, kết luận từng RQ, tách AST TypeScript khỏi verifier Python | [Slide](Presentation/Final/Slides.pdf), [USAGE](USAGE.md) | Có |
| Đ1 · Chưa nêu triết lý và đóng góp kiểm chứng | Nêu DSR, chỉ số, benchmark và đóng góp gắn với RQ | [Báo cáo Chương 1](Report/Bao_cao_tieu_luan.pdf), [REPRODUCE](REPRODUCE.md) | Có |
| Đ1 · Gỡ Pass@1 mô phỏng và nhãn GPT/Opus sai | Chỉ dẫn số VLP từ Hình 4 với GPT-5.4/DeepSeek V4 Flash; CodeTrust dùng phép đo review riêng | [Phần kết quả VLP trên slide](Presentation/Final/Slides.pdf) | Có |
| Đ1/Đ2 · Thiếu pilot người | CSV chưa xác thực chỉ dùng làm kịch bản thử bộ chấm. Chưa đo tác động với người. | [Giải trình](docs/Giai_trinh_TT6.pdf) | Đã rút kết luận về người. Nguồn CSV chưa phân giải trong phạm vi biên bản được bàn giao |
| Lịch và bộ chấm RV | Lịch cân bằng nhưng khác ít nhất 40/48 phiên so với lịch sinh. Sau ánh xạ 11 verdict, còn 5 tiêu chí RQ3 đủ dữ liệu. | [Phép kiểm](Experiments/replay_scenario.py), [kết quả](Experiments/scenario_audit.json) | Đã đối chiếu. Chưa có hồ sơ duyệt sai lệch |
| Đ2 · Workbook dựng bằng script, lệch nguồn và ngày | Phiếu xác nhận ghi công ty cấp nội dung, nhóm lập tệp; liệt kê trường xác nhận và trường còn chờ | [Đối chiếu phiếu và C1–C8](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Một phần. Loại các trường chưa phân giải khỏi căn cứ kết luận hiệu quả |
| Đ2 · Quyền gửi diff qua GreenNode | Tách panel agent khỏi pilot cục bộ. Phiếu 23/12 ghi EV-07 cho cả hai kho, đánh dấu quyền lịch sử của Python, để trống TypeScript | [Phạm vi xác nhận trang 5](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Mở; không suy diễn quyền |
| Đ2 · Thiếu khai báo AI và người rà | Liệt kê công cụ, việc AI hỗ trợ, phép kiểm và đầu mối | [AI_USAGE](AI_USAGE.md), [CONTRIBUTIONS](CONTRIBUTIONS.md) | Có khai báo; xác nhận từng thành viên còn mở |
| Đ2 · P11/P12 hợp đồng viết sau oracle | Giới hạn kết luận vào tái kiểm một lỗi đã biết trên harness | [Bài báo RQ3](Paper/LaTeX/paper.tex), [log v2](Experiments/bkplus_crosshair/results_v2.json) | Có giới hạn; hợp đồng mù còn mở |
| Đ2 · Rà người với oracle, truy vết và tài liệu; lặp S03x | Tạo phiếu rà, đối soát bằng chạy offline; tách lượt DeepSeek dang dở | [Rà độc lập](Experiments/README.md#rà-soát-độc-lập), [S03x](Experiments/s03x/README.md) | Chờ người và hạn mức được duyệt |
| Đ2 · Tệp phụ lỗi thời, bản Anh ngắn; Docker | Chỉ mục bàn giao, tài liệu cài đặt và bản thảo mở rộng; giữ Dockerfile đang dùng | [README](README.md), [INSTALL](INSTALL.md), [bản Anh](Paper/Manuscript.pdf) | Có bản bàn giao; cần người ngoài nhóm cài thử |
| Thông báo §3–4 và §5.3 · V1.0, ba ca chạy thử, live/replay và Hình 3 | Viết hướng dẫn cài, chạy, đối chiếu bảng offline; thêm đường mở Hình 3 từ giao diện | [USAGE](USAGE.md), [REPRODUCE](REPRODUCE.md), [mã fixture](Code/reproduction/figure3.py) | Có lệnh và tiêu chí đối chiếu |
| Thông báo §6–10 · Điều hướng, đóng góp, đề xuất tiếp | Dùng README làm chỉ mục, dùng hiện vật tại đường dẫn hiện hành; ghi hồ sơ cần chốt | [README](README.md), [Research Blueprint](Research/BLUEPRINT.md) | Bàn giao cục bộ; chốt phiên bản, quyền truy cập và gửi thông báo còn mở |

## Phần IV của phiếu lần 2 · Các câu hỏi khi bảo vệ

| Câu hỏi | Trả lời trong giới hạn bằng chứng |
|---|---|
| Ai nhận tệp, vì sao metadata gần mẫu trắng, ai phỏng vấn? | TL-01/TL-02 ghi doanh nghiệp cấp nội dung để nhóm lập tệp. Metadata phản ánh khâu lập tệp. Chưa xác minh được người nhận, kênh chuyển hay trình tự từng phút. Giữ nguyên dữ liệu phỏng vấn và đánh dấu chênh ngày C7. |
| Ai tạo kho, ai cho phép gửi diff? | Tổ chức sở hữu kho không chứng minh ai tạo kho hoặc ai cho phép. Phiếu 15/12 để trống bảng quyền. Phiếu 23/12 đánh dấu Python được phép ở thời điểm chuyển và để trống ô tương ứng cho TypeScript. Trình diễn và tái lập chạy cục bộ. |
| Nếu bỏ bốn lỗi cùng họ? | Không còn tiêu chí dương để ước lượng recall trong tập 32 PR. Bằng chứng còn lại về truy vết và khả năng vận hành không chứng minh phát hiện lỗi mới. Pilot người có mẫu và oracle riêng. |
| P11/P12 có bắt được khi viết mù? | Chưa biết. Hợp đồng viết sau oracle chỉ kiểm tra lại điều kiện đã biết. |
| EV-07 cần mô hình cỡ nào? | Chưa có phép đo để chốt cấu hình LLM nội bộ. Demo cục bộ chạy quy tắc và hợp đồng. Replay đọc đầu ra đã lưu. |
| Từng người chứng minh phần việc thế nào? | Mở [bảng phân công](CONTRIBUTIONS.md), chỉ tệp đầu vào, diễn giải một kết quả và trình bày một giới hạn do chính mình kiểm tra. |

Hai mốc QA chỉ mô tả hiện trạng. Phạm vi bảo mật giới hạn hồ sơ doanh nghiệp ở biên bản. Nhóm giữ các số này dưới nhãn số liệu tổng hợp QA và ghi riêng phần có thể tái lập từ hiện vật kỹ thuật.

## Hạng mục cần chốt từ Phần III của phiếu lần 2

| Ưu tiên | Hạng mục cần chốt | Bằng chứng đủ để đóng |
|---|---|---|
| P0 | Nguồn gốc AS-IS và phạm vi pilot | Xác nhận được người nhận, kênh chuyển, trường còn chênh và quyền dùng từng minh chứng. Phiếu 15/12 xác nhận từng phần. Log gốc pilot chưa đối chiếu độc lập. Các mốc QA 4,2 giờ và 18,5 giờ chỉ làm bối cảnh. |
| P0 | Kiểm tra giao thức A/B | Chỉ 5 tiêu chí đủ điều kiện, dưới mức 10. Rút kết luận về người. | [Chấm lại](Experiments/replay_scenario.py) |
| P1 | Rà độc lập truy vết và oracle | Một người ngoài nhóm biên soạn tập dữ liệu gán lại 20–30 liên kết PR100 và một bộ nhãn độc lập cho 32 PR. Lưu dữ liệu gán nhãn và báo κ người–người. |
| P1 | Sàng lọc tài liệu | Một thành viên điền 30 tiêu đề trong [phiếu rà người](Reference/Literature_Review/human_screening_blank.csv), kèm quyết định và lý do. |
| P1 | CrossHair với hợp đồng mù | Người viết hợp đồng nhận tiêu chí, mã và phạm vi hỗ trợ. Oracle được giữ riêng cho đến khi khóa hợp đồng và kết quả. |
| P1 | S03x và DeepSeek | Khi có quyền gọi API và hạn mức, chạy ít nhất ba lượt cho từng cấu hình, lưu metadata, báo dao động và hoàn tất các lượt DeepSeek còn thiếu. |
| P2 | Cài đặt độc lập, Docker và mở rộng KB | Có hướng dẫn, Dockerfile và bản thảo tiếng Anh 10 trang. Bằng chứng còn thiếu gồm nhật ký cài đặt của người ngoài nhóm và phép đo KB ngoài thư viện chuẩn. |


## Đối chiếu góp ý cho gói 21/12

| Mục thầy yêu cầu | Cách xử lý trong bản nộp | Trạng thái |
|---|---|---|
| §2 · Nguồn 48 phiên, mốc giờ, chọn PR và mã ticket | Trả lời bốn điểm trong [giải trình riêng](docs/Giai_trinh_TT6.pdf). Biên bản ghi phiên thực, trong khi tài liệu kèm CSV gọi là kịch bản. Số tính từ CSV đặt ở phụ lục thử bộ chấm. | Bản giải trình đã chuẩn bị. Nhóm trưởng xác nhận và gửi theo kênh học phần. |
| §3.1 · Sai lệch giao thức | Báo cáo nêu cả hai script, chuyển 11 verdict `pending` thành `abstain` trong replay và giữ nguyên oracle. RQ3 còn 5 tiêu chí, gồm 2 đổi đúng, 0 đổi sai, 3 giữ nguyên. | Có thể chạy `python3 Experiments/replay_scenario.py --check` tại máy có hồ sơ. |
| §3.2 · Lệnh tái lập trên bản tải mới | Chuẩn hóa `PYTHONPATH=Code`, cài npm từ thư mục `Code/`, chạy từ bản sao nguồn ở thư mục mới với venv mới và dữ liệu lưu. | Xem [cài đặt](INSTALL.md) và [tái lập](REPRODUCE.md). |
| §3.3 · Nhận xét, công bố và GreenNode | Phân biệt phiếu 15/12 và 23/12. Biên bản mới ghi nhận dùng thử, phạm vi công bố và quyền theo kho. Chỉ chạy offline cho đợt xác minh này. | Phạm vi công bố và xử lý từng kho do nhóm trưởng đối chiếu theo biên bản trước phát hành. |
| §3.4–5 · Đóng góp và mốc nộp | Thêm phiên bản tham chiếu và đầu mối theo từng hiện vật trong [phân công](CONTRIBUTIONS.md). [Phiếu chốt](docs/submission_it5440.md) giữ phần tên tag đang chờ xác nhận. | Từng thành viên tự xác nhận. Tag và SHA chốt sau khi duyệt bản nộp. |
| §4 · Đồng bộ câu trả lời và kiểm thử | Báo cáo, bài báo và slide tách ba RQ, số kỹ thuật, phản hồi doanh nghiệp, panel agent và RV. Sáu phép thử Hình 3 và 187 kiểm thử ở cấu hình nghiệm thu. Tài liệu không còn dẫn DOI thầy nêu cần loại. | Đã sửa bộ nguồn và dựng lại PDF. |
| §5 · Truy vết tiếng Việt và giá trị ở B03 | Stress test 20 cặp Việt/Anh cho 1/20 và 20/20 đúng hạng 1. Đối chứng mới trên 100 PR cho baseline diff 130/120/30 và CodeTrust 80/140/80 khi khớp dòng. | [Đối chứng PR100](Experiments/pr100/README.md). Giữ tìm kiếm diff trong quy trình và dùng AST để đọc ngữ cảnh, chuẩn bị hợp đồng. |
| §5–6 · Rà độc lập, thử người và lặp mô hình | Phiếu sàng lọc, giao thức và công cụ chấm sẵn. Có bằng chứng cài lại trên bản sao nguồn cùng máy. | Cần người rà độc lập, reviewer tham gia và quyền/hạn mức cho lượt live. |

## Đối chiếu lại theo phiếu đánh giá lần 2

| Tiêu chí | Lần 2 | Ước lượng hiện tại | Căn cứ |
|---|---:|---:|---|
| 1. Tài liệu và ứng dụng | 8,0 | 8,5 | Mở rộng tìm kiếm, hồ sơ truy vấn và sàng lọc. Phiếu sàng lọc độc lập bằng người còn hạn chế. |
| 2. RQ và hiện trạng | 6,0 | 8,0 | Hai phiếu xác nhận và đối chiếu 15/12, 23/12, đã chọn C1/C2/C8. Nguồn mốc QA và C7 còn giới hạn. |
| 3. Trình bày theo RQ, thử công cụ | 8,5 | 9,0 | Báo cáo theo RQ, kết quả benchmark và buổi dùng thử có biên bản. |
| 4. Đóng góp và phương pháp đo | 8,0 | 8,5 | Đối chứng, oracle khóa, công bố kết quả âm tính. RQ3 người thiếu dữ liệu trước–sau. |
| 5. Triển khai, hiệu quả, hoàn thiện và bài báo | 5,5 | 8,0 | Dùng thử có hỗ trợ ngày 23/12 và kết quả PR-hard ngày 24/12. Bộ PR-hard là ca tổng hợp và chưa có bằng chứng hiệu quả trên PR thường kỳ. |

Trung bình tham khảo 8,4/10 nếu dùng trọng số đều như bảng lần 2. Đây là tự đánh giá của nhóm. Đối chiếu theo hồ sơ đã nhận, không phụ thuộc phản hồi bổ sung từ BKplusSoft.
