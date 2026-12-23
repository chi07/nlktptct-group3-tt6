# Ghi chú triển khai CodeTrust

- Replay B03 ghép kết luận đã lưu theo PR và head SHA, rồi đối chiếu oracle đã khóa. VLP §V-E tách chi phí token và thời gian người dùng. Phân tích CodeTrust giữ thời gian máy riêng và chỉ tính điểm hòa vốn với giả định công kiểm đầy đủ/kiểm nhanh. Hai trong bốn tiêu chí panel được đồng thuận báo đạt có nhãn oracle không đạt. Script và số đếm trong [gói phân tích](../Experiments/industrial_replay/README.md).

- Đối chiếu góp ý §5 về giới hạn tiếng Việt và vai trò B03. Thêm hai điều kiện trong `Experiments/trace_language.py` qua cùng điểm vào `server.analyze` ở chế độ cục bộ. Hai điều kiện dùng cùng mã getter và cùng bộ xếp hạng, chỉ khác thuật ngữ kèm tiêu chí. `make reproduce` kiểm bốn số 1/20, 20/20, 20/20, 0/20. Đây là phép thử hậu nghiệm, thuật ngữ đúng được cung cấp và mẫu số là getter tổng hợp. VLP §IV-C dùng truy hồi ngữ nghĩa và phán xét liên kết. Phép đo này kiểm tra phụ thuộc từ vựng của chế độ lexical trong CodeTrust.
- Kiểm thử bản sửa đạt 187/187 tại gốc và trên bản sao tệp theo dõi cùng máy. Bản sao cài TypeScript từ npm cache ở chế độ offline và dùng interpreter Python đã có ở gốc. `make run` trên cổng 18765 trả HTTP 200 cho giao diện ca Hình 3. Lệnh Node và tái lập đều đạt. Replay API đối chiếu bộ đếm held-out và ghi riêng chênh độ phủ mã nguồn giữa cây hiện hành và bản lưu.

- Góp ý 21/12: thêm baseline truy vết trên diff giữ cùng tokenizer, Jaccard và top-3. Chấm oracle sau dự đoán. Baseline đạt 130/120/30, mệnh đề CodeTrust đạt 80/140/80 TP/FP/FN. Nối phép đo vào make reproduce. Script nghiệm thu mặc định dùng mẫu cục bộ, xác minh phản ví dụ qua HTTP và bỏ qua đề xuất sửa qua mô hình khi chưa bật quyền.

- Báo cáo và phụ lục RV đã cập nhật phạm vi bảo mật theo xác nhận của nhóm. Đã biên dịch lại báo cáo bằng XeLaTeX, kiểm tra trích xuất PDF tại mục hiện trạng, kết luận và phụ lục RV. Không thay đổi dữ liệu hay phép chấm.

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

- Báo cáo đọc cùng phiếu ký ngày 23/12, PDF tr. 1–4. Phiếu ghi trình diễn có hỗ trợ và xác nhận C1/C2/C8. Hồ sơ RV có hai mô tả về nguồn cần đối chiếu với bản bàn giao và log theo phiên. Báo cáo giới hạn CSV ở phép thử bộ chấm. Bảng AS-IS và script sinh bảng dùng cùng ghi chú xác nhận.

Các nhật ký mốc cũ có trong lịch sử Git. Kế hoạch hiện hành ở [plan.md](../plan.md).

Bản pull chạy kiểm toán kỹ thuật mặc định mà không cần workbook nội bộ. Cờ `--local-survey` và bộ replay RV cần hồ sơ gốc tại máy được cấp quyền.
