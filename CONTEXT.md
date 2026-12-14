# Bàn giao CodeTrust

## S05 — truy vết lưu ứng viên bị bác bỏ, unit chưa liên kết, provider chat-completions tùy chọn (nhánh `feat/s05`, 2026-11-26)

- Thiết kế add-on, không sửa `vlp.py`, `server.py`, `benchmark/run.py`: `vlp_patch.py` (vá hàm có hoàn tác), `llm_provider.py` (GreenNode/OpenRouter/Groq/DeepSeek qua `/chat/completions`), `vlp_extras.py` (add-on `judge`, `decomposition`, `dedupe`, `trace`), `benchmark/run_resumable.py`. Không gọi `install()` thì luồng chung giữ nguyên. Hướng dẫn và giới hạn: `docs/optional_llm_provider.md`.
- Add-on `trace` ghi mọi ứng viên top-3 với trạng thái `rejected` (kèm lý do) hoặc `no_judgment` vào `review.rejected_candidates`, tính unit prompt/tài liệu chưa liên kết bằng mã vào `review.unlinked` (bỏ `kind=context`, cờ `had_candidates`) và đưa cho bước mismatch.
- Phát hiện lỗi thiết kế ở judge chung: prompt hỏi mã có *triển khai đúng* yêu cầu không, nên mã sai bị loại khỏi liên kết và bước mismatch không thấy (`price * 0.15` cho "giảm 15%" không ra finding). Add-on `judge` chỉ xét tương ứng. Nên cân nhắc đưa vào `vlp.py` chung.
- `run_resumable.py`: lưu sau từng ca, dừng khi hết quota (cả provider add-on lẫn đường OpenAI gốc), `--resume` từ chối trộn cấu hình (provider, model, embedding, add-on, hash mã đường chấm điểm), ca lỗi nhà cung cấp bị loại khỏi điểm thay vì tính là "không phát hiện".
- S03 bằng LLM: `reports/s03_groq_qwen3.8-27b_addons.json` (Qwen3.8-27B/Groq, 4 add-on, embedding lexical, 21/21 ca, 18/11/2026): tp=7 fp=6 fn=7, P=0,54, R=0,50. Chạy trên mã trước khi merge main ngày 26/11; sau merge `server.py` (dựng statement) đã đổi nên cần chạy lại để xác nhận. Mỗi nhóm chỉ 1–2 ca dương và prompt đã chỉnh trên chính corpus, nên số liệu chỉ mang tính thăm dò.
- Kiểm thử: 44 test của phần này (`test_llm_provider_optional.py`, `test_vlp_extras.py`, `test_run_resumable.py`, `test_vlp_retrieval_judge.py` cho `retrieve_candidates`/`judge_links` chung). `make test` sau merge main: 160 test đạt, 18 skip (Python 3.14, Git 2.25).
- Chưa làm: nhãn trace chuẩn để đo precision/recall của truy hồi và judge; embedding thần kinh thay lexical; hiển thị `rejected_candidates`/`unlinked` trên giao diện; chạy lại S03 sau merge và với model thứ hai.

## S06 — API knowledge base và verifier theo phiên bản (nhánh `feat/s06`, 2026-11-21)

- KB `codetrust/apikb/python_stdlib.json` tăng từ 10 lên 186 mục. Mỗi mục có tham số theo từng phiên bản, dữ kiện added/deprecated/removed, raises, pitfalls, alternatives. `apikb_versions.py` khảo sát từng mục trên CPython 3.9–3.13 (`-I -S`), đã bác bỏ và sửa 6 dữ kiện soạn tay; hiện 186/186 khớp. Chạy lại sau mỗi lần sửa KB.
- `apikb.verify_file` kiểm tra từng phiên bản đích (mặc định 3.10–3.13, đổi bằng `target_pythons` trong payload hoặc `CODETRUST_TARGET_PYTHONS`): vi phạm (API/tham số không có, gán đối số, quy tắc giá trị) tách khỏi cảnh báo (deprecated, tài nguyên, kết quả bỏ qua). `api_checks` có `warnings`, `kb_misses`, `coverage`, `pythons`. `lookup()`/`alternatives()` là giao diện cho S05.
- Đánh giá `reports/s06_results.md`: held-out precision 100%, recall 54,2% tổng (73,3% trên API trong KB), 0 báo nhầm trên mã đúng; nhóm thay đổi phiên bản 19/19 lỗi, 4/4 cảnh báo (bỏ thông tin phiên bản: 9/19, 1/4); độ phủ mã nguồn CodeTrust 93,9%. `make test` 116 ca đạt trên Python 3.10/3.11/3.12/3.13 (17–19 skipped như trước).
- Chưa làm: chọn ứng viên bằng LLM, nối với `detect_mismatches`, kiểu tham số (typeshed), numpy/pandas, ablation pass@1.

- Hai gợi ý trên form dùng câu chữ chung cho dịch vụ mô hình. Tên mô hình và đích xử lý hiển thị riêng.

- [codetrust.md](codetrust.md) trình bày đóng góp, bằng chứng và hướng cải tiến so với VLP gốc.

- Trang chính dùng tiêu đề «Rà soát pull request» và «Tạo phiên rà soát». Kiểm tra qua HTTP và `make test` 95/95.

- Trang chính bỏ hai nút mẫu. README và guide Python có link mẫu trực tiếp. Tải PR hiển thị vòng xoay và khóa nút trong thời gian chờ. Chrome kiểm tra trạng thái thành công/lỗi và kết quả cũ khi đổi PR. `make test` đạt 95/95.

- Rút gọn nội dung kiểm chứng, kiểm tra API và trạng thái phân tích trên giao diện. Chrome đã xác nhận ba trạng thái kiểm tra API. `make test` đạt 95/95.

- Guide demo Python và TypeScript có bước trình diễn đề xuất sửa, kiểm chứng và câu trả lời về phạm vi. Python dùng mẫu clamp để tái hiện phản ví dụ, TypeScript dùng test tổng bằng 0.

- Form đánh dấu trường bắt buộc bằng `*`, chặn tải nếu thiếu PR/kho và chặn phân tích nếu chưa chọn tệp. Nút tải có màu tím. Mẫu Hình 3 vẫn có qua API tái tạo.

- Form PR rút gọn. Kho GitHub hiện khi nhập số, phạm vi hiện sau khi tải, tiêu chí và mô hình nằm trong Tùy chọn. Chrome xác minh hai PR demo thật và chế độ cục bộ mặc định. `make test` đạt 95/95.

- Rà soát codebase: bỏ hàm và CSS không dùng, dùng chung chuẩn hóa đường dẫn và tô màu diff, siết route phiên và đóng phản hồi HTTP lỗi của model. `make test` 95/95 và Chrome chạy trọn vòng sửa với model giả, CrossHair thật.

- Rà soát PR demo thật: CodeTrust nạp token từ `.env` lúc khởi động và phân tích cục bộ hai PR #1, cho 41 mệnh đề Python và 34 mệnh đề TypeScript. Bộ đọc diff nhận đúng dòng thêm bắt đầu bằng `++`. `make test` đạt 94/94.

- Dọn mã đầu vào cũ sau khi chuyển sang PR. Bỏ bộ nhập ZIP/Git cục bộ chỉ còn test nội bộ và hợp nhất hướng dẫn TypeScript vào Markdown. `make test` đạt 93/93 và cả ba PR mẫu phân tích được qua HTTP cục bộ.

## Repo demo GitHub — 2026-11-18

- Hai hướng dẫn điền form và ô copy sẵn nằm ở `demo_python.md` và `demo_typescript.md`.

- Demo nhiều tệp đã tách sang `chi07/codetrust-python-demo` và `chi07/codetrust-typescript-demo`. Mỗi repo private có nhánh nền `main` và nhánh `codex/positive-total-validation`, đã đẩy qua SSH. Cả hai ví dụ cố ý lọt ca tổng bằng 0.
- Đã xác minh diff remote gồm ba tệp mỗi repo và phân tích cục bộ sinh 41 mệnh đề Python, 34 mệnh đề TypeScript. Test demo dương/âm đạt và tái hiện lỗi bằng 0. `make test` đạt 99/99.
- GitHub API xác nhận token hiện tại đọc được hai repo nhưng từ chối thao tác tạo pull request. Link mở PR điền sẵn base/head nằm ở README. Kiểm thử import qua API PR chạy sau khi có số PR. Phần di chuyển và tài liệu ở working tree nhánh thử nghiệm.

## Rà soát cấp pull request — 2026-11-18

- Nhánh kiểm tra `codex/pr-only-review` tách từ `main`. Giao diện tải một PR GitHub theo URL hoặc số kèm kho, hiển thị manifest và cho chọn phạm vi AI trước khi phân tích. Ba PR mô phỏng tiếp tục chạy offline.
- HTTP analyze chỉ dùng snapshot PR do server cấp. GitHub đọc base/head và tệp thay đổi, còn snapshot sửa giữ liên kết tới phiên cha. Test HTTP dùng GitHub giả lập và xác nhận API từ chối đầu vào file/ZIP/Git cục bộ. `make test` đạt 99/99, kiểm tra cú pháp JS đạt. Chrome kiểm tra tải PR giả lập, đổi số PR và phân tích mẫu Hình 3. Tích hợp với PR GitHub thật còn chờ lượt xác minh của người dùng.
- Chạy `make run` rồi chọn **Tải pull request** hoặc **Tải PR mẫu**. Các thay đổi đang ở working tree trên nhánh thử nghiệm.

- Merge `main` (`cf59ba3`) vào `s08`: gộp thông tin S08 với nhập PR GitHub và parser TypeScript, bảo toàn nội dung cả hai phía. `make test`: 98 ca, 95 đạt, 3 skipped (2 TypeAlias/Python 3.12, 1 isolation OS); npm ci cài TypeScript 5.9.3 theo lockfile, JS/parser syntax đạt. Browser S08 với model giả và CrossHair thật đạt toàn luồng ở 1440/768/390. Guard sửa/CrossHair chỉ cho Python; context TypeScript vẫn giữ trong snapshot con. Lịch sử PR đồng bộ khi chuyển phiên, refresh PR không nhầm bản vá bộ nhớ với commit gốc. Kết quả này là mốc hiện hành; số kiểm thử bên dưới thuộc lịch sử trước merge.

- Đóng gói nhánh `s08` theo yêu cầu commit/push của người dùng: kiểm tra lại `make test` đạt 88/91 ca, 3 skipped; cú pháp JS và git diff --check đạt. Các artifact báo cáo sinh tự động hiện không có trong workspace; các đường dẫn reports S08 bên dưới ghi nhận lượt kiểm chứng trước, tái tạo bằng test/browser commands trong README. Không khôi phục artifact đã được bỏ khỏi workspace.

- Chỉnh checkbox phê duyệt theo ảnh người dùng (2026-11-18): nhãn flex, checkbox 16×16 px, cách chữ 8 px, không còn chịu width:100% của input chung. Chrome xác nhận ở 1440/768/390, nhấn nhãn/Space đều hoạt động; node --check đạt, make test 91 ca (88 đạt, 3 skipped).

## Triển khai S08 — 2026-11-18

- Đã triển khai `repair.py` và API/UI cho edited statement, confirmed finding, counterexample → candidate/diff → apply/reject → phiên con → xác nhận và phê duyệt lại → CrossHair. Giữ signature/decorator, chặn stale/duplicate, retry apply trả cùng con; bảo toàn criteria/nguồn/manifest, phân biệt commit gốc với mã đã vá. Mặc định 3 vòng (`CODETRUST_MAX_REPAIR_ROUNDS`). Apply không chạy mã hay mô hình.
- Mục tiêu kiểm chứng được giữ qua các vòng, map assertion bằng AST và ngữ cảnh thực thi. Xóa/đổi/assert bị bỏ qua bởi nhánh/return mới cần formalize lại; contract thay thế được đánh dấu reformulated. UI có bản nháp contract, mở sẵn mô tả thay đổi, điều hướng cha–con, mẫu clamp và xuất JSON đầy đủ.
- Nghiệm thu: `make test` dùng root `.venv` tự động: **91 ca, 88 đạt, 3 skipped** (2 TypeAlias cần Python 3.12, 1 OS isolation không có). CrossHair 0.0.113 đã cài vào root `.venv`; test cú pháp JS đạt. Log `reports/s08-tests.txt`; test fixture Git đã tương thích Git 2.25.1.
- Playwright + Chrome chạy toàn bộ UI/HTTP/CrossHair thật, không có page errors hoặc overflow ở 1440/768/390. Trước sửa: `clamp(1, 0)` là counterexample; sau xác nhận lại cùng contract: confirmed_all_paths trong bound. Evidence `reports/s08_browser_evidence.json`, ảnh `reports/s08-ui/`. Bộ sinh patch trong lượt này là mô hình giả xác định ở test-only `browser_server.py`, không đánh giá chất lượng LLM thật.
- Còn kiểm chứng: đề xuất với endpoint LLM thật được phép. S08.6 chưa đóng hoàn toàn theo kế hoạch. Isolation công cụ trên máy này không chặn network/filesystem; chỉ chạy fixture tin cậy. Các cảnh báo thẩm mỹ/contrast có sẵn ngoài khu vực mới chưa xử lý trong S08.
- Chạy `make run` (cổng 8000) hoặc `CODETRUST_PORT=8011 make run`; chọn **Tải mẫu vòng sửa**. Phiên lưu trong RAM. Có README/API/test instructions mới. Bước tiếp: chạy một lượt LLM thật được phép với cùng kịch bản rồi cập nhật trạng thái nghiệm thu S08, tiếp tục các mục nghiên cứu khác của nhóm.
- Nhánh bàn giao là `s08`, commit và push được người dùng yêu cầu; bảo toàn các sửa tài liệu đang có. Chi tiết triển khai và lệnh tái lập ở đầu `docs/implement_notes.md`.

## Phần việc S08 của thành viên — kế hoạch ngày 2026-11-18

- Người dùng chốt tên đề tài: “Xây dựng phần mềm CodeTrust hỗ trợ LTV rà soát mã do AI tạo ra tại BKplusSoft dựa trên VLP”; giao lập kế hoạch bổ sung đề xuất sửa/diff/snapshot mới/xác nhận lại/kiểm tra lại, chưa yêu cầu triển khai ở lượt này.
- Đã đọc PDF tại `/home/hoangbui/Downloads/2607.02333v1.pdf`; SHA-256 trùng bản `papers/2607.02333v1.pdf`. Căn cứ chính §IV-A tr. 4, Hình 3 tr. 5, §IV-D tr. 7. Kế hoạch chi tiết S08.1–S08.6, API/data/state, test và tiêu chí nghiệm thu nằm ở đầu `plan.md`.
- Phần có sẵn: API propose/apply, reservation chống áp dụng trùng, review con, test mô hình giả; còn thiếu diff/UI, phản hồi edited statement, đủ metadata, revalidation trước recheck và bảo toàn mục tiêu kiểm chứng. Test `test_repair_loop.py`: 9 ca, 7 đạt, 2 skipped do thiếu CrossHair; không chạy LLM thật.
- Quyết định đề xuất cho triển khai: sửa một hàm đồng bộ cấp module; apply chỉ tạo snapshot + tài liệu mới, không chạy mã; mọi xác nhận con pending, contract cũ là bản nháp, duyệt lại rồi `/checks/run`; mặc định giới hạn 3 vòng là giả định của nhóm. Không mở rộng cloud/React/benchmark trong phần việc này.
- Bước đầu khi bắt đầu triển khai: S08.1 chuẩn hóa payload phản hồi và fingerprints; tiếp đến helper candidate/diff, lifecycle snapshot, recheck, rồi UI và nghiệm thu. Bảo toàn các thay đổi chưa commit từ lần rà soát trước. Lượt này chỉ sửa tài liệu kế hoạch/bàn giao/ghi chú/ma trận; chưa sửa ứng dụng.

## Rà soát hiện tại — 2026-11-18

- Theo yêu cầu phân tích dự án: đã đọc README, requirements, kế hoạch/SRS, mã, bài VLP và hướng dẫn tiểu luận; không sửa mã ứng dụng. Các số kiểm thử trong phần bàn giao cũ bên dưới là kết quả lịch sử.
- Môi trường rà soát: Python 3.10.18, Git 2.25.1, chưa cài CrossHair. `make test PYTHON="$PWD/.venv/bin/python"`: 75 test, 56 đạt, 6 lỗi, 13 skipped. Hai lỗi dùng cú pháp `type` của Python 3.12; bốn lỗi fixture dùng `git init -b`. Test HTTP chạy được khi có quyền socket loopback; `node --check codetrust/static/app.js` đạt.
- `make run` gặp cổng 8000 đã được dùng; chạy riêng bản kiểm tra tại 8011, health và luồng HTTP Hình 3 → analyze thành công (local_heuristic, 6 mệnh đề, 3 liên kết, 2 câu hỏi). Đã dừng bản kiểm tra; chưa kiểm tra hiển thị bằng trình duyệt.
- Đã tái hiện: `apply_repair` mất acceptance_criteria/repository/base/head; hash phiên không phân biệt tiêu chí chấp nhận khác nhau; benchmark phân bổ FP vào nhóm oracle thay vì nhóm dự đoán. Cần sửa trước khi dùng kết quả để nghiệm thu S08/S10. Bằng chứng và cách tái hiện tại đầu `docs/implement_notes.md`.
- Baseline local mới: `reports/benchmark_local_2026-11-18.json`, 21 ca, 0 lỗi thực thi, recall 0 cả 7 nhóm. Không gọi mô hình hoặc dịch vụ ngoài trong lần rà soát này.
- Bước tiếp: xử lý tương thích môi trường → bảo toàn dữ liệu qua vòng sửa và định danh yêu cầu → sửa scorer → chạy lại detector với provenance, rồi nghiệm thu UI và thực nghiệm. Phạm vi doanh nghiệp/cloud vẫn chưa nghiệm thu.
- Thay đổi chưa commit của lần rà soát: tài liệu bàn giao/kế hoạch/ghi chú/ma trận và artifact baseline; không commit/push. IDE đã tạo `.venv` để kiểm thử; đã bỏ `pyproject.toml` phụ sinh vì dự án không yêu cầu thay đổi đóng gói.

## Bàn giao trước lần rà soát

## Tích hợp từ main

Mở rộng TypeScript (.ts) theo hướng chuyển đổi dựa trên AST ở §IV-B. Tái dùng snapshot, truy vết và xác nhận. CrossHair, phân giải lời gọi liên tệp và kiểm tra API của Python chưa được mở rộng sang TypeScript. Kiểm chứng: 80 test đạt, gồm hai test TypeScript.

Mốc FR-02/FR-03 (2026-11-18): nhập PR GitHub chỉ đọc theo URL hoặc số PR, ghi base/head và chạy phân tích cục bộ. Đây là phần tích hợp đầu vào cho luồng §IV-A, Hình 3 của bài báo. Giả định GitHub.com, chỉ tệp Python thay đổi. Ba test giả lập GitHub và toàn bộ 78 test đạt.

Mốc 2026-11-18 (S08/S09, bài báo §IV-A và §IV-D): chặn áp dụng trùng bản sửa, đặt lại kết quả CrossHair khi xác nhận hoặc hợp đồng đổi, tổng hợp kết quả theo tập kiểm tra hiện hành. Kiểm thử cục bộ: 75/75 đạt, cú pháp JavaScript đạt.

Mục tiêu là tái tạo VLP, áp dụng cho rà soát Python và đánh giá cải tiến. Nguồn chuẩn gồm requirements.md và papers/2607.02333v1.pdf. Theo dõi tiêu chí tại plan.md và đặc tả tại docs/srs.md.

- S01–S02 đã có bằng chứng. Mẫu Hình 3 qua GET /api/sample/figure3 tải riêng hàm lỗi, mô hình tệp trong bộ nhớ. Oracle và bản sửa ở reproduction/figure3.py và tests/test_figure3.py. Hậu tố tăng dần là giả định minh họa.
- S03 một phần: codetrust/benchmark/ (cases.py = dữ liệu cho detector, oracle.py = nhãn, run.py = chấm điểm). Chạy python3 -m benchmark.run --detector null|llm [--allow-external-ai] từ codetrust; chỉ có kết quả detector null (mọi recall 0, kiểm tra harness), chưa có kết quả LLM. Ghi chú cũ: bước tiếp theo S03. Bổ sung corpus có ca dương và âm, có oracle độc lập cho từng nhóm Bảng II, sau đó đo kết quả detector. Bộ lọc đã loại finding thiếu cả hai ID bằng chứng hoặc có nhãn ngoài taxonomy.
- S07 một phần: verifier.py chạy CrossHair thật (cài trong codetrust/.venv: python3 -m venv .venv && .venv/bin/pip install crosshair-tool==0.0.113; test CrossHair tự bỏ qua nếu thiếu). Lưu ý: analysis_kind=asserts của CrossHair coi assert đầu hàm là tiền điều kiện nên không dùng; dùng harness PEP316. no_counterexample_found không phải chứng minh. Hợp đồng pre/post do reviewer nhập qua POST /api/reviews/<id>/checks/contract (gắn với mệnh đề đã xác nhận, merge vào /checks/propose, chạy qua /checks/run). Kết quả test gần nhất 45 đạt.
- S06 một phần: apikb.py và apikb/python_stdlib.json; analyze() luôn chạy cục bộ và trả review.api_checks (violations, checked_calls, unresolved). Chỉ kiểm tra lời gọi phân giải được tới KB; lời gọi phương thức chỉ nhận ứng viên top-3, chưa chọn.
- S04–S06, S08–S11 còn mở. Chưa có nghiệm thu grammar, API verifier, CrossHair, vòng sửa hay đánh giá benchmark. Giao diện nút tải mẫu đã qua kiểm tra cú pháp và chưa chạy trên trình duyệt. Chạy mô hình thực cần quyền gửi dữ liệu và API khả dụng. Nghiên cứu người dùng cần người tham gia.
- Từ codetrust chạy python3 server.py và mở http://127.0.0.1:8000. Chạy python3 -m unittest discover -s tests. Kết quả gần nhất 21 đạt. Chạy riêng ca tái tạo bằng python3 -m unittest discover -s tests -p test_figure3.py. Chưa có lệnh benchmark đầy đủ.
- Repo nhóm chứa mã ứng dụng trong codetrust/ và mã minh họa trong demo-repo/. Xem git status --short. Tài liệu bàn giao nằm ở thư mục cha.

- S04 một phần: LiterateVisitor mở rộng (xem plan.md), item có parent_id, review.grammar_coverage. Thử gọi OpenAI lần nữa vẫn HTTP 429 sau retry (không có số liệu LLM); S03/S05 chờ API khả dụng.
- S09 một phần: UI Bước 4 có checkbox phê duyệt, nút Chạy kiểm tra, form hợp đồng, khối api_checks/grammar_coverage. Đã kiểm tra bằng node --check và luồng HTTP analyze, validation, propose, run (ra counterexample thật); chưa có người hoặc trình duyệt tự động xác nhận hiển thị.
- S11 một phần: docs/traceability.md là nguồn trạng thái chi tiết; cập nhật nó sau mỗi mốc. requirements.md vẫn ghi 10 kiểm thử (đã cũ, hiện 37).

- Kiểm chứng lại 2026-11-17: xem docs/traceability.md mục 7. Đã sửa bản dịch literate bỏ keyword/default/raise-from/loop-else/decorator, chặn POST từ trang ngoài (Host/Origin/Content-Type), thêm trạng thái CrossHair `confirmed_all_paths|timeout|unsupported|error`, thêm `--detector local` cho benchmark (recall 0, baseline từ vựng).
- Bổ sung 2026-11-17: vòng sửa S08 (API, chưa có UI, test bằng mô hình giả), gợi ý hợp đồng bằng LLM, call_edges theo import, cô lập CrossHair (sandbox-exec/unshare). Khóa API trong .env hết credit (HTTP 429 credit_balance_exhausted) nên S03/S05/S10 vẫn chặn; 52 test đạt.
- FR-02/FR-03 (2026-11-17): codetrust/snapshot.py (manifest, zip, git chỉ đọc, diff), metadata nguồn và tiêu chí chấp nhận trong analyze, UI nhập git/zip. Đặt CODETRUST_REPO_ROOTS (phân tách bằng dấu :) để cho phép kho ngoài thư mục dự án. 65 test đạt.
- S07 (2026-11-17, nhánh feat/s07): Sửa verifier.py tương thích Windows (resource tùy chọn, .venv/Scripts/crosshair.exe); cài crosshair-tool==0.0.113 vào codetrust/.venv; bổ sung suggest_local_contract (POST /api/reviews/<id>/checks/suggest_local_contract + nút "Gợi ý hợp đồng (cục bộ)" ở Bước 4); hỗ trợ kiểm tra phương thức trong class cấp module (instance, @staticmethod, @classmethod). Chạy toàn bộ 73 test trên Windows: 68 đạt (14/14 test_verifier.py chạy CrossHair thật), 1 skipped (IsolationTests không có sandbox-exec/unshare trên Windows), 4 error ở test_snapshot.GitTests do os.symlink cần quyền Admin/Developer Mode (WinError 1314).


## Báo cáo tiểu luận ngày 2026-11-19

Báo cáo nhóm trên Google Docs đã lưu. Báo cáo mô tả CodeTrust trong kịch bản giả định đã phát hành nội bộ tại BKplusSoft và tách các mốc mô phỏng khỏi bằng chứng chạy cục bộ. Mốc nguồn đối chiếu trước chỉnh tài liệu là c0e4229.

- Bản mở rộng đã lưu trên Drive. Bộ đếm Google Docs xác nhận 41 trang. Bổ sung kiến trúc, vận hành BKplusSoft theo kịch bản, ca Python/TypeScript và giao thức đối chứng. Số liệu mô phỏng vẫn ghi nhãn.

- Đã chỉnh định dạng báo cáo trên Google Docs theo mục III.1.2 của hướng dẫn: thân bài chữ thường, đề mục phân cấp, giảm ngắt trang và khoảng trắng. Kiểm tra trực tiếp khổ A4 với lề 3,5/3/2,5/2,5 cm. Bộ đếm xác nhận 38 trang và 8.980 từ, trạng thái đã lưu vào Drive.

- Thu gọn các đề mục báo cáo theo yêu cầu: tiêu đề chương 16 pt, đề mục 14 pt, viết hoa theo câu. Google Docs xác nhận đã lưu 37 trang và 8.980 từ.

- Đã lưu năm hình minh họa trong báo cáo Google Docs và thêm danh mục hình. Sơ đồ VLP dựa trên §IV, biểu đồ tham chiếu Hình 4 của bài báo, ca Python dựa trên nhật ký CrossHair cục bộ. Biểu đồ ghi rõ các mốc CodeTrust là mô phỏng.


## Đối chiếu CodeTrust ngày 2026-11-25

Đã lưu mục 4.6.1–4.6.2 của báo cáo và slide đối chiếu trước kết luận trên Drive. So sánh Default Code, ClarifyGPT, TiCoder, PInG, VLP và CodeTrust trên một ví dụ điều kiện biên. Căn cứ VLP §IV, §V-A–V-B, Bảng IV và Hình 4. Trình bày riêng giao thức pass@1 và phép đo rà soát PR, giữ nhãn mô phỏng cho chênh lệch CodeTrust.

- Đã chỉnh cách giới thiệu CodeTrust và quy trình áp dụng tại BKplusSoft trong báo cáo. Yêu cầu vận hành được mô tả theo phạm vi áp dụng, các mốc Pass@1 vẫn có nhãn mô phỏng. Google Docs xác nhận đã lưu.

## Sửa theo đánh giá TT6 ngày 07/12/2026

- Nguồn trực tiếp là phiếu đánh giá trong `docs/DanhGia_Nhom3_TT6_CodeTrust.docx` và bản VLP §IV-B–D, Bảng II, §V-A/Hình 4. Repo hiện chưa có PDF hướng dẫn tiểu luận. Chỉ đối chiếu các tiêu chí hướng TT được ghi trong plan và phiếu đánh giá.
- Slide repo gỡ kết quả Pass@1 mô phỏng và chuyển sang bằng chứng RQ. Bản thảo `paper/main.pdf`, đóng góp, từ khóa và mẫu chấm BKplusSoft đã có. Nội dung lưu Google Docs trong nhật ký lịch sử cần chỉnh riêng.
- `reports/pr100/` chứa bundle, manifest, oracle và đầu ra. Thực nghiệm của nhóm chạy trên 100 ca PR do nhóm xây dựng, mỗi ca có cặp base/head trong Git, gồm 70 ca dương và 30 đối chứng. RQ1 đạt P 36,4%, R 50,0%. Proxy RQ2 có 0 TP, 20 FP và 70 FN. CrossHair trả 10 phản ví dụ và 10 `confirmed_all_paths` trên 20 ca ngưỡng đã hình thức hóa thủ công.
- Chưa mở PR trên GitHub. `gh auth status` báo token không hợp lệ. Chưa có phiên review BKplusSoft hay phép so A/B/C trên 100 PR. Dùng mẫu chấm sau khi có dữ liệu được cấp quyền.
- `make test` chạy 160 lượt, 1 skip. `make run` trả HTTP cho trang chính và PR mẫu trên localhost. `node --check` đạt. Hai lệnh cần bind localhost hoặc sandbox con đã được chạy với quyền môi trường tương ứng.

## Hoàn thiện hồ sơ thực nghiệm ngày 08/12/2026

- Phạm vi lần này là báo cáo và bằng chứng đánh giá, bỏ qua slide. Bản cập nhật là nguồn LaTeX và PDF báo cáo.
- Giao thức pilot người và biểu mẫu khảo sát ở `docs/bkplussoft_human_protocol.md`. Còn chờ hướng dẫn học phần, xác nhận doanh nghiệp, lịch reviewer và dữ liệu thật. Chưa mở phiên reviewer người.
- Báo cáo có phần trả lời RQ1–RQ3, giả thuyết triển khai, giới hạn bằng chứng và mẫu số API 772/822 khớp JSON hiện lưu.

## Nghiệm thu lại bốn tiêu chí ngày 08/12/2026

- `docs/assessment_evidence.md` lưu hiện trạng quan sát từ metadata, tiêu chí bác bỏ và kết quả tái chạy. Khảo sát phỏng vấn và baseline dài hạn vẫn chờ xác nhận.
- Lượt cục bộ với quyền loopback và cơ chế cô lập đạt 159/160, 1 skip. Trang chính và API mẫu trả HTTP 200. PR100, API held-out và CrossHair khớp số đếm gốc. Quét độ phủ API cho mã hiện hành là 920/979, tách khỏi mẫu số lịch sử 772/822.

## Bản nộp theo phản hồi BKplusSoft

Báo cáo LaTeX và hai PDF ở `output/` đã đồng bộ với gói `bkpussoft-pilot-reports/`. Phân biệt phân tích cục bộ 32/32, sàng lọc 3/32 đủ bằng chứng, replay oracle 25/29 ca chuyển tiếp và trạng thái GitHub 32 mở, 0 review, 0 merge ở snapshot bàn giao (đợt nộp review 10/12/2026 thêm 33 review COMMENT, chưa có merge). Trung vị 50,816 ms là phép xác minh vị trí trong replay. Giao thức đo thời gian từ yêu cầu đến quyết định nằm trong `docs/analysis_plan.md`. Bản DOCX/PPTX cũ chưa đồng bộ và không dùng làm bản nộp. Xem `docs/implement_notes.md` để đối chiếu build và kiểm thử.

Đợt 10/12/2026: sàng lọc độc lập lần hai trên mẫu 30 tiêu đề (đồng thuận 19/30, phân xử +8 → tổng 36 công trình); nộp 33 review COMMENT lên 32 PR của hai kho pilot qua API (script `submit_reviews.py`, kết quả `review-submit.json`); chạy panel agent 48 phiên (4 persona) trên 12 PR trong `reports/agent_panel/` — tái hiện điểm mù superuser 0/8 phát hiện mỗi chế độ. Đã xóa tham chiếu `docs/course/` và `HuongDanTieuLuan` theo yêu cầu. Còn chờ dữ liệu AS-IS và đợt đối chứng reviewer người từ BKplusSoft.

Bổ sung cuối 10/12 (sau phản biện 8,5/6,5/8,0/8,0/6,5): `operation-evidence/decision-log.csv` (chuỗi quyết định theo SHA và review_id cho 32 PR); `reports/acceptance/` (log nghiệm thu đầu-cuối qua API — mẫu clamp.py cho phản ví dụ, PR #11 cho lỗi môi trường); `run_panel.py --rescore` thêm phân tích per_pr và pair_agreement và sensitivity leave-one-out (số liệu hiện hành ở mục 14/12).

Sau phản biện lần 3 (7,6): `decision-log.csv` dựng lại từ GitHub trực tiếp với `submitted_at` gốc (33 review trên đủ 32 PR); `run_acceptance.py` thêm vòng sửa đầy đủ (đề xuất → áp dụng → phiên con → kiểm tra lại, LLM cục bộ) và kịch bản TypeScript; `docs/lit_search/` thêm `screening_reconciliation.csv` + `source_decision_matrix.md`; `output/README.md` khai báo bộ nộp chính thức; sửa tên S09 trong plan.md.

## Củng cố tiêu chí 1–4

Bản PDF cập nhật có hai ma trận bằng chứng và thêm đối chiếu theo cặp A/B/C* tại BKplusSoft. Script `reports/verify_submission_evidence.py` chạy cục bộ trên JSON/CSV lưu. Không có phản hồi khảo sát hay biên bản AS-IS trong `docs/asis_data/`. Xem kế hoạch phân tích để áp dụng giao thức cho đợt độc lập.

## Hiệu chỉnh nguồn và kiểm tra theo cặp sau phản biện

- Hình 5 của VLP ghi Low effort 2,4 cho VLP và 1,7 cho PInG. Đã sửa báo cáo và slide, đồng thời làm rõ vòng sửa, mẫu số API và lớp dương của bảng đối chứng.
- `reports/verify_submission_evidence.py` đối chiếu vị trí theo cặp và theo ngôn ngữ. B giữ 15 ca khớp của A và có thêm P09, T09, cùng một tiêu chí được triển khai trên hai ngôn ngữ. Mười bối cảnh PR100 cho cùng số đếm trace.
- Hồ sơ còn chờ xác nhận AS-IS và dữ liệu đợt đối chứng độc lập từ BKplusSoft.

## Chuẩn bị đợt đối chứng reviewer người

Có công cụ phân công từ CSV metadata và bảng điều kiện chấm lại cho cả năm tiêu chí trong `docs/submission_acceptance.md`. Cần xác nhận của BKplusSoft để đi từ hồ sơ khả thi sang thu dữ liệu người.

## Khảo sát hiện trạng BKplusSoft đã hoàn tất và đối soát

- Đã tiếp nhận và xử lý đầy đủ hai tài liệu chính thức từ BKplusSoft: `output/02_Mau_quy_trinh_hien_tai_da_dien.docx` (quy trình 6 bước B01--B06 trên REPO-CORE-01 do Tech lead R01 ký xác nhận 26/11/2026, EV-01--EV-07) và `output/Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx` (10 phiếu khảo sát R01--R10, 7 mục phỏng vấn I01--I07, 28/27 PR baseline GitLab nội bộ).
- Đã xuất thành `docs/asis_data/survey.csv`, `interviews.csv`, `process_steps.csv` và tạo `docs/evidence_catalog.md`.
- `docs/asis_ingest.py` cập nhật bảng hiện trạng chi tiết `output/latex/asis_results.tex`, phân định rõ 3 tầng dữ liệu: (1) Khảo sát tự báo cáo; (2) Baseline quy trình thường kỳ GitLab nội bộ; (3) Pilot kỹ thuật GitHub.
- Đối soát toàn bộ các câu hỏi tính toán: S04 (22 phút), S05 (6/10 ở mức 26--50%, 2/10 ở 51--75%, 1/10 >75%, 1/10 không rõ), S06 (9/10 chứa Ticket Jira), S07 (trung vị 2), S08 (trung vị 2), S09 (trung vị 4 lần/4 tuần), S10 (3 ca lỗi lọt sau merge), S11 (4 cấm, 3 có điều kiện, 3 không rõ -> 7/10 bị ràng buộc cấm/hạn chế AI ngoài), S12 (5 phút sẵn sàng thêm), 4,2h review đầu và 18,5h approve trên GitLab.
- Sửa triệt để các điểm phản biện 7,4 và 8,0: bảng kiểm tuyên bố cuối báo cáo (VLP ít tốn công hơn PInG: 2,4 vs 1,7; không dùng 4,2); Slide 11 vẽ riêng 2 sơ đồ (AS-IS 6 bước thuần túy B01--B06 và TO-BE chèn CodeTrust); Slide 12 bổ sung CrossHair BKplusSoft vào RQ3; Slide 3 định nghĩa cột kiểm chứng; Slide 6 chú thích ảnh Hình 4; Slide 20 phân biệt HTTP API với trạng thái verifier; chuẩn hóa ngày nộp 08/12/2026 trên mọi văn bản và README bàn giao; phân biệt trạng thái `no_counterexample` của P04/P08 với `confirmed_all_paths`; kết luận đóng gọn cho từng RQ kèm mẫu số và điều kiện áp dụng; phân tích độ nhạy leave-one-out theo họ lỗi (loại `rbac_superuser` thì fp=0).
- Cập nhật ma trận nguồn-quyết định TC1 (cột Đã đo / Dự kiến, hạn chế chuyển giao theo HyTri), phân loại 7 trạng thái verifier TC3, độ nhạy leave-one-out theo họ lỗi TC4, và đồng bộ toàn bộ báo cáo (35 trang) và slide (22 trang). Đã nghiệm thu sạch sẽ.


## Đối soát bốn tiêu chí ngày 14/12/2026

Mốc này cập nhật các ghi chú cũ về AS-IS. Có 10 phiếu, PV-01 và xác nhận quy trình R01. S10 có 4 phiếu Có, gồm 3 kỹ thuật và 1 nghiệp vụ. Chạy `python3 reports/audit_tt6.py` để đối chiếu. Hai nhánh agent cùng đúng 9/20 lượt có nhãn. Cần log GitLab đầy đủ và pilot người để đánh giá tác động.

## Đối chứng hợp đồng và nghiệm thu Chrome ngày 14/12/2026

Bản nộp 36 trang, 22 slide. Đính chính kết luận clamp cũ. Phản ví dụ sau sửa chỉ xuất hiện khi bỏ giả định hi >= 0. Xem reports/acceptance/clamp-contracts.json và browser/evidence.json.

## Dọn kho ngày 14/12/2026

Bản nộp duy nhất ở output/report.pdf và output/slides.pdf. Giữ nguồn trong output/latex và xem output/README.md để biên dịch lại.

## Bàn giao bộ chấm ngày 14/12/2026

Bản chính thức ở output/report.pdf (mục 5.1) và output/slides.pdf (slide 21). Giao thức tại docs/bkplussoft_human_protocol.md và mẫu trống tại docs/pilot_templates/. Lệnh chấm nhận lịch, phiên, oracle riêng và danh sách tiêu chí. Không đưa dữ liệu thật vào Git. 48 phiên trong báo cáo hiện là agent. Chưa thu dữ liệu người, chưa nhận đủ log GitLab hoặc hướng dẫn học phần gốc.

Ngày 14/12/2026, Phạm Văn Chí được xác nhận là trưởng nhóm. Phân công tại Phụ lục A theo plan.md, không quy đổi thành tỷ lệ đóng góp thực tế.

## Chuyển sang GLM 5.3 qua GreenNode (14/12/2026)

Mục này thay thế số liệu của các mô hình chạy cục bộ trước đây; các tệp kết quả cũ đã xóa khỏi repo. Kết quả Qwen3.8-27B/Groq (`s03_groq_qwen3.8-27b_addons.json`) giữ nguyên.

- Cấu hình: `z-ai/glm-5.3` qua `https://tokenplan.api.greennode.ai/v1`, reasoning effort **low** (`OPENAI_REASONING_EFFORT`, `LLM_REASONING_EFFORT`, mặc định low). Khóa chỉ nằm trong `codetrust/.env` (gitignore). GreenNode `/responses` bỏ qua `text.format` json_schema nên đặt `OPENAI_STRUCTURED_API=chat_completions` (lời gọi có cấu trúc của `vlp` đi qua `llm_provider.structured_response`). Endpoint không có mô hình embedding nên dùng `EMBEDDING_PROVIDER=lexical`.
- LLM-21: pipeline chung TP 10/FP 15/FN 4 (P 40,0%, R 71,4%); có 4 add-on S05 TP 12/FP 11/FN 2 (P 52,2%, R 85,7%); 21/21 ca, 0 lỗi. Wilson trong `reports/stats/intervals.json`.
- Panel agent 48 phiên (`run_panel.py` gọi GreenNode): 0 lỗi, trung vị 1,42 s; 29 đạt/19 thiếu bằng chứng/0 không đạt; A TP7/FP6/FN5, B TP8/FP8/FN4; phát hiện không đạt 0/8 mỗi chế độ; đồng thuận tuyệt đối 7/12 PR; cặp R1–R2 7/12, R3–R4 12/12. Cả 4 ca không đạt thuộc `rbac_superuser`, nên "bỏ họ này thì fp=0" đúng theo cấu tạo; đã bỏ diễn giải "chứng minh điểm mù tập trung duy nhất vào superuser" ở báo cáo và slide.
- Nghiệm thu `clamp.py`: hợp đồng cũ thiếu `pre: hi >= 0` khiến cả bản sửa đúng có phản ví dụ `clamp(-1, -1)`; kết luận "phiên con bắt được bản sửa chưa đủ" không còn dùng. Lượt mới: `counterexample` 155,3 ms → GLM 5.3 đề xuất sửa 1,4 s → phiên con `confirmed_all_paths` 164,2 ms. Chế độ `github` không gửi mã PR tới AI ngoài trừ khi `ACCEPT_ALLOW_EXTERNAL_AI=1` (EV-07).
- Gói bàn giao: xóa nhánh C nguyên bản (`native-C/`, `native-c-probe.json`, `review-C.json`, `run_ai_comparison_vlp.py`) và các đoạn nhắc tới nó; doanh nghiệp không dùng kết quả này. Mode C của thiết kế nghiên cứu người (`codetrust-pilot-study/`) giữ nguyên.
- Taxonomy verifier: `counterexample` 14 lượt, `confirmed_all_paths` 11 ca (thêm phiên con `clamp.py`), `output_error` 0 ca với GLM 5.3.
- Kiểm thử: `make test` 160 lượt, 18 skip. CrossHair 0.0.113 cài trong `.venv` của repo.

## Gộp sửa P0 từ nhánh review/p0-fixes-2026-12-08 (14/12/2026)

- Nhánh review tách từ main trước khi main có khảo sát AS-IS, 33 review COMMENT và panel agent, nên không merge thẳng. Nội dung riêng của nhánh được chuyển sang `feat/glm-5.3` bằng gộp ba chiều; phần AS-IS, review đã nộp và panel giữ theo main.
- Thêm script và kết quả: `reports/rq3_repair/` (tái kiểm bản sửa: 10/10 bản đúng sang `confirmed_all_paths`, 10/10 bản sai vẫn `counterexample`, từ chối 20/20 lần nới hợp đồng), `reports/bkplus_crosshair/recheck_v2.py` + `results_v2.json` (P11/P12 phản ví dụ, P04 duyệt hết đường đi, P08 hết thời gian ở 10 s và 60 s; sửa `core.route` làm 3 phản ví dụ biến mất), `reports/stats/sensitivity.py` + `.json`. Chạy lại cả hai script CrossHair ngày 14/12 cho cùng trạng thái.
- `sensitivity.py` đọc kết quả GLM 5.3: hai đơn vị đếm trùng nhau (10/15/4 và 12/11/2); ca sạch bị báo 5/7 và 2/7. Dung sai ±1 dòng PR100: P 81,4%, R 87,5%. API trên 16 PR Python BKplusSoft: 15 lời gọi được kiểm, 5 thiếu KB, 50 không ánh xạ.
- Báo cáo: lề 3,5/3/2,5/2,5 cm (trên/dưới/trái/phải, theo mục III.1.2 hướng dẫn), phương trình P/R/F1, bảng dung sai, bảng hai đơn vị LLM, §Tái kiểm trên bản sửa, độ phủ API, RACI, khung đo triển khai, đoạn phân tích lai (toolguided, hytri), nhãn Agent-A/B/C*, P08 là hết thời gian. Bảng AS-IS thu cỡ chữ cho vừa lề mới.
- Thêm bài ngắn `output/latex/paper.tex` (5 trang, tiếng Anh) với số GLM 5.3.
- Gói bàn giao BKplusSoft: nhãn Agent-A/B/C*, mục CrossHair, phụ lục tự chấm 7/10 (không phải đánh giá độc lập).
- Taxonomy verifier: `confirmed_all_paths` 12 ca (thêm P04), `no_counterexample` 0 ca, `timeout` 1 ca (P08).

## Gộp origin/main 8d15781 vào feat/glm-5.3 (14/12/2026)

- Main có hai commit của Chí (a72e1b5, 8d15781) viết trên số liệu trước GLM. Khi gộp: giữ số liệu GLM 5.3 và kết quả chạy lại (`recheck_v2.py`, `rq3_repair/`), giữ toàn bộ phần mới của main (đối chứng hợp đồng `clamp`, đối chứng âm, nghiệm thu Chrome, bộ chấm pilot người, bìa trưởng nhóm, dọn kho, `.gitignore` cho tệp biên dịch).
- Sàng lọc lần hai ghi đúng là agent Devin (theo `docs/lit_search/README.md`), không phải "người đọc thứ hai".
- "Đối chiếu theo PR" (`reports/audit_tt6.py`) tính lại trên phiên GLM: A 7/20, B 8/20 lượt đúng; B trừ A +5 điểm phần trăm, bỏ một PR cho [0; +11,11].
- Taxonomy: dòng `unsupported`, `dependency_error` theo cách đếm của main; P08 là `timeout` ở 10 s và 60 s theo `recheck_v2.py`.
- Báo cáo: thống nhất 7 trạng thái chuẩn hóa (6 trạng thái thô); mô tả giới hạn tài nguyên đúng với `verifier.py` (CPU 60 s, tệp 1 MB, `RLIMIT_AS` 4 GiB trên Linux, `unshare -n` nếu có, `sandbox-exec` trên macOS).
- `verify_submission_evidence.py`: `submitted_reviews` đếm từ `decision-log.csv` (33), đối chiếu `review-submit.json` (29); snapshot ghim giữ ở `reviews_in_pinned_snapshot` (0).
- Kiểm thử: `make test` 163 lượt, 6 bỏ qua (4 thiếu npm cho TypeScript, 1 thiếu công cụ cô lập mạng, 1 Python 3.14 ngoài dải khảo sát API); `reports/test_score_human_pilot.py` 12 đạt.

## Sửa bộ chấm S03: FP theo loại dự đoán (14/12/2026)

- Lỗi do Hoàng nêu lại trong `review/2026-12-14` (mục 2.1), đã ghi từ 18/11 ở "Phát hiện đã tái hiện" mục 3: `benchmark/run.py` và `run_resumable.py` cộng mọi báo nhầm vào loại oracle của ca. Hai runner nay dùng chung `run.tally`: TP/FN theo loại oracle, mỗi phát hiện khác loại oracle (hoặc trên ca sạch) là FP của loại mô hình dự đoán. Thêm hai test hồi quy (`test_benchmark`, `test_run_resumable`).
- `reports/stats/rescore_s03.py` chấm lại `per_kind` từ phát hiện đã lưu, không gọi mô hình, kiểm tổng TP/FP/FN và TP/FN theo loại không đổi. Áp dụng cho `benchmark_llm_glm-5.3*.json` và `s03_groq_qwen3.8-27b_addons.json`.
- GLM 5.3 FP theo loại dự đoán (thiếu bước/thừa bước/thiếu đặc tả/thiếu kiến thức miền/sai thao tác/sai giá trị/sai luồng): pipeline chung 3/3/5/1/0/2/1, add-on 3/3/3/0/0/2/0. Tổng giữ 10/15/4 và 12/11/2; Wilson và `sensitivity.py` chỉ dùng tổng nên không đổi.
- Cập nhật `paper.tex` (Bảng `tab:kind` và đoạn mô tả), `report.tex` §LLM-21, slide LLM-21: câu cũ "báo nhầm tập trung ở thiếu bước và sai luồng" là hệ quả của lỗi chấm.
- `sensitivity.py`: độ lệch dòng gần nhất ghi riêng ca hòa (+1: 31, ±1: 29, +2: 20) thay cho chọn ngẫu nhiên; sửa câu tương ứng trong `paper.tex`.

## Việc P0 theo phản biện 14/12 (14/12/2026, chiều)

- Nguồn gốc dữ liệu hiện trạng: thêm `docs/asis_data/provenance.md` (tệp nhận, công cụ tạo theo siêu dữ liệu, tệp nhóm chép và trường nhóm thêm, mốc 17–26/11 → giao 08/12 theo commit `2b1a1c5`, tám chỗ lệch C1–C8). Chưa có email xác nhận của R01; phiếu đề nghị `docs/bkplussoft_xac_nhan.md` thêm C7 (ngày phỏng vấn 24/11 hay 25–26/11).
- Không sửa đè số doanh nghiệp: `process_steps.csv` giữ 25/11 như sheet Quy trinh, báo cáo dùng 26/11 theo phiếu quy trình và ghi rõ chỗ lệch; `interviews.csv` I01 giữ ghi chú gốc 8/10, thêm chú thích 9/10. Bỏ chữ "ký" ở báo cáo, `asis_ingest.py`, `evidence_catalog.md`, `implement_notes.md` vì hai tệp không có ảnh chữ ký.
- `asis_ingest.py`: bảng A dùng `\footnotesize` như bản đã commit (trước đó sửa tay `asis_results.tex`), dòng B ghi "R01 xác nhận phiếu quy trình 26/11/2026" và "EV-01–EV-06, chính sách EV-07".
- Báo cáo: phụ đề "Đánh giá khả thi kỹ thuật tại BKplusSoft"; đóng góp thứ năm (triển khai dưới EV-07) ở §1.5 và câu ở tóm tắt; §3.6 ghi đúng mốc và trỏ tới `provenance.md`; đoạn và bảng "Ràng buộc EV-07" ở §3.7; câu VLP chậm ở tác vụ ngắn (§V-E) nối với PR trung vị 23 dòng ở §4.11; 165 kiểm thử; Bảng B.2 ghi "DN cung cấp, chờ xác nhận".
- Slide: phụ đề ở slide 1; slide 6 thêm ý tác vụ ngắn; slide 10 "159 đạt, 6 bỏ qua"; slide 11 EV-01–EV-07, dòng EV-07, dòng nguồn trỏ `provenance.md`.
- Bài ngắn: phụ đề "A Technical Feasibility Study at a Software Company"; mục mới "Review Practice at the Company" (quy trình, Bảng khảo sát, baseline, phỏng vấn); đoạn 33 review và panel 48 phiên; đoạn triển khai dưới EV-07 và đe dọa "Company data"; đóng góp (5); câu tác vụ ngắn. Sửa "pre-registered" thành "planned, protocol not yet frozen" và câu kết luận còn nhắc "local LLMs". 6 trang.
- `make test`: 165 lượt, 159 đạt, 6 bỏ qua. `reports/audit_tt6.py` đạt. Build bằng tectonic 0.17.0: report 45 trang, slides 22, paper 6.

## Việc nhóm tự làm được, không chờ doanh nghiệp (14/12/2026, chiều)

- 4.2 Khóa giao thức pilot người: `docs/preregistration_2026-12-14.md` và manifest `docs/preregistration_2026-12-14.sha256` (10 tệp, `sha256sum -c` từ gốc kho). Thiết kế tối thiểu 2×12 (24 phiên) bên cạnh 4×12; `prepare_human_pilot.py` và `score_human_pilot.py` nhận 2 hoặc 4 reviewer.
- 2.5 GitLab: `codetrust/gitlab_pr.py` (MR theo `head_sha`, cùng cấu trúc snapshot GitHub), route `/api/snapshots/gitlab-mr` và kind `gitlab_mr` trong `server.py`, `docs/asis_metrics_gitlab.py` (mở → review đầu, mở → approve). Thử trên gitlab.com (`reports/gitlab_import/live_check.md`). Script số đo cần token GitLab nội bộ (401 khi không có token). Giao diện `app.js` mới có nút nhập GitHub.
- S03x: 42 ca mới, oracle khóa 14:26 trước lượt chạy đầu. GLM 5.3 chạy ba cấu hình, đủ 63/63 ca. Lợi thế add-on trên LLM-21 không lặp lại, judge quan hệ không tăng phát hiện. DeepSeek V4.1 Flash bị OpenRouter trả HTTP 402 (0 credit), chỉ xong 27/12/5 ca. Xem `reports/s03x/README.md`. Báo cáo có §4.5 mới, slide RQ2 làm lại; bài ngắn thay bảng theo loại bằng bảng S03x.
- 1.2 Q10–Q11: 109 lượt khớp, 47 tiêu đề mới, giữ 5 (llmpa, sdhd, soliditymig, hytri, toolguided). Q11 tìm lại hai bài giảng viên giao. Tổng hợp 41 công trình. PRISMA 2.249 → 417 → 352 → 28. Sàng lọc do agent Claude làm một mình, **cần một thành viên rà lại** `docs/lit_search/q10_q11_screening.csv`.
- 1.4 Danh mục tài liệu báo cáo dùng `output/latex/IEEEtran-vi.bst` ("và cộng sự", "và"). Đã kiểm 13pt, giãn dòng 1,5, phương trình đánh số theo chương, không mục nào chỉ có một mục con, không `\nocite`. Times New Roman chưa cài trên máy build nên dùng TeX Gyre Termes (cùng metric).
- `make test`: 181 lượt, 175 đạt, 6 bỏ qua. Audit và `verify_submission_evidence.py` đạt. PDF: report 46 trang, slides 22, paper 6.
