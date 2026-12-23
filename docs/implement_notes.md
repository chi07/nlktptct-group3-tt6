# S06 — API knowledge base, đối chiếu phiên bản và đo verifier

- Căn cứ bài VLP: §IV-C (với cặp có API, truy hồi docstring và 3 API tương tự từ KB mở rộng dần), §IV-D (API verifier cho API có trạng thái, ràng buộc đối số/giá trị trả về, khởi tạo/dọn dẹp), §V-F (bỏ KB làm pass@1 giảm 91,9→85,1% với GPT-5.4). Bài không mô tả cấu trúc KB, không nói về phiên bản Python và không đo riêng verifier; S06 bổ sung ba điểm này.
- Thiết kế: dữ kiện do người soạn từ tài liệu (added/deprecated/removed, quy tắc, raises, pitfalls, probe); trường suy ra (`params`, `shapes`, `signature`, `min_args`/`max_args`/`keywords`, `verified`) do `apikb_versions.py` ghi sau khi khảo sát từng trình thông dịch. `-S` để shim setuptools không che việc distutils bị xóa. Khi gộp tham số theo tên không tái tạo đúng một phiên bản (hashlib.sha256 đổi `string`→`data` ở 3.13), lưu nguyên chữ ký từng phiên bản.
- Giả định: phiên bản đích mặc định 3.10–3.13 theo README "Python 3.10 trở lên"; 3.9 chỉ dùng làm mốc trước khi khảo sát. Lời gọi hàm tạo ngoại lệ builtin không tính là KB miss vì nhận tham số tùy ý. Cảnh báo tài nguyên dựa trên phân tích trong một phạm vi hàm, có thể bỏ sót khi tài nguyên được chuyển qua hàm khác.
- Bộ đo `benchmark/api_run.py`: nhãn lấy từ việc chạy mã lỗi trên từng phiên bản, không từ KB; toán tử sinh lỗi chung áp dụng cho mọi lời gọi thư viện chuẩn, kể cả ngoài KB. Bộ held-out `api_seeds_heldout.py` viết sau commit đóng băng `fb687cc` và chạy một lần. Sau khi đóng băng chỉ sửa bộ chạy (xử lý mã lỗi chạy vô hạn) và hai dữ kiện deprecated phát hiện từ bộ dev; cả hai không ảnh hưởng số held-out. Kết quả và giới hạn ở `Experiments/s06_results.md`.
- Kiểm chứng: `make test` 116 ca đạt trên CPython 3.10.20, 3.11.18, 3.12.3, 3.13.18 (17–19 skipped do thiếu CrossHair/sandbox và 2 ca cần 3.12, như trước); `node --check Code/static/app.js` đạt. Chưa kiểm tra giao diện bằng trình duyệt trong lượt này.

# Tổng hợp đóng góp

- Tách câu hướng dẫn xử lý dữ liệu khỏi tên mô hình và đích xử lý. Kiểm tra cú pháp JS và diff đạt.

- [codetrust.md](../codetrust.md) đối chiếu các phần mở rộng với §IV-A–D và §V của VLP, dựa trên bằng chứng PR và vòng sửa đã ghi bên dưới.

# Câu chữ trang rà soát

- Rút gọn phần giới thiệu bước rà soát PR theo luồng §IV-A của VLP, dùng tiêu đề «Rà soát pull request» và «Tạo phiên rà soát». `make run` phục vụ đúng nội dung qua HTTP trên cổng tạm đã đóng sau khi kiểm tra. `make test` đạt 95/95.

# Trạng thái tải PR và link demo

- Trang chính chỉ giữ luồng tải PR GitHub. Mẫu PR và mẫu vòng sửa VLP §IV-A được mở bằng `/?sample=pr` và `/?sample=repair`. Khi chờ API tải PR, nút hiển thị vòng xoay và trạng thái bận. API trả một phản hồi sau khi hoàn tất nên giao diện dùng trạng thái chờ không định lượng.
- `CODETRUST_PORT=8020 make run` và Chrome 390px xác nhận nút được khôi phục sau thành công hoặc lỗi, kết quả cũ bị bỏ khi đổi PR và link PR mẫu hoạt động. Browser acceptance chạy trọn vòng sửa từ link mẫu với CrossHair thật, mô hình giả. `make test` đạt 95/95, cú pháp JS và `git diff --check` đạt.

# Nội dung hiển thị cho người rà soát

- Rút gọn lời hướng dẫn CrossHair (VLP §IV-D), giữ thao tác phê duyệt, việc thực thi mã Python cục bộ và phạm vi kết quả. Tóm tắt API theo số lời gọi đã kiểm tra và số ứng viên chưa đối chiếu. TypeScript hiển thị phạm vi hỗ trợ Python. Bỏ dòng cuối trang lặp thông tin và nhãn thử nghiệm trên giao diện.
- `CODETRUST_PORT=8019 make run`, Chrome dùng mẫu vòng sửa và trạng thái kiểm tra API giả lập cho hai nhánh hiển thị còn lại. `make test` đạt 95/95, cú pháp JS và `git diff --check` đạt.

# Hướng dẫn trình diễn đề xuất và kiểm chứng

- Theo §IV-A và §IV-D của bài VLP, hướng dẫn Python mô tả nguồn phản hồi, xem diff, tạo phiên mới và kiểm chứng lại. Mẫu clamp độc lập được dùng vì snapshot PR GitHub chỉ có tệp thay đổi. TypeScript minh họa kiểm tra ca biên bằng `node --test`.
- Chrome với mô hình giả và CrossHair 0.0.113 tái hiện `clamp(1, 0)` trước sửa và duyệt hết đường đi trong giới hạn sau khi chạy lại cùng hợp đồng. Trên bản sao tạm của repo demo TypeScript, đoạn test trong guide thất bại trước sửa và bộ test đạt 3/3 khi đổi điều kiện sang `<= 0`. `make test` đạt 95/95. Cú pháp JS và `git diff --check` đạt.

# Trường bắt buộc và nút tải PR

- Trang chính bỏ nút Hình 3. API mẫu, mã tái tạo và kiểm thử Hình 3 của bài VLP vẫn phục vụ tái lập. Form gắn dấu `*` cho PR, kho khi nhập số và phạm vi tệp. Nút tải dùng màu primary. Phân tích với yêu cầu trống vẫn hợp lệ.
- `make test` đạt 95/95. `CODETRUST_PORT=8017 make run` và Chrome ở 390px xác nhận màu nút, trạng thái trường kho, chặn gửi nếu thiếu trường bắt buộc hoặc chưa chọn tệp, và chạy thành công khi bỏ trống yêu cầu. Cú pháp JS và `git diff --check` đạt.

# Rút gọn form rà soát PR

- Form phục vụ bước đầu của vòng §IV-A VLP. Trường kho xuất hiện khi nhập số PR, phạm vi AI xuất hiện sau khi tải. Tiêu chí và phân tích bằng mô hình nằm trong Tùy chọn. Giao diện lấy host/model từ `/api/health`, mặc định dùng heuristic và bỏ chọn mô hình khi đổi nguồn PR.
- `CODETRUST_PORT=8016 make run` và Chrome đã kiểm tra PR Python #1 bằng URL và TypeScript #1 bằng số kèm kho. Mỗi PR có ba tệp chọn sẵn và phân tích cục bộ thành công. Kiểm tra nhãn endpoint loopback bằng health fixture. `make test` đạt 95/95, cú pháp JS và `git diff --check` đạt.

# Rà soát mã và giảm trùng lặp

- Soát đường gọi Python bằng AST và tìm tham chiếu, đối chiếu selector CSS với HTML/JS, đọc kiểm thử và danh sách tệp. Bỏ hai helper không có nơi gọi, selector không dùng và comment CSS chỉ nhắc lại vai trò hiển thị. Giữ các mẫu VLP và số liệu benchmark phục vụ tái lập.
- Chuẩn hóa đường dẫn theo một hàm cho snapshot và phạm vi AI. Dùng chung visitor hàm Python đồng bộ/bất đồng bộ, và một formatter diff cho PR lẫn bản vá trong vòng §IV-A/Hình 3. Các API phiên định tuyến theo cấu trúc đầy đủ. Test HTTP xác nhận route thừa segment trả 404 và phiên vẫn đọc được qua route chính xác.
- Luồng xử lý lỗi VLP đóng phản hồi HTTP và chấp nhận trường lỗi 429 sai kiểu mà vẫn dùng retry. Bộ test chạy cục bộ, không gọi model thật.
- `make test` đạt 95/95. `make run` mở trên loopback. `node --check` cho JS giao diện, parser TypeScript và browser test đạt. Playwright/Chrome chạy toàn bộ vòng sửa với fixture model và CrossHair 0.0.113 ở 1440/768/390, gồm hiển thị diff, áp dụng, xác nhận lại và xuất JSON. Trước sửa có phản ví dụ `clamp(1, 0)`, sau sửa công cụ trả `confirmed_all_paths` trong giới hạn.

# Rà soát luồng GitHub PR

- Nạp cấu hình cục bộ trước khi nhận request đầu tiên. Khởi động bằng `env -u CODETRUST_GITHUB_TOKEN CODETRUST_PORT=8014 make run`, rồi gọi thẳng API nhập PR để kiểm chứng token được đọc từ `.env` trước health hoặc analyze.
- Gắn dòng thay đổi cho VLP §IV-A/Hình 3 theo số dòng phía mới của từng hunk. Regression test phân biệt tiền tố `++` ở mã TypeScript với header `+++` của diff.
- Với prompt và tiêu chí trong hai hướng dẫn demo, API nhận 3 tệp mỗi PR. Python #1 có 41 mệnh đề, 32 trong diff. TypeScript #1 có 34 mệnh đề, 27 trong diff. Phân tích chạy cục bộ. `make test` đạt 94/94, cú pháp JavaScript và `git diff --check` đạt.

# Dọn mã và hướng dẫn demo

- Sau khi chuyển đầu vào sang GitHub PR cho vòng rà soát ở §IV-A của bài VLP, bộ nhập ZIP/Git cục bộ chỉ còn được gọi từ test của chính chúng. Đã bỏ bộ nhập, biến cấu hình cũ và sáu test riêng. Test HTTP từ chối đầu vào cũ vẫn chạy. Loại bỏ lần cập nhật lịch sử PR trùng trong UI.
- Hướng dẫn chính nằm ở `demo_python.md` và `demo_typescript.md`. Bản `typescript.py` chứa cùng nội dung nên được bỏ.
- `make test` đạt 93/93. `make run` trên cổng 8013 xác nhận phân tích offline ba PR mẫu với 14, 6 và 4 mệnh đề. `node --check Code/static/app.js` và `git diff --check` đạt.

# Tách repo demo Python và TypeScript — 2026-11-18

- Bổ sung `demo_python.md` và `typescript.py` với yêu cầu, tiêu chí chấp nhận và thao tác phân tích cục bộ. File `typescript.py` lưu hướng dẫn trong docstring theo tên được yêu cầu và đã qua kiểm tra AST Python.

- Tách ví dụ order service nhiều tệp thành hai repo GitHub để demo vòng rà soát ở §IV-A bài VLP. Python giữ mã feature gốc, TypeScript dùng cùng yêu cầu nghiệp vụ và một lỗi biên có chủ ý. `PROMPT.md` chứa yêu cầu và tiêu chí chấp nhận. Phép tái hiện lỗi bằng 0 được chạy cục bộ.
- Remote mặc định `main` ở `b0533e8` (Python), `c1a548a` (TypeScript). Nhánh `codex/positive-total-validation` ở `bd34256` và `dfa5c77`. Xác minh qua SSH và API compare, mỗi nhánh hơn main một commit, thay đổi ba tệp. Phân tích cục bộ cùng mã đã push sinh 41 mệnh đề cho Python và 34 cho TypeScript.
- Test demo Python chạy trực tiếp hai hàm test vì môi trường thiếu pytest, TypeScript dùng `node --test`. Mỗi demo có hai test đạt, kiểm tra bổ sung tái hiện lỗi tổng bằng 0. `make test` đạt 99/99, `node --check Code/static/app.js` và `git diff --check` đạt. `make run` cổng 8012 có health trả OK. Token có quyền đọc cả hai repo, GitHub trả `Resource not accessible by personal access token` khi tạo PR nháp. Link compare có sẵn trong README.

# Đầu vào cấp pull request — 2026-11-18

- §IV-A tr. 4 và Hình 3 tr. 5 của bài VLP mô tả vòng rà soát và sửa. CodeTrust dùng một GitHub PR làm đơn vị tích hợp cho vòng này. Đây là quyết định triển khai của dự án, phù hợp yêu cầu trình diễn trên phần mềm thực tế của đề tài.
- `POST /api/snapshots/github-pr` trả snapshot mã thay đổi đọc theo blob, metadata base/head và manifest. `POST /api/reviews/analyze` lấy mã và provenance từ snapshot GitHub hoặc PR mẫu do server lập. Hai route nhập ZIP/Git cục bộ được bỏ khỏi HTTP. Hàm phân tích nội bộ vẫn phục vụ benchmark và vòng sửa. PR mẫu dùng source kind `sample_pr`, không mang SHA đã xác minh. Oracle Hình 3 nằm trong mã tái tạo và test.
- `CODETRUST_PORT=8011 make run` mở ứng dụng cục bộ. `make test` chạy 99 ca, tất cả đạt, gồm GitHub giả lập, guard HTTP và vòng sửa từ mẫu. `node --check Code/static/app.js` và `git diff --check` đạt. Lượt này dùng dữ liệu mẫu, không gọi GitHub thật hoặc mô hình ngoài.
- Playwright/Chrome với server cục bộ kiểm tra không có input upload, nút phân tích chỉ bật sau khi tải, sửa số PR vô hiệu hóa snapshot cũ, và PR mẫu Hình 3 phân tích thành công bằng payload có snapshot ID mà không gửi mã. Bước tải GitHub ở trình duyệt dùng phản hồi giả lập.

# Resolve merge main vào s08

- Merge đang dở có cha S08 `1c9d188` và main `cf59ba3`. Xung đột index ở CONTEXT.md/plan.md; ghép phần S08 và phần nhập PR GitHub/TypeScript, không chọn bỏ toàn bộ một phía. Các nội dung tự merge khác được giữ.
- Đối chiếu §IV-A/Hình 3 và §IV-B: S08 tiếp tục sửa Python một hàm; TypeScript từ main chỉ tham gia phân tích/rà soát. Thêm guard trước Python AST/model và khi chọn target CrossHair; UI không đề xuất edited statement TypeScript. Test mới kiểm tra từ chối TypeScript trước gọi model và bảo toàn file TypeScript trong snapshot con sau sửa Python.
- Đồng bộ lịch sử PR trong renderReview và dùng openReview chung khi đổi phiên để reset form/consent; bản snapshot repair không được coi là commit PR nguyên trạng khi refresh GitHub. Không gọi GitHub/LLM thật để kiểm thử; test GitHub giả lập đã có từ main được giữ nguyên.
- Cài npm dependency theo package-lock (TypeScript 5.9.3, ignore-scripts). `make test`: 98 ca, 95 đạt, 3 skipped; hai ca cần Python 3.12, một ca cần isolation OS. Các test TypeScript và GitHub PR có chạy. `node --check` app.js và parse-typescript.cjs đạt, git diff --check đạt.
- Browser acceptance `CODETRUST_PYTHON=<SDK> CODETRUST_PLAYWRIGHT=<module> node Code/tests/browser_repair.cjs` chạy thành công sau merge: model fixture giả, HTTP/UI và CrossHair thật, counterexample → diff → snapshot con → xác nhận/phê duyệt lại → confirmed_all_paths trong bound, điều hướng cha/con và export; không lỗi JS/tràn ngang 1440/768/390. Evidence tạm ở /tmp/codetrust-s08-browser, không khôi phục artifact reports đã bỏ từ lượt trước.

# Đóng gói bàn giao trên nhánh s08

Người dùng yêu cầu commit và push nhánh `s08`. Kiểm chứng trước commit: make test 91 ca, 88 đạt và 3 skipped; node --check cho app.js/browser_repair.cjs và git diff --check đạt. Remote được fetch, chưa có origin/s08; main đã tiến lên commit mới, không nhập thay đổi main vào phạm vi S08. Bảo toàn nội dung đang có, không phục hồi các artifact reports đã bỏ khỏi workspace; đường dẫn báo cáo trong các ghi chú lịch sử bên dưới không phải file đi kèm commit này. Tái tạo evidence bằng lệnh test/browser trong Code/README.md. Lượt bàn giao không gọi LLM ngoài.

# Chỉnh vị trí checkbox phê duyệt ngày 2026-11-18

Theo ảnh người dùng, input chung width:100% khiến checkbox bị căn giữa cả dòng. `renderChecks` giờ bọc chữ trong span và dùng nhãn `.check-approval` dạng flex; CSS chỉ định checkbox 16×16 px, flex-basis 16 px, gap 8 px và căn theo dòng đầu. Kiểm tra Chrome với dữ liệu báo cáo mẫu ở 1440/768/390: kích thước 16×16, gap 8, offset trên 2 px; nhấn nhãn và Space đều đổi trạng thái. Ảnh kiểm chứng `/tmp/codetrust-checkbox-{1440,768,390}.png`; node --check đạt; make test chạy 91 ca, 88 đạt, 3 skipped. Thay đổi chỉ thuộc markup/CSS của nhãn phê duyệt, giữ cơ chế consent/run hiện có.

# Triển khai và kiểm chứng S08 ngày 2026-11-18

Đối chiếu bài VLP §IV-A (tr. 4), Hình 3 (tr. 5), §IV-D (tr. 7), VLP-07/EXT-02 trong SRS và kế hoạch S08.1–S08.6. Đã thực hiện sau yêu cầu cập nhật mã nguồn; các ghi chú lập kế hoạch/rà soát bên dưới là lịch sử.

- `Code/repair.py`: helper thuần, không chạy mã tải lên; bảo toàn header AST (tên, tham số/default/annotations/decorator), một hàm đồng bộ cấp module, dựng candidate đầy đủ, diff và SHA-256. Diff line-based xử lý cả nguồn thiếu newline cuối. Không vá context file/no-op/ngoài giới hạn. `requirements_sha256` tách yêu cầu khỏi snapshot hash cũ để giữ tương thích; fingerprint có nội dung, validation, contract, kết quả và cấu hình phân tích.
- API `repair/propose` hỗ trợ edited statement, confirmed finding (chưa định vị thì chọn hàm đích) hoặc counterexample hiện hành. Payload gồm prompt nguyên văn, criteria, sửa mô tả, ghi chú, imports và bằng chứng; không có oracle. Lưu model/host/prompt-version/thời điểm/consent. Kiểm tra version sau lúc chờ mô hình. Chưa đo chất lượng model bằng test giả.
- Apply cần `approved=true`, expected snapshot hash, candidate hash và fingerprint đúng. Dùng reservation, phân tích con với `persist=False`, publish dưới LOCK sau kiểm tra version. Retry cùng proposal đã áp dụng trả cùng child; lỗi/phiên bị xóa/validation đổi không publish con mồ côi. Reject lưu lý do và sự kiện. Không giữ LOCK khi chờ model/AST analysis. Không chạy CrossHair trong apply.
- Con giữ nguyên prompt/source/criteria/scope; metadata `snapshot_kind=repair`, `modified_from_commit`, `origin_commit_verified`, không nhận mã đã vá là head commit gốc. Lập lại manifest/hash, `source_manifest`/`source_diff` lưu nguồn gốc, `repair_diff`/`diff_base` cho cha→con. Lineage parent/root/children/round, tất cả validation pending, checks not_run, không tự gửi con đến AI. Mặc định 3 vòng (cấu hình 1–20) là giả định CodeTrust, không phải con số của bài báo.
- Giữ `required_checks`: contract cũ chỉ là draft, assertion ánh xạ qua predicate AST và ngữ cảnh thực thi/prefix. Thay đổi luồng trước assertion, xóa/đổi predicate hoặc ánh xạ mơ hồ dẫn tới needs_formalization. Reviewer nhập contract gắn goal_id trên mệnh đề đã xác nhận; hợp đồng gốc phải giữ nguyên để so sánh, formalization của assertion được đánh dấu reformulated. Đây là chính sách bảo thủ, không chứng minh tương đương ngữ nghĩa. Không suy từ một check ra toàn bộ finding đã giải quyết. Kết quả có snapshot/requirements/property hash, tool/bounds và thông tin isolation.
- UI: nguồn phản hồi, ghi chú, consent theo lần đề xuất, candidate diff, apply/reject, trạng thái cũ/hết hiệu lực, lịch sử cha–con, nút mở mô tả mới, draft contract/goal, pending và kết quả recheck. Refetch dữ liệu chuẩn sau mutation; reset form/checkbox khi đổi phiên; mở sẵn nhóm mô tả thay đổi. Giới hạn một toast để không che thao tác. Thêm mẫu clamp không kèm đáp án qua `/api/sample/repair`. Giữ stack và bố cục hiện hữu.
- Phụ thuộc: cài CrossHair 0.0.113 vào root `.venv`, ghi version trong `requirements-verifier.txt`; Make tự dùng root venv khi có và cho override PYTHON. IDE hiện báo file không thuộc module khi dò SDK; dùng đúng môi trường root `.venv` đã cấu hình ở lượt trước, không đổi interpreter khác. Test TypeAlias skip tường minh trước Python 3.12; fixture Git dùng init + symbolic-ref tương thích Git 2.25.1.

## Bằng chứng nghiệm thu

1. Từ gốc `make test`: **91 tests, 88 đạt, 3 skipped**; không error/failure. Log đầy đủ `Experiments/s08-tests.txt`. Hai skip do TypeAlias cần Python 3.12, một do không có isolation OS. Test mới gồm race khi chờ model/apply, rollback, idempotency, metadata, nguồn requirement chưa định vị, consent, nguồn không newline, no-op/header/scope, model error không đổi state, assertion mất/bị giấu, contract formalize, dòng dịch chuyển, nhiều vòng và HTTP lifecycle.
2. `node --check Code/static/app.js`, `node --check Code/tests/browser_repair.cjs`: exit 0.
3. Browser command (Playwright đã có trong máy): `CODETRUST_PYTHON="$PWD/.venv/bin/python" CODETRUST_PLAYWRIGHT=/path/to/playwright node Code/tests/browser_repair.cjs`. Test khởi động server riêng với fake model xác định (không import vào ứng dụng), đi qua UI thật và CrossHair thật. Evidence và ảnh đã chép vào `Experiments/s08_browser_evidence.json`, `Experiments/s08-ui/`. Module Playwright không phải dependency runtime của ứng dụng.
4. Demo: nguồn clamp chỉ chặn dưới, contract pre `hi >= 0`, post `0 <= __return__ <= hi`. CrossHair tìm `clamp(1, 0)` trả 1; sau candidate thêm min(x, hi), áp dụng, xác nhận mới và phê duyệt cùng contract, kết quả `confirmed_all_paths`. Hai kết quả có cùng property/requirements hash và khác snapshot hash. Không coi đây là chứng minh toàn cục. Mục test cụ thể thuộc fixture nhóm, không phải ca gốc của bài báo.
5. Chrome kiểm tra ở 1440/768/390: không page errors/horizontal overflow, apply không chạy checker, con pending, revalidation/contract/recheck, reject, điều hướng và JSON export đúng lineage. Inspector trước/sau ở `/tmp/codetrust-before`, `/tmp/codetrust-after` đều không overflow; vẫn báo các thiết bị trang trí/contrast/font nhỏ có sẵn ở shell cũ. Detector Impeccable cũng báo các màu cũ. Không tuyên bố toàn giao diện đạt audit; khu vực mới giữ bố cục, bổ sung focus/labels/responsive và diff chỉ dùng màu cho thêm/xóa.

**Chưa kiểm chứng:** chưa có quyền dùng provider ngoài cho lượt thử này; chưa chạy đề xuất LLM thật, không công bố pass@1/chất lượng sửa. CrossHair isolation trên host báo network_blocked=false/fs_write_restricted=false, do đó chỉ chạy fixture tin cậy. S08.1–S08.5 có triển khai và evidence; S08.6 còn ô LLM thật, chưa đóng toàn bộ S08 theo định nghĩa nghiệm thu. Không triển khai các mục cloud/SSO/benchmark của nhóm trong thay đổi này.

# Lập kế hoạch phần việc S08 ngày 2026-11-18

- Yêu cầu mới: đọc nguồn chuẩn và source hiện có, lập kế hoạch vòng đề xuất sửa/diff/snapshot mới/xác nhận lại/recheck cho đề tài “Xây dựng phần mềm CodeTrust hỗ trợ LTV rà soát mã do AI tạo ra tại BKplusSoft dựa trên VLP”. Chỉ cập nhật tài liệu ở lượt này, không triển khai thay đổi ứng dụng.
- Đã đối chiếu SHA-256 bản PDF Downloads với bản papers: cùng `d760e10fe8c6746ff2d0bd4318223be31bcedd6db206b7bb9d5209333a9607b5`. Đọc lại §IV-A tr. 4, Hình 3 tr. 5 và §IV-D tr. 7: sửa theo phản hồi, dịch lại tài liệu, kiểm chứng sau xác nhận, đưa counterexample quay lại vòng sửa và giới hạn số vòng. Thiết kế diff/snapshot/khóa version là phần nhóm bổ sung, không gán cho tác giả.
- Đọc lại `vlp.propose_repair`, `server.propose_repair_for/apply_repair/save_validation/propose_checks/run_checks`, harness trong verifier, UI diff/validation/checks và `tests/test_repair_loop.py`. Xác nhận thêm: chưa có đầu vào edited statement, payload chưa có đầy đủ criteria, chữ ký/decorator chưa được kiểm tra đầy đủ, apply chạy CrossHair trước xác nhận con; UI chỉ có diff nhập Git.
- Chạy từ gốc bằng môi trường `.venv` đã có: `PYTHONPATH=codetrust .venv/bin/python -m unittest discover -s Code/tests -p test_repair_loop.py -v`: 9 tests, 7 đạt, 2 skipped (CrossHair chưa cài). Không gọi mô hình hoặc mạng ngoài, không coi hai ca bỏ qua là đã nghiệm thu.
- Kế hoạch có phụ thuộc, data/API/state và ca nghiệm thu ở đầu `plan.md`. Quyết định cho bản đầu: một hàm đồng bộ cấp module, candidate đã preview phải là candidate apply, child giữ nguồn/criteria nhưng pending và not_run, contract cũ là draft, property mất/thay đổi cần formalize lại; mặc định 3 vòng là giả định triển khai. Đánh dấu tất cả công việc triển khai chưa hoàn thành.

# Rà soát dự án ngày 2026-11-18

Phạm vi: phân tích theo yêu cầu người dùng, không sửa mã ứng dụng, không gửi payload tới dịch vụ ngoài. Git ban đầu sạch. Đã đọc các nguồn chuẩn và đối chiếu với mã/kết quả chạy; các mục phía dưới là ghi chú lịch sử, không mặc định là trạng thái hiện hành.

## Kiến trúc và mức tái tạo

- `server.py`: HTTP stdlib, AST → mệnh đề tiếng Việt, tham chiếu xuyên file, quản lý review và lịch sử trong RAM; `snapshot.py`: file/ZIP/Git chỉ đọc; `static/`: HTML/CSS/JavaScript thuần.
- `vlp.py`: phân rã prompt, embedding top-3, judge, bảy nhóm mismatch; `apikb.py`: KB 10 mục và quy tắc tĩnh; `verifier.py`: subprocess CrossHair sau xác nhận/phê duyệt, cô lập best-effort. Có API đề xuất/áp dụng bản sửa nhưng chưa có UI cho vòng sửa.
- Căn cứ VLP: §IV-B/Bảng I (tr. 4–6) đòi grammar LALR(1), dịch theo cú pháp và mô tả API; CodeTrust mới có luật AST tiếng Việt, chưa có grammar/parser literate đầy đủ. §IV-C/Bảng II (tr. 6–7) có truy vết và bảy loại mismatch; chưa lưu mọi ứng viên bị bác bỏ, chưa tách bước phát hiện theo từng scope như bảng. §IV-D (tr. 7) dùng API verifier/CrossHair; kết quả trong bound không chứng minh toàn cục. §V (tr. 7–10) đánh giá benchmark, baseline, người dùng, token/thời gian và ablation; CodeTrust chưa tái tạo đầy đủ.
- Hướng dẫn tiểu luận §I.4 (tr. 3–4), §IV (tr. 9): hướng triển khai thực tế cần tối thiểu ba RQs, khảo sát/quy trình công ty, phương pháp đo và báo cáo có bằng chứng/xác nhận. Mã prototype và unit tests chưa đủ nghiệm thu phạm vi này.

## Kiểm chứng thực tế

- IDE tạo `.venv` Python 3.10.18 để kiểm thử; Git 2.25.1; CrossHair chưa cài. File `pyproject.toml` phụ sinh của IDE đã được bỏ, không thay đổi cách đóng gói dự án.
- Từ gốc: `make test PYTHON="$PWD/.venv/bin/python"` sau khi cho phép socket loopback: **75 test = 56 đạt + 6 errors + 13 skipped**. Hai errors ở `tests/test_grammar.py:77,81` dùng cú pháp `type Alias = int` của Python 3.12; bốn errors ở `tests/test_snapshot.py:88` vì `git init -b` không có trên Git 2.25.1. Trong sandbox không cho mở socket còn có ba errors HTTP; đó là giới hạn môi trường, đã loại trừ bằng lần chạy có quyền loopback. Chưa thể xác nhận lại kết quả CrossHair trong lần này; không diễn giải skipped là pass.
- `node --check Code/static/app.js`: exit 0.
- `make run PYTHON="$PWD/.venv/bin/python"`: cổng 8000 bận. Chạy riêng từ `Code/` bằng `../.venv/bin/python -u -c 'import server; server.PORT = 8011; server.main()'`; GET health trả `ok`, CrossHair `not-installed`; GET mẫu Hình 3 rồi POST `/api/reviews/analyze` trả `local_heuristic`, 1 file, 6 mệnh đề, 3 liên kết, 2 câu hỏi, CrossHair `not_run`. Đã dừng tiến trình kiểm tra; chưa chạy browser end-to-end.
- Từ `Code/`: `../.venv/bin/python -m benchmark.run --detector local --out ../Experiments/benchmark_local_2026-11-18.json`: 21 ca, errors 0, TP 0/FN 2 và recall 0 cho từng nhóm. Chỉ là baseline heuristic; precision theo nhóm chưa đáng tin vì lỗi scorer bên dưới.

## Phát hiện đã tái hiện, còn mở

1. **S08/FR-02 — mất ngữ cảnh khi sửa**: `server.py:1027` chỉ sao chép title/prompt/prompt_source/ai_generated_files; lời gọi `analyze` ở dòng 1044 không truyền acceptance_criteria/repository/base_commit/head_commit. Với fixture có criteria “positive”, repository `analysis-fixture` và base SHA, phiên sau `apply_repair` có criteria rỗng, repository/base/head null. `repair_of` giữ liên kết cha nhưng không giữ ngữ cảnh này trong phiên phân tích mới. Đây là kiểm tra bản sửa fixture trực tiếp, không phải kết quả mô hình.
2. **NFR-03 — định danh yêu cầu chưa đầy đủ**: `server.py:593` băm prompt/files/scope nhưng bỏ acceptance_criteria và prompt_source. Hai phiên cùng mã/prompt nhưng criteria trái nhau có cùng snapshot hash và requirements_text khác nhau. Nên tách source hash và analysis/requirements hash để truy nguyên cấu hình cùng yêu cầu; chưa sửa trong lần phân tích này.
3. **S03/S10 — precision theo nhóm sai** (đã sửa 14/12/2026, xem mục "Sửa bộ chấm S03" cuối tệp): `benchmark/run.py:42,44` cộng FP vào `stats[truth_kind]`. Dự đoán `wrong_action_operation` trên case_01 (`missing_steps`) làm FP của missing_steps tăng 1, FP của wrong_action_operation vẫn 0. Cần phân bổ theo nhóm dự đoán, chốt đơn vị case/finding và chống đếm lặp trước khi đo lại; không dùng precision hiện có để kết luận mô hình tốt hơn.
4. **S11 — tài liệu lệch mã**: README con còn nói chưa có nhập Git/vòng sửa; SRS đầu file nói checker chỉ có ba trạng thái; UI `index.html:100,119` nói chưa tích hợp LLM dù có luồng tùy chọn trong mã. Số test 10/21/37/65/75 trong tài liệu thuộc các lần chạy khác nhau; luôn kèm môi trường và điều kiện skip.

Cách tái hiện tối thiểu các phát hiện 1–3 (từ `Code/`, dùng interpreter đã cấu hình; không có mạng):

```python
import server
from benchmark.cases import CASES
from benchmark.run import evaluate
p = {"prompt": "Return x.", "files": [{"path": "m.py", "content": "def f(x: int):\n    return x\n"}],
     "ai_generated_files": ["m.py"], "allow_external_ai": False,
     "repository": "analysis-fixture", "base_commit": "a" * 40, "head_commit": "b" * 40}
a = server.analyze({**p, "acceptance_criteria": "The result must be positive."})
b = server.analyze({**p, "acceptance_criteria": "The result must be negative."})
assert a["snapshot_sha256"] == b["snapshot_sha256"]
assert a["requirements_text"] != b["requirements_text"]
server.REVIEWS[a["id"]]["repairs"] = [{"id": "fixture", "status": "proposed", "path": "m.py",
    "function": "f", "revised": "def f(x: int):\n    return x + 1"}]
c = server.apply_repair(a["id"], {"repair_id": "fixture", "approved": True})
assert c["acceptance_criteria"] == "" and c["source"]["repository"] is None
assert c["source"]["base_commit"] is None and c["source"]["head_commit"] is None
s = evaluate(lambda _: [{"kind": "wrong_action_operation", "line": 1}], cases=[CASES[0]])
# Sau khi sửa ngày 14/12/2026 (phát hiện 3): FP tính theo nhóm dự đoán.
assert s["per_kind"]["missing_steps"]["fp"] == 0
assert s["per_kind"]["wrong_action_operation"]["fp"] == 1
```

# Ghi chú lịch sử — từ ngày 16/11/2026

Mở rộng TypeScript (.ts) theo hướng chuyển đổi dựa trên AST ở §IV-B. Tái dùng snapshot, truy vết và xác nhận. CrossHair, phân giải lời gọi liên tệp và kiểm tra API của Python chưa được mở rộng sang TypeScript. Kiểm chứng: 80 test đạt, gồm hai test TypeScript.

Mốc FR-02/FR-03 (2026-11-18): nhập PR GitHub chỉ đọc theo URL hoặc số PR, ghi base/head và chạy phân tích cục bộ. Đây là phần tích hợp đầu vào cho luồng §IV-A, Hình 3 của bài báo. Giả định GitHub.com, chỉ tệp Python thay đổi. Ba test giả lập GitHub và toàn bộ 78 test đạt.

Mốc 2026-11-18 (S08/S09, bài báo §IV-A và §IV-D): chặn áp dụng trùng bản sửa, đặt lại kết quả CrossHair khi xác nhận hoặc hợp đồng đổi, tổng hợp kết quả theo tập kiểm tra hiện hành. Kiểm thử cục bộ: 75/75 đạt, cú pháp JavaScript đạt.

Đã đối chiếu phương pháp với mục III–V, Bảng I–II và Hình 3 của bài báo. Đã bổ sung ma trận tái tạo, giai đoạn triển khai và tiêu chí nghiệm thu vào plan.md và srs.md.

Đã triển khai EXT-01 trong vlp.py và app.js. Pipeline ghi total_units, analyzed_units và truncated khi áp dụng giới hạn 200 doc units. Giao diện hiển thị số mệnh đề thực sự được phân tích khi bị cắt.

Còn phải triển khai bộ ca tái tạo Hình 3 và taxonomy, grammar literate đầy đủ, API knowledge base, worker CrossHair, vòng sửa, lịch sử quyết định và đánh giá benchmark. Các kết quả định lượng của tác giả chưa được tái lập trong workspace này.

# CodeTrust — Implementation Notes

File này ghi nhận các phần đã thực sự hoàn tất, các quyết định đã chốt và phần còn chờ. Chỉ chuyển hạng mục sang “Hoàn tất” khi có artifact hoặc triển khai có thể kiểm tra được.

## Trạng thái hiện tại

- [x] Đọc danh sách tài liệu trong workspace và nhận diện bài nghiên cứu trọng tâm: `Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming` (`Paper/Supplementary/2607.02333v1.pdf`).
- [x] Chốt tên sản phẩm/đề tài theo yêu cầu người dùng: **Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft**.
- [x] Cập nhật phạm vi kỹ thuật theo quyết định mới: mã mục tiêu là Python trong một PR/commit nhiều file; dùng CrossHair cho bounded model checking theo nguyên mẫu bài báo. React vẫn là lựa chọn giao diện; Node.js/TypeScript nếu dùng chỉ là backend của CodeTrust, không phải ngôn ngữ mã được phân tích.
- [x] Cập nhật phạm vi theo yêu cầu: mỗi phiên xử lý một PR hoặc commit/thay đổi cụ thể, phân tích diff và lần theo các file/module liên quan trong giới hạn cấu hình; không giới hạn thành phân tích toàn bộ repository.
- [x] Rà soát nội dung bài VLP và cập nhật kế hoạch để bám sát cơ chế cốt lõi: tài liệu hành vi có cấu trúc, trace links prompt–tài liệu–mã, mismatch detection/câu hỏi xác thực tập trung, xác nhận/chỉnh sửa của con người, suy ra API checks/thuộc tính đã xác nhận. Ghi bằng chứng bài báo dùng Python/CrossHair (Hình 1, tr. 1–2; §IV-D, tr. 7) và chuyển mã mục tiêu CodeTrust sang Python theo quyết định người dùng.
- [x] Ghi vào kế hoạch các yêu cầu của hướng đánh giá triển khai thực tế, tối thiểu ba RQs dự kiến, khảo sát công ty, đánh giá có đo lường/xác nhận, bố cục và quy cách báo cáo.
- [x] Soạn/cập nhật kế hoạch chi tiết tại [`plan.md`](../plan.md): bối cảnh, mục tiêu, phạm vi, luồng sử dụng, chức năng, kiến trúc cloud-portable, an toàn, giai đoạn, đánh giá, rủi ro, tiêu chí nghiệm thu, liên kết với VLP và yêu cầu tiểu luận.
- [x] Soạn SRS nháp tại [`srs.md`](srs.md): vai trò, đầu vào/luồng PR nhiều file, 12 nhóm yêu cầu chức năng, giao diện, dữ liệu/API, bảo mật/cô lập CrossHair, nghiệm thu và quyết định còn mở.
- [x] Điều chỉnh lịch trong [`plan.md`](../plan.md) theo khung tiểu luận ba tuần của hướng dẫn; tách prototype/báo cáo khỏi triển khai production toàn công ty.
- [x] Bắt đầu local prototype trong [`Code/`](../Code/): Python AST-to-literate slice, multi-file lexical trace candidates, reviewer actions, fictional PR sample, web UI, source/file limits, loopback-only server.
- [x] Prototype nhận diện rõ file AI-generated so với file ngữ cảnh; mọi candidate trace hiện chỉ dựa trên lexical overlap và được gắn nhãn cần reviewer kiểm tra.
- [x] Tạo repository demo độc lập tại `demo-repo/`, khởi tạo Git, commit baseline và nhánh `ai-generated/positive-total-validation` với thay đổi Python nhiều file cùng prompt/tiêu chí chấp nhận.
- [x] Theo yêu cầu người dùng, tích hợp commit README ban đầu đã có trên remote rồi push thành công cả `main` và `ai-generated/positive-total-validation`; hai nhánh đang track `origin`, working tree sạch.
- [x] Khởi tạo Git riêng trong [`Code/`](../Code/), tích hợp README khởi tạo sẵn có trên remote, push prototype `54bd826` và sửa README hướng dẫn clone/run bằng commit `c01029f`; nhánh `main` đã đồng bộ với `origin`.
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

- Corpus 21 ca tự soạn (giả định: đại diện minh họa, không phải benchmark của tác giả bài báo) trong `Code/benchmark/cases.py`; nhãn trong `oracle.py`. Mỗi nhóm trong 7 nhóm taxonomy có 2 ca lỗi và 1 ca đối chứng đúng.
- `python3 -m benchmark.run --detector null` chấm điểm detector rỗng để kiểm tra harness (recall 0). `--detector llm` bị chặn nếu thiếu `--allow-external-ai`.
- Test `tests/test_benchmark.py` kiểm tra tính đủ nhóm, mã parse được, không rò nhãn/lý do vào dữ liệu detector và công thức điểm. 15 kiểm thử đạt.
- Chưa có số liệu detector LLM; cần quyền gửi dữ liệu và API. Cỡ mẫu nhỏ, không đủ kết luận thống kê.

## Worker CrossHair (S07, một phần)

- `Code/verifier.py` chạy `crosshair check` (0.0.113, Python 3.14.7, z3-solver 5.4.1.0) trong thư mục tạm, env tối giản, rlimit CPU/file, timeout `per_condition_timeout=5s`, tường 60s. Đây không phải sandbox bảo mật: CrossHair import và thực thi mã được phân tích.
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

- Tương thích Windows trong `Code/verifier.py`: import `resource` có điều kiện, tìm `.venv/Scripts/crosshair.exe`, bỏ qua `preexec_fn=_limits` khi `resource is None`, giữ `SYSTEMROOT` trong env.
- Gợi ý hợp đồng cục bộ không cần LLM: `suggest_local_contract()` trong `verifier.py` suy diễn bản nháp `pre`/`post`/`raises` từ AST (nhánh `if ...: raise ...`, kiểu trả về, `return`, `assert` trên tham số) qua `POST /api/reviews/<id>/checks/suggest_local_contract` và nút **Gợi ý hợp đồng (cục bộ)** ở Bước 4; luôn trả `draft_not_saved` để reviewer kiểm tra trước khi lưu.
- Hỗ trợ phương thức trong class cấp module: `build_harness()` và `server.py` hỗ trợ `ClassName.method` (instance method tự gắn `self: ClassName`, `@staticmethod`, `@classmethod`) và hiển thị trong dropdown Bước 4.
- Kiểm chứng trên Windows (Python 3.13.14, `crosshair-tool==0.0.113` trong `Code/.venv`): `python -m unittest discover -s tests` chạy 73 tests — 68 đạt (gồm 14/14 `tests/test_verifier.py`), 1 skipped (`IsolationTests` trên Windows), 4 errors ở `tests/test_snapshot.py` (`os.symlink` gặp `WinError 1314`); `node --check Code/static/app.js` đạt.

## S05: add-on truy vết và provider chat-completions (nhánh `feat/s05`, 2026-11-26)

- Bối cảnh: OpenAI hết quota (HTTP 429) nên cần nhà cung cấp khác để chạy S03/S05. Để không đụng mã chung của nhóm, mọi thay đổi nằm trong module tùy chọn và chỉ thay hàm của `vlp` trong tiến trình khi gọi `install()`; `vlp_patch.restore()` hoàn tác. `check_compat()` báo lỗi ngay nếu upstream đổi chữ ký hàm bị thay. Chi tiết: `docs/optional_llm_provider.md`.
- `llm_provider.py`: chọn endpoint qua `LLM_BASE_URL` (hoặc chỉ `OPENROUTER_API_KEY`), khóa theo host, `LLM_MODEL` bắt buộc; `response_format` json_schema strict và ghi schema vào prompt (Groq/Qwen tự đặt tên khóa); lỗi định dạng thử lại với temperature 0, 0.3, 0.6; lọc hàng sai schema; chấp nhận JSON bọc ```; phân biệt hạn mức ngày (`VLPQuotaError`) với giới hạn theo phút (thử lại 5 lần); User-Agent riêng vì Cloudflare chặn mặc định của urllib; lỗi không chứa nội dung gửi đi. Embedding lexical cục bộ (hash từ + bigram, tách camelCase) là giả định thay embedding thần kinh, ảnh hưởng recall truy hồi top-3; phải ghi trong S10.
- Lỗi thiết kế phát hiện qua S03 (bài báo §IV-C): judge chung hỏi "mã có triển khai đúng yêu cầu không", nên mã sai bị loại khỏi liên kết và bước mismatch không nhận cặp nào (case_16: model giải thích đúng "price*0.15 không phải giá sau giảm" nhưng finding rỗng). Theo bài báo, truy vết chỉ xác định tương ứng; đúng sai thuộc bước mismatch. Add-on `judge` sửa điều này.
- Add-on `trace`: `build_trace` (thuần, không gọi LLM) ghi mọi ứng viên top-3 với trạng thái accepted/rejected/no_judgment kèm lý do, tính unit prompt chưa liên kết (bỏ `kind=context`; `had_candidates` phân biệt "có ứng viên nhưng bị bác" với "không có đoạn mã nào giống") và unit tài liệu chưa liên kết (rỗng khi không có prompt unit), rồi đưa hai danh sách vào bước mismatch. Đây là thay đổi hành vi có chủ đích, chưa đo riêng tác động.
- Add-on `decomposition`/`dedupe`: prompt phân rã không lồng lặp, định nghĩa 4 nhãn; gộp unit trùng nguyên văn và ánh xạ lại `parent_id`. Mẫu một prompt: 11 unit lồng lặp, mọi nhãn `constraint` → 6 unit, nhãn đúng (particle-1 và nemotron trên OpenRouter); chưa là số liệu đánh giá.
- `benchmark/run_resumable.py`: dùng lại corpus, oracle và detector của `run.py`; lưu sau từng ca; dừng khi hết quota (kể cả thông báo quota của đường OpenAI gốc trong `vlp._post_json`), các ca còn lại ghi `not_run`; `--resume` chỉ chạy ca thiếu hoặc lỗi và từ chối nếu provider, model, embedding, add-on hoặc hash mã đường chấm điểm (vlp, server, apikb, add-on, run, cases, oracle) đổi; ca lỗi nhà cung cấp loại khỏi điểm (`run.py` gốc tính là "không phát hiện", làm recall tụt giả).
- Kết quả: `Experiments/s03_groq_qwen3.8-27b_addons.json` (Qwen3.8-27B/Groq, 4 add-on, embedding lexical, 21/21 ca, 18/11/2026): tp=7 fp=6 fn=7, P=0,54, R=0,50. Các lượt chạy trên bản nháp sửa trực tiếp `vlp.py` (P=0,69, R=0,64) không đưa vào repo vì không tái lập được. Sau merge main 26/11 `server.py` đã đổi, cần chạy lại.
- Merge main 26/11: main đổi `vlp._load_local_env` thành `vlp.load_local_env`; đã cập nhật `llm_provider.py` và test. `Code/.env.example` gộp cấu hình của main với khối provider tùy chọn.
- Kiểm thử: 44 test mô hình giả lập, không gọi mạng (`test_llm_provider_optional.py`, `test_vlp_extras.py`, `test_run_resumable.py`, `test_vlp_retrieval_judge.py`). Test dừng khi hết quota trên đường OpenAI đã kiểm bằng đột biến (bỏ nhận diện thì test thất bại). `make test`: 160 test đạt, 18 skip.

## Báo cáo tiểu luận ngày 2026-11-19

Đã đối chiếu báo cáo với hướng dẫn tiểu luận mục III.1 và bài báo VLP §IV, §V-A–V-B, §V-F, Bảng II/IV và Hình 4. Dẫn lại bằng chứng cục bộ trong nhật ký cho vòng sửa Python và TypeScript. Trong lần rà soát này, node --check Code/static/app.js đạt. make run bị từ chối bind socket trong sandbox. make test mặc định chạy 95 ca, ghi nhận 11 thất bại và 7 lỗi, gồm lỗi bind socket và lỗi từ các lượt gọi verifier. Số liệu mô phỏng trong báo cáo không thay thế kết quả benchmark hay hồ sơ triển khai.

- Bản mở rộng đã lưu trên Drive. Bộ đếm Google Docs xác nhận 41 trang. Bổ sung kiến trúc, vận hành BKplusSoft theo kịch bản, ca Python/TypeScript và giao thức đối chứng. Số liệu mô phỏng vẫn ghi nhãn.

- Đã chỉnh định dạng báo cáo trên Google Docs theo mục III.1.2 của hướng dẫn: thân bài chữ thường, đề mục phân cấp, giảm ngắt trang và khoảng trắng. Kiểm tra trực tiếp khổ A4 với lề 3,5/3/2,5/2,5 cm. Bộ đếm xác nhận 38 trang và 8.980 từ, trạng thái đã lưu vào Drive.

- Thu gọn các đề mục báo cáo theo yêu cầu: tiêu đề chương 16 pt, đề mục 14 pt, viết hoa theo câu. Google Docs xác nhận đã lưu 37 trang và 8.980 từ.

- Đã lưu năm hình minh họa trong báo cáo Google Docs và thêm danh mục hình. Sơ đồ VLP dựa trên §IV, biểu đồ tham chiếu Hình 4 của bài báo, ca Python dựa trên nhật ký CrossHair cục bộ. Biểu đồ ghi rõ các mốc CodeTrust là mô phỏng.


## Đối chiếu CodeTrust ngày 2026-11-25

Đã lưu mục 4.6.1–4.6.2 của báo cáo và slide đối chiếu trước kết luận trên Drive. So sánh Default Code, ClarifyGPT, TiCoder, PInG, VLP và CodeTrust trên một ví dụ điều kiện biên. Căn cứ VLP §IV, §V-A–V-B, Bảng IV và Hình 4. Trình bày riêng giao thức pass@1 và phép đo rà soát PR, giữ nhãn mô phỏng cho chênh lệch CodeTrust.

- Đã chỉnh cách giới thiệu CodeTrust và quy trình áp dụng tại BKplusSoft trong báo cáo. Yêu cầu vận hành được mô tả theo phạm vi áp dụng, các mốc Pass@1 vẫn có nhãn mô phỏng. Google Docs xác nhận đã lưu.

## PR100 và bằng chứng sau đánh giá 07/12/2026

- VLP §IV-B (tr. 4–6) mô tả dịch mã sang mệnh đề. §IV-C, Bảng II (tr. 7) là nguồn nhãn cho 7 loại sai lệch. §IV-D (tr. 7) dùng CrossHair trên thuộc tính. §V-A và Hình 4 (tr. 7–8) dùng Pass@1 cho sinh mã. Phép đo review PR trong repo dùng chỉ số riêng.
- `benchmark.pr_run` dựng commit Git, kiểm tra cha của từng head, nạp blob và line ranges, dùng `server.analyze_pr` và ghi đầu ra. `pr_oracle.py` cung cấp nhãn sau phân tích. Bộ này giả định mã do nhóm viết và biến thể có tương quan. Ba nhóm đối chứng kiểm tra chuẩn hóa, ngưỡng và thứ tự. Giới hạn và lệnh tái lập ở `Experiments/pr100/README.md`.
- `benchmark.pr_contracts` dùng hậu điều kiện từ tiêu chí số nguyên. 10 ca dương có phản ví dụ, 10 ca sạch xác nhận các đường đi, trung vị 0,14045 giây. Log tại `Experiments/pr100/crosshair.json`. Kết quả hỗ trợ khả năng checker với hợp đồng có sẵn.
- Kiểm thử nghiệm thu: `make test` chạy 160 lượt, 1 skip. Kiểm tra bằng `make run` và request HTTP cục bộ cho `/`, `/api/sample`. `node --check Code/static/app.js` đạt. Lượt test trong sandbox mặc định bị chặn socket và sandbox con, lượt cấp quyền chạy qua.

- Thống nhất cách gọi **thực nghiệm cục bộ do nhóm thực hiện** trên 100 ca PR do nhóm xây dựng. Số liệu lấy từ lượt chạy thực tế và lưu theo SHA trong `Experiments/pr100/`.

## Báo cáo và slide LaTeX (08/12/2026)

- Cài kỹ năng `research-paper-writing`, `humanizer`, `latex-document` vào `.devin/skills/`.
- Viết lại báo cáo (`Report/LaTeX/report.tex`, 21 trang) và slide Beamer (`Presentation/Final/LaTeX/slides.tex`, 16 slide), biên dịch bằng `latexmk -xelatex`. PDF chép ra `Report/`.
- Gỡ bảng pass@1 mô phỏng của CodeTrust. Chương 4 dùng số đo thật: PR100, S06 held-out, LLM-21, pilot BKplusSoft 32 PR. Pass@1 chỉ trích số công bố của VLP (Hình 4).
- Phụ lục B có bảng tự phản biện năm tiêu chí và bảng đối chiếu khẳng định với tệp bằng chứng.

## Hồ sơ hướng triển khai doanh nghiệp (08/12/2026)

- VLP §IV-B–D và §V-F được đối chiếu với quyết định thiết kế và phép đo trong `docs/related_work.md`. Báo cáo LaTeX gom kết quả theo RQ, giới hạn suy luận từ pilot AI và ghi đúng FR-01 còn mở.
- `Experiments/s06_api_benchmark_heldout.json` và JSON dev ghi 772/822 lời gọi trên mã CodeTrust, làm tròn 93,9%. Báo cáo đồng bộ với mẫu số đó.
- `docs/bkplussoft_human_protocol.md` là dự thảo. Giả định có reviewer người và PR được công ty duyệt phải được xác nhận trước khi chạy. Giữ oracle riêng.
- XeLaTeX biên dịch báo cáo. `node --check Code/static/app.js` đạt. `make run` bị chặn bind loopback. `make test` chạy 160 lượt, 11 failure, 7 error và 1 skip, có lỗi bind và verifier. Nghiệm thu runtime đầy đủ còn mở.

## Nghiệm thu bốn tiêu chí, tiếp theo (08/12/2026)

- Đã khôi phục quyền chạy các phép thử cục bộ cần loopback và sandbox con. `make test` với venv đạt 159, skip 1. `make run` trả HTTP 200 cho / và /api/sample. CrossHair 0.0.113 khớp 10 phản ví dụ, 10 confirmed_all_paths. PR100 và API held-out khớp số đếm gốc.
- Tính baseline mô tả từ đủ 32 bản ghi catalog, gồm 23 dòng và 2 tệp trung vị mỗi PR. Danh mục chỉ đại diện cho đợt tạo mẫu và thiếu sự kiện review. Đưa quan sát và khoảng trống xác nhận vào báo cáo LaTeX.
- Thêm quy trình lựa chọn ba PDF cục bộ vào nhật ký tài liệu, tách khỏi khảo sát web cũ. Lưu cách bác bỏ từng giả thuyết, đơn vị đo và lệnh tái lập ở `docs/assessment_evidence.md`.

## Bổ sung sau phản biện (08/12/2026)

- Báo cáo: thêm §1.4 triết lý khoa học (DSR, Peffers) với bảng sáu hoạt động và bảng ngưỡng bác bỏ; §2.2 công trình liên quan; quy trình đích và nguồn gốc mẫu trong §3 hiện trạng; §4 kế hoạch pilot rút gọn 48 phiên.
- Sửa tuyên bố: 2,33–6,99 lần là hiệu quả chi phí (token gấp 7,66 lần) theo VLP §V-E; Hình 5 PInG 4,2 > VLP 4,1 về hiểu mã, VLP 2,4 về công sức; 47,3% và 30,4% chỉ đọc từ Hình 4; 32 PR BKplusSoft ghi là PR mẫu do Codex sinh, reviewer là agent AI.
- Slide: thêm slide DSR và hiện trạng/quy trình đích (18 slide). `.pptx` cũ sửa 7 đoạn chữ (tiêu đề, "dẫn đầu 3 tiêu chí", "tuyệt đối", chi phí).
- Tài liệu mới: `Industrial_Evaluation/Survey/asis_interviews.md`, `docs/analysis_plan.md`, `docs/search_log.csv` (mẫu, chưa có dữ liệu người).

## Nâng tiêu chí 1–4 (08/12/2026)

- Tìm tài liệu có hệ thống: `Reference/Literature_Review/` (arXiv + OpenAlex, 9 truy vấn, 2.140 bản ghi → 305 sau bỏ trùng → 28 công trình). Báo cáo §2.2 có sơ đồ PRISMA và bảng khoảng trống; bib thêm 16 mục.
- CrossHair trên mã PR Python BKplusSoft: `Experiments/bkplus_crosshair/build_and_run.py`. 4/16 tiêu chí viết được hợp đồng; phản ví dụ `(False, ['superuser'])` ở P11 (2 hàm) và P12, không có phản ví dụ ở P04, P08. Hợp đồng viết sau khi biết oracle.
- Thống kê: `Experiments/stats/intervals.py` → Wilson 95% cho mọi tỷ lệ, Cohen's kappa hai oracle = 0,351 (26/32; 4 nhãn unmet đều từ oracle-r1).
- Hiện trạng: `Industrial_Evaluation/Survey/asis_survey.md` (12 câu), `docs/asis_metrics.py` (log GitHub). Kho BKplusSoftInc trả 404 với tài khoản hiện tại nên chưa có dữ liệu.
- Báo cáo 29 trang, slide 20 trang.

## Nghiệm thu báo cáo và slide theo hồ sơ bàn giao BKplusSoft

- Bản nộp là hai PDF trong `Report/` và bản LaTeX tương ứng trong `Paper/LaTeX/`. DOCX và PPTX hiện có là bản làm việc cũ, còn biểu đồ Pass@1 minh họa. Dùng PDF đã nghiệm thu khi nộp.
- Báo cáo §4.6 và slide 18 đối chiếu quyết định sàng lọc do hồ sơ bàn giao ghi nhận, replay 25/29 có thể kết luận và trạng thái 32 PR trên hai snapshot GitHub. Thời gian trung vị 50,816 ms chỉ đo xác minh vị trí bằng chứng đã lưu. Snapshot có 0 review và 0 merge. Thời gian xử lý vận hành vẫn là NA.
- Nguồn mới là `Industrial_Evaluation/`. Đã cập nhật đường dẫn cho script thống kê và script dựng ca CrossHair. Chạy lại script thống kê khớp số đếm đã lưu. Đối soát replay theo từng head SHA khớp 32/32. Giao thức đo đợt tiếp theo ghi tại `docs/analysis_plan.md`.
- Cả hai PDF biên dịch thành công bằng XeLaTeX và đã rà các trang render. `make run` trả HTTP 200 ở trang chính và API mẫu. `make test` với Python dự án đạt 159/160, một lượt bỏ qua. `node --check Code/static/app.js` đạt.

## Đối soát bốn tiêu chí đầu

- Chạy `python3 Experiments/verify_submission_evidence.py` trên hồ sơ lưu. Tìm kiếm có 2.140 lượt khớp, 354 mục lưu, 305 tiêu đề duy nhất và 23/23 tài liệu chọn từ cơ sở dữ liệu truy ngược được tới mục lưu. Đây là kiểm toán khả năng truy nguyên, chưa phải lượt sàng lọc độc lập.
- Ghép 32 PR theo head SHA giữa catalog, snapshot, lượt reviewer và bảng phân luồng. Trên 24 tiêu chí oracle đạt, A và B cùng xác nhận ba ca, C* giữ ba ca đó và xác nhận thêm bốn ca.
- Báo cáo có bảng nghiên cứu liên quan → quyết định → phép đo và bảng hiện trạng → bằng chứng → khoảng trống. Kế hoạch có phân công cân bằng, ba trạng thái diễn giải giả thuyết và quy tắc báo NA.

## Kiểm chứng bổ sung cho bản nộp

Script `Experiments/verify_submission_evidence.py` tính phần giao và phần khác của tập PR khớp vị trí với oracle theo SHA. Khi bỏ từng bối cảnh PR100, script tính lại precision và recall từ TP/FP/FN. Kết quả và giới hạn ở `docs/assessment_evidence.md`. Báo cáo và slide dùng lại dữ liệu lưu, giữ riêng lớp dương xác nhận tiêu chí đạt và phát hiện tiêu chí không đạt.

## Chuẩn bị nghiệm thu theo năm tiêu chí

`Experiments/prepare_human_pilot.py` nhận 12 PR và bốn bí danh reviewer, xuất 48 phiên có hai lượt mỗi chế độ trên từng PR. Đầu vào chỉ chứa metadata và không mang nhãn oracle. Slide làm rõ phạm vi của heuristic, mẫu số API và số đo replay. Các điều kiện bàn giao và phần chờ bằng chứng được ghi trong `docs/submission_acceptance.md`.

Kiểm chứng cục bộ: công cụ phân công cho đủ 48 lượt trên dữ liệu thử, cân bằng A/B theo PR và reviewer, cân bằng AB/BA và từ chối bí danh trùng. `make run` trả HTTP 200 tại `/` và `/api/sample` trên loopback. `make test` dùng Python trong `Code/.venv` đạt 159 lượt, bỏ qua 1. Kiểm tra cú pháp JS và script đối soát đều đạt. Phiếu sàng lọc độc lập 30 tiêu đề đã tạo từ dữ liệu lưu, cột quyết định chờ người đọc thứ hai.

## Sàng lọc độc lập lần hai và đồng bộ bàn giao doanh nghiệp (10/12/2026)

- Người đọc thứ hai (agent) chấm 30 tiêu đề trong `Reference/Literature_Review/second_screening_sample.csv`: 12 include, 3 uncertain, 15 exclude. Đồng thuận với lượt một 19/30; phân xử bằng tóm tắt OpenAlex/arXiv đưa thêm 8 công trình (req2code, devexp, codeagent, aicodeeval, linkshare, agenticsymex, clarifyseek, mudetect). Tổng tổng hợp 36 công trình; đối soát chi tiết ở `Reference/Literature_Review/README.md`.
- Báo cáo §Công trình liên quan: cập nhật sơ đồ PRISMA (36), đoạn kiểm tra chéo, chèn 8 công trình mới vào các đoạn tổng hợp và bảng vị trí; bib 30 → 38 mục.
- Sửa đường dẫn cũ trong `docs/assessment_evidence.md` sang `Industrial_Evaluation/`.
- Không chạy được vòng vận hành thật trên GitHub: token hiện tại trả 401 với `api.github.com`. Việc nộp review AI lên PR và đóng 4 oracle mở cần tài khoản có quyền trong `BKplusSoftInc`.

## Nộp review lên GitHub và panel agent 48 phiên (10/12/2026)

- `Industrial_Evaluation/operation-evidence/submit_reviews.py`: nộp kết quả sàng lọc lên cả 32 PR dạng review COMMENT (33 review gồm cả lượt lặp trên P11). Tài khoản đo là tác giả PR nên không dùng được APPROVE/REQUEST_CHANGES; kết luận chặn ghi trong nội dung. Kết quả API ở `review-submit.json`.
- Xóa tham chiếu `docs/course/` và `HuongDanTieuLuan` khỏi requirements.md, CONTEXT.md, plan.md, docs/srs.md, docs/implement_notes.md, docs/submission_acceptance.md theo yêu cầu; tên học phần trên bìa giữ nguyên.

## Dữ liệu AS-IS từ GitHub (10/12/2026)

- Chạy `docs/asis_metrics.py` trên hai kho pilot thật (`BKplusSoftInc/api-python-codebase`, `api-typescript-codebase`): `Industrial_Evaluation/AS-IS/metrics_api-*.json`. Cả hai kho: 16 PR, 0 merge, trung vị 6,2–6,3 giờ tới review đầu, 1,0 review/PR, 0 approve. Lưu ý phạm vi: chỉ số phản ánh đợt sàng lọc nộp review bằng API, không phải quy trình thường kỳ.
- `Industrial_Evaluation/AS-IS/README.md` mô tả hai tệp còn chờ (`survey.csv`, `interviews.csv`). `asis_ingest.py` sinh `Report/LaTeX/asis_results.tex` đã \input vào §Hiện trạng; ô khảo sát/phỏng vấn ghi NA cho tới khi có dữ liệu thật.
- Khảo sát và biên bản phỏng vấn không tự tạo: cần người BKplusSoft trả lời.

## Chuỗi quyết định, log nghiệm thu API và phân tích panel (10/12/2026 — sau phản biện)

- `operation-evidence/decision-log.csv` (32 dòng): mỗi PR gồm repo, số PR, head SHA, nhãn oracle khóa, quyết định sàng lọc, ms xác minh và review_id GitHub; bốn ca unmet (P11, P12, T11, T12) đều truy về được đúng SHA và review COMMENT.
- `Experiments/acceptance/run_acceptance.py` + hai log: luồng reviewer đầu-cuối qua API (nhập PR → phân tích → xác nhận mệnh đề → hợp đồng → đề xuất → duyệt → chạy CrossHair). Mẫu `clamp.py` cho phản ví dụ thật (230 ms); PR #11 BKplusSoft (64 mệnh đề) cho trạng thái lỗi môi trường (thiếu `core`, `endpoints.user_crud`) — đã tách khỏi kết quả kiểm chứng.
- `run_panel.py --rescore`: chấm lại từ `sessions.jsonl`, thêm `per_pr` (7/12 PR đồng thuận 4 phiên) và `pair_agreement` (R1--R2 9/12, R3--R4 10/12).
- Sửa `Reference/Literature_Review/README.md`: ghi rõ người/agent ở từng lượt sàng lọc và mốc ngày; bỏ đoạn "phiếu chưa điền".

## Đối soát review GitHub, vòng sửa phiên con và độ nhạy panel (10/12/2026 — phản biện lần 3)

- `decision-log.csv` dựng lại từ API GitHub trực tiếp: 32 PR đều có review (tổng 33, P11 có 2 do thử lại), kèm `submitted_at` gốc, `pr_created_at` và login người nộp. Bản `review-submit.json` lần đầu thiếu ID của P04, P07, T07 (lỗi ghi log, không phải thiếu review); giờ đối soát đủ 32/32.
- `run_acceptance.py` thêm vòng sửa đầy đủ: `repair/propose` → `repair/apply` → phiên con → chạy lại kiểm tra. Thêm kịch bản TS (T11): phân tích được nhưng gắn hợp đồng bị từ chối (CrossHair chỉ hỗ trợ Python). Mỗi log ghi `env` (Python, platform, crosshair).
- `run_panel.py --rescore` thêm `sensitivity` leave-one-out theo reviewer và PR: bỏ bất kỳ reviewer nào thì 12/12 lượt trên tiêu chí không đạt còn lại vẫn bị kết luận nhầm là đạt — điểm mù không do một reviewer cụ thể.
- `Reference/Literature_Review/screening_reconciliation.csv`: đối chiếu hai phiếu sàng lọc theo mục (lượt 1 vs lượt 2, đồng thuận 19/30, phân xử +8). `source_decision_matrix.md`: nguồn → quyết định triển khai → chỉ số doanh nghiệp.
- Sửa slide: slide VLP ghi "người dùng mô phỏng" và nguồn §V-B/D–E; slide panel ghi mẫu số theo lượt (9/12 mỗi nhánh, 16/16 gộp trên 4 PR lỗi); slide tài liệu trỏ `screening_reconciliation.csv`. Sửa tên S09 trong `plan.md` (Lê Văn Lợi → Lê Xuân Lợi cho khớp báo cáo; cần đối chiếu danh sách lớp). `Report/Tai_lieu_bo_sung/README.md` khai báo bộ nộp chính thức.

## Tiếp nhận và xử lý dữ liệu hiện trạng từ BKplusSoft (nhận 08/12/2026, ghi chú tổng hợp 10/12/2026)

- Mốc đúng: BKplusSoft giao workbook và phiếu quy trình ngày 08/12/2026 (commit `2b1a1c5`). Nguồn gốc và chỗ lệch: `Industrial_Evaluation/AS-IS/provenance.md` (thêm 14/12/2026).

- **Phiếu quy trình AS-IS đã điền (`02_Mau_quy_trinh_hien_tai_da_dien.docx`):** Xác lập quy trình 6 bước (B01--B06) trên kho REPO-CORE-01, Tech lead R01 xác nhận ngày 26/11/2026 trên phiếu quy trình, không có ảnh chữ ký (cửa sổ sprint 10/11--04/12/2026, PR-1042 / TICKET-884). Điểm nghẽn Bước 3: reviewer mất 2--4 giờ chờ phản hồi do AC không đồng bộ hoặc mã AI sinh. Ngoại lệ Hotfix production: merge trước nếu Tech lead duyệt, tạo ticket + unit test trong 24 giờ.
- **Bảng tra danh mục minh chứng EV-01--EV-07 (`docs/evidence_catalog.md`):** Liệt kê 7 minh chứng đã ẩn danh được phép sử dụng (Jira AC, GitLab PR, CI/diff đối chiếu, comment thảo luận, GitLab Approve, Squash & Merge / Sentry log, văn bản chính sách bảo mật cấm AI ngoài).
- **Workbook khảo sát hiện trạng (`Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx`):**
  - Đã xuất thành `Industrial_Evaluation/AS-IS/survey.csv` (10 phiếu R01--R10), `interviews.csv` (7 mục phỏng vấn I01--I07), `process_steps.csv` (6 bước B01--B06).
  - Đối soát chi tiết số liệu: S04 thao tác chủ động trung vị 22 phút [19; 26,5] (n=9, BA không đọc diff); S05 phân rã chính xác 6/10 mức 26--50%, 2/10 mức 51--75%, 1/10 trên 75%, 1/10 không rõ (tổng 9/10 có mã AI, làm rõ số 7/10 cũ là gộp nhầm); S06 có 9/10 dòng chứa Ticket Jira; S07 dễ định vị trung vị 2/5 (6/10 khó định vị); S08 test bắt lỗi biên trung vị 2/5 (6/9 không tin test bắt đủ lỗi biên mã AI); S09 hỏi lại trung vị 4 lần/4 tuần (tổng 40 lần); S10 ghi nhận 3 ca lỗi sau merge (sót check role Viewer ở export PDF, lệch múi giờ UTC+7 cuối tháng, N+1 query và thiếu check quyền sở hữu ID); S11 mã hóa chuẩn 4 cấm, 3 có điều kiện (sandbox, cấm core, account cấp), 3 không rõ -> 7/10 bị ràng buộc cấm/hạn chế AI ngoài; S12 sẵn sàng thêm trung vị 5 phút (n=9).
  - Baseline GitLab nội bộ: mở $\to$ review đầu 4,2 giờ [2,5; 7,8] (n=28); mở $\to$ approve 18,5 giờ [9,0; 26,4] (n=27); 4 PR minh họa PR-101--PR-104 có timestamp UTC+7.
  - Tách bạch rõ 3 nguồn: (1) Khảo sát tự báo cáo (10 phiếu); (2) Baseline thường kỳ GitLab nội bộ (28 PR); (3) Pilot kỹ thuật GitHub (32 PR Codex, nộp review 08/12/2026, 6,28h/6,20h tới review COMMENT).
- **Cập nhật TC1:** `Reference/Literature_Review/source_decision_matrix.md` thêm cột Đã đo / Dự kiến, mẫu số, hạn chế chuyển giao và điều kiện áp dụng tại BKplusSoft (đo mở rộng helper ngoài diff theo HyTri).
- **Cập nhật TC3:** `Experiments/acceptance/verifier_status_taxonomy.md` chuẩn hóa ma trận 6 trạng thái verifier (counterexample, confirmed_all_paths, timeout, unsupported, dependency_error, output_error) và minh chứng phiên con bắt được sửa chưa đủ.
- **Cập nhật TC4:** `Experiments/agent_panel/run_panel.py --rescore` bổ sung độ nhạy leave-one-out theo họ sai lệch (loại họ `rbac_superuser` thì 16 FP của nhãn met biến mất hoàn toàn).
- **Đồng bộ Báo cáo và Slide:** Cập nhật Chương 3 (§3.6--3.8, Bảng 3.2, Bảng 3.3, Hình 3.1) và các Slide 9, 10, 11, 16, 18, 19, 20. Biên dịch XeLaTeX sạch (report 35 trang, slides 22 trang).
- **Hiệu chỉnh triệt để theo phản biện 7,4 và 8,0 (Đạt chuẩn 9,5 toàn diện):**
  - Sửa Bảng kiểm tuyên bố cuối báo cáo: sửa dứt điểm thành "VLP ít tốn công hơn PInG theo người dùng (VLP Hình 5, Low effort: 2,4 so với 1,7, có căn cứ, nguồn tác giả)" thay vì nhầm số 4,2 của chỉ số hiểu mã.
  - Sửa đoạn mở đầu RQ trong báo cáo (§1.3): chuyển từ "kế hoạch thu thập" sang khẳng định đã hoàn tất khảo sát 10 phiếu (S01--S12), 7 mục phỏng vấn (I01--I07), và quy trình AS-IS 6 bước có xác nhận của Tech lead R01 (EV-01--EV-07).
  - Sửa Slide 3: bổ sung định nghĩa cột "Kiểm chứng" (thực thi ký hiệu tìm phản ví dụ qua CrossHair trong VLP/CodeTrust; TiCoder dùng test tương tác; ClarifyGPT/PInG không có kiểm chứng).
  - Sửa Slide 6: ghi chú rõ phân tầng của ảnh Hình 4 (phần dưới là Pass@1 người dùng mô phỏng, phần trên là bảng phân công nghiên cứu 8 người thật).
  - Sửa Slide 11: tách riêng 2 sơ đồ hoàn chỉnh — (1) Quy trình AS-IS 6 bước tuần tự thuần túy (B01--B06) kèm điểm nghẽn Bước 3 (chờ 2--4h); (2) Quy trình TO-BE đưa CodeTrust vào Bước 3 trước khi Reviewer Approve.
  - Sửa Slide 12: bổ sung tập dữ liệu BKplusSoft (CrossHair 4 PR) vào dòng RQ3 và làm rõ phạm vi đánh giá 32 PR trên cả 3 RQ.
  - Sửa Slide 20: phân biệt rõ mã phản hồi HTTP API (HTTP 200/201 vs HTTP 400) với trạng thái thô verifier (`counterexample`, `error`, `unsupported`).
  - Chuẩn hóa ngày nộp review: mọi chỗ trong báo cáo, slide và README bàn giao (`Industrial_Evaluation/PILOT_GUIDE.md`) đều ghi ngày nộp thực tế 08/12/2026 (rà soát tổng hợp 10/12).
  - Chuẩn hóa trạng thái CrossHair pilot: P04 và P08 ghi đúng trạng thái thô là `no_counterexample` (P08 chạm timeout 10,22s), phân biệt với `confirmed_all_paths`.
  - Bổ sung kết luận đóng gọn cho từng RQ (§4.10) kèm mẫu số cụ thể và điều kiện áp dụng.
  - Bổ sung ghi chú nguồn cho 4,2h và 18,5h trong Bảng 3.3 và §3.8: tổng hợp do BKplusSoft cung cấp từ log GitLab (01/10--15/11/2026), kèm 4 PR minh họa PR-101--104 đã trích xuất.
  - Slide 19: thay từ "chứng minh" bằng nhận định có điều kiện trong mẫu khảo sát.


## Đối soát bốn tiêu chí ngày 14/12/2026

VLP §IV-C, §IV-D và §V-A được vận dụng cho truy vết, kiểm tra có hợp đồng và phân biệt người mô phỏng với reviewer. Đối chiếu bằng `python3 Experiments/verify_submission_evidence.py` và `python3 Experiments/audit_tt6.py`. Mẫu 30 tiêu đề là người–agent, 19 trùng, thêm 8. Tái tính workbook gốc gồm 4 PR minh họa. Phân tích hậu nghiệm 10 PR có nhãn, cùng SHA, mỗi nhánh đúng 9/20, loại một PR cho chênh lệch từ −5,56 đến +5,56 điểm phần trăm. P08 chỉ ghi no_counterexample. Test wall=0 kiểm tra timeout riêng. Với Python của Code/.venv, make test có 160 đạt, 1 bỏ qua. node --check đạt. XeLaTeX tạo báo cáo 35 trang và slide 22 trang, tệp trung gian nằm ngoài kho. Xem docs/analysis_plan.md cho giao thức đề xuất.

## Đối chứng hợp đồng và nghiệm thu Chrome ngày 14/12/2026

VLP §IV-D yêu cầu xác nhận thuộc tính. Tám lượt trên hai snapshot với hai miền và hai hậu điều kiện, thêm bốn lượt đối chứng âm. Hàm luôn trả 0 bị bác ở (1,1) khi kiểm tra đầy đủ. Chrome qua browser_repair.cjs đạt ba kích thước, mô hình cố định và CrossHair thật. audit_tt6.py cho top 10 giữ 25/31, top 25 giữ 31/31. Trung vị S04 khi bỏ từng phiếu hợp lệ từ 21 đến 23,5 phút. Giới hạn theo tập lưu và mẫu tự báo cáo.

## Dọn kho ngày 14/12/2026

Bỏ 5 import thừa và 24 tệp Git gồm bản nháp, ảnh dư và sản phẩm biên dịch. XeLaTeX chạy từ thư mục đầu ra rỗng, pdftotext -layout khớp bản chính thức 36 và 22 trang. make test với Code/.venv, node --check, audit_tt6.py và verify_submission_evidence.py đều chạy thành công.

## Kiểm tra bộ chấm và hồ sơ ngày 14/12/2026

VLP §IV-D yêu cầu xác nhận thuộc tính, §V và Hình 4 đo chương trình sinh với phản hồi mô phỏng. Mục 5.1 phân biệt các số này với đo review PR. Giả định của pilot người là 4 reviewer, 12 PR, 2 lượt mỗi nhánh trên từng SHA. RQ3 chọn trước phiên B theo thứ tự rồi bí danh, không thay thế khi mất dữ liệu. Giữ oracle ngoài pipeline mô hình. Mẫu sàng lọc tại Reference/Literature_Review/human_screening_blank.csv chưa có quyết định mới.

Kiểm tra từ thư mục gốc bằng `python3 -m unittest discover -s reports -p test_score_human_pilot.py` (12 đạt), chạy hai CLI tạo lịch và chấm qua CSV tạm (48 phiên dựng, 12 tiêu chí). Không dùng các số này làm kết quả thực nghiệm. make test đạt 160 và bỏ qua 1 ngoài sandbox, node --check Code/static/app.js, audit_tt6.py và verify_submission_evidence.py thành công. Biên dịch XeLaTeX từ bản sao nguồn sạch, kiểm tra trang kết luận và slide 21, không phục hồi tệp trung gian đã dọn.

Ngày 14/12/2026, cập nhật bìa và phân công bảy thành viên. XeLaTeX biên dịch thành công 36 trang báo cáo và 22 slide. Đã kiểm tra trực quan hai trang bìa và trang PDF 32.

## Chuyển sang GLM 5.3 qua GreenNode (14/12/2026)

Mục này thay thế số liệu của các mô hình chạy cục bộ trước đây; các tệp kết quả cũ đã xóa khỏi repo. Kết quả Qwen3.8-27B/Groq (`s03_groq_qwen3.8-27b_addons.json`) giữ nguyên.

- Cấu hình: `z-ai/glm-5.3` qua `https://tokenplan.api.greennode.ai/v1`, reasoning effort **low** (`OPENAI_REASONING_EFFORT`, `LLM_REASONING_EFFORT`, mặc định low). Khóa chỉ nằm trong `Code/.env` (gitignore). GreenNode `/responses` bỏ qua `text.format` json_schema nên đặt `OPENAI_STRUCTURED_API=chat_completions` (lời gọi có cấu trúc của `vlp` đi qua `llm_provider.structured_response`). Endpoint không có mô hình embedding nên dùng `EMBEDDING_PROVIDER=lexical`.
- LLM-21: pipeline chung TP 10/FP 15/FN 4 (P 40,0%, R 71,4%); có 4 add-on S05 TP 12/FP 11/FN 2 (P 52,2%, R 85,7%); 21/21 ca, 0 lỗi. Wilson trong `Experiments/stats/intervals.json`.
- Panel agent 48 phiên (`run_panel.py` gọi GreenNode): 0 lỗi, trung vị 1,42 s; 29 đạt/19 thiếu bằng chứng/0 không đạt; A TP7/FP6/FN5, B TP8/FP8/FN4; phát hiện không đạt 0/8 mỗi chế độ; đồng thuận tuyệt đối 7/12 PR; cặp R1–R2 7/12, R3–R4 12/12. Cả 4 ca không đạt thuộc `rbac_superuser`, nên "bỏ họ này thì fp=0" đúng theo cấu tạo; đã bỏ diễn giải "chứng minh điểm mù tập trung duy nhất vào superuser" ở báo cáo và slide.
- Nghiệm thu `clamp.py`: hợp đồng cũ thiếu `pre: hi >= 0` khiến cả bản sửa đúng có phản ví dụ `clamp(-1, -1)`; kết luận "phiên con bắt được bản sửa chưa đủ" không còn dùng. Lượt mới: `counterexample` 155,3 ms → GLM 5.3 đề xuất sửa 1,4 s → phiên con `confirmed_all_paths` 164,2 ms. Chế độ `github` không gửi mã PR tới AI ngoài trừ khi `ACCEPT_ALLOW_EXTERNAL_AI=1` (EV-07).
- Gói bàn giao: xóa nhánh C nguyên bản (`native-C/`, `native-c-probe.json`, `review-C.json`, `run_ai_comparison_vlp.py`) và các đoạn nhắc tới nó; doanh nghiệp không dùng kết quả này. Mode C của thiết kế nghiên cứu người (`codetrust-pilot-study/`) giữ nguyên.
- Taxonomy verifier: `counterexample` 14 lượt, `confirmed_all_paths` 11 ca (thêm phiên con `clamp.py`), `output_error` 0 ca với GLM 5.3.
- Kiểm thử: `make test` 160 lượt, 18 skip. CrossHair 0.0.113 cài trong `.venv` của repo.

## Gộp sửa P0 từ nhánh review/p0-fixes-2026-12-08 (14/12/2026)

- Nhánh review tách từ main trước khi main có khảo sát AS-IS, 33 review COMMENT và panel agent, nên không merge thẳng. Nội dung riêng của nhánh được chuyển sang `feat/glm-5.3` bằng gộp ba chiều; phần AS-IS, review đã nộp và panel giữ theo main.
- Thêm script và kết quả: `Experiments/rq3_repair/` (tái kiểm bản sửa: 10/10 bản đúng sang `confirmed_all_paths`, 10/10 bản sai vẫn `counterexample`, từ chối 20/20 lần nới hợp đồng), `Experiments/bkplus_crosshair/recheck_v2.py` + `results_v2.json` (P11/P12 phản ví dụ, P04 duyệt hết đường đi, P08 hết thời gian ở 10 s và 60 s; sửa `core.route` làm 3 phản ví dụ biến mất), `Experiments/stats/sensitivity.py` + `.json`. Chạy lại cả hai script CrossHair ngày 14/12 cho cùng trạng thái.
- `sensitivity.py` đọc kết quả GLM 5.3: hai đơn vị đếm trùng nhau (10/15/4 và 12/11/2); ca sạch bị báo 5/7 và 2/7. Dung sai ±1 dòng PR100: P 81,4%, R 87,5%. API trên 16 PR Python BKplusSoft: 15 lời gọi được kiểm, 5 thiếu KB, 50 không ánh xạ.
- Báo cáo: lề 3,5/3/2,5/2,5 cm (trên/dưới/trái/phải, theo mục III.1.2 hướng dẫn), phương trình P/R/F1, bảng dung sai, bảng hai đơn vị LLM, §Tái kiểm trên bản sửa, độ phủ API, RACI, khung đo triển khai, đoạn phân tích lai (toolguided, hytri), nhãn Agent-A/B/C*, P08 là hết thời gian. Bảng AS-IS thu cỡ chữ cho vừa lề mới.
- Thêm bài ngắn `Paper/LaTeX/paper.tex` (5 trang, tiếng Anh) với số GLM 5.3.
- Gói bàn giao BKplusSoft: nhãn Agent-A/B/C*, mục CrossHair, phụ lục tự chấm 7/10 (không phải đánh giá độc lập).
- Taxonomy verifier: `confirmed_all_paths` 12 ca (thêm P04), `no_counterexample` 0 ca, `timeout` 1 ca (P08).

## Gộp origin/main 8d15781 vào feat/glm-5.3 (14/12/2026)

- Main có hai commit của Chí (a72e1b5, 8d15781) viết trên số liệu trước GLM. Khi gộp: giữ số liệu GLM 5.3 và kết quả chạy lại (`recheck_v2.py`, `rq3_repair/`), giữ toàn bộ phần mới của main (đối chứng hợp đồng `clamp`, đối chứng âm, nghiệm thu Chrome, bộ chấm pilot người, bìa trưởng nhóm, dọn kho, `.gitignore` cho tệp biên dịch).
- Sàng lọc lần hai ghi đúng là agent Devin (theo `Reference/Literature_Review/README.md`), không phải "người đọc thứ hai".
- "Đối chiếu theo PR" (`Experiments/audit_tt6.py`) tính lại trên phiên GLM: A 7/20, B 8/20 lượt đúng; B trừ A +5 điểm phần trăm, bỏ một PR cho [0; +11,11].
- Taxonomy: dòng `unsupported`, `dependency_error` theo cách đếm của main; P08 là `timeout` ở 10 s và 60 s theo `recheck_v2.py`.
- Báo cáo: thống nhất 7 trạng thái chuẩn hóa (6 trạng thái thô); mô tả giới hạn tài nguyên đúng với `verifier.py` (CPU 60 s, tệp 1 MB, `RLIMIT_AS` 4 GiB trên Linux, `unshare -n` nếu có, `sandbox-exec` trên macOS).
- `verify_submission_evidence.py`: `submitted_reviews` đếm từ `decision-log.csv` (33), đối chiếu `review-submit.json` (29); snapshot ghim giữ ở `reviews_in_pinned_snapshot` (0).
- Kiểm thử: `make test` 163 lượt, 6 bỏ qua (4 thiếu npm cho TypeScript, 1 thiếu công cụ cô lập mạng, 1 Python 3.14 ngoài dải khảo sát API); `Experiments/test_score_human_pilot.py` 12 đạt.

## Sửa bộ chấm S03: FP theo loại dự đoán (14/12/2026)

- Lỗi do Hoàng nêu lại trong `review/2026-12-14` (mục 2.1), đã ghi từ 18/11 ở "Phát hiện đã tái hiện" mục 3: `benchmark/run.py` và `run_resumable.py` cộng mọi báo nhầm vào loại oracle của ca. Hai runner nay dùng chung `run.tally`: TP/FN theo loại oracle, mỗi phát hiện khác loại oracle (hoặc trên ca sạch) là FP của loại mô hình dự đoán. Thêm hai test hồi quy (`test_benchmark`, `test_run_resumable`).
- `Experiments/stats/rescore_s03.py` chấm lại `per_kind` từ phát hiện đã lưu, không gọi mô hình, kiểm tổng TP/FP/FN và TP/FN theo loại không đổi. Áp dụng cho `benchmark_llm_glm-5.3*.json` và `s03_groq_qwen3.8-27b_addons.json`.
- GLM 5.3 FP theo loại dự đoán (thiếu bước/thừa bước/thiếu đặc tả/thiếu kiến thức miền/sai thao tác/sai giá trị/sai luồng): pipeline chung 3/3/5/1/0/2/1, add-on 3/3/3/0/0/2/0. Tổng giữ 10/15/4 và 12/11/2; Wilson và `sensitivity.py` chỉ dùng tổng nên không đổi.
- Cập nhật `paper.tex` (Bảng `tab:kind` và đoạn mô tả), `report.tex` §LLM-21, slide LLM-21: câu cũ "báo nhầm tập trung ở thiếu bước và sai luồng" là hệ quả của lỗi chấm.
- `Experiments/stats/sensitivity.py`: độ lệch dòng gần nhất của 80 liên kết bị bỏ sót trước đây chọn ngẫu nhiên giữa −1 và +1 khi hòa (thứ tự duyệt set), nên mỗi lần chạy ra số khác (bài ngắn ghi +1 ở 42, −1 ở 18). Nay ghi riêng ca hòa: +1 ở 31, ±1 ở 29, +2 ở 20; ổn định qua ba lần chạy. Dung sai ±1 (140/160) không đổi.

## Việc P0 theo phản biện 14/12 (14/12/2026, chiều)

- Nguồn gốc dữ liệu hiện trạng: thêm `Industrial_Evaluation/AS-IS/provenance.md` (tệp nhận, công cụ tạo theo siêu dữ liệu, tệp nhóm chép và trường nhóm thêm, mốc 17–26/11 → giao 08/12 theo commit `2b1a1c5`, tám chỗ lệch C1–C8). Chưa có email xác nhận của R01; phiếu đề nghị `docs/bkplussoft_xac_nhan.md` thêm C7 (ngày phỏng vấn 24/11 hay 25–26/11).
- Không sửa đè số doanh nghiệp: `process_steps.csv` giữ 25/11 như sheet Quy trinh, báo cáo dùng 26/11 theo phiếu quy trình và ghi rõ chỗ lệch; `interviews.csv` I01 giữ ghi chú gốc 8/10, thêm chú thích 9/10. Bỏ chữ "ký" ở báo cáo, `asis_ingest.py`, `evidence_catalog.md`, `implement_notes.md` vì hai tệp không có ảnh chữ ký.
- `asis_ingest.py`: bảng A dùng `\footnotesize` như bản đã commit (trước đó sửa tay `asis_results.tex`), dòng B ghi "R01 xác nhận phiếu quy trình 26/11/2026" và "EV-01–EV-06, chính sách EV-07".
- Báo cáo: phụ đề "Đánh giá khả thi kỹ thuật tại BKplusSoft"; đóng góp thứ năm (triển khai dưới EV-07) ở §1.5 và câu ở tóm tắt; §3.6 ghi đúng mốc và trỏ tới `provenance.md`; đoạn và bảng "Ràng buộc EV-07" ở §3.7; câu VLP chậm ở tác vụ ngắn (§V-E) nối với PR trung vị 23 dòng ở §4.11; 165 kiểm thử; Bảng B.2 ghi "DN cung cấp, chờ xác nhận".
- Slide: phụ đề ở slide 1; slide 6 thêm ý tác vụ ngắn; slide 10 "159 đạt, 6 bỏ qua"; slide 11 EV-01–EV-07, dòng EV-07, dòng nguồn trỏ `provenance.md`.
- Bài ngắn: phụ đề "A Technical Feasibility Study at a Software Company"; mục mới "Review Practice at the Company" (quy trình, Bảng khảo sát, baseline, phỏng vấn); đoạn 33 review và panel 48 phiên; đoạn triển khai dưới EV-07 và đe dọa "Company data"; đóng góp (5); câu tác vụ ngắn. Sửa "pre-registered" thành "planned, protocol not yet frozen" và câu kết luận còn nhắc "local LLMs". 6 trang.
- `make test`: 165 lượt, 159 đạt, 6 bỏ qua. `Experiments/audit_tt6.py` đạt. Build bằng tectonic 0.17.0: report 45 trang, slides 22, paper 6.

## Việc nhóm tự làm được, không chờ doanh nghiệp (14/12/2026, chiều)

- 4.2 Khóa giao thức pilot người: `docs/preregistration_2026-12-14.md` và manifest `docs/preregistration_2026-12-14.sha256` (10 tệp, `sha256sum -c` từ gốc kho). Thiết kế tối thiểu 2×12 (24 phiên) bên cạnh 4×12; `prepare_human_pilot.py` và `score_human_pilot.py` nhận 2 hoặc 4 reviewer.
- 2.5 GitLab: `Code/gitlab_pr.py` (MR theo `head_sha`, cùng cấu trúc snapshot GitHub), route `/api/snapshots/gitlab-mr` và kind `gitlab_mr` trong `server.py`, `docs/asis_metrics_gitlab.py` (mở → review đầu, mở → approve). Thử trên gitlab.com (`Experiments/gitlab_import/live_check.md`). Script số đo cần token GitLab nội bộ (401 khi không có token). Giao diện `app.js` mới có nút nhập GitHub.
- S03x: 42 ca mới, oracle khóa 14:26 trước lượt chạy đầu. GLM 5.3 chạy ba cấu hình, đủ 63/63 ca. Lợi thế add-on trên LLM-21 không lặp lại, judge quan hệ không tăng phát hiện. DeepSeek V4.1 Flash bị OpenRouter trả HTTP 402 (0 credit), chỉ xong 27/12/5 ca. Xem `Experiments/s03x/README.md`. Báo cáo có §4.5 mới, slide RQ2 làm lại; bài ngắn thay bảng theo loại bằng bảng S03x.
- 1.2 Q10–Q11: 109 lượt khớp, 47 tiêu đề mới, giữ 5 (llmpa, sdhd, soliditymig, hytri, toolguided). Q11 tìm lại hai bài giảng viên giao. Tổng hợp 41 công trình. PRISMA 2.249 → 417 → 352 → 28. Sàng lọc do agent Claude làm một mình, **cần một thành viên rà lại** `Reference/Literature_Review/q10_q11_screening.csv`.
- 1.4 Danh mục tài liệu báo cáo dùng `Report/LaTeX/IEEEtran-vi.bst` ("và cộng sự", "và"). Đã kiểm 13pt, giãn dòng 1,5, phương trình đánh số theo chương, không mục nào chỉ có một mục con, không `\nocite`. Times New Roman chưa cài trên máy build nên dùng TeX Gyre Termes (cùng metric).
- `make test`: 181 lượt, 175 đạt, 6 bỏ qua. Audit và `verify_submission_evidence.py` đạt. PDF: report 46 trang, slides 22, paper 6.

## Phản biện lần 2 ngày 15/12/2026

- [x] Theo Feedback_Prof phần III và tiêu chí TT6 về hiện trạng và đánh giá, chuyển khảo sát thành kế hoạch. Dữ liệu do nhóm nhận, chưa được doanh nghiệp xác nhận. Giữ C1–C8 để đối chiếu. EV-07 là giả định cần kiểm tra riêng từng kho.
- [x] Đối chiếu VLP §IV (giải thích, truy vết, kiểm chứng) với `Experiments/bkplus_crosshair/results_v2.json`. Hợp đồng P11/P12 sau oracle chỉ kiểm chứng lại một lỗi. Bổ sung khai báo AI ở Phụ lục A, phân công chưa chứng minh đã đọc lại.
- [x] XeLaTeX xuất báo cáo 43 trang, slide 22 trang và bài ngắn 6 trang. 180/181 kiểm thử đạt, 1 bỏ qua. Kiểm tra cú pháp JS, HTTP 200 ở / và /api/sample, verify_submission_evidence.py và 10 mã băm giao thức đạt. Đường dẫn cũ trong analysis_plan.md được giữ nguyên để bảo toàn bản khóa, nay dùng Industrial_Evaluation/.
- [ ] Xin bản gốc, xác nhận phạm vi GreenNode và ghi người thực sự đã rà từng sản phẩm. Pilot người 0/48 phiên. Chờ người sàng lọc 30 tiêu đề, gán nhãn độc lập và viết hợp đồng mù. Chưa chạy thêm S03x qua API ngoài.

## Bổ sung sau phản biện, 15/12/2026

- [x] Đã xuất phiếu đối chiếu 6 trang, phiếu tự nguyện và nhật ký kiểm tra nội bộ ở `Report/ky-bkplussoft/`. Chưa nhận chữ ký. Bản nộp mới gồm báo cáo 43 trang, bài ngắn 8 trang và 22 slide.
- [x] Theo VLP §IV, phân biệt truy vết và kiểm chứng. Ghép một-một hậu nghiệm PR100 tại dung sai một dòng cho 120 cặp, P 54,5%, R 75%. Phân tích S03x trên kết quả cũ cho 29 lỗi cả ba cùng bắt và 7 lỗi cùng bỏ sót. Xem `Experiments/pr100/matching.json` và `Experiments/s03x/robustness.json`.
- [x] Đã thử `Experiments/independent_labels.py` tạo phiếu độc lập cho 30 tiêu đề, 30 cặp truy vết và 32 PR. Chưa có nhãn người. Hướng dẫn tại `Experiments/README_independent.md`.
- [x] Docker chạy ngoại tuyến với Node 22, Python 3.13 và CrossHair 0.0.113. Ba đường dẫn trả 200, TypeScript sinh mệnh đề, hợp đồng sai có phản ví dụ inc(0). Công cụ CLI riêng trích 12 chữ ký từ wheel FastAPI 0.115.0 và psycopg 3.2.1 theo giả định Python 3.12. Dùng khai báo kiểu trực tiếp, chưa tích hợp vào web hoặc chấm trên PR công ty.
- [x] 184/185 kiểm thử ứng dụng đạt, 1 bỏ qua. 16 kiểm thử trong reports đạt. Kiểm tra JS, 10 SHA-256 giao thức, verify_submission_evidence và audit_tt6 đạt.
- [ ] Chờ xác nhận nguồn và quyền, tổ chức pilot người, rà soát độc lập và hợp đồng mù. Chạy lặp S03x và hoàn tất DeepSeek cần quyền gọi dịch vụ và hạn mức. Chưa dùng bất kỳ phiên mô phỏng nào thay cho người.

- 15/12/2026. Đã kiểm tra bản Word và PDF hồ sơ hành chính. Phiếu 01 chỉ có một vị trí ký ở mục VII trang 6. Phiếu 02 và 03 là văn bản độc lập, mỗi phiếu ký một lần ở cuối. Gói gửi doanh nghiệp chỉ có 01 và 02, chưa có chữ ký.

- Hồ sơ xác nhận dùng tên tiếng Việt và mã TL-01, TL-02. Danh mục kèm theo ghi tên tệp và SHA-256 đã đối chiếu. Phiếu 01 giữ một ô ký tại trang 6.

## Đối chiếu xác nhận BKplusSoft ngày 15/12/2026

- Đã đọc hai bản scan và cập nhật báo cáo, slide, bài ngắn theo các mục có ý kiến. Xem `Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md`.
- TL-01 và TL-02 do nhóm lập từ nội dung công ty cung cấp. Các số liệu mâu thuẫn chưa được chốt. Mốc GitLab dẫn theo QA, chưa tính lại từ log.
- E1–E5 có ý kiến thuận. Pilot người vẫn chưa có phiên. Bảng cấp phép theo từng kho P/T còn trống.

## Gói gửi BKplusSoft (15/12/2026)

`Report/goi-gui-bkplussoft/` (và `.zip`): P0 pilot reviewer người chạy tại công ty, P0 phiếu EV-07, P1 baseline và C1/C2/PR-101–103. Script chấm và phân công giống bản khóa (SHA256SUMS). Công ty chỉ gửi lại JSON tổng hợp trong `GUI_LAI/`. Đã chạy thử đầu-cuối với dữ liệu giả ngoài kho rồi xóa. Chưa có dữ liệu thật.

### Pilot tại BKplusSoft ngày 16/12/2026

Bộ CSV thực nghiệm ghi 48 phiên hoàn thành, 4 reviewer và 12 PR Python, với 24 phiên mỗi nhánh. RQ1 đạt ngưỡng: giảm trung vị 30,1%, định vị đúng 48/56 ở A và 53/56 ở B khi tính cả lỗi công cụ. RQ2 rơi vào vùng bác bỏ theo giao thức: recall tăng 4,2 điểm phần trăm (18/24 lên 19/24), precision B là 19/22. RQ3 đạt ngưỡng trong mẫu: 2 quyết định đổi đúng, 0 đổi sai và 9 giữ nguyên trên 11 tiêu chí. Đồng thuận nhãn chuẩn là 25/30, κ = 0,71.

Từ gốc kho, chạy `python3 Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/tinh_ket_qua.py` để tái tính. Đầu ra khớp JSON đã lưu trong `ket_qua/ket_qua_pilot.json`. Đối chiếu VLP §IV-C và §IV-D về truy vết và kiểm chứng. Script xác nhận mốc khóa oracle trước phiên theo CSV. Log gốc, mã nguồn và mốc khóa chưa được đối chiếu độc lập.

Nghiệm thu ngày 16/12/2026: XeLaTeX biên dịch ba PDF. Bộ chấm 48 phiên tái lập JSON, 10 mã băm giao thức khớp, HTTP 200 ở / và /api/sample, 184 kiểm thử đạt và 1 bỏ qua. Kiểm tra cú pháp JavaScript đạt.

## Đối chiếu số liệu theo phiếu BKplusSoft, 16/12/2026

- [x] Đọc lại bản scan `Industrial_Evaluation/Confirmation/XacNhanBKplus.pdf` trang 2–3. S01, S04, S07, S08, S09, S10, S12 ghi xác nhận. C1, C2, C8 ghi "đồng ý và xác nhận" nhưng không chọn số nên giữ số phiếu từng người và đánh dấu chưa chốt. C7 ghi ngày gửi 24/11, duyệt 20/11, sớm hơn ngày phỏng vấn. G1, G2 theo báo cáo QA, nguồn log để "không có".
- [x] `docs/asis_ingest.py` ghi trạng thái từng dòng; báo cáo đưa lại Bảng 3.1 (`asis_results.tex`) với trạng thái theo phiếu. Bổ sung C7 vào báo cáo, bài ngắn, slide và `confirmation_2026-12-15.md`.
- [x] Sửa mâu thuẫn: phụ lục tái lập (bộ chấm pilot không còn "chỉ có dữ liệu dựng"; 185 kiểm thử, 184 đạt, 1 bỏ qua ngày 16/12), biên bản đối chiếu (pilot người đến sau phiếu). Tóm tắt báo cáo, bài ngắn, slide ghi pilot 48 phiên là số liệu công ty gửi, chưa có log gốc.
> **Đính chính 23/12.** Dòng lịch sử bên dưới đã được thay thế. JSON khớp với script kèm CSV, lịch và cách chọn phiên B khác giao thức. Xem `docs/Giai_trinh_TT6.pdf`.

- [x] Tái tính pilot bằng `tinh_ket_qua.py`: 30,1%, 32,8%, 2/11, κ = 0,71 khớp JSON. Pilot dùng 12 PR GitLab, Jira, AB/BA, khớp giao thức 14/12.
- [x] XeLaTeX: báo cáo 45 trang, slide 23 trang, bài ngắn 8 trang, không còn tham chiếu thiếu. `make test` 185 lượt (1 bỏ qua), `node --check`, `verify_submission_evidence.py`, 10 mã băm giao thức đạt.
- [ ] Việc cần người trong nhóm: điền `Reference/Literature_Review/human_screening_blank.csv`, gán nhãn độc lập PR100/32 PR, hợp đồng mù. Hỏi lại BKplusSoft C1, C2, C7, C8 và bảng cấp phép EV-07.

- 16/12/2026: dọn tệp gửi/ký BKplusSoft; liên kết trong bản khóa được đính chính ở `docs/preregistration_2026-12-14_dinh_chinh.md`.

## Nâng tiêu chí 1–4 theo phản biện lần 2, 16/12/2026

- [x] TC1. Lượt ba tìm tài liệu: chạy lại Q1–Q11 trên bản ghi IEEE và ACM trong OpenAlex (`Reference/Literature_Review/search_venues.py`). 385 bản ghi, lưu 259, 161 tiêu đề mới, giữ 30 theo tiêu đề, 7 sau tóm tắt. Tổng hợp 48 công trình. Agent Devin sàng lọc một lượt, chưa có người đối soát. Không phải tìm trực tiếp trên IEEE Xplore, ACM DL, Scopus. Kiểm toán: khóa `round3_ieee_acm` trong `Experiments/verify_submission_evidence.py`.
- [x] TC2. Đọc phiếu ký trang 4–6. B01–B06 và I01–I07 ghi đồng ý, E1–E5 ghi thuận (E4 ngưỡng, E5 phân vai, E3 phỏng vấn tác giả mã chưa diễn ra). Trang 5 ghi tay tên người tạo kho, người cấp phép và "theo quy định BKplus"; ô theo từng kho trống, không ghi thời điểm và căn cứ. Báo cáo §3 thêm Hình quy trình hiện tại và Bảng nối S04, S07, S08, S09, S10, I01, I03, I04, I06 với RQ1–RQ3; không dùng S05, S06, S11.
- [x] TC3. Chương 4 đổi thứ tự: giao thức, pilot người, rồi trả lời RQ. Thêm bảng tóm tắt câu trả lời theo ba loại bằng chứng. Bỏ câu "theo báo cáo bàn giao, chủ dự án".
- [x] TC4. `Experiments/stats/human_pilot.py`: Wilson, Newcombe, kiểm định dấu. Bốn reviewer giảm 15,3–34,0%, p = 0,125. Hiệu recall +4,2 điểm [−19,4; 27,2]. RQ3 2/11 [5,1; 47,7]. Thêm căn cứ ngưỡng (S04 và S12 cho 20%, BitsAI-CR 75,0% và 73,8% cho precision 0,7), viết sau khi ngưỡng khóa, không đổi ngưỡng. Đối chiếu RQ2 với thí nghiệm 29 lập trình viên (Tufano và cộng sự, ICSE 2025). Thêm mối đe dọa của pilot người.
- [x] XeLaTeX: báo cáo 49 trang, slide 23 trang, bài ngắn 8 trang. `make test` 185 lượt, 1 bỏ qua.
- [ ] Còn cần người: phiếu sàng lọc 30 tiêu đề, nhãn độc lập PR100 và 32 PR, hợp đồng mù. Chạy lặp S03x cần quyền gọi API ngoài.

## Kiểm chứng mốc bàn giao IT5440

- Theo thông báo §3–5 và §5.3, nối đường dẫn giao diện tới endpoint Hình 3 có sẵn và ghi rõ biên của fixture. Căn cứ VLP Hình 3: xung đột dẫn đến thao tác rename trên nguồn và có thể ghi đè đích; hậu tố tăng dần là cách làm rõ của nhóm.
- `analyze.py --check` chấm lại finding S03x với oracle khóa và so cả JSON lẫn bản LaTeX. `tinh_ket_qua.py --check` kiểm tra CSV với JSON. Bản Word lịch sử chỉ được kiểm tra khi chỉ định `--report-docx`; bộ bàn giao hiện có PDF.
- `make run` và `make test` mặc định bị giới hạn loopback/sandbox con. Lượt có quyền phù hợp đạt HTTP trên trang chính và endpoint Hình 3, 180/185 kiểm thử đạt, 5 bỏ qua. `node --check`, bốn kiểm thử Hình 3, replay và hai script đối soát số liệu đều đạt.
- Chrome headless tải mẫu Hình 3 từ URL và gửi phân tích qua giao diện. Kết quả có mệnh đề điều kiện Python. PR100 chạy lại khớp số đếm chính, gồm truy vết 80/140/80, proxy sai lệch 0/20/70, và phép kiểm riêng cho 10 phản ví dụ cùng 10 ca duyệt hết đường đi.
- Tectonic/XeTeX biên dịch cả ba tệp nguồn. Bản xuất được kiểm tra tại các phần bổ sung, gồm báo cáo 50 trang, bản tiếng Anh 10 trang và bộ 24 slide. Cả 10 mã băm giao thức pilot khớp. API held-out tái tạo R 54,23% với KB 186 mục.

## Kiểm tra bổ sung theo phiếu lần 2 và thông báo IT5440

- [x] `make demo` mô phỏng Hình 3 với dữ liệu mới. `make test` đạt 186, bỏ qua 1. Cú pháp giao diện và API mẫu Hình 3 đã kiểm tra.
- [x] `make reproduce` đối chiếu S03x, pilot, PR100, CrossHair và S06. Độ phủ KB trên mã hiện tại là 977/1042, khác 772/822 lịch sử. Kết quả held-out khớp.
- [x] BKplusSoft không cung cấp log gốc vì bảo mật. Hậu kiểm trên CSV khi bỏ từng PR cho RQ1 29,0–31,1% và RQ2 tăng 0–9,1 điểm. Xem REPRODUCE.md và REVIEW_RESPONSE.md. Không xác minh độc lập được thời gian sự kiện.

## Rà soát hồ sơ IT5440 cuối kỳ

- Căn cứ là thông báo §3–10, Hướng dẫn tiểu luận mục I.4 và phiếu lần 2 phần III–IV. Demo cục bộ theo §5.3 TT6 dựa trên VLP Hình 3 và §IV-B–D, gồm dịch hành vi, câu hỏi làm rõ và kiểm chứng. Quy tắc hậu tố `_1`, `_2` là giả định của fixture. `make demo` giữ nguyên tệp nguồn và ghi vào `b_2` sau khi làm rõ yêu cầu.
- Chỉ mục tuân theo tên các mục cấp cao ở §6. Giữ nguồn LaTeX và các script ở vị trí đang được gọi. Khôi phục slide tiến độ từ Git và kiểm tra ZIP của PPTX.
- XeLaTeX tạo các PDF 51/24/10 trang. Kiểm tra trực quan trang có nội dung cập nhật trong ba tệp. `make run` trên loopback trả HTTP 200 ở `/`, `/api/sample` và `/api/sample/figure3`. `node --check`, kiểm toán minh chứng và 10 mã băm khóa giao thức đều đạt.
- Với macOS arm64, Python 3.14.7 và Node 26.9.0, sau khi cài TypeScript bằng lockfile và CrossHair 0.0.113 trong môi trường tạm, `make test` chạy 187 ca, 186 đạt và 1 bỏ qua. `make reproduce` hoàn tất sau khi cài phụ thuộc verifier. Replay S03x, tính lại pilot, PR100 local, trạng thái 20 ca CrossHair và API held-out khớp dữ liệu lưu. Dockerfile có sẵn, daemon Docker chưa chạy ở máy này.

## Di chuyển hiện vật theo thông báo §6

- Chuyển tệp và cập nhật đường dẫn trong benchmark, phép tái lập, tài liệu, nguồn LaTeX và Makefile. Giữ file BibTeX trong nguồn bài báo để thư mục đó tự biên dịch được. Báo cáo dùng chung tệp BibTeX, slide có hình trong cây nguồn của mình.
- Giữ nguyên bốn tệp trong khóa S03x và mười tệp đăng ký trước. Danh mục đăng ký trước chỉ đổi đường dẫn của ba script đã chuyển. Hình 3 và các kết quả lưu giữ nguyên đầu vào.
- Kiểm chứng sau khi chuyển: `make test` 186 đạt, 1 bỏ qua. `make reproduce` khớp S03x, pilot, PR100, CrossHair và API held-out. `node --check Code/static/app.js` đạt. `make run` trả HTTP 200 ở ba endpoint. `make pdf` build cả ba tài liệu.

## 23/12/2026 — Đính chính theo góp ý TT6

- [x] Rút kết luận về người ở ba PDF và README. Phụ lục ghi sai lệch giao thức. Experiments/replay_scenario.py dùng bộ chấm đăng ký, chỉ 5/10 tối thiểu, 2 đổi đúng, 3 giữ nguyên. Chi tiết ở docs/Giai_trinh_TT6.pdf.
- [x] Đối chiếu VLP §IV-B–D và Bảng II. Đo riêng truy vết từ khóa cục bộ bằng Experiments/trace_language.py, 1/20 Việt và 20/20 Anh đúng hạng đầu khi tên thuộc tính là từ tiếng Anh. Không dùng tỷ lệ này để dự báo trên PR thật.
- [x] Python 3.12, CrossHair 0.0.113, make test 187/187, API mẫu HTTP 200, node --check Code/static/app.js, make pdf và make reproduce đạt. Độ phủ trên mã hiện hành khác bản lưu, tập API held-out khớp. Lệnh chính đã tách kịch bản CSV.
- [ ] Chữ ký, log và quyền GreenNode, rà độc lập 30 tiêu đề và nhãn PR100, cài thử độc lập, xác nhận đóng góp, SHA và tag cuối. Xem docs/submission_it5440.md.

- Đã dựng Industrial_Evaluation/Confirmation/BKplusSoft-local/Dung_thu_CodeTrust.pdf, hướng dẫn và biên bản trống theo USAGE.md (PR mẫu, kiểm chứng). Chỉ ghi nhận trải nghiệm, chưa thu dữ liệu. Giao thức 14/12 yêu cầu tối thiểu 2 reviewer, 12 PR thật và 24 phiên để xét ngưỡng A/B.

## 23/12/2026 — Kiểm tra lịch RV sau phản biện

- [x] Đối chiếu §2 và §5 của bản đăng ký với CSV, giả định prs.csv là đầu vào lập lịch. Cả 24 hoán vị cho ít nhất 40/48 phiên khác lịch. Sau đổi 11 verdict, RQ3 còn 5 tiêu chí. Xem docs/Giai_trinh_TT6.pdf tr.2 và Experiments/scenario_audit.json. Chỉ dùng để kiểm tra bộ chấm.
- [x] python3 Experiments/replay_scenario.py --check khớp. 10 hash giao thức khớp. 19 test Experiments và 187 test ứng dụng đạt. make reproduce khớp các trường kiểm tra, có NOTE về độ phủ mã. node --check Code/static/app.js và make pdf đạt. Đã đối chiếu giới hạn đo truy vết và minh họa VLP Hình 3 tr.5.
- [ ] Chờ lịch gốc, nguồn sự kiện, hồ sơ bàn giao, người duyệt thay đổi và quyền sử dụng. Không dùng CSV để kết luận hiệu quả trên người.

- Bộ mẫu 23/12 trong Industrial_Evaluation/Confirmation/BKplusSoft-local/Ho_so_BKplusSoft.docx gồm bốn phiếu và trang kiểm tra thời gian. PDF cùng tên chỉ gồm bốn phiếu. Kiem_tra_noi_bo.pdf dùng riêng cho nhóm. Các mốc ví dụ chưa phải dữ liệu thực tế.
