# Cập nhật ngày 16/11/2026

Mở rộng TypeScript (.ts) theo hướng chuyển đổi dựa trên AST ở §IV-B. Tái dùng snapshot, truy vết và xác nhận. CrossHair, phân giải lời gọi liên tệp và kiểm tra API của Python chưa được mở rộng sang TypeScript. Kiểm chứng: 80 test đạt, gồm hai test TypeScript.

Mốc FR-02/FR-03 (2026-11-18): nhập PR GitHub chỉ đọc theo URL hoặc số PR, ghi base/head và chạy phân tích cục bộ. Đây là phần tích hợp đầu vào cho luồng §IV-A, Hình 3 của bài báo. Giả định GitHub.com, chỉ tệp Python thay đổi. Ba test giả lập GitHub và toàn bộ 78 test đạt.

Mốc 2026-11-18 (S08/S09, bài báo §IV-A và §IV-D): chặn áp dụng trùng bản sửa, đặt lại kết quả CrossHair khi xác nhận hoặc hợp đồng đổi, tổng hợp kết quả theo tập kiểm tra hiện hành. Kiểm thử cục bộ: 75/75 đạt, cú pháp JavaScript đạt.

Đã đối chiếu phương pháp với mục III–V, Bảng I–II và Hình 3 của bài báo. Đã bổ sung ma trận tái tạo, giai đoạn triển khai và tiêu chí nghiệm thu vào plan.md và srs.md.

Đã triển khai EXT-01 trong vlp.py và app.js. Pipeline ghi total_units, analyzed_units và truncated khi áp dụng giới hạn 200 doc units. Giao diện hiển thị số mệnh đề thực sự được phân tích khi bị cắt.

Còn phải triển khai bộ ca tái tạo Hình 3 và taxonomy, grammar literate đầy đủ, API knowledge base, worker CrossHair, vòng sửa, lịch sử quyết định và đánh giá benchmark. Các kết quả định lượng của tác giả chưa được tái lập trong workspace này.

# CodeTrust — Implementation Notes

File này ghi nhận các phần đã thực sự hoàn tất, các quyết định đã chốt và phần còn chờ. Chỉ chuyển hạng mục sang “Hoàn tất” khi có artifact hoặc triển khai có thể kiểm tra được.

## Trạng thái hiện tại

- [x] Đọc danh sách tài liệu trong workspace và nhận diện bài nghiên cứu trọng tâm: `Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming` (`papers/2607.02333v1.pdf`).
- [x] Chốt tên sản phẩm/đề tài theo yêu cầu người dùng: **Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft**.
- [x] Cập nhật phạm vi kỹ thuật theo quyết định mới: mã mục tiêu là Python trong một PR/commit nhiều file; dùng CrossHair cho bounded model checking theo nguyên mẫu bài báo. React vẫn là lựa chọn giao diện; Node.js/TypeScript nếu dùng chỉ là backend của CodeTrust, không phải ngôn ngữ mã được phân tích.
- [x] Cập nhật phạm vi theo yêu cầu: mỗi phiên xử lý một PR hoặc commit/thay đổi cụ thể, phân tích diff và lần theo các file/module liên quan trong giới hạn cấu hình; không giới hạn thành phân tích toàn bộ repository.
- [x] Rà soát nội dung bài VLP và cập nhật kế hoạch để bám sát cơ chế cốt lõi: tài liệu hành vi có cấu trúc, trace links prompt–tài liệu–mã, mismatch detection/câu hỏi xác thực tập trung, xác nhận/chỉnh sửa của con người, suy ra API checks/thuộc tính đã xác nhận. Ghi bằng chứng bài báo dùng Python/CrossHair (Hình 1, tr. 1–2; §IV-D, tr. 7) và chuyển mã mục tiêu CodeTrust sang Python theo quyết định người dùng.
- [x] Rà soát `HuongDanTieuLuan 2026.pdf` và ghi vào kế hoạch các yêu cầu của hướng đánh giá triển khai thực tế, tối thiểu ba RQs dự kiến, khảo sát công ty, đánh giá có đo lường/xác nhận, bố cục và quy cách báo cáo.
- [x] Soạn/cập nhật kế hoạch chi tiết tại [`plan.md`](plan.md): bối cảnh, mục tiêu, phạm vi, luồng sử dụng, chức năng, kiến trúc cloud-portable, an toàn, giai đoạn, đánh giá, rủi ro, tiêu chí nghiệm thu, liên kết với VLP và yêu cầu tiểu luận.
- [x] Soạn SRS nháp tại [`srs.md`](srs.md): vai trò, đầu vào/luồng PR nhiều file, 12 nhóm yêu cầu chức năng, giao diện, dữ liệu/API, bảo mật/cô lập CrossHair, nghiệm thu và quyết định còn mở.
- [x] Điều chỉnh lịch trong [`plan.md`](plan.md) theo khung tiểu luận ba tuần của hướng dẫn; tách prototype/báo cáo khỏi triển khai production toàn công ty.
- [x] Bắt đầu local prototype trong [`codetrust/`](codetrust/): Python AST-to-literate slice, multi-file lexical trace candidates, reviewer actions, fictional PR sample, web UI, source/file limits, loopback-only server.
- [x] Prototype nhận diện rõ file AI-generated so với file ngữ cảnh; mọi candidate trace hiện chỉ dựa trên lexical overlap và được gắn nhãn cần reviewer kiểm tra.
- [x] Tạo repository demo độc lập tại [`demo-repo/`](demo-repo/), khởi tạo Git, commit baseline và nhánh `ai-generated/positive-total-validation` với thay đổi Python nhiều file cùng prompt/tiêu chí chấp nhận.
- [x] Theo yêu cầu người dùng, tích hợp commit README ban đầu đã có trên remote rồi push thành công cả `main` và `ai-generated/positive-total-validation`; hai nhánh đang track `origin`, working tree sạch.
- [x] Khởi tạo Git riêng trong [`codetrust/`](codetrust/), tích hợp README khởi tạo sẵn có trên remote, push prototype `54bd826` và sửa README hướng dẫn clone/run bằng commit `c01029f`; nhánh `main` đã đồng bộ với `origin`.
- [x] Sửa lỗi phân tích do gắn nhãn phạm vi AI trước khi tạo danh sách statements; bổ sung traceback an toàn không in source vào log; push commit `c78ca85` lên `codetrust` origin/main.
- [x] Ghi rõ cloud/provider chưa được chọn và không sử dụng mã nội bộ hoặc LLM bên thứ ba cho đến khi có phê duyệt; có thể tiếp tục bằng dữ liệu giả/tổng hợp.

## Chưa triển khai

- [ ] Chưa khảo sát/quy trình phỏng vấn tại BKplusSoft; chưa xác nhận use case cụ thể.
- [ ] Chưa có SRS được phê duyệt hay wireframe; local prototype mới là spike, chưa phải bản được BKplusSoft nghiệm thu.
- [x] Có SRS bản nháp v0.1; chưa được BKplusSoft/giảng viên duyệt.
- [ ] Chưa có authentication, database schema/durable storage, Git PR diff ingestion hay CrossHair sandbox worker.
- [ ] Chưa chạy bộ kiểm thử hay đánh giá người dùng.
- [ ] Chưa chọn cloud, region, identity provider, LLM provider/model hay retention thực tế.
- [ ] Chưa triển khai staging/production; chưa chạy pilot hoặc đánh giá người dùng.

## Quyết định đang dùng làm giả định trong kế hoạch

- Giao diện: React + TypeScript.
- Backend: Node.js + TypeScript.
- Dữ liệu MVP: một prompt/yêu cầu và một PR/commit/thay đổi Python; phân tích diff cùng các dependency liên quan xuyên nhiều file với giới hạn dung lượng, số file và độ sâu truy vết.
- Phương pháp cốt lõi theo VLP: tài liệu hành vi có cú pháp/cấu trúc kiểm soát; liên kết prompt/yêu cầu–tài liệu–mã; LLM gợi ý mismatch/câu hỏi rà soát có bằng chứng; con người xác nhận; kiểm tra được suy ra từ nội dung đã xác nhận.
- Tuyên bố mức đảm bảo phải phản ánh triển khai thật: unit/integration test không tương đương model checking; dùng CrossHair cho assertion/thuộc tính được hỗ trợ, ghi lại version/cấu hình chạy, phân biệt có counterexample, không tìm thấy counterexample trong lượt chạy, inconclusive/unsupported và timeout.
- Hướng tiểu luận giả định: đánh giá triển khai thực tế tại BKplusSoft; có ba RQs dự thảo trong plan, cần xác nhận với giảng viên/công ty.
- Kiến trúc MVP: modular monolith cùng worker tách biệt cho tác vụ không tin cậy; PostgreSQL; Docker; sandbox cô lập cho chạy test.
- Cloud: portable, chưa gắn với AWS/Azure/GCP hay nền tảng cụ thể; cần phê duyệt của BKplusSoft trước dữ liệu thật.

## Nhật ký cập nhật

### 2026-11-11

- Tạo `plan.md` và `implement_notes.md` làm baseline kế hoạch; sau đó cập nhật phạm vi từ một hàm/tệp sang một PR/commit cụ thể xuyên nhiều file.
- Cập nhật plan theo mô tả VLP đã rà soát; thêm trace links, tài liệu có cấu trúc, câu hỏi xác thực, human validation, kiểm tra dẫn xuất và ranh giới rõ giữa test với model checking.
- Đối chiếu phần triển khai trong paper: tài liệu literate theo cú pháp, trace link đơn vị hành vi, mismatch detection, property checks và CrossHair cho Python; bằng chứng trang/mục được ghi vào plan.
- Theo quyết định mới của người dùng, chuyển ngôn ngữ mã mục tiêu từ TypeScript/JavaScript sang Python và dùng CrossHair; phân biệt rõ stack xây CodeTrust (React, có thể dùng Node.js/TypeScript cho API) với ngôn ngữ repository được phân tích (Python).
- Tạo SRS v0.1 làm đầu vào review; các giới hạn cloud, repository/prompt mẫu, auth, retention, LLM provider và CrossHair vẫn đang mở.
- Tạo prototype local đầu tiên; source được xử lý trong memory, không ghi mã vào log và không thực thi mã tải lên. Trace links hiện là heuristic lexical overlap, không phải phương pháp LLM của bài báo; CrossHair/LLM/cloud chưa kết nối.
- Local spike hiện dùng HTML/CSS/JavaScript tĩnh và Python stdlib để có thể chạy không cài dependency; đây chưa phải stack sản phẩm React + Node API đã đề xuất.
- Demo repo đã được push lên remote đã cấu hình. Nhánh feature có thể dùng làm nguồn cho PR; chưa tạo PR.
- Repo CodeTrust đã push local prototype lên remote; chưa chạy tests, chưa triển khai cloud và chưa kết nối CrossHair/LLM.
- Đọc hướng dẫn tiểu luận và đưa yêu cầu của hướng triển khai thực tế, RQs, đánh giá tại công ty và quy cách báo cáo vào plan.
- Tạo source code cho local prototype; chưa chạy bộ kiểm thử hay đánh giá người dùng.
- Tăng cỡ chữ và line-height cho nội dung chính, biểu mẫu, truy vết, trạng thái và mã nguồn trong CodeTrust để dễ đọc hơn; commit `a985e44` đã push lên `origin/main`.
- Việt hóa nhãn, hướng dẫn, trạng thái và thông báo thao tác trên giao diện CodeTrust; giữ nguyên các tên kỹ thuật như Python, AST và CrossHair; commit `a07e7f1` đã push lên `origin/main`.

- Bắt đầu tái tạo một phần VLP trong CodeTrust: AST-to-literate tiếng Việt có giữ nguyên biểu thức/mã nguồn, nhóm tài liệu theo hàm/lớp; prompt decomposition giữ trích dẫn chính xác và phân cấp; embedding retrieval top-3, LLM trace-link judge và phát hiện mismatch theo taxonomy. Model mặc định ghim `gpt-5.4-2026-03-05`, embedding `text-embedding-3-small`.
- Đọc khóa `OPENAI_API_KEY` từ `.env` workspace bằng loader phía máy chủ; khóa không hiển thị, không ghi log, không đưa vào Git. Mặc định không gửi dữ liệu ra ngoài; cần checkbox đồng ý rõ ràng cho từng phiên.
- Thêm 5 kiểm thử cho AST translation, prompt-unit quote/hierarchy, cosine similarity và điều kiện consent; tất cả qua, `py_compile`, `node --check` và `git diff --check` cũng qua.
- Thử tích hợp trực tiếp bằng PR mẫu giả lập; OpenAI trả HTTP 429 liên tục sau retry/backoff. Chưa thu được kết quả decomposition/trace/mismatch từ model. Không gửi mã BKplusSoft/khách hàng trong lượt thử.
- Chưa thể gọi đây là reproduce hoàn chỉnh: còn thiếu VLP grammar đầy đủ, repair/code-generation loop, API knowledge-base verifier, CrossHair worker và đánh giá benchmark/user study.
- Đã push phần tái tạo một phần và kiểm thử lên `codetrust` origin/main bằng commit `4d366c0`; repository sạch sau push.

## Tích hợp Hình 3

CodeTrust tải mẫu qua nút **Tải ví dụ Hình 3**. Route chỉ cung cấp prompt diễn giải và hàm lỗi, oracle ở bộ kiểm thử. Đã chạy 11 kiểm thử, kiểm tra cú pháp JavaScript và git diff --check. Phần đánh giá bằng mô hình thật và kiểm tra trình duyệt còn mở.

## Benchmark mismatch (S03, một phần)

- Corpus 21 ca tự soạn (giả định: đại diện minh họa, không phải benchmark của tác giả bài báo) trong `codetrust/benchmark/cases.py`; nhãn trong `oracle.py`. Mỗi nhóm trong 7 nhóm taxonomy có 2 ca lỗi và 1 ca đối chứng đúng.
- `python3 -m benchmark.run --detector null` chấm điểm detector rỗng để kiểm tra harness (recall 0). `--detector llm` bị chặn nếu thiếu `--allow-external-ai`.
- Test `tests/test_benchmark.py` kiểm tra tính đủ nhóm, mã parse được, không rò nhãn/lý do vào dữ liệu detector và công thức điểm. 15 kiểm thử đạt.
- Chưa có số liệu detector LLM; cần quyền gửi dữ liệu và API. Cỡ mẫu nhỏ, không đủ kết luận thống kê.

## Worker CrossHair (S07, một phần)

- `codetrust/verifier.py` chạy `crosshair check` (0.0.113, Python 3.14.7, z3-solver 5.4.1.0) trong thư mục tạm, env tối giản, rlimit CPU/file, timeout `per_condition_timeout=5s`, tường 60s. Đây không phải sandbox bảo mật: CrossHair import và thực thi mã được phân tích.
- Phát hiện khi tích hợp: `--analysis_kind=asserts` coi các assert dẫn đầu hàm là tiền điều kiện (báo "Confirmed over all paths" sai ngữ cảnh), và không kiểm tra hàm có assert ở giữa. Giải pháp: sinh harness PEP316 (`post: True`) gọi hàm, chỉ ném lại AssertionError; ngoại lệ khác (ví dụ ValueError xác thực đầu vào) bị bỏ qua. Dòng assert gây lỗi lấy từ traceback `--report_verbose`.
- Trạng thái: `counterexample`, `no_counterexample_found` (giới hạn, không phải chứng minh), `unknown` (hết giờ, thiếu CrossHair, hàm không hỗ trợ, đầu ra lạ). Không gộp unknown với pass.
- Luồng: xác nhận assertion, `POST /checks/propose`, reviewer phê duyệt qua `POST /checks/run` với `approved_check_ids`. Assertion đã sửa thành ngôn ngữ tự nhiên chỉ được đánh dấu `needs_formalization` và không chạy. Mọi lần xác nhận lại xóa `derived_checks`.
- Giới hạn: chỉ assert có sẵn trong hàm cấp module; chưa sinh pre/post từ tài liệu; chưa có nút giao diện; chưa có API verifier (S06). 21 kiểm thử đạt (CrossHair test cần `.venv`).

### Hợp đồng pre/post (S07, bổ sung)

- `POST /api/reviews/<id>/checks/contract` nhận `statement_id`, `pre`, `post`, `raises`. Mệnh đề phải ở trạng thái `confirmed`, nằm trong hàm cấp module. Biểu thức Python một dòng, kiểm tra cú pháp bằng `ast`, tối đa 300 ký tự; `__return__` dùng được trong `post`.
- Harness gắn docstring `pre:`/`post:`/`raises:` (PEP316) lên hàm bọc; ngoại lệ không khai báo trong `raises` bị CrossHair báo là phản ví dụ. Hợp đồng bị loại khỏi `/checks/propose` khi mệnh đề nguồn không còn `confirmed`.
- Giả định: reviewer hình thức hóa thuộc tính; CodeTrust chưa tự sinh. Đây là giản lược so với bài báo (IV-D), chưa đánh giá độ khả thi (RQ3). Biểu thức do reviewer nhập được thực thi trong worker sau khi phê duyệt, cùng mức cô lập best-effort. 24 kiểm thử đạt.

## API knowledge base và verifier (S06, một phần)

- Mục IV-D của bài báo (API usage checks): bản tái tạo giản lược, hoàn toàn cục bộ. `apikb/python_stdlib.json` có 10 mục (open, int, range, os.remove, random.randint/choice, time.sleep, math.sqrt, json.loads, shutil.copyfile), mỗi mục có chữ ký, mô tả, quy tắc, `source_url` tới docs.python.org và `doc_version`. Giả định: nhóm soạn tay từ tài liệu, chưa đối chiếu từng mục theo một phiên bản Python cố định; không khẳng định đầy đủ.
- `apikb.verify_file` phân giải tên qua `import`/`from ... import`, loại tên bị che bóng (hàm, biến, tham số cùng tên) và lời gọi phương thức trên đối tượng cục bộ. Chỉ báo vi phạm khi bằng chứng là hằng số (ví dụ `math.sqrt(-4)`, `open(f, 'rw')`) hoặc sai số đối số/từ khóa; đối số `*args/**kw` không bị kiểm tra.
- Truy hồi top-3 dùng độ chồng lấn từ vựng (Jaccard), không phải embedding. Lời gọi không phân giải chỉ nhận ứng viên `candidate_unselected`; bước chọn bằng LLM như bài báo chưa triển khai.
- `analyze()` luôn chạy verifier này (không gửi dữ liệu ra ngoài) và lưu `review.api_checks`, chỉ cho tệp trong phạm vi AI. 32 kiểm thử đạt. Chưa đo precision/recall trên corpus, chưa hiển thị trên giao diện.

## Grammar và phân cấp (S04, một phần)

- Mục IV-B/Bảng I của bài báo (dịch theo cú pháp, phần lớn xác định): `LiterateVisitor` nay mô tả thêm with/async with, `+=` và toán tử khác, walrus, del, import, global/nonlocal, break/continue, await, yield, lambda, biểu thức điều kiện, comprehension, match/case, try-else và try*. Mỗi mẫu câu là chuỗi cố định có chèn mã gốc bằng `ast.unparse`; test xác nhận kết quả xác định (chạy hai lần giống nhau).
- Phân cấp: sau khi duyệt, `finalize()` gán `parent_id` là đơn vị bao nhỏ nhất (hàm, lớp, điều kiện, vòng lặp, ngữ cảnh) theo khoảng dòng.
- Giới hạn cú pháp: `review.grammar_coverage` đếm câu lệnh và liệt kê câu lệnh không có quy tắc (hiện là `TypeAlias`, và mọi nút mới của Python sau này). Pass và Expr không tính. Chưa mô tả riêng decorator, f-string, tham số kiểu của hàm generic.
- Giả định: tiếng Việt và cách diễn đạt do nhóm chọn, không phải ngôn ngữ literate của tác giả (bài báo không công bố đủ chi tiết). Chưa đánh giá độ dễ hiểu với người dùng. 37 kiểm thử đạt.
- Thử chạy benchmark LLM (S03) lần thứ hai: vẫn HTTP 429 sau retry, nên chưa có số liệu LLM; key có trong `.env` nhưng quota/giới hạn tốc độ của tài khoản chặn.

## Giao diện kiểm chứng (S09, một phần)

- Bước 4 hiển thị trạng thái từng kiểm tra (chờ phê duyệt, có phản ví dụ, không tìm thấy phản ví dụ, unknown), cảnh báo không phải chứng minh, hộp xác nhận trước khi chạy mã, form hợp đồng pre/post, kết quả `api_checks` kèm liên kết nguồn tài liệu và độ phủ cú pháp. Mệnh đề được thụt lề theo `parent_id`.
- Khi đổi quyết định xác nhận, giao diện xóa danh sách kiểm tra cũ cho khớp server. CSP không cho style nội tuyến nên thụt lề dùng `data-depth` và CSS.
- Kiểm chứng: `node --check`, 37 test, và luồng HTTP thật qua server local (analyze, validation, propose, run). Chưa chạy trong trình duyệt tự động; cần người dùng mở giao diện xem thử.

## Kiểm chứng lại bằng mã (2026-11-17)

- Bản dịch literate giờ giữ keyword của lời gọi, chữ ký đầy đủ (mặc định, kiểu, `/`, `*`), `raise from`, `else` của vòng lặp và decorator. Giả định: văn bản tiếng Việt do nhóm tự thiết kế, chưa so được với ngữ pháp của tác giả.
- Server từ chối yêu cầu có Host không phải loopback, Origin khác Host, hoặc POST không phải `application/json` (chống DNS rebinding và CSRF dẫn tới chạy CrossHair trên mã do trang ngoài gửi). Bằng chứng: trước khi sửa `curl` với Origin lạ trả 201.
- CrossHair chạy với `--report_all`: `Confirmed over all paths` thành `confirmed_all_paths`, `Not confirmed` thành `no_counterexample_found`, hết `wall` thành `timeout`. Vẫn không diễn giải thành chứng minh.
- `python3 -m benchmark.run --detector local`: baseline từ vựng, recall 0 ở 7 nhóm. Test: `tests/test_fidelity_and_security.py`. Tổng 45 test đạt, `node --check` đạt.

## Vòng sửa, gợi ý hợp đồng, cô lập (2026-11-17)

- Sửa mã: mô hình chỉ đề xuất; bản sửa phải là đúng một hàm cấp module cùng tên, parse được. `apply_repair` cần `approved=true`, giữ phiên cũ, tạo phiên mới và chạy lại kiểm tra gốc. Giả định: không sinh mã từ đầu như bài báo.
- Cô lập: thử trực tiếp mã cố mở socket và ghi ngoài thư mục tạm dưới `sandbox-exec`, cả hai bị chặn và không để lại tệp. Không phải sandbox cứng.
- API key: dùng khóa trong `.env` (không in ra). Gọi thử embeddings và responses đều 429 `insufficient_quota`; không có số liệu LLM nào được tạo.

## FR-02/FR-03 (2026-11-17)

- Mọi tệp đầu vào đều có dòng trong `review.manifest` (nhận hoặc bỏ qua + lý do). Tệp không phải `.py` trong danh sách gửi lên giờ được ghi vào manifest thay vì làm cả phiên lỗi; đường dẫn xấu, tệp trùng trong danh sách gõ tay vẫn lỗi.
- Git đọc từ commit đã chọn, không đọc cây làm việc. Giả định: ngữ cảnh (`include_context`) là mọi `.py` khác ở head, để nối `call_edges`; phạm vi AI mặc định là tệp thay đổi.
- Thử thực tế: nhập `HEAD~2..HEAD` của chính repo này (26 tệp, 37 dòng manifest), `analyze` ra 2.956 mệnh đề, 791 nằm trong diff.
- Gặp cổng 8000 bị tiến trình cũ giữ nên test thủ công chạy ở cổng 8011.

## Hoàn thiện S07 trên Windows (2026-11-17)

- Tương thích Windows trong `codetrust/verifier.py`: import `resource` có điều kiện, tìm `.venv/Scripts/crosshair.exe`, bỏ qua `preexec_fn=_limits` khi `resource is None`, giữ `SYSTEMROOT` trong env.
- Gợi ý hợp đồng cục bộ không cần LLM: `suggest_local_contract()` trong `verifier.py` suy diễn bản nháp `pre`/`post`/`raises` từ AST (nhánh `if ...: raise ...`, kiểu trả về, `return`, `assert` trên tham số) qua `POST /api/reviews/<id>/checks/suggest_local_contract` và nút **Gợi ý hợp đồng (cục bộ)** ở Bước 4; luôn trả `draft_not_saved` để reviewer kiểm tra trước khi lưu.
- Hỗ trợ phương thức trong class cấp module: `build_harness()` và `server.py` hỗ trợ `ClassName.method` (instance method tự gắn `self: ClassName`, `@staticmethod`, `@classmethod`) và hiển thị trong dropdown Bước 4.
- Kiểm chứng trên Windows (Python 3.13.14, `crosshair-tool==0.0.113` trong `codetrust/.venv`): `python -m unittest discover -s tests` chạy 73 tests — 68 đạt (gồm 14/14 `tests/test_verifier.py`), 1 skipped (`IsolationTests` trên Windows), 4 errors ở `tests/test_snapshot.py` (`os.symlink` gặp `WinError 1314`); `node --check codetrust/static/app.js` đạt.
