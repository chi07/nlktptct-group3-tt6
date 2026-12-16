# S03x: mở rộng bộ phát hiện sai lệch dùng LLM lên 63 ca (14/12/2026)

## Thiết kế

- Corpus: 21 ca S03 gốc (`codetrust/benchmark/cases.py`) và 42 ca mới (`cases_s03x.py`, `case_22`–`case_63`). Mỗi loại sai lệch có 4 ca lỗi và 2 ca sạch, tổng 63 ca (42 lỗi, 21 sạch). Ca mới do nhóm viết, theo đúng khuôn S03.
- Oracle: `oracle_s03x.py` ghi nhãn, loại, dòng đánh dấu và lý do cho từng ca. Corpus và oracle bị khóa lúc **14/12/2026 14:26:31 +0700**, trước lượt chạy đầu tiên, bằng `lock_oracle.py`, kết quả ở `oracle_lock.json` (SHA-256 của 4 tệp). `benchmark.run_resumable --corpus s03x|all` và `analyze.py` sẽ từ chối chấm nếu mã băm không khớp.
- Cấu hình:
  - `none`: pipeline chung. Judge VLP gốc hỏi đơn vị mã có *hiện thực* yêu cầu không.
  - `all`: add-on S05 đủ. Judge quan hệ hỏi đơn vị mã có *nhắm tới* yêu cầu không, kể cả khi làm sai. Thêm phân rã, gộp trùng và truy vết.
  - `nojudge`: như `all` nhưng bỏ judge.
  - So `all` với `nojudge` là so **hai cách chấm của LLM judge**. So `all` với `none` là so cả gói add-on.
- Chấm điểm: `benchmark.run.tally`, giống LLM-21. Báo nhầm (FP) được tính vào loại mà mô hình dự đoán. Phép so cặp từng ca dùng McNemar chính xác, hai phía.
- Mô hình:
  - GLM 5.3 qua GreenNode, reasoning effort low, embedding lexical.
  - DeepSeek V4.1 Flash qua OpenRouter (`deepseek/deepseek-v4.1-flash`, cùng `.env`, biến `LLM_*` đặt theo tiến trình).
  - Dữ liệu gửi đi chỉ là mã do nhóm viết, nên không vướng EV-07.

## Kết quả (GLM 5.3, 63/63 ca, 0 lỗi mỗi cấu hình)

| Cấu hình | TP/FP/FN | Precision | Recall | Recall 21 gốc | Recall 42 mới | Ca sạch bị báo |
|---|---|---|---|---:|---:|---:|
| none | 33/27/9 | 55,0% [42,5; 66,9] | 78,6% [64,1; 88,3] | 85,7% | 75,0% | 8/21 |
| nojudge | 32/28/10 | 53,3% [40,9; 65,4] | 76,2% [61,5; 86,5] | 78,6% | 75,0% | 4/21 |
| all | 30/29/12 | 50,8% [38,4; 63,2] | 71,4% [56,4; 82,8] | 78,6% | 67,9% | 5/21 |

So cặp trên từng ca (tên ca nằm trong `results.json`, khóa `comparisons`):

| Phép so | Ca lỗi chỉ A bắt / chỉ B bắt | p | Ca sạch chỉ A báo / chỉ B báo | p |
|---|---|---:|---|---:|
| judge: all (A) vs nojudge (B) | 1 / 3 | 0,625 | 2 / 1 | 1,0 |
| gói add-on: all (A) vs none (B) | 1 / 4 | 0,375 | 0 / 3 | 0,25 |

Nhận xét:

1. **Lợi thế add-on trên LLM-21 không lặp lại.** Chạy lại 21 ca gốc: `none` 12/11/2 (lượt sáng là 10/15/4), `all` 11/14/3 (lượt sáng là 12/11/2). Cùng cấu hình mà hai lượt lệch tới 2 TP và 4 FP, nên chỉ so một lượt chạy là chưa đủ.
2. **Judge quan hệ không làm tăng phát hiện.** Phần giảm báo nhầm trên ca sạch (8/21 xuống 4–5/21) đến từ phân rã, gộp trùng và truy vết, không đến từ judge. Mức giảm này chưa có ý nghĩa thống kê.
3. **Loại thiếu kiến thức miền khó nhất**: chỉ bắt được 2, 2 và 1 trong 6 ca. FP tập trung ở loại thiếu bước (8, 14 và 7).

## DeepSeek V4.1 Flash: chưa hoàn tất

- OpenRouter trả **HTTP 402** sau vài chục lời gọi. `/api/v1/credits` cho `total_credits` = 0, `total_usage` ≈ 0,17 USD. Lần đầu chạy ba cấu hình song song; lần thứ hai chạy tuần tự và resume, vẫn bị chặn.
- Đã có: `none` 27/63 ca (36 lỗi 402), `nojudge` 12/63, `all` 5/63. `analyze.py` chỉ chấm các ca xong. Bảng LaTeX chỉ đưa dòng `none` và ghi rõ 27/63. Chưa so sánh hai mô hình.
- Muốn chạy tiếp thì nạp credit OpenRouter, rồi chạy:

  ```bash
  cd codetrust
  LLM_BASE_URL=https://openrouter.ai/api/v1 LLM_MODEL=deepseek/deepseek-v4.1-flash \
  LLM_API_KEY="$(grep '^OPENROUTER_API_KEY=' .env | cut -d= -f2-)" \
  ../.venv/bin/python -m benchmark.run_resumable --detector llm --allow-external-ai --corpus all \
    --extras none --out ../reports/s03x/deepseek-v4.1-flash_none.json --resume --force-resume
  ```

  Với hai cấu hình còn lại, `--extras` là `decomposition,dedupe,trace` và `judge,decomposition,dedupe,trace`.
- Cần `--force-resume` vì `server.py` đã đổi sau các lượt này (thêm route `/api/snapshots/gitlab-mr`). Thay đổi đó không chạm đường chấm, và oracle vẫn được kiểm bằng `oracle_lock.json`.

## Tái lập

```bash
python3 reports/s03x/analyze.py   # ghi results.json và output/latex/s03x_results.tex
cd codetrust && ../.venv/bin/python -m unittest tests.test_s03x_corpus
```

Tệp: `glm-5.3_{none,nojudge,all}.json` và `deepseek-v4.1-flash_{none,nojudge,all}.json` (đầu ra theo ca và `run`: mô hình, add-on, mã băm mã nguồn, khóa oracle). Lệnh dùng cho lượt GLM là `run_resumable --corpus all --extras <...>`, với `LLM_*` lấy từ `codetrust/.env`.

## Giới hạn

- 42 ca mới do cùng nhóm viết LLM-21. Khóa oracle chỉ ngăn chỉnh nhãn sau khi đã thấy kết quả, chưa loại được thiên lệch của người viết.
- Mỗi cấu hình chỉ chạy một lượt. Dao động giữa các lượt (mục 1) cùng cỡ với chênh lệch giữa các cấu hình.

## Độ nhạy hậu nghiệm

Chạy `python3 reports/s03x/robustness.py` từ thư mục gốc. Chương trình kiểm tra mã băm oracle, yêu cầu đủ 63 mã ca duy nhất trên từng cấu hình GLM và sinh `robustness.json`. Ba bit theo thứ tự none, nojudge, all. Với ca lỗi, 1 là phát hiện đúng loại. Với ca sạch, 1 là có cảnh báo. Bảy tập bỏ từng loại lỗi có phần tử trùng nhau và dùng cùng một lượt lưu.
