# Ghi chú triển khai CodeTrust

## Hướng dẫn hoàn thiện giải trình RV

Đã thêm [hướng dẫn](huong_dan_sua_giai_trinh.md) và [dự thảo](Giai_trinh_TT6_du_thao.md) theo §2/§3.1/§7 bản góp ý. Đối chiếu `score_human_pilot.py`, `replay_scenario.py`, giao thức và JSON lưu; dẫn số kiểm toán là kết quả lưu do thiếu CSV gốc. Dự thảo không suy đoán tác giả CSV, nguồn giờ hay lý do đổi script; bổ sung trường người phụ trách và mã chứng cứ. Chưa thay `Giai_trinh_TT6.tex/.pdf`, chưa có chữ ký hoặc bằng chứng gửi. Không có XeLaTeX/latexmk để dựng PDF tại máy này. Các thay đổi chỉ là tài liệu hướng dẫn và bản nháp.

## Đối chiếu bản góp ý gói 21/12

[Ma trận góp ý](feedback_crosscheck_2026-12-23.md) đối chiếu bản DOCX trong Downloads với báo cáo 48 trang, bài báo 9 trang và slide 24 trang hiện tại. Phần rút kết luận pilot/sai lệch giao thức đã có; hồ sơ nguồn, gửi giải trình, cấp phép, xác nhận cá nhân và nghiệm thu độc lập chưa đủ. Chạy lại song ngữ: Việt 1/20, Anh 20/20 đúng dòng hạng đầu; 19 test script đạt; 10 checksum khóa khớp. Replay RV dừng vì thiếu CSV gốc tại checkout. Còn lệnh cũ trong tài liệu phụ và đường dẫn rút gọn trong phụ lục. Không sửa mã ứng dụng, dữ liệu khóa hoặc PDF trong lượt đối chiếu.

## Rà soát kỹ thuật 23/12/2026

[Bản nhận xét](project_review_2026-12-23.md) đối chiếu VLP §III–V, thông báo IT5440 và mã hiện hành. `make test`: 187 ca, 180 đạt, 7 bỏ qua sau khi cho phép loopback; `node --check` và HTTP PR mẫu đạt. PR100 từ bundle, CrossHair 10/10 ca lỗi và 10/10 đối chứng, API held-out 308/568 khớp. `make reproduce` chưa đạt toàn bộ do Git 2.25.1 thấp hơn yêu cầu. Probe dùng mô hình giả xác nhận `docs[:200]` có thể bỏ mệnh đề thay đổi cuối tệp. Không sửa mã hoặc gọi dịch vụ ngoài; chưa kiểm chứng TypeScript, giao diện bằng trình duyệt, live LLM hoặc nguồn gốc pilot trong phiên này.

| Thành phần | Đối chiếu VLP và bằng chứng |
|---|---|
| Mệnh đề, truy vết và câu hỏi | VLP §IV-B–D, Bảng II. CodeTrust neo vào SHA và vùng diff. [Ma trận truy vết](traceability.md), [PR100](../Experiments/pr100/README.md) |
| Ca xung đột tên tệp | VLP Hình 3, tr. 5. [Kịch bản và lệnh chạy](../USAGE.md) |
| API theo phiên bản | VLP §IV-C–D và §V-F. S06 thêm thông tin phiên bản từ CPython và dùng tập held-out. [Kết quả](../Experiments/s06_results.md) |
| Vòng sửa | Phiên con giữ mục tiêu kiểm chứng, duyệt lại hợp đồng trước khi chạy CrossHair. Ghim snapshot cha và kiểm tra mã băm trước khi áp dụng. [Đặc tả](srs.md) |
| Mô hình tùy chọn | Chế độ cục bộ là mặc định. Oracle nằm ngoài payload. [Cấu hình](optional_llm_provider.md), [S03x](../Experiments/s03x/README.md) |

## Bằng chứng và giới hạn

- PR100 truy vết đúng dòng đạt precision 36,4% và recall 50,0%. Heuristic phát hiện 0/70 sai lệch. Phép thử tổng hợp Việt–Anh đạt đúng dòng hạng đầu 1/20 và 20/20. Tên thuộc tính khớp từ tiếng Anh, nên số đo chỉ mô tả phép thử từ khóa.
- S06 phát hiện 308/568 lỗi held-out. CrossHair bắt 10/10 lỗi ngưỡng với hợp đồng cho sẵn. Timeout và lỗi môi trường là trạng thái riêng. [Hồ sơ đo và điều kiện](assessment_evidence.md)
- RV ghi 48 phiên chưa xác thực. Với giả định `prs.csv` là đầu vào lập lịch, cả 24 hoán vị bí danh cho ít nhất 40/48 phiên khác lịch. Sau chuẩn hóa 11 verdict, bộ chấm đăng ký còn 5 tiêu chí RQ3 (2 đổi đúng, 3 giữ nguyên), dưới mức tối thiểu 10. [Giải trình](Giai_trinh_TT6.pdf), [bản kiểm toán](../Experiments/scenario_audit.json)
- Nhật ký nghiệm thu trước đợt dọn Markdown ghi 187 kiểm thử ứng dụng và 19 kiểm thử thực nghiệm đạt. `make reproduce` khớp các trường đánh giá, có ghi chú về chênh lệch độ phủ mã hiện hành. Xem [lệnh tái lập](../REPRODUCE.md).

Các nhật ký mốc cũ có trong lịch sử Git. Kế hoạch hiện hành ở [plan.md](../plan.md).

Bản pull chạy kiểm toán kỹ thuật mặc định mà không cần workbook nội bộ. Cờ `--local-survey` và bộ replay RV cần hồ sơ gốc tại máy được cấp quyền.
