# Đặc tả bổ sung theo bài báo VLP

## Quy tắc nguồn và phạm vi

Đặc tả căn cứ mục IV-B, IV-C, IV-D và Bảng II của papers/2607.02333v1.pdf. CodeTrust hiện là prototype tái tạo một phần. Các yêu cầu triển khai cloud và nghiệp vụ doanh nghiệp trong bản cũ là hướng phát triển, cần được đánh giá sau khi hoàn tất pipeline nghiên cứu.

## Trạng thái thực tế

Trạng thái từng FR, từng mục bài báo và điểm lệch giữa SRS với mã nằm ở [traceability.md](traceability.md). SRS dưới đây mô tả đích; nhiều FR (đăng nhập, cloud, kiểm thử động) chưa triển khai. Checker hiện phân biệt counterexample/confirmed_all_paths/no_counterexample_found/timeout/unsupported/error, cùng not_run ở phiên; không coi kết quả trong bound là chứng minh toàn cục.

S08 đã có luồng đề xuất/diff/apply/reject và snapshot con. Reviewer phải xác nhận/phê duyệt lại trước CrossHair, với mục tiêu kiểm chứng giữ từ cha; contract cũ là bản nháp, assertion mất/đổi ngữ cảnh cần formalization. Phạm vi hiện hành là một hàm đồng bộ cấp module, giới hạn vòng cấu hình; không sửa cây Git. Provenance phân biệt commit nguồn với mã vá. API dùng `/api/reviews/{id}/repair/propose|apply|reject`, `/validation` và `/checks/contract|propose|run`; apply cần approved và expected_snapshot_sha256. Kiểm thử HTTP/UI và CrossHair thật có evidence trong `reports/`; đề xuất bằng LLM thật chưa nghiệm thu, xem đầu `implement_notes.md`.

Hai bộ dữ liệu minh họa nhiều tệp ở repo GitHub riêng [Python](https://github.com/chi07/codetrust-python-demo) và [TypeScript](https://github.com/chi07/codetrust-typescript-demo). Mỗi repo có baseline `main`, nhánh `codex/positive-total-validation` và yêu cầu gốc trong `PROMPT.md`.

Form nhập PR chỉ hiện trường kho GitHub khi người dùng nhập số PR. Danh sách tệp thuộc phạm vi AI xuất hiện sau khi tải snapshot. Tiêu chí chấp nhận và tùy chọn phân tích bằng mô hình nằm trong mục **Tùy chọn**. Phân tích mặc định dùng heuristic cục bộ. Giao diện đọc host, model và trạng thái cục bộ từ `/api/health` trước khi bật lựa chọn mô hình.

Trường định danh PR và kho đi kèm số PR có dấu `*`. Phân tích cần ít nhất một tệp trong phạm vi AI. Yêu cầu, tiêu chí chấp nhận và phân tích bằng mô hình là tùy chọn.

## Yêu cầu nghiệm thu chi tiết

| ID | Yêu cầu | Đầu vào và đầu ra | Trường hợp lỗi và nghiệm thu |
|---|---|---|---|
| VLP-01 | Giữ ngữ nghĩa tài liệu | Python → unit có path, line, biểu thức, ngữ cảnh | SyntaxError trả lỗi rõ ràng, cấu trúc chưa hỗ trợ phải hiện giới hạn |
| VLP-02 | Phân rã prompt nguyên văn | Prompt → quote, start, end, parent | Quote phải khớp substring, parent phải hợp lệ và không chu trình |
| VLP-03 | Truy vết top-3 | Prompt unit và doc unit → ứng viên và judge | Ít hơn ba tài liệu dùng toàn bộ, lưu rationale và model |
| VLP-04 | Bảy loại mismatch | Unit và links → câu hỏi, bằng chứng, loại | ID ngoài tập bị loại, câu hỏi rỗng bị loại, finding là đề nghị review |
| VLP-05 | Phản hồi người dùng | Item ID, trạng thái, nội dung sửa | Chỉ nhận confirmed, edited, rejected, unclear, bản sửa phải có nội dung |
| VLP-06 | Kiểm tra thuộc tính | Assertion đã xác nhận → kết quả verifier | Timeout và lỗi công cụ phải có trạng thái riêng, ghi bound và phiên bản |
| VLP-07 | Sửa và xác nhận lại | Phản hồi, counterexample → diff và snapshot mới | Mỗi vòng có ID, các xác nhận trên mã đổi phải được vô hiệu hóa |
| EXT-01 | Minh bạch phạm vi phân tích | Danh sách tài liệu → số đã xét, tổng số, cờ cắt | Không được ngầm coi phần chưa xét là đã review |
| EXT-02 | Lịch sử quyết định | Sự kiện xác nhận → thời điểm và giá trị trước/sau | Xuất JSON giữ thứ tự, gắn hash snapshot |

## Quy tắc dữ liệu và đánh giá

Mỗi phiên gồm prompt và nguồn prompt, files, phạm vi mã AI, statements, prompt_units, trace_links, findings, model, thời điểm và trạng thái verifier. Mỗi finding phải có ít nhất một unit làm bằng chứng. Thay đổi câu mô tả chỉ thể hiện phản hồi của reviewer cho đến khi một vòng sửa mã hoàn tất. Trạng thái xác nhận finding thể hiện đánh giá của người dùng và không tự động chứng minh chương trình đúng.

Kiểm thử phải bao gồm đầu vào trống, prompt thiếu, file trùng, syntax lỗi, quote ngoài prompt, ID sai, bản sửa rỗng, lỗi dịch vụ AI và tài liệu vượt giới hạn phân tích. Luồng local phải chạy được khi không dùng dịch vụ AI. Kết quả đánh giá ghi cấu hình, tập dữ liệu, số mẫu và các ca bị loại.

Benchmark S03 dùng `s03-predicted-kind-fp-v2`: TP/FN theo ca dương, FP theo từng phát hiện và gắn với loại dự đoán; ca sạch tính mọi phát hiện là FP. Đầu ra ghi phiên bản chấm. Chấm lại từ đầu ra lưu phải giữ provenance lượt sinh và hash nguồn, ghi rõ chỉ số định vị nào không thể tái tính vì thiếu dòng phát hiện. Bảng trước/sau và giới hạn ở `reports/s03_rescore_2026-12-14/README.md`.

## Đặc tả ban đầu được bảo toàn

# CodeTrust — Đặc tả yêu cầu phần mềm (SRS) bản nháp

**Trạng thái:** Bản nháp dùng để thảo luận; chưa được BKplusSoft hoặc giảng viên phê duyệt.  
**Phiên bản:** 0.1  
**Đề tài:** Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft.  
**Tài liệu liên quan:** [`plan.md`](plan.md), bài *Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming*.

## 1. Mục đích và quy ước

Tài liệu này chuyển kế hoạch CodeTrust thành yêu cầu có thể thiết kế, cài đặt và nghiệm thu. CodeTrust là ứng dụng web cloud dùng trong nội bộ BKplusSoft để hỗ trợ lập trình viên rà soát **một PR hoặc một commit/thay đổi Python cụ thể xuyên nhiều file**. Ý tưởng phương pháp bám theo VLP: dịch mã thành tài liệu hành vi có cấu trúc; truy vết đơn vị yêu cầu tới đơn vị tài liệu và mã; phát hiện sai lệch, đặt câu hỏi xác thực; để con người xác nhận tài liệu; rồi suy ra kiểm tra API và thuộc tính để CrossHair kiểm tra.

Các từ **phải**, **nên**, **có thể** lần lượt biểu thị yêu cầu bắt buộc, khuyến nghị và lựa chọn triển khai. Đây là SRS dự thảo; quyết định về dữ liệu thật, cloud, danh tính và nhà cung cấp LLM còn cần công ty phê duyệt.

## 2. Phạm vi sản phẩm

### 2.1 Trong phạm vi

- Ứng dụng web nội bộ, truy cập từ nhiều địa điểm qua HTTPS.
- Mỗi phiên gắn với một PR, commit hoặc thay đổi cụ thể trong repository Python.
- Đầu vào gồm snapshot/diff và các file liên quan trong giới hạn cấu hình; prompt/yêu cầu gốc (nếu có), tiêu chí chấp nhận, và xác định phần mã do AI tạo.
- AST Python để lấy cấu trúc và vị trí mã; tài liệu hành vi theo bộ cú pháp literate xác định.
- Liên kết truy vết prompt/yêu cầu–tài liệu–mã; phát hiện mismatch và câu hỏi rà soát tập trung.
- Xác nhận/chỉnh sửa/bác bỏ tài liệu bởi lập trình viên; lịch sử phiên bản.
- Sinh/đề xuất API checks, tiền điều kiện, hậu điều kiện, bất biến và assertion; chạy bounded model checking bằng CrossHair trên phần hỗ trợ.
- Unit tests bổ sung trong sandbox riêng biệt.
- Báo cáo kết quả và trạng thái `counterexample_found`, `no_counterexample_found_in_run`, `inconclusive`, `unsupported`, `timeout`, `not_run` có nguồn gốc; không dùng chữ “pass” để hàm ý chứng minh đúng toàn cục.

### 2.2 Ngoài phạm vi MVP

- Hỗ trợ ngôn ngữ mã đích khác Python; tự động merge/deploy hoặc tự sửa mã mà không có duyệt của người dùng.
- Phân tích vô hạn toàn repository, nhiều PR trong một phiên, tích hợp CI tự động hoặc thay thế quy trình review hiện có.
- Chứng minh tính đúng đắn toàn chương trình, đảm bảo phát hiện mọi lỗi, hay coi kết quả CrossHair có giới hạn là bảo đảm tuyệt đối.
- Đưa mã nội bộ/khách hàng lên cloud hoặc gửi đến LLM bên thứ ba trước khi BKplusSoft phê duyệt.

## 3. Người dùng và vai trò

| Vai trò | Nhiệm vụ | Quyền tối thiểu |
|---|---|---|
| Lập trình viên/reviewer | Tạo phiên, nhập PR và yêu cầu, rà soát tài liệu/câu hỏi, xác nhận thuộc tính, duyệt chạy kiểm tra | Chỉ xem/sửa/xóa phiên mình được cấp quyền |
| Quản trị viên thử nghiệm | Quản lý người dùng/nhóm, cấu hình retention và nguồn tích hợp | Quản lý tổ chức và cấu hình; không mặc định đọc nội dung mã |
| Người đánh giá nghiên cứu | Xem số liệu tổng hợp đã khử định danh | Chỉ xem dữ liệu nghiên cứu đã được cho phép |

Đăng nhập ưu tiên SSO/IdP BKplusSoft hiện có nếu công ty cung cấp; nếu không, phải chốt phương thức phù hợp trước pilot.

## 4. Giả định và giới hạn đầu vào

- V0.1 giả định người dùng có quyền hợp pháp cung cấp PR/snapshot và prompt/yêu cầu liên quan.
- Prompt gốc có thể thiếu hoặc không còn. Khi đó, người dùng nhập yêu cầu/tiêu chí thay thế và đánh dấu nguồn là `reconstructed`; hệ thống không được trình bày nó như prompt nguyên bản.
- Một phiên gắn với một pull request GitHub chỉ đọc. PR mẫu do server tạo phục vụ demo cục bộ.
- Giới hạn kích thước snapshot, số file, độ sâu phụ thuộc và thời gian chạy sẽ được cấu hình sau khi thử nghiệm với repository mẫu; mọi file bị bỏ qua phải được báo cho người dùng.
- Kết quả phụ thuộc khả năng CrossHair biểu diễn/khám phá chương trình trong bound đã chọn; `unknown` không có nghĩa là chương trình đúng.

## 5. Quy trình nghiệp vụ chính

1. Người dùng đăng nhập và tạo phiên rà soát.
2. Người dùng tải GitHub PR hoặc PR mẫu, nhập yêu cầu/tiêu chí và đánh dấu các tệp có mã AI sinh ra trước khi phân tích.
3. CodeTrust kiểm tra định dạng/quyền truy cập, lập manifest file, xác định diff và thông báo giới hạn (file bỏ qua, kích thước, parse failure).
4. Python AST parser trích hàm, lớp, điều kiện, lời gọi, imports, trả về, assertion và vị trí dòng; indexer lập quan hệ tham chiếu trong phạm vi đã chọn.
5. Bộ chuyển đổi literate tạo các mệnh đề có cú pháp rõ ràng, giữ cấu trúc điều khiển/data flow và gắn từng mệnh đề với vị trí mã. Phần lời gọi API/biểu thức cần diễn giải được đánh dấu riêng, kèm docstring/tài liệu nếu có.
6. Bộ truy vết chia prompt/yêu cầu thành đơn vị hành vi phân cấp; liên kết ứng viên đến mệnh đề tài liệu và mã theo ngữ nghĩa/ngữ cảnh. LLM judge kiểm tra liên kết ứng viên; hệ thống không tự coi liên kết chưa được xem xét là sự thật chắc chắn.
7. Bộ mismatch detection rà các cặp đã liên kết và đơn vị chưa liên kết; tạo câu hỏi xác thực kèm đoạn yêu cầu, mệnh đề tài liệu, vị trí mã, loại nghi vấn và lý do.
8. Lập trình viên xác nhận, sửa, bác bỏ hoặc để chưa rõ từng mệnh đề/câu hỏi; mỗi thay đổi tạo bản ghi phiên bản và người thao tác.
9. Từ tài liệu đã xác nhận, CodeTrust đề xuất API checks và thuộc tính dạng tiền điều kiện/hậu điều kiện/bất biến. Người dùng xem và duyệt trước khi kiểm chứng.
10. CrossHair chạy trên hàm/assertion được hỗ trợ trong worker cô lập, với timeout/bound đã cấu hình. Phản ví dụ gắn với assertion và trace links liên quan. Unit tests bổ sung được duyệt và chạy trong sandbox.
11. Người dùng xem báo cáo, kết quả `counterexample_found/no_counterexample_found_in_run/inconclusive/unsupported/timeout/not_run`, các giới hạn và đường truy vết; có thể xóa phiên theo chính sách retention.

## 6. Yêu cầu chức năng

### FR-01 — Đăng nhập và phân quyền

- Hệ thống phải xác thực người dùng bằng cơ chế được BKplusSoft phê duyệt.
- Hệ thống phải phân quyền theo tổ chức/vai trò và kiểm tra quyền ở mọi thao tác đọc, sửa, chạy, xuất, xóa.
- Hệ thống phải kết thúc/thu hồi phiên đăng nhập theo chính sách đã chọn.

**Nghiệm thu:** Người dùng không được cấp quyền không thể truy cập phiên của người khác bằng cách sửa ID/URL/API.

### FR-02 — Tạo phiên và khai báo nguồn

- Người dùng phải tạo được phiên gắn với một PR, repository và commit base/head do server lấy từ GitHub, cùng prompt/yêu cầu và tiêu chí chấp nhận do người dùng nhập. PR mẫu có metadata nguồn riêng.
- Người dùng phải có thể khai báo nguồn prompt: `original`, `reconstructed` hoặc `unavailable`.
- Người dùng phải đánh dấu phạm vi mã AI tạo; có thể chọn một phần thay đổi nếu PR gồm cả mã viết tay.
- Hệ thống phải giữ metadata nguồn (repository/commit/hash) nhưng không ghi mã thô vào log.

**Nghiệm thu:** Phiên không bắt đầu phân tích nếu thiếu source snapshot hoặc không thể xác định commit/snapshot; giao diện cho thấy nguồn prompt và phạm vi mã.

### FR-03 — Nhập snapshot/diff an toàn

- Hệ thống phải kiểm tra loại tệp, kích thước, đường dẫn, file trùng lặp và số lượng file trước khi xử lý snapshot PR.
- Hệ thống phải kiểm tra đường dẫn trong manifest PR. API chỉ phân tích snapshot nguồn PR do server tạo và trả HTTP 400 nếu nhận trường `files` hoặc thiếu snapshot hợp lệ.
- Hệ thống phải tạo manifest gồm file nhận, file bỏ qua và lý do.
- Hệ thống phải hỗ trợ xem diff của thay đổi đã chọn; không được tự lấy dữ liệu repository ngoài quyền read-only đã duyệt.

### FR-04 — Phân tích cấu trúc Python

- Hệ thống phải parse Python bằng AST và trích tối thiểu module, class, function, signature, control flow, điều kiện, lời gọi, import, return, raise/assert và line range.
- Hệ thống phải truy vết tham chiếu xuyên file trong giới hạn cấu hình và hiển thị file/symbol không phân tích được.
- Parser phải là nguồn chuẩn cho vị trí mã; LLM không được tự tạo line reference.

**Nghiệm thu:** Với fixture nhiều file, mỗi mệnh đề được sinh có file/dòng hợp lệ; file parse lỗi được đánh dấu rõ và không bị âm thầm bỏ qua.

### FR-05 — Tạo tài liệu literate có cấu trúc

- Hệ thống phải chuyển cấu trúc mã sang tập mệnh đề ngôn ngữ tự nhiên theo grammar/syntax được đặc tả, có thể parse lại và có ngữ nghĩa rõ.
- Phần dịch AST sang tài liệu phải xác định khi có thể; cấu trúc điều kiện, vòng lặp, tham số và trả về phải được giữ.
- Phần không thể diễn giải bằng luật phải được đánh dấu là `LLM-assisted`/`API-level`, kèm nguồn docstring/tài liệu hoặc ghi rõ không có nguồn.
- Hệ thống phải biểu diễn tiền điều kiện, hậu điều kiện và bất biến assertion-based khi chúng có trong mã/tài liệu.
- Mỗi mệnh đề phải có ID ổn định trong phiên, vị trí mã, loại chuyển đổi và nguồn gốc (AST rule/LLM/user edit).

**Nghiệm thu:** Người đọc có thể truy từ mệnh đề về mã; phần LLM không bị trình bày như bản dịch xác định.

### FR-06 — Phân rã yêu cầu và trace links

- Hệ thống phải phân rã prompt/yêu cầu thành đơn vị hành vi/constraint đủ nhỏ; với yêu cầu phức hợp cần giữ quan hệ cha-con/ngữ cảnh.
- Hệ thống phải tạo liên kết ứng viên từ đơn vị yêu cầu tới mệnh đề tài liệu và mã tương ứng.
- Hệ thống phải hiển thị trạng thái liên kết, bằng chứng, nguồn, và độ tin cậy hoặc nhãn cần rà soát.
- Hệ thống phải cho phép reviewer chỉnh, xác nhận hoặc bác bỏ liên kết.
- Nếu prompt nguồn unavailable, không được tạo/hiển thị trace link như thể nó dựa trên prompt gốc.

### FR-07 — Phát hiện sai lệch và câu hỏi xác thực

- Hệ thống phải kiểm tra mismatch trên cả đơn vị đã liên kết (intent–documentation mismatch) lẫn đơn vị yêu cầu/tài liệu chưa liên kết (có thể thiếu hành vi hoặc thừa hành vi).
- Phân loại mismatch dựa trên taxonomy từ bài báo và phải ghi rõ phiên bản taxonomy.
- Mỗi câu hỏi phải chỉ rõ đơn vị prompt, mệnh đề tài liệu, vị trí mã liên quan, loại nghi vấn và lý do; câu hỏi không có bằng chứng phải bị loại hoặc đánh dấu thiếu nguồn.
- Người dùng phải trả lời bằng `take suggestion`, `keep documentation`/xác nhận hiện tại, `edit`, hoặc `comment/clarify`; trạng thái chưa trả lời phải được giữ.

### FR-08 — Xác nhận tài liệu và lịch sử

- Người dùng phải xác nhận/sửa/bác bỏ/đánh dấu chưa rõ từng mệnh đề và phát hiện.
- Hệ thống phải lưu nội dung trước/sau, người thực hiện, thời gian và liên kết nguồn theo phiên bản.
- Chỉ tài liệu/thuộc tính đã xác nhận mới đủ điều kiện đầu vào để sinh verifier checks; phần chưa rõ phải được loại khỏi phạm vi kiểm chứng hoặc đánh dấu rõ.

### FR-09 — API checks và thuộc tính hình thức

- Từ tài liệu đã xác nhận, hệ thống phải đề xuất các điều kiện tiền/hậu, bất biến/assertion và API usage checks liên quan.
- API checks phải gắn với API/docstring/knowledge source được dùng; khi có nhiều hành vi/API khả dĩ hoặc thiếu đặc tả, hệ thống phải hỏi làm rõ thay vì tự chọn.
- Người dùng phải xem và duyệt thuộc tính/kiểm tra trước khi chạy.
- Hệ thống phải lưu phiên bản property, liên kết tới mệnh đề tài liệu và commit/hash mã được kiểm tra.

### FR-10 — CrossHair bounded model checking

- Worker phải gọi CrossHair trên phạm vi hàm/thuộc tính đã duyệt, với phiên bản và tham số chạy được ghi lại.
- Hệ thống phải phân biệt ít nhất: `counterexample_found`, `no_counterexample_found_in_run` (không diễn giải thành chứng minh đúng toàn cục), `inconclusive`, `unsupported`, `timeout`, `error` và `not_run`.
- Bộ chuyển đổi kết quả phải bám theo [tài liệu lệnh `crosshair check`](https://crosshair.readthedocs.io/en/stable/contracts.html): mã thoát 0 nghĩa là lượt chạy không tìm thấy counterexample, 1 là có counterexample, 2 là lỗi khác; giao diện không được đổi kết quả mã 0 thành khẳng định đúng tuyệt đối.
- Khi có counterexample, hệ thống phải hiển thị đầu vào gây lỗi, assertion vi phạm, stack/trace hữu ích và trace link liên quan; không tự sửa mã.
- CrossHair phải chạy trong môi trường cô lập với CPU, bộ nhớ, thời gian, filesystem và outbound network được giới hạn.

### FR-11 — Kiểm thử động bổ sung

- Hệ thống có thể đề xuất unit tests/edge-case tests từ tài liệu đã xác nhận; người dùng phải duyệt trước khi chạy.
- Test runner phải chạy tách biệt khỏi API service và CrossHair worker theo sandbox policy.
- Báo cáo phải phân biệt kết quả test động với kết quả CrossHair; một nhóm test pass không được thay thế trạng thái `unknown` của checker.

### FR-12 — Báo cáo, xuất và xóa

- Báo cáo phiên phải bao gồm commit/snapshot hash, prompt source, file được phân tích/bỏ qua, tài liệu, trace links, phát hiện, xác nhận của người dùng, properties, phiên bản CrossHair/bound, kết quả và giới hạn.
- Xuất dữ liệu chỉ theo quyền; phải có chế độ loại bỏ mã/prompt nhạy cảm.
- Người dùng được phép xóa phiên; hệ thống phải xóa hoặc đánh dấu lịch xóa tất cả bản sao liên quan theo retention/backup policy đã phê duyệt.

## 7. Yêu cầu giao diện

- **Danh sách phiên:** PR/commit, trạng thái, người tạo, thời gian, trạng thái kiểm tra.
- **Tạo phiên:** tải GitHub PR hoặc PR mẫu, nhập yêu cầu, nguồn prompt, phạm vi AI-generated, cảnh báo về dữ liệu.
- **Màn hình rà soát:** ba vùng liên kết: yêu cầu/prompt phân cấp, diff + mã nhiều file, tài liệu literate/câu hỏi; chọn một mục làm nổi bật các vị trí tương ứng.
- **Màn hình xác nhận:** thao tác xác nhận/sửa/bác bỏ/chưa rõ; lịch sử thay đổi và nguồn gốc AI/parser/user.
- **Màn hình kiểm chứng:** danh sách properties/API checks đã duyệt, cấu hình CrossHair, bound/timeout, trạng thái và counterexample.
- **Báo cáo:** summary cùng chi tiết truy vết, exclusions và giới hạn.

Giao diện phải hỗ trợ nội dung dài và điều hướng tới file/dòng; màu sắc không phải cách duy nhất để thể hiện trạng thái.

## 8. Yêu cầu dữ liệu và API

### 8.1 Thực thể chính

`User`, `Organization`, `ReviewSession`, `RepositorySnapshot`, `ChangedFile`, `RequirementUnit`, `BehaviorStatement`, `TraceLink`, `MismatchFinding`, `UserValidation`, `DerivedProperty`, `APICheck`, `CrossHairRun`, `TestRun`, `AuditEvent`.

Mọi thực thể phân tích phải gắn với session và source hash để không trộn kết quả giữa các commit. Không lưu prompt/mã vào audit log.

### 8.2 API hiện hành cho đầu vào PR

- `POST /api/snapshots/github-pr` nhận URL PR hoặc số PR kèm kho `owner/repo`.
- `GET /api/sample`, `/api/sample/figure3`, `/api/sample/repair` cung cấp snapshot PR mô phỏng cục bộ.
- `POST /api/reviews/analyze` nhận snapshot ID và phạm vi tệp AI cùng metadata yêu cầu. Server lấy nội dung tệp và nguồn từ snapshot.

Các API phiên dưới đây gồm cả tên định hướng.
- `GET /api/reviews/{id}` — lấy trạng thái/kết quả.
- `PATCH /api/reviews/{id}/statements/{statementId}` — sửa/xác nhận mệnh đề.
- `PATCH /api/reviews/{id}/trace-links/{linkId}` — xác nhận/chỉnh trace link.
- `POST /api/reviews/{id}/checks/propose` — đề xuất API checks/properties từ phần đã xác nhận.
- `POST /api/reviews/{id}/checks/{checkId}/run` — chạy CrossHair sau khi user duyệt.
- `DELETE /api/reviews/{id}` — yêu cầu xóa phiên.

Đây là tên định hướng, cần hoàn thiện OpenAPI schema trước cài đặt.

## 9. Yêu cầu phi chức năng

### NFR-01 Bảo mật và quyền riêng tư

- HTTPS/TLS; mã hóa dữ liệu lưu trữ; quản lý secrets bằng secret manager của cloud được duyệt.
- Phân quyền theo tổ chức/role, kiểm soát tenant, rate limits và giới hạn payload.
- Mặc định không log mã, prompt, output LLM hoặc secrets; log chỉ metadata vận hành đã giảm thiểu.
- Không gửi mã nội bộ tới LLM bên ngoài cho đến khi được BKplusSoft phê duyệt nhà cung cấp, region, điều khoản và retention.
- Không dùng dữ liệu BKplusSoft để huấn luyện mô hình; cần xác nhận bằng điều khoản nhà cung cấp.

### NFR-02 Cô lập mã không tin cậy

- CrossHair và test runner phải dùng worker/container không đặc quyền, không có credentials, không có outbound network, filesystem tạm và quota/timeout.
- Snapshot PR phải kiểm tra đường dẫn và giới hạn nội dung trước khi phân tích.
- Không chạy mã người dùng trong process của API hoặc frontend.

### NFR-03 Khả năng tái lập và truy vết

- Mỗi kết quả phải ghi source hash, parser/literate grammar version, prompt/model version (nếu có), taxonomy version, CrossHair version/config, timestamp và bounds.
- Cùng một source hash và cấu hình phải tạo artifact có phiên bản, không ghi đè lịch sử xác nhận.

### NFR-04 Hiệu năng và khả dụng

- Tác vụ phân tích/kiểm chứng chạy nền; UI hiển thị trạng thái `queued/running/completed/failed`.
- Ngưỡng thời gian phản hồi và concurrency sẽ được chốt sau khi benchmark trên repository mẫu; mỗi job có timeout hữu hạn.
- Lỗi provider/parser/checker phải thông báo nguyên nhân an toàn và cho phép thử lại khi phù hợp.

### NFR-05 Triển khai cloud

- Đóng gói bằng container, cấu hình theo môi trường, không chứa secrets trong repository.
- Có staging trước pilot, HTTPS, backup/restore cho DB, retention, monitoring và hướng dẫn vận hành.
- Nhà cung cấp cloud/region chưa chốt; chỉ chọn sau khi BKplusSoft xác nhận chính sách dữ liệu và truy cập nội bộ.

## 10. Tiêu chí nghiệm thu tổng hợp

1. Reviewer tạo được một phiên cho một pull request Python hoặc TypeScript nhiều tệp từ GitHub hoặc PR mẫu.
2. Manifest thể hiện file được phân tích/bỏ qua; parser AST trả line references chính xác cho cấu trúc được hỗ trợ.
3. Tài liệu literate được tạo theo grammar đã đặc tả và truy ngược được về AST/source line.
4. Prompt được chia thành đơn vị hành vi; trace links và mismatch questions có bằng chứng; người dùng có thể xác nhận/chỉnh/bác bỏ.
5. Chỉ properties đã xác nhận mới được gửi sang CrossHair.
6. CrossHair trả kết quả phân biệt có counterexample, không tìm thấy counterexample trong lượt chạy, inconclusive/unsupported, timeout/error và chưa chạy; kết quả truy vết về property và source hash, không gọi “không tìm thấy” là chứng minh toàn cục.
7. Worker/test runner được kiểm tra có timeout, giới hạn tài nguyên và không có network/credential.
8. Báo cáo phiên chứa provenance, kết quả, giới hạn và không lẫn unit-test pass với formal checking.
9. Xóa phiên và chính sách log/retention hoạt động theo cấu hình đã phê duyệt.
10. Pilot/reporting đáp ứng các yêu cầu nghiên cứu và hình thức của học phần; kết quả triển khai công ty có bằng chứng/xác nhận phù hợp.

## 11. Quyết định còn mở — cần BKplusSoft/giảng viên xác nhận

1. Repository Python/PR nào làm pilot; phần mã AI-generated và prompt gốc có thể cung cấp không?
2. Có được dùng cloud không; provider/region và cách truy cập nội bộ nào được duyệt?
3. Có được gọi LLM bên ngoài không; nếu không, có endpoint nội bộ nào không?
4. SSO/IdP, nhóm/quyền và retention mã nguồn được yêu cầu thế nào?
5. Mức hỗ trợ phiên bản Python/dependency và giới hạn runtime CrossHair nào phù hợp?
6. Framework tests hiện dùng (ví dụ pytest), số developer tham gia và cách xin consent/đánh giá.
7. Báo cáo hướng TT/đề tài cụ thể được giảng viên xác nhận chưa?

## 12. Theo dõi thay đổi

| Phiên bản | Thay đổi | Trạng thái |
|---|---|---|
| 0.1 | Bản SRS đầu tiên theo VLP, Python/CrossHair, PR nhiều file và yêu cầu cloud nội bộ | Nháp — chờ khảo sát và duyệt |


## Mẫu tái tạo Hình 3

GET /api/sample/figure3 trả payload chuẩn của form phân tích. Payload chứa một file Python với hàm lỗi và prompt diễn giải giữ chỗ chưa đặc tả quy tắc đặt tên. Oracle và bản sửa chỉ dùng trong bộ kiểm thử. Finding từ mô hình phải có ít nhất một ID bằng chứng hợp lệ và nhãn thuộc Bảng II.

## Bằng chứng benchmark sau phản biện

PR100 kiểm tra luồng phân tích snapshot với diff Git cục bộ và SHA xác thực từ bundle, qua cùng `analyze_pr` mà giao diện sử dụng sau khi nhập PR. Tập này bổ sung bằng chứng cho FR-03, FR-04, FR-06 và tạo baseline FR-07. Năm loại ngoài proxy heuristic chưa có số đo trên PR100 với mô hình. Phép thử riêng trên 20 ca ngưỡng đối chiếu FR-10 tại lớp verifier, với hợp đồng từ tiêu chí có sẵn. Kết quả hiện tại và lệnh tái lập nằm ở [PR100](../reports/pr100/README.md). Nghiệm thu triển khai doanh nghiệp vẫn cần [pilot BKplusSoft](bkplussoft_pilot_template.md) có dữ liệu và người tham gia thật.
