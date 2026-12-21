# Tái lập kết quả CodeTrust

Chạy từ gốc repository. Mặc định dùng dữ liệu lưu, không cần khóa API. Dữ liệu doanh nghiệp chỉ chia sẻ theo quyền đã duyệt.

## Một lệnh cho buổi bảo vệ

Sau khi cài theo INSTALL, chạy `make reproduce` từ gốc. [Bộ điều phối](Experiments/reproduce.py) dừng khi có sai lệch, dùng thư mục tạm cho kết quả mới và không ghi đè bảng gốc. Cần Git và CrossHair có thể tạo tiến trình con. Không gọi LLM. Cần bộ CSV được phép dùng trong học phần để tái tính phần người.

- Kiểm tra Hình 3, chấm lại S03x từ đầu ra lưu và so JSON pilot với CSV.
- [Phân tích bổ sung](Experiments/stats/pr_sensitivity.py) bỏ cả hai nhánh của từng PR. Trong 12 tập con, RQ1 đạt 29,0–31,1%, RQ2 tăng 0–9,1 điểm phần trăm. Các tập con chồng lấn. Đây là khoảng biến thiên, không phải khoảng tin cậy.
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
python3 Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/tinh_ket_qua.py --check
python3 Experiments/stats/human_pilot.py
```

S03x chấm lại từng finding lưu từ mô hình với oracle đã khóa, tính TP/FP/FN, Wilson và McNemar rồi kiểm tra JSON lẫn bảng LaTeX. Lệnh không gọi mô hình. GLM 5.3 có 63 ca/cấu hình; DeepSeek V4.1 Flash chưa hoàn tất. Xem [cấu hình, lệnh live và sai khác giữa lượt chạy](Experiments/s03x/README.md), [cách dựng prompt](Code/vlp.py) và trường `run` trong từng JSON để biết model/provider và tham số đã lưu. Số lần retry, chi phí và thời gian chỉ báo khi hiện vật gốc có trường tương ứng. Bộ chấm người kiểm tra JSON từ CSV doanh nghiệp cung cấp. BKplusSoft không cung cấp log gốc vì bảo mật. Việc tính lại kiểm tra tính nhất quán của hồ sơ và không xác thực độc lập sự kiện.

| Kết luận/bảng | Dataset và giao thức | Kiểm chứng và trạng thái |
|---|---|---|
| Truy vết đúng dòng 80/140/80; heuristic sai lệch 0/20/70 | [PR100](Experiments/pr100/README.md), 100 cặp Git tổng hợp, oracle tách riêng | `benchmark.pr_run`; benchmark kiểm soát |
| KB 186 mục bắt 308/568 lỗi held-out | [S06](Experiments/s06_results.md), oracle CPython, KB 10 mục và KB bỏ phiên bản là đối chứng | `benchmark.api_run --seed-set heldout`; tập đột biến, không suy rộng sang framework |
| So sánh ba cấu hình LLM | [S03x](Experiments/s03x/) và [bảng LaTeX](Report/LaTeX/s03x_results.tex) | `analyze.py --check`; GLM replay đầy đủ, DeepSeek dở dang |
| Vòng sửa phân biệt 10 đúng và 10 sai | [RQ3 repair](Experiments/rq3_repair/results.json), hợp đồng cố định | `Experiments/rq3_repair/run_repair_recheck.py`; đối chứng kỹ thuật |
| 48 phiên; định vị giảm 30,1%; recall +4,2 điểm; verifier đổi đúng 2/11 | [CSV và JSON pilot người](Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/ket_qua/) và [giao thức](docs/preregistration_2026-12-14.md) | `tinh_ket_qua.py --check`; tính lại từ CSV, chưa đối chiếu log gốc |
| 33 COMMENT; panel agent bỏ sót lỗi | [Log quyết định](Industrial_Evaluation/operation-evidence/) và [phiên agent](Experiments/agent_panel/) | `verify_submission_evidence.py`, `audit_tt6.py`; thử kỹ thuật, tách khỏi pilot người |

## 3. Chạy lại toàn phần

```sh
run_dir=$(mktemp -d)
PYTHONPATH=codetrust .venv/bin/python -m benchmark.pr_run "$run_dir"
PYTHONPATH=codetrust .venv/bin/python -m benchmark.pr_contracts "$run_dir"
(cd Code && ../.venv/bin/python -m benchmark.api_run --seed-set heldout --out "$run_dir/api-heldout.json")
```

Đối chiếu số đếm và trạng thái, không dùng thời gian tuyệt đối giữa các máy làm điều kiện đạt. Chạy vòng sửa và harness theo lệnh trong phụ lục báo cáo trên bản sao làm việc vì các script tạo lại JSON. Lượt live dùng hướng dẫn S03x và chính sách dữ liệu tương ứng. Đọc phạm vi đối soát lịch, tiêu chí và head SHA trong [giao thức](docs/bkplussoft_human_protocol.md).
