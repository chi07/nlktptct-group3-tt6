# Panel agent 48 phiên (10/12/2026)

Bổ sung cho đợt đối chứng A/B/C* của bộ bàn giao BKplusSoft. Mục tiêu: mô phỏng
quy trình đối chứng theo phiên (2 lượt A + 2 lượt B trên mỗi PR) với nhiều
"reviewer" khác nhau để đo biến thiên giữa các lượt và chênh lệch A so với B.

**Nhãn trung thực:** đây là panel **agent** — bốn bí danh R1..R4 là bốn persona
được nhắc trong prompt, chạy qua một mô hình cục bộ (Ollama). Kết quả không đại
diện cho reviewer người và được báo riêng với pilot người khi có.

## Thiết kế

- 12 PR chọn từ 32 PR pilot: P02, P03, P04, P07, P11, P12, P13, T02, T03, T05,
  T11, T12 (gồm cả 4 ca oracle-không-đạt và 2 ca oracle còn mở P02, T02).
- `approved-prs.csv`: metadata (base/head SHA, ngôn ngữ, tầng độ khó theo số
  dòng diff). `reports/prepare_human_pilot.py` sinh `assignments.csv`: 4
  reviewer × 12 PR = 48 phiên, mỗi PR có 2 phiên A và 2 phiên B.
- Mode A: tiêu chí + diff. Mode B: thêm câu hỏi review và liên kết truy vết
  ứng viên từ snapshot CodeTrust (đầu vào giống nhánh B của đợt A/B/C*).
- Mô hình: `qwen3.6:latest` qua Ollama, `format=json`, temperature 0,2. Mỗi
  phiên ghi thời gian gọi, verdict và dòng bằng chứng trích dẫn.
- Oracle: `codetrust-ai-comparison/oracle-scores.json` (24 met, 4 unmet; P02 và
  T02 pending, loại khỏi mẫu số chấm).

## Chạy lại

```sh
python3 run_panel.py            # 48 phiên
python3 run_panel.py --limit 2  # chạy thử
```

Cần Ollama đang chạy với `qwen3.6:latest`. Đổi mô hình bằng `--model`.

## Kết quả

- `sessions.jsonl`: một dòng JSON mỗi phiên (verdict, evidence, seconds).
- `score.json`: TP/FP/FN xác nhận "met" và phát hiện "unmet" theo mode và
  reviewer, phân bố verdict, trung vị giây, phân tích `per_pr` (đồng thuận
  tuyệt đối 4 phiên hay không) và `pair_agreement` (tỷ lệ đồng thuận giữa
  cặp reviewer cùng PR, cùng chế độ).

`--rescore` chấm lại từ `sessions.jsonl` đã lưu mà không gọi Ollama —
dùng khi sửa công thức tổng hợp.

## Kết quả phiên 10/12/2026

48/48 phiên đạt, 0 lỗi, trung vị 43,9 giây; 36 đạt / 10 thiếu bằng chứng /
2 không đạt. Confirm recall 9/12 (75%), precision ~52,9%; detect-unmet 0/8
mỗi chế độ. Đồng thuận tuyệt đối theo PR: 7/12 (P04, P07, P11, P12, T05,
T11, T12). Đồng thuận cặp: R1--R2 9/12 cặp phiên, R3--R4 10/12.

## Giới hạn

- Một mô hình cho cả bốn persona, nên khác biệt giữa R1..R4 phản ánh prompt
  chứ không phải mô hình khác nhau. Không suy rộng sang reviewer người.
- Verdict dựa trên diff; hành vi phụ thuộc mã ngoài diff (middleware, helper)
  có thể bị đánh "insufficient" dù oracle là "met".
