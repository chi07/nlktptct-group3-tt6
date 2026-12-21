# Ma trận truy vết: yêu cầu → bài báo → triển khai → bằng chứng → trạng thái

**Triển khai S08 (2026-11-18):** §IV-A/Hình 3/§IV-D → `repair.py`, API/UI propose/diff/apply/reject, snapshot con/pending, retained goals và recheck sau duyệt. `Experiments/s08-tests.txt`: 91 ca, 88 đạt, 3 skipped; `Experiments/s08_browser_evidence.json`: Chrome UI/HTTP + CrossHair thật, counterexample clamp(1,0) → confirmed_all_paths sau xác nhận lại cùng contract. Bộ sinh patch trong browser test là mô hình giả; còn thiếu lượt LLM thật được phép nên S08 vẫn Một phần theo nghiệm thu đầy đủ. Đã sửa mất criteria/provenance trong apply và thêm requirements hash. Phân biệt các mô tả “chưa có UI/snapshot/recheck” bên dưới là ghi chú lịch sử; trạng thái mới và giới hạn nằm ở đầu implement_notes.md.

**Kế hoạch S08 theo phần việc được giao (2026-11-18):** [plan.md](../plan.md) phần đầu ánh xạ §IV-A tr. 4, Hình 3 tr. 5, §IV-D tr. 7 sang payload sửa, candidate/diff, snapshot con, xác nhận lại và recheck. Đã xác minh PDF Downloads trùng bản repo và chạy riêng test vòng sửa (7 đạt, 2 skipped trên 9 ca). Đây là kế hoạch chưa triển khai; S08 tiếp tục là Một phần, không tự đóng sau mốc lập kế hoạch.

**Rà soát bổ sung 2026-11-18:** xem đầu [implement_notes.md](implement_notes.md) và [CONTEXT.md](../CONTEXT.md). Trên Python 3.10.18/Git 2.25.1, 75 test gồm 56 đạt, 6 errors và 13 skipped (chưa có CrossHair); không tái xác nhận được mốc “75/75” ở môi trường này. HTTP Hình 3 và cú pháp JavaScript hoạt động. Có hai artifact LLM cũ trong `Experiments/` nhưng thiếu provenance; baseline local mới ở `Experiments/benchmark_local_2026-11-18.json`. Đã tái hiện lỗi mất criteria/metadata qua vòng sửa, hash không phân biệt criteria và phân bổ FP sai taxonomy; S08/S10 vẫn mở. Những ghi chú “chưa có số liệu LLM” và số kiểm thử phía dưới là lịch sử, cần đọc cùng bổ sung này.

Cập nhật theo mã và lần chạy `make test` (65 kiểm thử đạt). Trang bài báo là số trang của `Paper/Supplementary/2607.02333v1.pdf`. Số liệu của tác giả chỉ được trích làm nguồn, CodeTrust chưa tái tạo số liệu nào của họ.

Quy ước trạng thái: **Xong** = đạt định nghĩa hoàn thành trong `requirements.md`; **Một phần** = có triển khai chạy được nhưng thiếu bằng chứng, hoặc thiếu phần của bài báo; **Chưa** = chưa có; **Chặn** = có mã nhưng chưa kiểm chứng được vì thiếu dịch vụ hoặc người tham gia.

## 1. Bài báo → CodeTrust

| Mục bài báo | Nội dung | Thành phần CodeTrust | Mức tái tạo, giản lược và giả định | Bằng chứng và lệnh | Trạng thái |
|---|---|---|---|---|---|
| III, Hình 2 (tr. 3) | Nghiên cứu lỗi và taxonomy 7 nhóm | `MISMATCH_TYPES` trong `Code/vlp.py` | Chỉ dùng taxonomy để phân loại. Chưa tái tạo nghiên cứu lỗi của tác giả (156/191, 169/203 lỗi nhìn thấy được qua tài liệu) | `tests/test_benchmark.py::test_kinds_match_paper_taxonomy...` | Một phần |
| IV-A, Hình 3 (tr. 4–5) | Sinh mã, vòng review-sửa, kiểm chứng sau xác nhận | Không có sinh mã. Có review và kiểm chứng | Giản lược lớn: CodeTrust nhận mã có sẵn, không sinh mã và không có vòng sửa (S08) | Không có | Chưa |
| IV-B, Bảng I (tr. 4–5) | Ngôn ngữ literate, dịch theo cú pháp, phần lớn xác định | `LiterateVisitor` trong `Code/server.py` | Mẫu câu tiếng Việt do nhóm tự thiết kế. Tác giả không công bố đủ ngữ pháp, nên không so được từng quy tắc. Thiếu bước dùng LLM điền vị từ cho lời gọi API (slot `F_v`), decorator, f-string, hàm generic. Hệ thống đánh dấu `python_level` cho lời gọi | `tests/test_grammar.py`, `tests/test_vlp_pipeline.py`; `cd Code && python3 -m unittest discover -s tests` | Một phần |
| IV-B (tr. 5–6) | Hiển thị phân cấp, khối thu gọn theo hàm/lớp, mở rộng đệ quy tối đa độ sâu 2 | `parent_id` từ `finalize()`, nhóm theo hàm trong giao diện | Chưa mở rộng đệ quy theo lời gọi hàm, chưa tự mở khối khi có câu hỏi, chưa kiểm tra bằng trình duyệt | `tests/test_grammar.py::test_hierarchy...` | Một phần |
| IV-C (tr. 6) | Phân rã prompt phân cấp, trích dẫn nguyên văn | `decompose_prompt` trong `vlp.py` | Dùng LLM, kiểm tra trích dẫn là chuỗi con của prompt. Chưa dừng đệ quy theo kích thước span. Add-on `decomposition`/`dedupe` (`vlp_extras.py`, tùy chọn) siết prompt và gộp unit trùng | `tests/test_vlp_pipeline.py::test_prompt_decomposition...`, `tests/test_vlp_extras.py` (mô hình giả lập). Đã chạy thật với Qwen3.8-27B/Groq trên corpus S03 (`Experiments/s03_groq_qwen3.8-27b_addons.json`) | Một phần |
| IV-C | Truy hồi top-3, LLM judge xác nhận liên kết | `retrieve_candidates`, `judge_links` | Embedding `text-embedding-3-small` và `gpt-5.4-2026-03-05`, tác giả dùng GPT-5.4 và DeepSeek V4 Flash. Add-on `trace` lưu ứng viên bị bác bỏ (`review.rejected_candidates`); add-on `judge` chỉ xét tương ứng, không xét đúng sai. Lượt chạy thật dùng embedding lexical cục bộ (khác bài báo). Chưa có nhãn trace chuẩn để đo truy hồi và judge | `tests/test_vlp_retrieval_judge.py`, `tests/test_vlp_extras.py`, `tests/test_vlp_pipeline.py`. Lượt Groq ở trên | Một phần |
| IV-C, Bảng II (tr. 6–7) | 7 loại mismatch và câu hỏi xác thực | `detect_mismatches` | Một lời gọi LLM theo taxonomy, loại finding thiếu ID bằng chứng. Add-on `trace` đưa unit chưa liên kết (tính bằng mã) vào bước mismatch; chưa tách tiêu chí linked API, function-level như Bảng II | `benchmark/` (21 ca), `benchmark/run_resumable.py`: P=0,54, R=0,50 (Qwen3.8-27B/Groq, thăm dò, chạy trước merge main 26/11) | Một phần |
| IV-C | Với cặp có API: truy hồi docstring và 3 API thay thế | `apikb.lookup`, `apikb.alternatives` (thay thế soạn tay trước, sau đó lân cận từ vựng), `apikb.retrieve` | KB 186 mục, có mô tả, raises, pitfalls. Chưa nối vào `detect_mismatches`, chưa có bước LLM chọn ứng viên (S05) | `tests/test_apikb_versions.py` | Một phần |
| IV-D (tr. 7) | API verifier | `Code/apikb.py`, `apikb/python_stdlib.json`, `apikb_versions.py` | Kiểm tra tĩnh cục bộ, không dùng LLM, theo từng phiên bản đích 3.10–3.13: API/tham số bị xóa hoặc chưa có, gán đối số, quy tắc giá trị; cảnh báo deprecated, tài nguyên không đóng (dọn dẹp), kết quả bỏ qua. 186 mục khảo sát thật trên CPython 3.9–3.13. Không kiểm kiểu tham số | `tests/test_apikb.py`, `tests/test_apikb_versions.py`, `Experiments/apikb_version_diff.csv`, `Experiments/s06_results.md` | Xong (S06) |
| IV-D | Bounded model checking bằng CrossHair | `Code/verifier.py` | CrossHair 0.0.113 chạy thật trên hàm cấp module và phương thức lớp (instance, `@staticmethod`, `@classmethod`). Thuộc tính do reviewer nhập hoặc gợi ý cục bộ từ AST (`/checks/suggest_local_contract`), không phát sinh khi sinh mã. Không dùng `--analysis_kind=asserts` vì coi assert đầu hàm là tiền điều kiện (xem `docs/implement_notes.md`) | `tests/test_verifier.py` (14/14 đạt khi cài `Code/.venv`) | Xong (S07) |
| IV-D | Phản ví dụ đưa lại vòng sửa | `propose_repair_for`, `apply_repair` (API `/repair/propose`, `/repair/apply`) | Mô hình đề xuất bản sửa một hàm từ phản ví dụ hoặc finding đã xác nhận; reviewer phải `approved=true`; tạo phiên mới từ snapshot đã vá và chạy lại kiểm tra bằng CrossHair. Chỉ hàm cấp module. Chưa có nút giao diện. Chưa chạy với mô hình thật (hết credit) | `tests/test_repair_loop.py` (mô hình giả lập, CrossHair thật) | Một phần |
| Hình 3 (tr. 5) | Ví dụ copy tệp, trùng tên, prompt thiếu đặc tả | `reproduction/figure3.py`, `GET /api/sample/figure3` | Hậu tố `_1`, `_2` là giả định minh họa của dự án | `tests/test_figure3.py` | Xong |
| V-A (tr. 7) | Benchmark BigCodeBench, QuantCodeEval | Không có | Chưa tải hay chạy | Không có | Chưa |
| V-A đến V-B | Baseline Default, Code, TiCoder, ClarifyGPT, PInG; pass@1 | Không có | Chưa cài baseline nào | Không có | Chưa |
| V-C, Bảng IV–V | Người dùng mô phỏng bằng LLM, độ nhất quán với người thật | Không có | Cần API và người tham gia | Không có | Chặn |
| V-D | Chất lượng câu hỏi, số câu hỏi trên mỗi dòng, khảo sát 5 câu (Hình 5) | Chưa có cơ chế đo | Cần người tham gia | Không có | Chặn |
| V-E, Hình 6 | Token và thời gian người dùng | Chưa có | Cần ghi token và thời gian trong pipeline | Không có | Chưa |
| V-F (tr. 10) | Ablation: API knowledge base, TLR liên quan đến triển khai | `benchmark/api_run.py` (ablation KB gốc / KB không có phiên bản / KB đầy đủ) | Đo trực tiếp precision/recall của verifier với nhãn từ thực thi, không phải pass@1. Held-out: KB gốc recall 7,8%, KB mới 54,2%, precision 100%. Ablation pass@1 như bài báo cần pipeline LLM (S05) | `Experiments/s06_api_benchmark*.json`, `Experiments/s06_results.md` | Một phần |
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
| FR-02 | Tạo phiên, khai báo nguồn | `describe_source` trong `server.py`: repository, base/head commit, tiêu chí chấp nhận, nguồn prompt, phạm vi AI; `source.commit_verified` | Một phần | Chưa có đăng nhập/người tạo phiên. Commit gõ tay chỉ nhận mã băm hex và luôn `commit_verified=false`; GitHub PR cung cấp commit đã xác minh. Tiêu chí chấp nhận được nối vào yêu cầu để truy vết (không phải prompt gốc) |
| FR-03 | Nhập snapshot PR an toàn | `github_pr.py` và `snapshot.py` nhập GitHub PR chỉ đọc, tạo manifest và giữ diff/dòng thay đổi. HTTP analyze nhận ID snapshot PR do server cấp. | Đã có test HTTP và GitHub giả lập | GitHub.com, giới hạn 100 tệp thay đổi, PR mẫu offline có provenance riêng |
| FR-04 | Phân tích AST | `LiterateVisitor`, `call_edges` | Một phần | Chưa kiểm thử fixture nhiều file đầy đủ, chưa hiển thị file không phân tích được |
| FR-05 | Tài liệu literate có cấu trúc | S04 | Một phần | Chưa parse lại được tài liệu, chưa có nhãn nguồn `LLM-assisted` |
| FR-06 | Phân rã yêu cầu, trace links | `vlp.py`, heuristic cục bộ | Chặn | Chưa kiểm chứng với mô hình thật |
| FR-07 | Mismatch và câu hỏi xác thực | `detect_mismatches` | Chặn | Chưa có số liệu; chưa có trả lời `take suggestion` hay `comment` |
| FR-08 | Xác nhận và lịch sử | `save_validation`, `validation_history` | Một phần | Không có người thực hiện (chưa có đăng nhập) |
| FR-09 | API checks và thuộc tính | `apikb.py` (theo phiên bản đích, gắn URL tài liệu), hợp đồng reviewer nhập | Một phần | Chưa tự đề xuất pre/post từ tài liệu; chưa hỏi làm rõ khi có nhiều API khả dĩ |
| FR-10 | CrossHair | `verifier.py` | Một phần | Đã tách `counterexample`, `confirmed_all_paths` (dùng `--report_all`), `no_counterexample_found`, `timeout`, `unsupported`, `error`. Cô lập best-effort: `sandbox-exec` (macOS) hoặc `unshare -n` (Linux) chặn mạng, macOS còn chặn ghi ngoài thư mục tạm, Linux có RLIMIT_AS; macOS chưa giới hạn bộ nhớ. Kết quả có trường `isolation` ghi cái đã áp dụng |
| FR-11 | Kiểm thử động | Không có | Chưa | Toàn bộ |
| FR-12 | Báo cáo, xuất, xóa | Xuất JSON, xóa phiên | Một phần | Chưa có chế độ loại dữ liệu nhạy cảm, chưa có báo cáo gồm kết quả CrossHair theo mẫu |

## 4. Điểm lệch tài liệu đã phát hiện

- `requirements.md` ghi 10 kiểm thử đạt; hiện có 65 (chạy `make test`).
- `Code/USER_GUIDE.md` còn nói CrossHair không được cài và mã tải lên không bao giờ được thực thi; không còn đúng, đã sửa.
- `docs/srs.md` mục FR-10 yêu cầu 7 trạng thái. Mã đã tách `counterexample`, `confirmed_all_paths`, `no_counterexample_found`, `timeout`, `unsupported`, `error`; `not_run` nằm ở `review.crosshair`. Còn thiếu `inconclusive` riêng (hiện gộp vào `no_counterexample_found`).
- `docs/srs.md` mục 4–6 mô tả đăng nhập và cloud; hiện không có, thuộc hướng phát triển.

## 5. Việc còn mở để đóng phạm vi

1. S03, S05: đã chạy LLM thật qua Groq (nhánh `feat/s05`, xem CONTEXT.md, `docs/optional_llm_provider.md`). Còn mở: chạy lại sau merge main 26/11, corpus quá nhỏ, chưa có nhãn trace chuẩn để đo truy hồi và judge, giao diện chưa hiển thị `rejected_candidates`/`unlinked`.
2. S08: vòng sửa mã và kiểm tra lại.
3. S10: thực nghiệm baseline và ablation theo V-B, V-F.
4. Chốt với giảng viên: có cần tái tạo benchmark BigCodeBench và QuantCodeEval hay dùng corpus riêng.

## 6. Công trình liên quan mã nguồn mở

Phương pháp: tìm kiếm web nhanh (2026-11-16) theo từ khóa VLP, trace link prompt-code, human-in-the-loop code generation. Chưa mở mã nguồn từng dự án và chưa kiểm tra giấy phép; mô tả dưới đây lấy từ trang README/tài liệu công khai. Kết luận "chưa tìm thấy" không có nghĩa là không tồn tại.

- Bản triển khai mã nguồn mở của chính VLP: chưa tìm thấy. Bài báo (`Paper/Supplementary/2607.02333v1.pdf`) không nêu liên kết mã. CodeTrust là bản tái tạo độc lập từ mô tả trong bài, nên không đảm bảo khớp chi tiết với hệ thống của tác giả.
- Các bài tóm tắt VLP trên web (agentpatterns.ai, codex.danielvaughan.com, emergentmind.com) là bài diễn giải, không phải mã nguồn và không dùng làm nguồn số liệu.

| Dự án | Nội dung | Khác với CodeTrust | Vai trò đề xuất |
|---|---|---|---|
| [PInG](https://github.com/NecoraNyaru/PInG) (ICSE 2025) | Người dùng sửa comment từng dòng để dẫn dắt LLM | Không có truy vết prompt ↔ mô tả, không taxonomy, không kiểm chứng hình thức | Baseline S10 (bài báo dùng) |
| [TiCoder](https://github.com/microsoft/TiCoder/) | Người dùng duyệt test để lọc và xếp hạng mã | Phản hồi trên test, không phải mô tả hành vi | Baseline S10 |
| [ClarifyGPT](https://github.com/ClarifyGPT/ClarifyGPT) | Hỏi làm rõ yêu cầu mơ hồ trước khi sinh mã | Hỏi trước khi sinh mã, không rà soát mã có sẵn | Baseline S10 |
| [verusforge](https://github.com/ChuyueSun/verusforge) | Người dùng duyệt đặc tả, kiểm chứng bằng Verus, kiểm tra đặc tả bị lệch | Sinh mã Rust, không truy vết prompt | Tham khảo thiết kế vòng sửa S08 |
| [staleproof](https://staleproof.dev/llms-full.txt) | Đồ thị lời gọi xuyên file, tìm tài liệu bị thay đổi làm sai | Kiểm tra tài liệu lệch với mã, không phải prompt lệch với mã | Tham khảo truy vết PR nhiều file |
| [CrossHair](https://github.com/pschanely/CrossHair) (MIT) | Thực thi ký hiệu Python tìm phản ví dụ | Là công cụ CodeTrust dùng, không phải hệ thống tương đương | Thành phần S07 |

Khác biệt của CodeTrust: rà soát mã có sẵn trong PR Python nhiều file, kết hợp truy vết prompt ↔ mô tả, câu hỏi theo taxonomy và kiểm chứng sau xác nhận. Chưa tìm thấy dự án mở kết hợp cả ba.

Ghi chú từ tài liệu CrossHair: chỉ phân tích hàm có ít nhất một pre/post-condition; `--report_all` báo `Confirmed over all paths` khi đã duyệt hết đường đi. `verifier.py` chưa phân biệt trường hợp này với hết giờ, cần cân nhắc khi quyết định FR-10.

## 7. Kiểm chứng lại bằng mã (2026-11-17)

Đọc `server.py`, `vlp.py`, `apikb.py`, `verifier.py`, `benchmark/` và chạy thực tế. Các lỗi tài liệu cũ không phát hiện được, đã sửa kèm test trong `tests/test_fidelity_and_security.py`:

| Phát hiện | Bằng chứng | Sửa |
|---|---|---|
| Bản dịch literate bỏ tham số keyword của lời gọi (`os.path.join(a, 'z', sep=1)` hiện thành `os.path.join(a, 'z')`) | chạy `analyze` | `visit_Call` thêm `k=v` và `**kw` |
| Chữ ký hàm bỏ giá trị mặc định và kiểu của tham số keyword-only, kiểu của `*args/**kw`, dấu `/`, dấu `*` | chạy `analyze` | viết lại `signature` |
| Bỏ `raise ... from ...`, khối `else` của `for/while`, decorator | chạy `analyze` | thêm vào văn bản mệnh đề |
| Server nhận POST từ trang web ngoài (Content-Type `text/plain`, Origin lạ, Host lạ) và có thể dẫn tới chạy CrossHair trên mã do trang đó gửi | `curl` trả 201 | `trusted_request`: kiểm tra Host, Origin, yêu cầu `application/json`; trả 403 |
| `/api/health` luôn báo `not-configured` dù CrossHair đã cài; ghi chú `vlp.py` và `crosshair` ban đầu nói worker chưa có | đọc mã | báo trạng thái thật, sửa ghi chú |
| CrossHair `no_counterexample_found` không phân biệt "đã duyệt hết đường đi" với hết thời gian; hết `wall` bị gộp vào `unknown` | chạy `crosshair check --report_all` cho thấy `Confirmed over all paths` và `Not confirmed` | dùng `--report_all`, thêm `confirmed_all_paths`, `timeout`, `unsupported`, `error` |
| `words()` không tách snake_case/camelCase nên trace link cục bộ bỏ lỡ `order_total` ↔ "order total" | đọc mã | tách định danh |

Số liệu mới: `python3 -m benchmark.run --detector local` (baseline từ vựng, không dịch vụ ngoài) cho recall 0 ở cả 7 nhóm trên corpus 21 ca, kèm nhiều dương tính giả. Đây là số liệu của baseline, không phải của LLM; chỉ cho thấy khớp từ vựng không phát hiện được lỗi ngữ nghĩa. `grammar_coverage` gần như luôn 100% vì chỉ kiểm tra có hàm `visit_*`, không đo độ trung thực của câu; đừng trích nó làm bằng chứng chất lượng.

Chưa sửa (giữ trạng thái Chưa/Chặn): vòng sửa mã S08, chạy LLM thật, cô lập mạng/bộ nhớ cho CrossHair, hợp đồng tự sinh, `call_edges` chỉ khớp theo tên hàm (không theo import).

### Bổ sung cùng ngày
- `call_edges` giờ theo import (`resolution`: `same_file`, `import`, `name_only`); tên mơ hồ giữa nhiều file không còn bị gán bừa.
- Gợi ý hợp đồng pre/post bằng mô hình: `POST /api/reviews/<id>/checks/suggest_contract` (chỉ bản nháp, không lưu, cần đồng ý gửi dữ liệu; reviewer vẫn nhập qua `/checks/contract` và phê duyệt).
- Lỗi phát hiện thêm: khóa API trong `.env` trả HTTP 429 `credit_balance_exhausted`; mã cũ không nhận ra và báo nhầm "giới hạn tốc độ". Đã sửa để báo hết quota. Lần chạy benchmark LLM thật vẫn bị chặn vì tài khoản hết credit (kiểm tra 2026-11-17, cả `/v1/embeddings` và `/v1/responses`).
- Chưa làm: nút giao diện cho sửa mã và gợi ý hợp đồng; giới hạn bộ nhớ trên macOS; chạy LLM thật (S03, S05, S10).

### FR-02/FR-03 (2026-11-17)

- `POST /api/snapshots/zip` (`application/zip`, tối đa 2 MB) và `POST /api/snapshots/git` (`repository`, `base`, `head`, `include_context`). `analyze` nhận `snapshot_id` và từ chối nếu nội dung tệp khác snapshot.
- Zip: chỉ nhận magic `PK`, tối đa 2.000 mục, 8 MB giải nén, tỷ lệ nén 200; bỏ qua symlink, path traversal, thư mục `.git`/`__pycache__`/`.venv`/`node_modules`, tệp trùng, không phải UTF-8, không phải `.py`, vượt giới hạn. Không giải nén ra đĩa.
- Git: chỉ `rev-parse`, `diff`, `ls-tree`, `cat-file`; kho phải nằm trong `CODETRUST_REPO_ROOTS` (mặc định chỉ kho chứa CodeTrust) và là thư mục gốc; tên ref không được bắt đầu bằng `-`. Không `fetch`, không mạng, không chạy hook.
- Mệnh đề có `in_diff` khi dòng giao với vùng sửa; giao diện hiện diff, manifest và nhãn "TRONG DIFF".
- Còn thiếu: nhập PR từ GitHub/GitLab, thay đổi chưa commit, tar, xác thực người dùng, kiểm tra thủ công trên trình duyệt (chỉ có `node --check` và test HTTP).
