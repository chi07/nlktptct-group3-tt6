# Tìm kiếm tài liệu có hệ thống (08/12/2026)

Tái lập: `python3 search.py` (cần mạng). Kết quả thô ở `raw/Q*.json`, số đếm ở `counts.csv`, danh sách giữ ở `included.csv`, metadata và tóm tắt của các bài bổ sung ở `selected_meta.json`, `selected_abstracts.json`.

## Nguồn và truy vấn

- arXiv API, trường `abs` (tóm tắt), không giới hạn năm.
- OpenAlex, bộ lọc `title_and_abstract.search` với cùng biểu thức, từ 01/01/2013.
- 9 truy vấn Q1–Q9 theo 8 nhóm từ khóa trong `../related_work.md` (tách "review" thành review dùng LLM và review công nghiệp).

| Mã | Chủ đề | arXiv | OpenAlex |
|---|---|---:|---:|
| Q1 | Làm rõ yêu cầu khi sinh mã | 4 | 6 |
| Q2 | Sinh mã có người trong vòng lặp | 19 | 91 |
| Q3 | Xác nhận/kiểm chứng mã do LLM sinh | 72 | 219 |
| Q4 | Truy vết yêu cầu tới mã bằng mô hình ngôn ngữ | 64 | 293 |
| Q5 | Review mã bằng LLM | 225 | 651 |
| Q6 | Modern code review trong công nghiệp | 10 | 60 |
| Q7 | Thực thi ký hiệu Python với hợp đồng | 2 | 13 |
| Q8 | Phát hiện dùng sai API | 40 | 140 |
| Q9 | Thực nghiệm trợ lý lập trình | 84 | 147 |
| **Tổng** | | **520** | **1.620** |

## Sàng lọc (sơ đồ PRISMA rút gọn)

1. Nhận diện: 2.140 bản ghi (520 arXiv + 1.620 OpenAlex).
2. Lấy 25 bản ghi đầu mỗi truy vấn và nguồn (arXiv theo độ liên quan, OpenAlex theo số trích dẫn): 354 bản ghi.
3. Bỏ trùng theo tiêu đề chuẩn hóa: 305 bản ghi.
4. Sàng lọc tiêu đề theo tiêu chí giữ/loại dưới đây: giữ 23.
5. Bổ sung theo trích dẫn ngược từ bài VLP và các bài đã giữ (snowballing): 5 (TiCoder, PInG, CodeReviewer, Paradis, Peffers).
6. Đưa vào tổng hợp: **28 công trình**.

Tiêu chí giữ: đề xuất hoặc đánh giá phương pháp về (a) làm rõ/xác nhận ý định với mã do LLM sinh, (b) truy vết yêu cầu–mã, (c) review mã có số đo, ưu tiên bối cảnh công nghiệp, (d) kiểm chứng hoặc phát hiện dùng sai API, (e) thực nghiệm đo tác động tại doanh nghiệp, (f) phương pháp luận nghiên cứu thiết kế.

Lý do loại chính: ngoài miền phần mềm (y tế, sinh thái, phần cứng), chỉ đề xuất mô hình sinh mã mà không đo xác nhận của người, chuyên về bảo mật mật mã ngoài phạm vi API thư viện chuẩn, bản trùng giữa arXiv và DOI.

## Giới hạn

- Một người sàng lọc tiêu đề; chưa có người thứ hai kiểm tra độc lập. Có lượt agent trên 30 tiêu đề, xem phần dưới.
- Chỉ đọc 25 kết quả đầu mỗi truy vấn; phần còn lại của 2.140 bản ghi chưa được xem.
- Chưa tìm trực tiếp trên IEEE Xplore, ACM DL, Scopus do cần quyền truy cập thư viện. Lượt ba (16/12) lọc bản ghi IEEE và ACM trong OpenAlex, xem cuối tệp.

## Phiếu sàng lọc độc lập

`second_screening_sample.csv` gồm 30 tiêu đề từ các lượt truy vấn lưu sẵn. Mẫu được chọn bằng cách chuẩn hóa NFKC, chuyển về chữ thường, bỏ ký tự ngoài nhóm chữ/số và gạch dưới, sắp theo SHA-256 của `TT6-20261208:<tiêu đề chuẩn hóa>` rồi lấy 30 mục đầu. Lượt một do một thành viên nhóm sàng lọc tiêu đề ngày 08/12/2026. Lượt hai do agent Devin sàng lọc độc lập ngày 10/12/2026 (đã điền `decision` và `reason`), khóa phiếu trước khi mở danh mục đã giữ. `screening_reconciliation.csv` đối chiếu trực tiếp hai phiếu theo từng mục: quyết định lượt 1, quyết định lượt 2, đồng thuận (19/30), kết quả phân xử và trạng thái trong tổng hợp. Ma trận nguồn→quyết định→chỉ số doanh nghiệp trong `source_decision_matrix.md`.

## Kết quả sàng lọc độc lập lần hai (10/12/2026)

Người sàng lọc thứ hai (agent Devin, đọc tiêu đề trước khi đối soát danh mục đã giữ) chấm 30 tiêu đề trong `second_screening_sample.csv` theo cùng tiêu chí: 12 `include`, 3 `uncertain`, 15 `exclude`. Đối soát với lượt một: đồng thuận 19/30 (4 cùng giữ, 15 cùng loại), bất đồng 8, còn 3 `uncertain`.

Phân xử bằng tóm tắt truy xuất từ OpenAlex (và arXiv cho S23):

| Mục | Lượt 1 | Lượt 2 | Phân xử | Căn cứ |
|---|---|---|---|---|
| S01 | loại | uncertain | loại | Truy vết trên mô hình hệ thống MDE, không phải mã nguồn |
| S02 | loại | include | **giữ** | Truy vết yêu cầu–mã bằng agent LLM (b) |
| S04 | loại | include | **giữ** | Nghiên cứu hiện trường GenAI tại doanh nghiệp (e) |
| S07 | loại | uncertain | loại | Công cụ khai thác dữ liệu review, không đo chất lượng review |
| S08 | loại | include | **giữ** | Review mã bằng đa agent, EMNLP 2024 (c) |
| S10 | loại | include | **giữ** | Đánh giá chất lượng mã AI trong hệ doanh nghiệp (e) |
| S12 | loại | include | loại | Bản báo cáo sớm của cùng nghiên cứu với S04 |
| S13 | loại | include | **giữ** | Nghiên cứu ca MCR tại OpenStack/Qt (c) |
| S15 | loại | uncertain | **giữ** | Agent viết hợp đồng CrossHair trên ứng dụng Python có CSDL (d) |
| S23 | loại | include | **giữ** | Hành vi hỏi làm rõ của mô hình sinh mã (a) |
| S24 | loại | include | **giữ** | Phát hiện dùng sai API tĩnh, MSR 2019 (d) |

Đồng thuận sau phân xử: 11 mục đổi trạng thái, trong đó 8 công trình được đưa vào tổng hợp (S02, S04, S08, S10, S13, S15, S23, S24). Tổng cộng **36 công trình** (23 + 5 trích dẫn ngược + 8 phân xử). Lỗi của lượt một chủ yếu là loại quá chặt ở tiêu đề có thuật ngữ khó nhận diện (S02, S08, S24) và nhóm công nghiệp (S04, S10, S13).

## Phiếu sàng lọc độc lập

[Phiếu trống 30 tiêu đề](human_screening_blank.csv) lấy mã và tiêu đề từ cùng mẫu đối soát, ẩn các quyết định trước. Mỗi người nhận một bản riêng. Ghi bí danh, ngày, lý do và một trong ba nhãn `include`, `exclude`, `uncertain`. Khóa từng phiếu trước khi ghép theo record_id. Báo tỷ lệ trùng nhãn trước phân xử trên 30 dòng, giữ riêng các dòng chưa chắc chắn và ghi căn cứ phân xử. Chưa có kết quả từ người đọc bổ sung. Mẫu này chỉ kiểm tra lại 30 tiêu đề đã chọn.

## Lượt hai: phân tích lai, Q10–Q11 (14/12/2026)

Chạy: `python3 search.py Q10 Q11`. Lệnh chỉ thay dòng Q10, Q11 trong `counts.csv`; Q1–Q9 giữ số ngày 08/12.

| Mã | Chủ đề | Truy vấn | arXiv | OpenAlex |
|---|---|---|---:|---:|
| Q10 | Phân tích lai có LLM | `("hybrid program analysis" OR "static and dynamic analysis") AND (LLM OR "large language model")` | 22 | 71 |
| Q11 | LLM dẫn bởi công cụ | `("LLM-guided" OR "tool-guided") AND ("symbolic execution" OR "CI failure" OR "code review")` | 4 | 12 |

- Nhận diện 109 bản ghi; lấy 25 đầu mỗi truy vấn và nguồn: 63; bỏ trùng: 47, không trùng tiêu đề nào của lượt một.
- Sàng lọc tiêu đề (phiếu `q10_q11_screening.csv`) theo tiêu chí (a)–(f) cộng tiêu chí (g): kết hợp LLM với phân tích tĩnh hoặc động để kiểm tra hay xác nhận mã, không chuyên về phát hiện mã độc hoặc lỗ hổng. Giữ 5, loại 42 (phần lớn là phát hiện lỗ hổng, mã độc, fuzzing).
- Giữ: `llmpa` (tổng quan LLM trong phân tích tĩnh, động, lai), `sdhd` (phân tích tĩnh + động phát hiện lỗi trong mã LLM sinh), `soliditymig` (LLM sinh mã + kiểm tra tương đương bằng thực thi ký hiệu), và hai bài giảng viên giao `hytri`, `toolguided`. Hai bài này nay được truy vết qua Q11, không chỉ qua tài liệu giảng viên.
- Tổng hợp cuối: 36 công trình lượt một + 5 = **41 công trình**.
- Người sàng lọc: agent Claude, đọc tiêu đề rồi tóm tắt của 3 bài mới để xác nhận. Chưa có lượt người thứ hai cho Q10–Q11.
- Kiểm toán: `python3 Experiments/verify_submission_evidence.py` (khóa `round2_q10_q11`).

## Lượt ba: bản ghi do IEEE và ACM xuất bản (16/12/2026)

Phản biện lần 2 nêu thiếu IEEE Xplore, ACM DL và Scopus. Nhóm không có quyền thư viện cho ba giao diện này. Lượt ba chạy lại nguyên văn Q1–Q11 trên OpenAlex với bộ lọc nhà xuất bản (`primary_location.source.publisher_lineage`): IEEE `P4310319808`, ACM `P4310319798`, từ 2013, xếp theo số trích dẫn. Đây là chỉ mục OpenAlex của hai nhà xuất bản, không thay được việc tìm trực tiếp trên IEEE Xplore, ACM DL hay Scopus.

Chạy: `python3 search_venues.py`. Kết quả: `counts_venues.csv`, `raw/venue_Q*.json`, `venue_new_candidates.csv`.

- Nhận diện 385 bản ghi (IEEE 257, ACM 128). Các bản ghi này là tập con của kết quả OpenAlex ở hai lượt trước nên không cộng vào tổng 2.249.
- Lấy 25 đầu mỗi truy vấn và nhà xuất bản: 259. Trong đó 161 tiêu đề chưa nằm trong 25 kết quả đầu của hai lượt trước, vì ở đó chúng xếp sau các bản ghi nhiều trích dẫn hơn.
- Sàng lọc tiêu đề 161 mục theo tiêu chí (a)–(g): giữ 30. Đọc tóm tắt 30 mục (`venue_abstracts.json`): giữ 7, loại 23. Phiếu: `venue_screening.csv`.
- Giữ: `nloutlines`, `tufanoexp`, `aireviewactions`, `contextcrbench` (review), `irllmtlr`, `hgtrtracer` (truy vết), `lamda` (dùng sai API).
- Tổng hợp cuối: 41 + 7 = **48 công trình**.
- Người sàng lọc: agent Devin, một lượt. Chưa có người đối soát. Mô tả trong báo cáo chỉ dùng số liệu có trong tóm tắt.
- Kiểm toán: `python3 Experiments/verify_submission_evidence.py` (khóa `round3_ieee_acm`).
