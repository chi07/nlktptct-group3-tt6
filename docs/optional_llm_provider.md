# Tùy chọn: nhà cung cấp LLM chat-completions và các add-on VLP

Phần này là **tùy chọn**. Không sửa `vlp.py`, `server.py`, `benchmark/run.py`; không bật thì repo chạy y như trước.
Chỉ khi chạy `python3 -m benchmark.run_resumable` (hoặc gọi `install()` thủ công) các hàm của `vlp` mới bị thay trong tiến trình đó.

| Tệp | Vai trò |
|---|---|
| `codetrust/vlp_patch.py` | Đăng ký vá hàm có thể hoàn tác (`patch`, `wrap`, `restore`). |
| `codetrust/llm_provider.py` | Nhà cung cấp `/chat/completions` (OpenRouter, Groq, Qwen/DashScope, DeepSeek, Ollama): chọn khóa theo host, schema ghi trong prompt, lọc hàng sai schema, thử lại lỗi JSON, nhận diện hết quota ngày, embedding lexical cục bộ. |
| `codetrust/vlp_extras.py` | Add-on bật/tắt riêng: `judge`, `decomposition`, `dedupe`, `trace`. |
| `codetrust/benchmark/run_resumable.py` | Chạy benchmark: lưu sau từng ca, dừng khi hết quota, `--resume`, loại ca lỗi khỏi điểm. |
| `codetrust/.env.example` | Biến môi trường. |

## Chạy

```bash
cd codetrust
export LLM_BASE_URL=https://api.groq.com/openai/v1 LLM_MODEL=qwen/qwen3.8-27b   # GROQ_API_KEY trong .env
python3 -m benchmark.run_resumable --detector llm --allow-external-ai --out ../reports/x.json
python3 -m benchmark.run_resumable --detector llm --allow-external-ai --out ../reports/x.json --resume   # chạy tiếp
python3 -m benchmark.run_resumable --detector llm --allow-external-ai --extras none ...                  # pipeline chung, không add-on
```
Chỉ cần `OPENROUTER_API_KEY` + `LLM_MODEL` là chọn OpenRouter. Không đặt `LLM_BASE_URL`/`OPENROUTER_API_KEY` thì dùng đường OpenAI của repo.
`--resume` từ chối nếu provider, model, embedding, add-on hoặc mã (`code_sha256`) đã đổi so với lần trước.

## Các add-on và lý do

- **judge**: prompt gốc hỏi "mã có *triển khai đúng* yêu cầu không", nên mã sai bị loại khỏi liên kết và bước mismatch không thấy nó (ví dụ `price * 0.15` cho "giảm 15%" không ra finding dù model giải thích đúng). Add-on đổi thành "đó có phải nỗ lực triển khai yêu cầu, kể cả sai"; đúng/sai để bước mismatch xử lý, đúng tinh thần truy vết trong bài báo. *Đây là sửa lỗi nên nên cân nhắc đưa vào mã chung.*
- **decomposition**: prompt phân rã chặt hơn (không lồng lặp, định nghĩa 4 nhãn). Mẫu một prompt: 11 đơn vị lồng lặp, mọi nhãn `constraint` → 6 đơn vị, nhãn đúng.
- **dedupe**: gộp đơn vị trùng nguyên văn, ánh xạ lại `parent_id`.
- **trace**: `review.rejected_candidates` (mọi ứng viên top-3: `rejected` kèm lý do, hoặc `no_judgment`), `review.unlinked` (unit prompt và tài liệu chưa liên kết, tính bằng mã; `kind=context` không bị báo; `had_candidates` phân biệt "có ứng viên bị bác" với "không có đoạn mã nào giống") và đưa danh sách này cho bước mismatch.

## Giới hạn và rủi ro

- Add-on thay hàm lúc chạy nên phụ thuộc chữ ký hàm của `vlp.py`. `check_compat()` (và test) báo ngay nếu upstream đổi chữ ký. Prompt judge/decomposition được **thay nguyên văn**; nếu upstream sửa prompt gốc, add-on vẫn dùng bản của nó.
- Embedding lexical (hash từ + bigram) yếu hơn embedding thần kinh và khác bài báo; mọi số liệu dùng nó phải ghi rõ.
- Hạn mức free (OpenRouter, Groq) thấp và đổi theo ngày; ID model free có thể biến mất. Báo cáo phải ghi model, ngày chạy, add-on.
- Các lượt chạy trước khi tách module (pipeline chưa commit, gửi kèm ngữ cảnh mã cho bước mismatch) không được đưa vào repo vì không tái lập được. Lượt Qwen3.8-27B trên pipeline đó cho P=0,69, R=0,64; chênh lệch so với nhánh này nằm ở 3 ca (case_02, case_11, case_19) và có thể do main đã bỏ ngữ cảnh mã khỏi dữ liệu bước mismatch (commit `ffc20a2`), chưa kiểm chứng.
- Mỗi nhóm mismatch chỉ có 1–2 ca dương và prompt đã được chỉnh sau khi xem kết quả trên chính corpus, nên số liệu chỉ mang tính thăm dò.
- `benchmark/run.py` gốc tính ca lỗi nhà cung cấp thành "không phát hiện gì" (làm recall tụt giả); `run_resumable.py` loại ca lỗi khỏi điểm. Nên báo người phụ trách `run.py`.
- Đường OpenAI gốc báo hết quota bằng `VLPError` thường; `run_resumable.is_quota` nhận diện qua chữ "quota" trong thông báo cố định của `vlp._post_json`. Nếu upstream đổi câu thông báo, test `test_upstream_openai_quota_also_stops_the_run` sẽ báo.
- Chưa thử thật đường OpenAI `/responses` (hết quota); phần đó không bị add-on thay đổi.

## Kết quả hiện có

Đính chính bộ chấm ngày 14/12/2026: JSON S03 hiện hành đã phân bổ lại FP theo loại dự đoán bằng `s03-predicted-kind-fp-v2`. Micro P/R bên dưới không đổi; precision theo loại thay đổi. Bản gốc, hash và bảng trước/sau ở [S03 rescore](../reports/s03_rescore_2026-12-14/README.md). Đây là chấm lại đầu ra lưu, không phải chạy lại Groq trên mã mới. Hash lượt sinh gốc được giữ riêng với hash scorer mới.

- `reports/s03_groq_qwen3.8-27b_addons.json`: Qwen3.8-27B qua Groq, 4 add-on, embedding lexical, đủ 21/21 ca (18/11/2026, case_07 chạy lại bằng `--resume`). P=0,54, R=0,50. Chạy trên main `ba3a9c8`. Main `73ad4c2` chỉ đổi phần nhập PR GitHub và nhánh `analyze` dành cho snapshot nhập vào, không chạm đường chấm điểm của benchmark (các ca không dùng snapshot), nên kết quả vẫn áp dụng. `code_sha256` trong tệp tính theo công thức cũ (chỉ `vlp.py` và tệp add-on); từ `73ad4c2` hàm băm gồm cả `server.py`, `apikb.py`, `benchmark/run.py`, corpus và oracle, nên tệp này không `--resume` được nữa (đã đủ ca nên không cần). Sau merge main 26/11, `server.py` (dựng statement cho detector) và `apikb.py` đổi nhiều, còn prompt trong `vlp.py` giữ nguyên; kết quả cần chạy lại để xác nhận trên mã hiện tại.

## Kiểm thử

`make test` (44 test của phần này: `test_llm_provider_optional.py`, `test_vlp_extras.py`, `test_run_resumable.py`, `test_vlp_retrieval_judge.py` cho `retrieve_candidates`/`judge_links` chung). Sau merge main 26/11: 160 test đạt, 18 skip (Python 3.14, Git 2.25).
