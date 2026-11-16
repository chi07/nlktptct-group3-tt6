# Ma trận truy vết: yêu cầu → bài báo → triển khai → bằng chứng → trạng thái

Cập nhật theo mã và lần chạy `make test` (37 kiểm thử đạt). Trang bài báo là số trang của `papers/2607.02333v1.pdf`. Số liệu của tác giả chỉ được trích làm nguồn, CodeTrust chưa tái tạo số liệu nào của họ.

Quy ước trạng thái: **Xong** = đạt định nghĩa hoàn thành trong `requirements.md`; **Một phần** = có triển khai chạy được nhưng thiếu bằng chứng, hoặc thiếu phần của bài báo; **Chưa** = chưa có; **Chặn** = có mã nhưng chưa kiểm chứng được vì thiếu dịch vụ hoặc người tham gia.

## 1. Bài báo → CodeTrust

| Mục bài báo | Nội dung | Thành phần CodeTrust | Mức tái tạo, giản lược và giả định | Bằng chứng và lệnh | Trạng thái |
|---|---|---|---|---|---|
| III, Hình 2 (tr. 3) | Nghiên cứu lỗi và taxonomy 7 nhóm | `MISMATCH_TYPES` trong `codetrust/vlp.py` | Chỉ dùng taxonomy để phân loại. Chưa tái tạo nghiên cứu lỗi của tác giả (156/191, 169/203 lỗi nhìn thấy được qua tài liệu) | `tests/test_benchmark.py::test_kinds_match_paper_taxonomy...` | Một phần |
| IV-A, Hình 3 (tr. 4–5) | Sinh mã, vòng review-sửa, kiểm chứng sau xác nhận | Không có sinh mã. Có review và kiểm chứng | Giản lược lớn: CodeTrust nhận mã có sẵn, không sinh mã và không có vòng sửa (S08) | Không có | Chưa |
| IV-B, Bảng I (tr. 4–5) | Ngôn ngữ literate, dịch theo cú pháp, phần lớn xác định | `LiterateVisitor` trong `codetrust/server.py` | Mẫu câu tiếng Việt do nhóm tự thiết kế. Tác giả không công bố đủ ngữ pháp, nên không so được từng quy tắc. Thiếu bước dùng LLM điền vị từ cho lời gọi API (slot `F_v`), decorator, f-string, hàm generic. Hệ thống đánh dấu `python_level` cho lời gọi | `tests/test_grammar.py`, `tests/test_vlp_pipeline.py`; `cd codetrust && python3 -m unittest discover -s tests` | Một phần |
| IV-B (tr. 5–6) | Hiển thị phân cấp, khối thu gọn theo hàm/lớp, mở rộng đệ quy tối đa độ sâu 2 | `parent_id` từ `finalize()`, nhóm theo hàm trong giao diện | Chưa mở rộng đệ quy theo lời gọi hàm, chưa tự mở khối khi có câu hỏi, chưa kiểm tra bằng trình duyệt | `tests/test_grammar.py::test_hierarchy...` | Một phần |
| IV-C (tr. 6) | Phân rã prompt phân cấp, trích dẫn nguyên văn | `decompose_prompt` trong `vlp.py` | Dùng LLM, kiểm tra trích dẫn là chuỗi con của prompt. Chưa dừng đệ quy theo kích thước span | `tests/test_vlp_pipeline.py::test_prompt_decomposition...` (mô hình giả lập). Chưa có lần chạy mô hình thật | Chặn |
| IV-C | Truy hồi top-3, LLM judge xác nhận liên kết | `retrieve_candidates`, `judge_links` | Embedding `text-embedding-3-small` và `gpt-5.4-2026-03-05`, tác giả dùng GPT-5.4 và DeepSeek V4 Flash. Chưa lưu ứng viên bị bác bỏ. Test chỉ kiểm tra cosine | `tests/test_vlp_pipeline.py`. Lần gọi thật gặp HTTP 429 | Chặn |
| IV-C, Bảng II (tr. 6–7) | 7 loại mismatch và câu hỏi xác thực | `detect_mismatches` | Một lời gọi LLM theo taxonomy, loại finding thiếu ID bằng chứng. Chưa tách tiêu chí theo phạm vi (unlinked, linked API, function-level) như Bảng II | `benchmark/` (21 ca, harness chấm điểm). Chưa có số liệu detector | Chặn |
| IV-C | Với cặp có API: truy hồi docstring và 3 API thay thế | `apikb.retrieve` (từ vựng) | Chưa nối vào `detect_mismatches`. KB 10 mục soạn tay | `tests/test_apikb.py` | Một phần |
| IV-D (tr. 7) | API verifier | `codetrust/apikb.py`, `apikb/python_stdlib.json` | Giản lược: kiểm tra tĩnh cục bộ theo quy tắc, không dùng LLM. KB nhỏ, chưa đối chiếu từng mục theo phiên bản Python | `tests/test_apikb.py` | Một phần |
| IV-D | Bounded model checking bằng CrossHair | `codetrust/verifier.py` | CrossHair 0.0.113 chạy thật. Khác bài báo: thuộc tính do reviewer nhập, không phát sinh khi sinh mã. Không dùng `--analysis_kind=asserts` vì coi assert đầu hàm là tiền điều kiện (xem `docs/implement_notes.md`) | `tests/test_verifier.py` (cần `codetrust/.venv`) | Một phần |
| IV-D | Phản ví dụ đưa lại vòng sửa | Chưa có | Phụ thuộc S08 | Không có | Chưa |
| Hình 3 (tr. 5) | Ví dụ copy tệp, trùng tên, prompt thiếu đặc tả | `reproduction/figure3.py`, `GET /api/sample/figure3` | Hậu tố `_1`, `_2` là giả định minh họa của dự án | `tests/test_figure3.py` | Xong |
| V-A (tr. 7) | Benchmark BigCodeBench, QuantCodeEval | Không có | Chưa tải hay chạy | Không có | Chưa |
| V-A đến V-B | Baseline Default, Code, TiCoder, ClarifyGPT, PInG; pass@1 | Không có | Chưa cài baseline nào | Không có | Chưa |
| V-C, Bảng IV–V | Người dùng mô phỏng bằng LLM, độ nhất quán với người thật | Không có | Cần API và người tham gia | Không có | Chặn |
| V-D | Chất lượng câu hỏi, số câu hỏi trên mỗi dòng, khảo sát 5 câu (Hình 5) | Chưa có cơ chế đo | Cần người tham gia | Không có | Chặn |
| V-E, Hình 6 | Token và thời gian người dùng | Chưa có | Cần ghi token và thời gian trong pipeline | Không có | Chưa |
| V-F (tr. 10) | Ablation: API knowledge base, TLR liên quan đến triển khai | Chưa có | Tác giả báo pass@1 giảm từ 66,2% xuống 58,8%; đây là số của tác giả, chưa tái tạo | Không có | Chưa |
| V-G (tr. 10) | Giới hạn: không đánh giá riêng độ trung thực của tài liệu | Ghi nhận ở S04 | CodeTrust cũng chưa đánh giá độ dễ hiểu với người dùng | `docs/implement_notes.md` | Ghi nhận |

## 2. Yêu cầu của `requirements.md` → trạng thái

| # | Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|---|
| 1 | Nghiên cứu bài báo | Một phần | Bảng trên đối chiếu mục III–V. Chưa đối chiếu hướng dẫn tiểu luận cho phần báo cáo |
| 2 | Tái tạo vấn đề và phương pháp | Một phần | Hình 3 xong. Bảng II chưa có số liệu |
| 3 | Hoàn thiện phần mềm | Một phần | Xem bảng FR bên dưới |
| 4 | Đề xuất, triển khai, đánh giá cải tiến | Chưa | Cải tiến đã có (khẳng định reviewer duyệt trước khi chạy, trạng thái unknown tách khỏi pass, hiển thị phạm vi bị cắt 200 mệnh đề, đồng ý gửi dữ liệu theo từng phiên) nhưng chưa đánh giá và chưa so sánh với baseline |
| 5 | Đồng bộ kế hoạch, đặc tả, tài liệu, bằng chứng | Một phần | Tài liệu này, `plan.md`, `CONTEXT.md`, `docs/implement_notes.md`. Xem mục 4 về chỗ lệch |

## 3. SRS (FR-01 đến FR-12) → trạng thái thực tế

| FR | Nội dung | Triển khai | Trạng thái | Thiếu so với SRS |
|---|---|---|---|---|
| FR-01 | Đăng nhập, phân quyền | Không có. Server chỉ nghe `127.0.0.1` | Chưa | Toàn bộ; cần BKplusSoft duyệt cơ chế |
| FR-02 | Tạo phiên, khai báo nguồn | Form có nguồn prompt, phạm vi mã AI | Một phần | Chưa có repository, commit base/head, tiêu chí chấp nhận riêng |
| FR-03 | Nhập snapshot an toàn | Giới hạn số tệp, kích thước, `safe_path`, chặn tệp trùng | Một phần | Chưa có archive, manifest tệp bỏ qua, diff |
| FR-04 | Phân tích AST | `LiterateVisitor`, `call_edges` | Một phần | Chưa kiểm thử fixture nhiều file đầy đủ, chưa hiển thị file không phân tích được |
| FR-05 | Tài liệu literate có cấu trúc | S04 | Một phần | Chưa parse lại được tài liệu, chưa có nhãn nguồn `LLM-assisted` |
| FR-06 | Phân rã yêu cầu, trace links | `vlp.py`, heuristic cục bộ | Chặn | Chưa kiểm chứng với mô hình thật |
| FR-07 | Mismatch và câu hỏi xác thực | `detect_mismatches` | Chặn | Chưa có số liệu; chưa có trả lời `take suggestion` hay `comment` |
| FR-08 | Xác nhận và lịch sử | `save_validation`, `validation_history` | Một phần | Không có người thực hiện (chưa có đăng nhập) |
| FR-09 | API checks và thuộc tính | `apikb.py`, hợp đồng reviewer nhập | Một phần | Chưa tự đề xuất pre/post từ tài liệu; chưa hỏi làm rõ khi có nhiều API khả dĩ |
| FR-10 | CrossHair | `verifier.py` | Một phần | Chỉ 3 trạng thái (`counterexample`, `no_counterexample_found`, `unknown`); SRS yêu cầu tách `inconclusive`, `unsupported`, `timeout`, `error`, `not_run`. Chưa cô lập mạng và bộ nhớ |
| FR-11 | Kiểm thử động | Không có | Chưa | Toàn bộ |
| FR-12 | Báo cáo, xuất, xóa | Xuất JSON, xóa phiên | Một phần | Chưa có chế độ loại dữ liệu nhạy cảm, chưa có báo cáo gồm kết quả CrossHair theo mẫu |

## 4. Điểm lệch tài liệu đã phát hiện

- `requirements.md` ghi 10 kiểm thử đạt; hiện có 37 (chạy `make test`).
- `codetrust/README.md` còn nói CrossHair không được cài và mã tải lên không bao giờ được thực thi; không còn đúng, đã sửa.
- `docs/srs.md` mục FR-10 yêu cầu 7 trạng thái, mã mới có 3. Cần quyết định: nâng mã hoặc sửa SRS.
- `docs/srs.md` mục 4–6 mô tả đăng nhập và cloud; hiện không có, thuộc hướng phát triển.

## 5. Việc còn mở để đóng phạm vi

1. S03, S05: chạy LLM thật (đang bị HTTP 429).
2. S08: vòng sửa mã và kiểm tra lại.
3. S10: thực nghiệm baseline và ablation theo V-B, V-F.
4. Chốt với giảng viên: có cần tái tạo benchmark BigCodeBench và QuantCodeEval hay dùng corpus riêng.
