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
- 23/12: Nguyên nhân truy vết tiếng Việt yếu: `words()` bỏ token dưới 3 ký tự nên phần lớn âm tiết (“số”, “dư”, “giá”) biến mất. Thêm `parse_glossary`/`glossary_words` trong `Code/server.py`: khớp trọn cụm, thêm định danh mã vào tập từ của tiêu chí, ghi `glossary_terms` trên liên kết. Không có từ điển thì liên kết giữ nguyên. Đo: phủ 10/20 cho 10/20, xoay vòng 0/20. 191/191 kiểm thử.
- 23/12: Thêm `Experiments/pilot_pr100/pilot.py` (build/session/score) và `Experiments/test_pilot_pr100.py`. Chọn cố định 12 PR (6 ngưỡng: 3 lỗi, 3 sạch; 6 logic: 3 lỗi, 3 sạch). Phiên B gọi `server.analyze_pr` cục bộ và cho reviewer tự viết hợp đồng CrossHair mà không thấy oracle. CrossHair chỉ có trong `.venv`; chạy bằng `.venv/bin/python`.
- 23/12: `Experiments/raw_results/agents-review/prepare.py` dựng 48 gói mù từ gói pilot PR100 (4 bí danh AG1–AG4); bốn subagent Claude trả lời; `Experiments/raw_results/agents-review/score.py` chấm theo oracle khóa và chạy CrossHair với đủ tệp thay đổi (lần đầu chỉ đưa một tệp nên lỗi import `registry`). Kết quả trần 24/24 mỗi chế độ; 6 phản ví dụ giả `apply('', '')`.
- 23/12: `pilot.py` đọc corpus qua `PILOT_CORPUS` (bundle `*.bundle`, nhóm từ trường `group` của manifest). `Experiments/raw_results/agents-review/` chuyển lượt PR100 vào `pr100/`, thêm `pr_hard/`; chấm cần đặt cả `PILOT_CORPUS` và `PILOT_RUN`. Phản ví dụ giả của hợp đồng mù đều là đầu vào ngoài miền (`split(0, 0)`, `queue([''])`).
- 23/12: `Industrial_Evaluation/Pilot/human-review/build.py` sinh HTML offline cho từng bí danh (mã nhúng, không oracle) và chép phiếu κ `titles.csv`, `trace.csv` (không gửi `bk.csv` vì chứa mã BKplusSoft). Chuỗi băm JS dùng `JSON.stringify` theo thứ tự khóa; `collect.py` tính lại bằng `json.dumps(..., separators=(",", ":"), ensure_ascii=False)` và khớp trên Chromium. `HUMAN_REVIEW_OUT` cho phép thử ở thư mục tạm.

- Chuẩn hóa vị trí hai bộ review theo cây §6 thông báo IT5440. Phân loại pilot người và mô phỏng agent theo cách phân biệt hai phép đánh giá trong VLP §V-B. Các gói đã phát và dữ liệu khóa được giữ nguyên từng byte. Tạo lại gói người và 48 gói agent PR-hard trên bản sao tạm. `collect.py` khớp cả ba tệp đầu ra, `score.py` khớp thống kê PR100 và PR-hard. `make test` đạt 191/191, `make run` trả 200 ở `/` và `/api/sample`, `node --check Code/static/app.js` và `make pdf` đạt.

- Kiểm tra 12 ca PR-hard và chạy lại bộ thu. Báo cáo ghi thời lượng 7,213–254,504 giây và phân biệt cờ log với kết quả chấm. Ngưỡng 10 giây chưa được hiệu chỉnh.

- Bản báo cáo dùng biên bản BKplusSoft 23/12 và kết quả PR-hard 24/12 theo phạm vi từng minh chứng. RQ3 người chưa đủ dữ liệu. Bảng tự đánh giá theo năm tiêu chí của phiếu lần 2 nằm ở REVIEW_RESPONSE.md.

- Đối chiếu commit eb2585c và e1c39c2 của chi07, cập nhật phụ lục báo cáo và CONTRIBUTIONS.md về phần phát triển, kiểm thử và rà soát tính năng của Phạm Văn Chí.
