# CodeTrust sau phản biện

CodeTrust hỗ trợ rà soát PR theo VLP. [Hồ sơ thử nghiệm](Industrial_Evaluation/) gồm 32 PR do Codex sinh, đánh giá bởi agent. [Thực nghiệm A/B với reviewer](Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/) ghi nhận 48 phiên trên 12 PR Python với 4 reviewer. RQ1 và RQ3 đạt ngưỡng trong mẫu. RQ2 có mức tăng recall 4,2 điểm phần trăm, dưới ngưỡng.

## Câu hỏi nghiên cứu

| RQ | Câu hỏi và giả thuyết | Chỉ số và bằng chứng |
|---|---|---|
| RQ1 | Mệnh đề từ AST gắn với dòng diff giúp reviewer định vị đúng tiêu chí nhanh hơn đọc diff bao nhiêu? Kỳ vọng tăng độ đúng và giảm thời gian định vị. | Đúng/tổng tiêu chí, giây định vị, P/R trace. Đã đo độ đúng trace tự động trên PR100. |
| RQ2 | Câu hỏi theo Bảng II làm thay đổi chất lượng phát hiện sai lệch và thời gian review ra sao? Kỳ vọng tăng recall với precision và thời gian trong ngưỡng do pilot chốt. | TP/FP/FN, P/R/F1 theo loại, thời gian review. Đã đo baseline heuristic của PR100. |
| RQ3 | API theo phiên bản và CrossHair trên thuộc tính đã xác nhận phát hiện thêm bao nhiêu lỗi so với đọc diff, với chi phí gì? Kỳ vọng thu thêm lỗi biên và lỗi API theo phiên bản. | Số lỗi bổ sung trên cùng PR, báo nhầm, trạng thái checker và thời gian. Đã có S06 held-out và kiểm tra thuộc tính ngưỡng trên PR100. |

## Triết lý và phương pháp

Nhóm áp dụng Design Science Research trong hệ hình thực dụng. Công cụ được thiết kế để hỗ trợ một quyết định của reviewer và được đánh giá theo khả năng tạo bằng chứng cho quyết định đó. Theo Peffers và cộng sự, nhóm đi từ xác định vấn đề (khung phỏng vấn hiện trạng), mục tiêu (ba RQ), thiết kế (chuyển VLP sang diff và SHA), trình diễn (demo Python và TypeScript), đánh giá (PR100, S03 và S06), đến truyền đạt (báo cáo và slide). Phiếu BKplusSoft xác nhận một phần hồ sơ hiện trạng. Pilot A/B đã có CSV 48 phiên từ doanh nghiệp và còn chờ đối chiếu độc lập với log gốc. [Phương pháp DSR](https://doi.org/10.2753/MIS0742-1222240302)

Lớp đánh giá định lượng theo hướng thực chứng, với giả thuyết có thể bị bác bỏ, định nghĩa TP/FP/FN và oracle giữ riêng. Khoảng tin cậy sẽ xét tính phụ thuộc giữa lượt review của một người và giữa các lượt dùng cùng PR. Với CrossHair, phạm vi kết luận gắn với hợp đồng, giả định đầu vào và giới hạn chạy. Phân tích chủ đề phỏng vấn sẽ giúp giải thích tình huống sử dụng, mức nhiễu và chi phí vận hành.

## Đóng góp có bằng chứng

1. **C1, RQ1/RQ2.** Chuyển truy vết theo ý định sang thay đổi PR. Mệnh đề gắn với SHA base/head và vùng diff. Demo và PR100 cung cấp ca đối chiếu để kiểm tra liên kết.
2. **C2, RQ3.** Kiểm tra API Python theo phiên bản. S06 dùng oracle chạy thật, tập held-out và ablation. Kết quả khảo sát CPython đã bác bỏ sáu dữ kiện soạn tay trước khi chốt 186 mục.
3. **C3, RQ3.** Lưu phiên sửa và xác nhận lại để chạy cùng hợp đồng trên mã mới. Ca clamp minh họa phản ví dụ trước sửa và trạng thái `confirmed_all_paths` sau sửa. PR100 bổ sung ca ngưỡng để đo checker trên nhiều SHA.
4. **C4, RQ1/RQ2.** S05 tách tiêu chí “mã liên quan đến hành vi này” khỏi “mã triển khai đúng”. Judge hỏi câu thứ hai có thể bỏ liên kết chính tới mã lỗi. Đây là quan sát thiết kế, cần so sánh hai cách hỏi trên cùng corpus để ước lượng ảnh hưởng.
5. **C5, cả ba RQ.** Công bố bộ tái lập 100 cặp Git, nhãn chấm đích, kết quả thô theo SHA và giao thức chuyển sang pilot có người tham gia.

## Bằng chứng và bàn giao

- [Tài liệu liên quan](docs/related_work.md).
- [Benchmark PR100](Experiments/pr100/README.md) và [API held-out](Experiments/s06_results.md).
- [Bản thảo bài báo](Paper/Manuscript.pdf).

## Đối chiếu năm tiêu chí của phiếu đánh giá

| Tiêu chí | Bằng chứng trong repo | Mục còn mở |
|---|---|---|
| Tài liệu và ứng dụng | 11 truy vấn, 352 tiêu đề duy nhất, thêm 161 tiêu đề từ lượt IEEE/ACM, giữ 48 công trình | Chờ người sàng lọc độc lập |
| RQ và khảo sát hiện trạng | Ba RQ đo được, khảo sát, phỏng vấn, AS-IS/TO-BE và [phiếu đối chiếu](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Xác minh C1, C2, C7, C8 và log GitLab |
| Trình bày và thử nghiệm | Slide theo RQ, PR100 có SHA, pilot A/B từ CSV và [ca Hình 3](USAGE.md) | Đối chiếu log gốc và chạy thử trên máy độc lập |
| Đóng góp, triết lý và đo | DSR, C1–C5, oracle riêng, chỉ số và giới hạn | So sánh hai prompt judge và chạy lại nhiều mô hình trên bộ đã khóa |
| Báo cáo thực nghiệm | Bản thảo LaTeX, kết quả thô, pilot và rubric | Đã cập nhật kết quả 48 phiên trong bộ PDF nộp. Đối chiếu yêu cầu học phần và góp ý tại [REVIEW_RESPONSE](REVIEW_RESPONSE.md). Còn đối chiếu log gốc. |
