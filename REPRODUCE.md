# Tái lập kết quả CodeTrust

Chạy từ gốc repository. Mặc định dùng dữ liệu lưu, không cần khóa API. Dữ liệu doanh nghiệp chỉ chia sẻ theo quyền đã duyệt.

## Một lệnh cho buổi bảo vệ

Sau khi cài theo INSTALL, chạy `make reproduce` từ gốc. [Bộ điều phối](Experiments/reproduce.py) dừng khi có sai lệch, dùng thư mục tạm cho kết quả mới và không ghi đè bảng gốc. Cần Git và CrossHair có thể tạo tiến trình con. Không gọi LLM.

- Kiểm tra Hình 3, chấm lại S03x từ đầu ra lưu và chạy đối chứng RQ1 giữa tìm từ khóa trên diff với truy vết mệnh đề AST.
- So PR100 theo số PR, truy vết, sai lệch và loại lỗi. So CrossHair theo số lượng từng trạng thái. So API theo toàn bộ kết quả trên tập held-out cố định, kể cả độ phủ seed. Riêng độ phủ trên mã CodeTrust thay đổi theo phiên bản nên được báo NOTE khi lệch. Với KB đầy đủ, bản lưu là 772/822 và lượt kiểm tra bổ sung là 977/1042. 308/568 lỗi phát hiện trên bộ cố định vẫn khớp.

## 1. Kiểm tra nhỏ

```sh
(cd Code && ../.venv/bin/python -m unittest discover -s tests -p test_figure3.py -v)
python3 Experiments/verify_submission_evidence.py
python3 Experiments/audit_tt6.py
```

Sáu phép kiểm Hình 3 gồm ca thường, ca ghi đè/mất nguồn, bản làm rõ cô lập oracle, khoảng trống trong dãy hậu tố và điều kiện đầu vào. Hai lệnh sau đối chiếu số đếm và dữ liệu đã lưu.

## 2. Replay và tái tạo bảng chính

```sh
python3 Experiments/s03x/analyze.py --check
.venv/bin/python Experiments/trace_language.py --check
```

S03x chấm lại từng finding lưu từ mô hình với oracle đã khóa, tính TP/FP/FN, Wilson và McNemar rồi kiểm tra JSON lẫn bảng LaTeX. `trace_language.py --check` kiểm sáu điều kiện truy vết tiếng Việt, gồm từ điển miền phủ 10/20 cụm (kỳ vọng 10/20) và từ điển lệch (0/20). Lệnh không gọi mô hình. GLM 5.3 có 63 ca/cấu hình; DeepSeek V4.1 Flash chưa hoàn tất. Xem [cấu hình, lệnh live và sai khác giữa lượt chạy](Experiments/s03x/README.md), [cách dựng prompt](Code/vlp.py) và trường `run` trong từng JSON để biết model/provider và tham số đã lưu. Số lần retry, chi phí và thời gian chỉ báo khi hiện vật gốc có trường tương ứng.

| Kết luận/bảng | Dataset và giao thức | Kiểm chứng và trạng thái |
|---|---|---|
| Truy vết đúng dòng 80/140/80; heuristic sai lệch 0/20/70 | [PR100](Experiments/pr100/README.md), 100 cặp Git tổng hợp, oracle tách riêng | `benchmark.pr_run`; benchmark kiểm soát |
| KB 186 mục bắt 308/568 lỗi held-out | [S06](Experiments/s06_results.md), oracle CPython, KB 10 mục và KB bỏ phiên bản là đối chứng | `benchmark.api_run --seed-set heldout`; tập đột biến, không suy rộng sang framework |
| So sánh ba cấu hình LLM | [S03x](Experiments/s03x/) và [bảng LaTeX](Report/LaTeX/s03x_results.tex) | `analyze.py --check`; GLM replay đầy đủ, DeepSeek dở dang |
| Vòng sửa phân biệt 10 đúng và 10 sai | [RQ3 repair](Experiments/rq3_repair/results.json), hợp đồng cố định | `Experiments/rq3_repair/run_repair_recheck.py`; đối chứng kỹ thuật |
| Thử bộ chấm riêng khi có CSV | Dữ liệu kịch bản, loại khỏi kết luận | python3 Experiments/replay_scenario.py, 5 tiêu chí dưới mức tối thiểu 10 |
| 33 COMMENT; panel agent bỏ sót lỗi | [Log quyết định](Industrial_Evaluation/operation-evidence/) và [phiên agent](Experiments/agent_panel/) | `verify_submission_evidence.py`, `audit_tt6.py`; thử kỹ thuật, tách khỏi pilot người |
| Phân luồng B03 và độ nhạy trên hai cấu hình lưu | [Đầu vào, giả định và kết quả](Experiments/industrial_replay/README.md) | `python3 Experiments/industrial_replay/analyze.py --check`; ghép mã PR và head SHA, so với oracle ngoại tuyến |

## 3. Chạy lại toàn phần

```sh
run_dir=$(mktemp -d)
PYTHONPATH=Code .venv/bin/python -m benchmark.pr_run "$run_dir"
PYTHONPATH=Code .venv/bin/python -m benchmark.pr_contracts "$run_dir"
(cd Code && ../.venv/bin/python -m benchmark.api_run --seed-set heldout --out "$run_dir/api-heldout.json")
```

Đối chiếu số đếm và trạng thái, không dùng thời gian tuyệt đối giữa các máy làm điều kiện đạt. Chạy vòng sửa và harness theo lệnh trong phụ lục báo cáo trên bản sao làm việc vì các script tạo lại JSON. Lượt live dùng hướng dẫn S03x và chính sách dữ liệu tương ứng. Đọc phạm vi đối soát lịch, tiêu chí và head SHA trong [giao thức](docs/bkplussoft_human_protocol.md).

## Đối chiếu riêng kịch bản RV khi có quyền đọc CSV

Chạy `python3 Experiments/replay_scenario.py --check`. Lệnh đọc CSV tại chỗ, thử mọi thứ tự bí danh, so lịch và giờ, đếm khoảng khóa oracle, kiểm tra nhãn gốc và chấm lại sau khi đổi 11 verdict pending thành abstain trong bộ nhớ. Xem [phụ lục giải trình](docs/Giai_trinh_TT6.pdf) và [mốc so sánh](Experiments/scenario_audit.json).

Mã thoát 0 chỉ xác nhận tái hiện các sai khác đã ghi, gồm ít nhất 40/48 phiên khác lịch sinh và 5 tiêu chí RQ3 đủ dữ liệu. Nếu kết quả thay đổi, kiểm tra từng đầu vào trước khi cập nhật mốc. Không dùng kết quả này để xác nhận người tham gia. Lệnh nằm ngoài `make reproduce`.

## Đối chiếu hồ sơ gốc tại máy được cấp quyền

Lệnh kiểm toán mặc định dùng dữ liệu trong bản pull. Trên máy có workbook gốc, thêm `--local-survey` vào lệnh `python3 Experiments/audit_tt6.py` để tính lại khảo sát. Kiểm toán RV là phép thử riêng cần CSV gốc. Bản pull có [tóm tắt phép đối chiếu](Experiments/scenario_audit.json) và [giải trình](docs/Giai_trinh_TT6.pdf).
