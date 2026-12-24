# Panel 4 agent rà soát trước (agents-review)

**Đây là kết quả của agent AI, không phải reviewer người.** Không dùng để điền sẵn phiếu cho người, vì làm vậy làm mất tính độc lập của κ và của lượt A. Người tham gia dùng gói trống tại [`Experiments/pilot_pr100/`](../../pilot_pr100/README.md).

## Thiết kế

- 12 PR cố định của gói pilot PR100 (6 ngưỡng, 6 logic; 6 lỗi, 6 sạch), lịch A/B cân bằng cho 4 bí danh AG1–AG4, 48 phiên. Danh sách PR, lịch và oracle được khóa trong `<tập>/kit/coordinator/LOCK.json` (tập `pr100/` và `pr_hard/`).
- `prepare.py` tạo gói mù `packets/AGx/<phiên>.md`: tiêu chí, tệp thay đổi có số dòng, diff; lượt B thêm đầu ra CodeTrust chạy cục bộ. Không có oracle trong gói.
- Mỗi agent là một subagent Claude riêng, mang một persona (thận trọng, thiên chấp nhận, điều kiện biên, nghĩa đen), chỉ được chỉ dẫn đọc gói của mình. Việc không đọc tệp khác là ràng buộc bằng chỉ dẫn, không bằng cô lập kỹ thuật.
- Lượt B: agent viết hậu điều kiện từ tiêu chí; `score.py` chạy CrossHair trên đủ các tệp thay đổi.

## Kết quả (23/12/2026)

| | A (chỉ mã, diff) | B (thêm CodeTrust) |
|---|---|---|
| Định vị đúng dòng oracle | 24/24 | 24/24 |
| Kết luận đúng | 24/24 | 24/24 |
| Recall / precision phát hiện unmet | 12/12 / 12/12 | 12/12 / 12/12 |
| Đồng thuận cặp cùng PR, κ | 12/12, κ = 1,0 | 12/12, κ = 1,0 |

Hợp đồng do agent viết mù (lượt B): 12/12 phản ví dụ trên PR lỗi; 6/6 `confirmed_all_paths` trên PR ngưỡng sạch; **6/6 phản ví dụ giả** trên PR sạch dạng `apply(log, reference)`, đều là `apply('', '')`. Hàm không khai báo kiểu nên CrossHair chọn `log` là chuỗi; hợp đồng thiếu tiền điều kiện về kiểu.

## Tập khó PR-hard (23/12/2026)

Để tránh hiệu ứng trần, nhóm dựng 12 PR mới (`Experiments/pr_hard/`): mô-đun 30–40 dòng với hàm phụ gây nhiễu, lỗi tinh vi (biên `>` thay `>=`, trang 1-based, ưu tiên `and`/`or`, giữ bản ghi cuối thay vì đầu, giảm tồn kho dở dang, `round()` làm tròn về số chẵn) và 6 bản đúng có bẫy tương tự. `build_corpus.py` chạy phép thử hành vi cho từng ca và chỉ ghi oracle khi hành vi khớp nhãn. Oracle được khóa trước khi agent chạy.

| | A | B |
|---|---|---|
| Định vị đúng / kết luận đúng | 24/24 / 24/24 | 24/24 / 24/24 |
| κ cặp | 1,0 | 1,0 |

Hợp đồng mù ở lượt B, sau khi đối chiếu từng phản ví dụ: phát hiện thật 8/12 trên PR lỗi (h01, h04, h07, h11 ở cả hai agent); h03 cho `no_counterexample_found` 2/2; h09 có một hợp đồng rỗng và một phản ví dụ giả `reserve({}, [''])`. Trên PR đúng: 6/12 `confirmed_all_paths`, 6/12 phản ví dụ giả, đều do đầu vào ngoài miền tiêu chí (`split(0, 0)`, `queue([''])`, `send_with_retry('')`).

Kết luận: agent vẫn ở mức trần dù tập khó hơn, nên panel agent không phân biệt được A và B. Hợp đồng viết mù bắt được lỗi có thể diễn đạt bằng giá trị trả về, nhưng không diễn đạt được số lần gọi hay trạng thái sau ngoại lệ, và báo nhầm khi thiếu tiền điều kiện. Tập PR-hard phù hợp hơn PR100 cho pilot người: `PILOT_CORPUS=Experiments/pr_hard .venv/bin/python Experiments/pilot_pr100/pilot.py build pilot_kit RV1 RV2`.

## Diễn giải

- **Hiệu ứng trần:** cả hai chế độ đạt tối đa, nên 12 PR này không phân biệt được A và B với agent. Nhiều khả năng người cũng gần trần về độ đúng; khác biệt nếu có sẽ nằm ở thời gian. Một pilot muốn đo lợi ích của CodeTrust cần PR dài hơn hoặc khó hơn.
- **Hợp đồng mù:** bắt đủ lỗi khi tiêu chí là hàm thuần trên số nguyên, nhưng báo nhầm khi tham số không có kiểu và hợp đồng thiếu tiền điều kiện. Người viết hợp đồng cần thêm điều kiện đầu vào hoặc mã cần chú thích kiểu.
- Oracle là nhãn tác giả PR100. Kết quả mô tả tập này và không thay cho phép đo với người.

Các gói đã phát trong `packets/` giữ đường dẫn ghi kết quả ở thời điểm chạy. Các tệp trả lời tương ứng nằm trong `<tập>/answers/` ngay tại đây.

## Tái lập

```sh
.venv/bin/python Experiments/raw_results/agents-review/score.py                                                  # PR100
PILOT_CORPUS=Experiments/pr_hard PILOT_RUN=pr_hard .venv/bin/python Experiments/raw_results/agents-review/score.py   # PR-hard
python3 Experiments/pr_hard/build_corpus.py   # dựng lại tập khó và tự kiểm nhãn
```
