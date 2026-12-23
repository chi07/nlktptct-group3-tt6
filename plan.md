# Checklist nghiệm thu đến 100%

- [x] Tổng quát hóa gợi ý trên form khi bật mô hình và khi chạy cục bộ.

- [x] Tổng hợp đóng góp và hướng đánh giá trong [codetrust.md](codetrust.md).

## Giới hạn đầu vào theo PR — 2026-11-18

- [x] Rút gọn tiêu đề và mô tả trang rà soát PR, xác nhận giao diện được phục vụ qua HTTP.

- [x] Hiển thị trạng thái tải PR, chuyển mẫu sang link trực tiếp và chạy lại demo vòng sửa trên Chrome.

- [x] Rút gọn câu chữ giao diện, kiểm tra trạng thái CrossHair và API trên Chrome.

- [x] Bổ sung hướng dẫn demo đề xuất sửa và kiểm chứng, gồm hợp đồng mẫu Python và test ca biên TypeScript.

- [x] Đánh dấu trường bắt buộc, kiểm tra phạm vi ít nhất một tệp, làm nổi nút tải và bỏ nút Hình 3 trên trang chính.

- [x] Rút gọn form và hiển thị đích mô hình theo cấu hình. Chrome tải PR Python bằng URL, TypeScript bằng số và kho, cả hai phân tích cục bộ.

- [x] Dọn mã lặp và mã không dùng. Kiểm thử API từ chối route phiên sai cấu trúc, chạy 95 test và browser acceptance vòng sửa.

- [x] Kiểm tra hai PR demo thật trên `main` qua HTTP cục bộ. Lần tải đầu chạy bằng token trong `.env`. Thêm kiểm thử hồi quy cho hunk có dòng bắt đầu bằng `++`.

- [x] Xóa mã ZIP/Git cục bộ đã mất điểm vào, giữ kiểm thử HTTP từ chối upload. Chạy lại 93 test và ba PR mẫu.

- [x] Chuẩn bị hướng dẫn copy nội dung form cho demo Python và TypeScript, gồm cách nhập PR bằng URL hoặc số.

- [x] FR-02/FR-03. Tải PR GitHub chỉ đọc, xác nhận phạm vi AI trước khi phân tích. Server giữ mã và nguồn theo snapshot ID. PR mẫu có provenance riêng và chạy offline.
- [x] Kiểm thử nhập PR giả lập, thiếu/sai snapshot ID, từ chối upload, guard cục bộ và vòng sửa từ PR mẫu. `make test` đạt 99/99 và `node --check Code/static/app.js` đạt.
- [x] Chrome xác nhận luồng tải PR giả lập, vô hiệu hóa snapshot khi đổi số PR và phân tích mẫu Hình 3 offline.
- [x] Đẩy hai repo demo Python và TypeScript cùng nhánh nền và nhánh thay đổi. Xác minh mỗi diff remote có ba tệp và CodeTrust phân tích được cả hai bộ mã cục bộ.
- [x] Xác minh luồng import PR thật trên `main` với hai PR demo #1 đã mở.

- [x] Tích hợp main cf59ba3 vào s08: giữ kế hoạch S08 và phần GitHub PR/TypeScript; kiểm tra guard Python-only, snapshot hỗn hợp và đồng bộ lịch sử phiên. Nghiệm thu sau merge: 98 tests (95 đạt, 3 skipped), cú pháp JS/parser và browser S08 đạt; model giả, CrossHair thật.

- [x] Đóng gói thay đổi S08 trên nhánh `s08` theo yêu cầu bàn giao: make test 91 ca (88 đạt, 3 skipped), JS syntax và git diff --check đạt; không phục hồi báo cáo sinh tự động đã bỏ khỏi workspace.

- [x] S09 bổ sung theo ảnh: căn checkbox phê duyệt cạnh nhãn, kiểm tra desktop/tablet/mobile và thao tác nhãn/bàn phím; make test 91 ca, 3 skipped (2026-11-18).

## Kế hoạch S08 — vòng đề xuất sửa, diff, snapshot mới, xác nhận lại và kiểm tra lại

**Đề tài:** Xây dựng phần mềm CodeTrust hỗ trợ LTV rà soát mã do AI tạo ra tại BKplusSoft dựa trên VLP.

**Phạm vi được giao ngày 2026-11-18:** cập nhật phần S08 và phần giao diện/kiểm thử trực tiếp phục vụ S08 theo kế hoạch đã lập và yêu cầu triển khai tiếp theo. Kế thừa Python stdlib + HTML/CSS/JavaScript hiện có; không đưa chuyển React, cloud, đăng nhập hay sửa benchmark vào hạng mục này.

**Cập nhật sau yêu cầu triển khai:** đã thực hiện S08.1–S08.5 và kiểm thử logic/HTTP/UI/CrossHair thật. `make test`: 91 ca, 88 đạt, 3 skipped; browser không lỗi/tràn ngang 1440/768/390. Evidence tại `Experiments/s08-tests.txt`, `Experiments/s08_browser_evidence.json`; mô hình sinh patch trong test là fixture giả xác định. S08.6 còn kiểm chứng đề xuất bằng LLM thật được phép, nên chưa đóng S08 toàn bộ. Thiết kế chi tiết dưới đây được giữ làm căn cứ; mục “hiện trạng” là ảnh chụp trước triển khai.

### 1. Căn cứ và hiện trạng đã kiểm tra

- Nguồn người dùng chỉ định: `/home/hoangbui/Downloads/2607.02333v1.pdf`, SHA-256 `d760e10fe8c6746ff2d0bd4318223be31bcedd6db206b7bb9d5209333a9607b5`; trùng từng byte với `Paper/Supplementary/2607.02333v1.pdf`.
- Bài báo §IV-A (tr. 4): review–repair nhiều vòng; reviewer sửa tài liệu thì sửa Python và dịch lại tài liệu; sau xác nhận mới kiểm chứng; phản ví dụ quay lại vòng sửa; có giới hạn số vòng. Hình 3 (tr. 5) minh họa luồng này. §IV-D (tr. 7): gửi đầu vào gây lỗi và assertion vi phạm cho LLM, kiểm chứng thuộc tính được người dùng xác nhận. Diff, cách lưu snapshot và chính sách vô hiệu hóa xác nhận là thiết kế của CodeTrust, không phải chi tiết được bài báo quy định.
- Đã có `vlp.propose_repair`, `server.propose_repair_for`, `server.apply_repair` và hai API `/repair/propose`, `/repair/apply`. Có bảo vệ áp dụng trùng và tạo review mới; chưa có preview diff hay UI vòng sửa. `app.js::renderDiff` chỉ đang hiển thị diff nhập Git.
- Đầu vào hiện chỉ có counterexample hoặc finding đã xác nhận; chưa nhận trực tiếp mệnh đề reviewer sửa và chưa đưa đủ acceptance criteria/revised_text vào payload sửa. Việc giữ nguyên chữ ký mới là chỉ dẫn cho LLM, chưa được kiểm tra bằng AST. `function_span` tính cả decorator nhưng đoạn nguồn đưa cho LLM bắt đầu ở `def`, nên phải xử lý nhất quán để không mất decorator.
- `apply_repair` bỏ metadata nguồn/criteria, tự chạy CrossHair trước khi người dùng xác nhận snapshot mới và không mang mục tiêu kiểm tra cũ sang luồng chuẩn bị kiểm tra của review con. Hash hiện chưa phân biệt acceptance criteria. Các điểm này phải sửa trong S08.
- Kiểm thử tập trung hiện tại: `PYTHONPATH=codetrust .venv/bin/python -m unittest discover -s Code/tests -p test_repair_loop.py -v`: 9 test, 7 đạt, 2 skipped vì chưa có CrossHair. Không gọi mô hình thật trong lần lập kế hoạch.

### 2. Luồng đích và các quyết định cho bản đầu

`Phản hồi reviewer / counterexample → đề xuất → xem diff → áp dụng → review/snapshot con → xác nhận lại → chuẩn bị thuộc tính → phê duyệt chạy → CrossHair → kết quả hoặc vòng sửa tiếp`.

- Một đề xuất sửa đúng một hàm đồng bộ cấp module trong file AI-generated; giữ nguyên tên, chữ ký, annotations và decorator. Không mở rộng ngay sang class method, async, thêm/xóa hàm, thêm imports hay nhiều file. Trường hợp ngoài phạm vi phải báo rõ; alias `top_level_function` hiện còn tìm được method nên cần chặn tường minh ở đường sửa. Những file ngữ cảnh vẫn có trong snapshot để phân tích/kiểm tra, không bị vá.
- Đề xuất không làm đổi mã, xác nhận hoặc kết quả cũ. Áp dụng chỉ vá snapshot trong bộ nhớ, không ghi cây Git hay tự commit. Duyệt áp dụng mã và duyệt thực thi mã là hai thao tác riêng trong sản phẩm.
- Giữ nguyên review cha; review con có ID và hash mới, liên kết cha/root/repair và số vòng. Đặt mọi xác nhận/link/finding của review con về pending, CrossHair not_run; chưa tối ưu tự kế thừa xác nhận của phần không đổi. Đây là lựa chọn bảo thủ, cần công bố ảnh hưởng tới công sức review.
- Sau áp dụng chạy lại AST, API checks tĩnh, call edges và gợi ý local; nhãn analysis_mode phải phản ánh local. Không tự gọi lại LLM. Chạy lại VLP bằng LLM khi người dùng chọn rõ là phần mở rộng tùy chọn, không phải điều kiện hoàn thành luồng S08 local.
- Đồng ý dùng AI ở review cha không tự trở thành phê duyệt chạy mã hoặc tự gửi snapshot con. UI cho đồng ý dùng mô hình ở lần đề xuất trên snapshot con; `/repair/propose` nhận lựa chọn cho lời gọi đó và lưu provenance, không cần phân tích lại chỉ để cấp quyền. Vẫn giữ tương thích với consent hiện có của phiên gốc.
- Giới hạn mặc định đề xuất cho bản đầu: tối đa 3 snapshot sửa đã áp dụng trên một nhánh, có cấu hình; đây là giả định của nhóm, bài báo chỉ nêu giới hạn số vòng mà không quy định con số trong §IV-A. Mỗi vòng do reviewer chủ động; đề xuất bị bác bỏ/lỗi không tự tạo vòng tiếp hoặc dùng hết số snapshot.

### 3. Các bước cập nhật code theo thứ tự phụ thuộc

| Bước | File/chức năng | Thay đổi dự kiến | Điều kiện kiểm tra |
|---|---|---|---|
| S08.1 | `server.py`, `vlp.py` | Chuẩn hóa đầu vào từ edited statement, confirmed finding hoặc counterexample; giữ nguyên văn prompt, criteria, mệnh đề gốc/sửa, ghi chú reviewer, property và counterexample; chỉ gửi ngữ cảnh cần thiết | Payload đủ ý định mới, không có oracle/credentials; từ chối nhiều nguồn kích hoạt mâu thuẫn, ID sai, finding chưa xác nhận, counterexample hết hiệu lực |
| S08.2 | `Code/repair.py` mới, tích hợp `server.py` | Tách helper thuần cho chọn hàm, kiểm tra AST/chữ ký/decorator, dựng toàn bộ candidate file, unified diff và fingerprint; server vẫn điều phối review/LOCK/HTTP | Diff được tính từ snapshot cha và chính candidate sẽ áp dụng; không chấp nhận sai tên/chữ ký, nhiều hàm, mã lỗi, sửa ngoài scope, no-op hoặc vượt giới hạn snapshot |
| S08.3 | `server.py::propose_repair_for/apply_repair` | Lưu đề xuất và version bằng chứng; áp dụng nguyên candidate đã preview, bảo toàn metadata, tạo snapshot/review con, lưu lineage; bỏ chạy CrossHair trong apply | Cha không đổi; con giữ criteria/nguồn; không kế thừa kết quả/xác nhận; từ chối stale/duplicate, xử lý retry và lỗi không tạo con mồ côi |
| S08.4 | `server.py::save_validation/propose_checks/run_checks`, `verifier.py` nếu cần | Khôi phục mục tiêu kiểm chứng cũ dưới dạng cần xác nhận; ánh xạ hàm/mệnh đề trên AST mới; giữ contract làm bản nháp, tạo check mới sau duyệt | Không dùng ID/dòng cũ làm bằng chứng hiện hành; không coi xóa/làm yếu assertion là sửa thành công; kết quả gắn hash snapshot/property hiện tại |
| S08.5 | `static/index.html`, `app.js`, `styles.css` | Thêm thao tác đề xuất từ tài liệu/finding/counterexample, panel giải thích + diff, áp dụng/bác bỏ, điều hướng cha–con và nhắc xác nhận lại; nối với Bước 4 hiện có | Người dùng hoàn tất luồng qua UI, không cần tự gọi API; không có thao tác áp dụng nào tự chạy mã; đổi phiên không hiển thị dữ liệu/form/check cũ |
| S08.6 | `tests/test_repair_loop.py`, test HTTP/UI, README và tài liệu | Cập nhật test cũ vốn kỳ vọng recheck ngay trong apply; bổ sung test lifecycle, dùng CrossHair thật cho nghiệm thu và ghi bằng chứng demo | Kiểm tra đủ luồng thành công/thất bại, phân biệt mô hình giả với mô hình thật; chỉ đóng S08 khi đủ bằng chứng theo mục 7 |

Tách module repair ở bước S08.2 nhằm kiểm thử phép vá và diff độc lập; không tái cấu trúc các pipeline khác. `snapshot.py` chỉ cần helper hash/manifest nếu tái sử dụng hợp lý, không thay đổi quyền đọc Git/ZIP.

### 4. Hợp đồng dữ liệu/API dự kiến

Giữ hai route hiện có để giảm ảnh hưởng phần việc các thành viên khác:

- `POST /api/reviews/{id}/repair/propose`: chọn đúng một `check_id`, `finding_id` hoặc `statement_id`; `reviewer_note` tùy chọn và lựa chọn dùng AI. Với finding chưa có statement (ví dụ missing_steps), reviewer chọn rõ file/hàm đích hiện có và server kiểm tra phạm vi. Trả ID, nguồn bằng chứng, nguyên văn cũ/mới, giải thích, unified diff, hash cha/candidate, fingerprint phản hồi, trạng thái proposed. Không áp dụng.
- `POST /api/reviews/{id}/repair/apply`: `repair_id`, `approved=true`, `expected_snapshot_sha256`; server tự đối chiếu fingerprint hiện hành. Trả review con và lineage; không gọi verifier. Cùng một đề xuất chỉ tạo được một con; retry sau thành công trả lại con đã tạo, không nhân đôi.
- Thêm `POST /api/reviews/{id}/repair/reject` để lưu bác bỏ có lý do; dùng GET review hiện có để tải lại proposal/lịch sử và điều hướng cha–con. GET/export không tự làm phát sinh công việc.
- Tái sử dụng `/validation`, `/checks/contract`, `/checks/propose`, `/checks/run` cho xác nhận và kiểm tra lại; không thêm endpoint riêng tự bỏ qua cơ chế phê duyệt.

Các trường tối thiểu cần bổ sung cho `repair`: nguồn kích hoạt, target path/function, nội dung phản hồi và property gốc, base/candidate hash, fingerprint yêu cầu/xác nhận/hợp đồng/kết quả, diff, model/endpoint-host/prompt-version/timestamp (không secrets), status và child_review_id. Fingerprint phải thay đổi khi reviewer đổi validation/contract/kết quả liên quan; kiểm tra lại sau lúc chờ mô hình và trước khi apply. Đề xuất cũ chuyển stale và yêu cầu tạo lại.

Trạng thái đề xuất: `proposed → applying → applied`, hoặc `rejected`/`stale`; thất bại áp dụng có thể khôi phục proposed nếu bằng chứng vẫn hiện hành. Mã nguồn review cha bất biến, nhưng trạng thái đề xuất và liên kết con được ghi như sự kiện lịch sử. Dùng LOCK cho reservation/publication, không giữ LOCK khi chờ mô hình/checker. Kiểm tra phiên còn tồn tại và version còn khớp trước khi publish; rollback lỗi không để snapshot/review con mồ côi.

Snapshot con cần giữ prompt/source/scope/criteria và provenance gốc. Head commit gốc là nguồn xuất phát, không khẳng định mã đã vá chính là nội dung của commit Git đó: gắn `modified_from_commit`/`snapshot_kind=repair` và trạng thái xác minh nguồn phân biệt. Không gắn lại snapshot_id của Git cũ cho nội dung đã thay đổi. Lập lại manifest/hash theo file mới, giữ danh sách file bị bỏ qua của nguồn gốc với nhãn lịch sử; lưu `source_diff` của PR ban đầu riêng, `repair_diff` là cha→con và có `diff_base` rõ ràng trên UI. Không hiển thị diff Git cũ như diff của mã đã vá.

Giữ snapshot hash hiện hữu tương thích; bổ sung hash yêu cầu/cấu hình (có prompt_source và acceptance criteria) cho fingerprint và provenance. Quyền dùng mô hình được ghi riêng, không dùng thay cho tính bất biến của nội dung hay phê duyệt thực thi.

### 5. Quy tắc xác nhận lại và kiểm tra lại

1. Apply tạo con và lập lại tài liệu; mọi item pending, chưa có check được phê duyệt/kết quả hiện hành. Lịch sử cũ vẫn xem được qua lineage, không chép thành xác nhận mới.
2. Lưu `required_checks` tham chiếu property/contract đã dẫn tới sửa; kèm fingerprint AST của assertion và symbol, không dựa riêng line number vì phép vá có thể dịch dòng. Thông báo các thuộc tính đã duyệt khác trong hàm bị sửa cũng cần xét lại.
3. Reviewer xác nhận mệnh đề mới. Contract cũ được đưa ra dạng nháp để đối chiếu và nhập lại qua form trên statement mới; không tự lưu/runnable. Assertion mất/thay đổi/không ánh xạ duy nhất phải đánh dấu needs_formalization; reviewer cần mô tả và duyệt property mới, không tự coi “không còn assert” là hết lỗi. Lưu liên hệ nếu mục tiêu đã được chủ động sửa, không so sánh hai property khác nhau như cùng một phép kiểm tra.
4. Chuẩn bị check mới, chọn phê duyệt rồi mới `/checks/run`. Recheck dùng snapshot con và đúng property đã xác nhận. So sánh với kết quả cha chỉ khi property tương ứng và có đủ provenance.
5. Có counterexample thì có thể đề xuất vòng tiếp; timeout/error/unsupported/thiếu CrossHair/thiếu property không phải đã sửa thành công. `no_counterexample_found` vẫn là kết quả trong giới hạn, không phải chứng minh; `confirmed_all_paths` cũng giữ cảnh báo giới hạn công cụ. Không tự đóng các finding chỉ vì một check không thấy lỗi; UI nêu rõ số mục tiêu đã kiểm tra/còn thiếu.

### 6. Kiểm thử và kịch bản demo

| Nhóm | Ca bắt buộc |
|---|---|
| Đề xuất | Edited statement thực sự có revised_text trong payload; finding chưa xác nhận bị chặn; nguồn requirement không có statement chọn target hợp lệ; counterexample phải thuộc version hiện hành; không rò oracle |
| Candidate/diff | Đổi điều kiện biên, thêm dòng, decorator, default/keyword-only/return annotation; từ chối sai signature, mã lỗi, nhiều hàm, ngoài scope/no-op; candidate preview bằng candidate apply |
| Snapshot/lịch sử | Cha và file ngữ cảnh không đổi, con có hash/lineage mới, criteria/metadata đủ; phân biệt source commit với patched source; manifest/diff mới hợp lệ; mọi validation/check pending |
| Đồng thời/lỗi | Validation/contract/result đổi khi chờ model hoặc sau preview, phiên bị xóa, apply kép/retry, đề xuất đã reject, lỗi analyze; không chạy stale hoặc sinh nhiều con; giới hạn số vòng |
| Recheck | Apply không gọi `verifier.run_check`; xác nhận/phê duyệt lại mới chạy; line assertion dịch được ánh xạ; xóa/làm yếu assert không tạo kết luận thành công; contract độc lập phát hiện bản vá giả; unknown/timeout/error không đổi thành pass |
| HTTP/UI | Đề xuất→diff→reject hoặc apply→xác nhận→kiểm tra→về cha→vòng tiếp; escape mã trong diff; loading/lỗi/retry; form và checkbox không giữ từ snapshot trước; export chứa lineage và kết quả đúng version |

Demo chính nên dùng fixture hàm có kiểu số nguyên và contract rõ ràng, ví dụ `clamp(x, hi)` được yêu cầu trả giá trị trong `[0, hi]` với `hi >= 0`, bản lỗi chỉ chặn biên dưới. CrossHair tìm phản ví dụ cho postcondition, đề xuất sửa cả biên trên, reviewer xem diff, tạo con, xác nhận/duyệt lại cùng contract rồi chạy lại. Thêm demo “bản vá chỉ xóa assertion” phải bị phát hiện là mất mục tiêu. Đây là fixture của nhóm; không gọi là ví dụ nguyên bản của bài báo. Mã tham chiếu/expected patch chỉ nằm trong test/evaluator, không đưa cho model sửa.

Phát triển dùng mô hình giả xác định để test logic, không cần API ngoài. Nghiệm thu riêng một lượt đề xuất với endpoint được phép (ưu tiên local nếu có) và CrossHair thật; lưu model/config, diff, snapshot IDs/hashes, phản hồi reviewer, kết quả trước/sau, timeout và giới hạn. Mô hình giả không chứng minh chất lượng đề xuất của LLM thật.

### 7. Checklist hoàn thành phần việc được giao

- [x] Đọc đúng PDF người dùng chỉ định, đối chiếu với bản repo, đọc mã/tests/UI và chạy test S08 hiện hành; hoàn thành kế hoạch này.
- [x] S08.1 Đề xuất nhận đúng phản hồi/criteria/counterexample và bảo vệ quyền gửi dữ liệu.
- [x] S08.2 Có candidate/diff được kiểm tra và version bằng chứng để chặn stale.
- [x] S08.3 Áp dụng tạo snapshot mới đúng provenance, giữ cha, không thực thi mã và không kế thừa xác nhận.
- [x] S08.4 Reviewer xác nhận/duyệt lại rồi mới recheck đúng property; phát hiện bản vá xóa nghĩa vụ.
- [x] S08.5 Dùng được toàn bộ luồng trong trình duyệt, xem diff và điều hướng cha–con.
- [ ] S08.6 Test hồi quy/HTTP/UI/CrossHair thật đã đạt, tài liệu đã cập nhật. Còn một lượt đề xuất bằng LLM thật tại endpoint được phép để khép nghiệm thu đầy đủ; model giả chỉ xác nhận logic ứng dụng.

Lệnh kiểm tra khi triển khai: từ gốc `make test` với interpreter của IDE, `node --check Code/static/app.js`, `make run` rồi chạy kịch bản trình duyệt. Kết quả toàn suite lần rà soát trước có lỗi do Python 3.10/Git 2.25.1 và thiếu CrossHair; cần xử lý/ghi rõ điều kiện môi trường, không nhận skipped là đạt. Chưa cài công cụ/gọi dịch vụ mới trong lần lập kế hoạch này. Chỉ đóng S08 sau nghiệm thu các ô trên; S10 và các mục cloud/nghiên cứu còn lại do nhóm theo dõi riêng.

## Kết quả rà soát độc lập ngày 2026-11-18

Lần rà soát này phân tích và ghi bằng chứng, không triển khai sửa ứng dụng. Chi tiết ở đầu `docs/implement_notes.md`; các kết quả cũ bên dưới được giữ làm lịch sử.

- [x] Đọc lại yêu cầu, bài VLP §III–V, Bảng I–II/Hình 3 và hướng dẫn tiểu luận §I.4/IV; kiểm tra mã cùng artifact hiện có.
- [x] Kiểm thử trên Python 3.10.18/Git 2.25.1: 56 đạt, 6 lỗi, 13 skipped trên 75 test; JavaScript đạt kiểm tra cú pháp; HTTP local mẫu Hình 3 hoạt động. Chưa tái xác nhận CrossHair vì môi trường này chưa cài.
- [x] Chạy baseline local trên 21 ca, lưu `Experiments/benchmark_local_2026-11-18.json` (recall 0 cả 7 nhóm); nhận diện hai artifact LLM cũ nhưng chưa đủ provenance để nghiệm thu.
- [ ] Làm rõ phiên bản Python/Git hỗ trợ và sửa test fixture tương ứng; hai test hiện đòi Python 3.12 dù README ghi 3.10+.
- [ ] S08/FR-02: bảo toàn acceptance criteria và metadata nguồn khi tạo phiên sau sửa; bổ sung định danh requirements/config để phân biệt các lần phân tích khác yêu cầu.
- [ ] S03/S10: sửa cách phân bổ false positive theo taxonomy dự đoán, thống nhất đơn vị chấm điểm và chạy lại benchmark trước khi công bố precision.
- [ ] S11: đồng bộ README con, SRS, checklist cũ và nhãn UI với mã thực tế; phân biệt rõ artifact đã có và kết quả đã nghiệm thu.

## Checklist bàn giao trước lần rà soát

Mở rộng TypeScript (.ts) theo hướng chuyển đổi dựa trên AST ở §IV-B. Tái dùng snapshot, truy vết và xác nhận. CrossHair, phân giải lời gọi liên tệp và kiểm tra API của Python chưa được mở rộng sang TypeScript. Kiểm chứng: 80 test đạt, gồm hai test TypeScript.

Mốc FR-02/FR-03 (2026-11-18): nhập PR GitHub chỉ đọc theo URL hoặc số PR, ghi base/head và chạy phân tích cục bộ. Đây là phần tích hợp đầu vào cho luồng §IV-A, Hình 3 của bài báo. Giả định GitHub.com, chỉ tệp Python thay đổi. Ba test giả lập GitHub và toàn bộ 78 test đạt.

Mốc 2026-11-18 (S08/S09, bài báo §IV-A và §IV-D): chặn áp dụng trùng bản sửa, đặt lại kết quả CrossHair khi xác nhận hoặc hợp đồng đổi, tổng hợp kết quả theo tập kiểm tra hiện hành. Kiểm thử cục bộ: 75/75 đạt, cú pháp JavaScript đạt.

100% được xác định khi tất cả bước dưới đây có bằng chứng chạy thành công. Ước lượng 30% trước đây là nhận định sơ bộ, chưa có phép đo trọng số. Theo dõi tiến độ bằng checklist này.

- [x] S01 Đối chiếu mục III–V, Bảng I–II và Hình 3 với kiến trúc hiện tại.
- [x] S02 Tái tạo Hình 3, kiểm thử trùng tên và không trùng tên, ghi giả định quy tắc đặt tên sau làm rõ.
- [ ] S03 Bổ sung ca kiểm chứng cho đủ bảy nhóm mismatch, giữ oracle ngoài dữ liệu gửi detector. (Đã xong: corpus 21 ca = 7 nhóm x 2 dương + 1 âm, oracle tách riêng, harness tính precision/recall/định vị, test chống rò oracle. Detector LLM đã chạy thật (nhánh `feat/s05`): Qwen3.8-27B/Groq, 4 add-on, 21/21 ca, P=0,54, R=0,50, `Experiments/s03_groq_qwen3.8-27b_addons.json`, lệnh `python3 -m benchmark.run_resumable`. Còn mở: chạy lại sau merge main 26/11 (server.py đổi), thêm model thứ hai, corpus lớn hơn; số liệu hiện chỉ mang tính thăm dò.)
- [ ] S04 Hoàn thiện tài liệu phân cấp, grammar và kiểm tra giới hạn cú pháp Python. (Đã xong một phần: thêm with, augassign, walrus, del, import, global/nonlocal, break/continue, await, yield, lambda, ifexp, comprehension, match, try-else/TryStar; parent_id phân cấp; review.grammar_coverage liệt kê câu lệnh chưa hỗ trợ như TypeAlias; 5 test. Còn mở: chưa có đánh giá chất lượng bản dịch với người dùng, câu lệnh type/def generic, decorator và f-string chưa mô tả riêng, giao diện chưa hiển thị cây phân cấp và grammar_coverage, chưa kiểm tra trên mã thực tế.)
- [ ] S05 Kiểm chứng prompt hierarchy, embedding top-3, judge, lưu ứng viên bị bác bỏ, xử lý unit không có liên kết. (Nhánh `feat/s05`, 2026-11-26, dạng add-on không sửa `vlp.py`: `vlp_extras.py` lưu mọi ứng viên top-3 kèm quyết định judge vào `review.rejected_candidates`, tính unit chưa liên kết bằng mã vào `review.unlinked` và đưa cho bước mismatch; judge chỉ xét tương ứng, không xét đúng sai; prompt phân rã chặt hơn và gộp unit trùng; `llm_provider.py` cho OpenRouter/Groq/Qwen. 44 test mô hình giả lập (gồm test cho `retrieve_candidates`/`judge_links` chung), đã chạy thật trên corpus S03. Còn mở: chưa có nhãn trace chuẩn nên chưa đo precision/recall của truy hồi và judge; embedding đang là lexical cục bộ; giao diện chưa hiển thị `rejected_candidates` và `unlinked`; add-on chưa vào luồng mặc định của server.)
- [x] S06 Xây API knowledge base có nguồn và phiên bản, truy hồi ba lựa chọn, verifier sử dụng API. (Nhánh `feat/s06`, 2026-11-21: KB 186 mục, mỗi mục khảo sát thật trên CPython 3.9–3.13 bằng `apikb_versions.py`, 186/186 khớp, bảng `Experiments/apikb_version_diff.csv`; verifier kiểm tra từng phiên bản đích 3.10–3.13 (API/tham số bị xóa hoặc chưa có, gán đối số theo chữ ký phiên bản, quy tắc giá trị), cảnh báo deprecated/tài nguyên/kết quả bỏ qua, `kb_misses` và độ phủ; `lookup()`/`alternatives()` cho S05; chọn phiên bản đích trên UI. Bộ đo nhãn bằng thực thi: held-out precision 100%, recall 73,3% trên API trong KB, 0 báo nhầm; nhóm thay đổi phiên bản 19/19 lỗi so với 9/19 khi bỏ thông tin phiên bản; độ phủ mã nguồn 93,9%. Chi tiết `Experiments/s06_results.md`. Còn mở: chọn ứng viên top-3 bằng LLM và nối vào `detect_mismatches` (S05), kiểu tham số, ablation pass@1 §V-F khi có API LLM.)
- [x] S07 Worker CrossHair chạy thực, thuộc tính được xác nhận, counterexample, timeout và trạng thái unknown. (Đã xong: Code/verifier.py + POST /api/reviews/<id>/checks/run, chạy thật CrossHair 0.0.113 trong Code/.venv trên Windows/Unix, chỉ assert đã xác nhận và được phê duyệt; tách trạng thái counterexample/confirmed_all_paths/no_counterexample_found/timeout/unsupported/error; hợp đồng pre/post/raises do reviewer nhập qua POST /checks/contract; bổ sung gợi ý hợp đồng cục bộ từ AST qua POST /checks/suggest_local_contract + nút UI Bước 4; hỗ trợ hàm cấp module và phương thức trong class cấp module (instance, @staticmethod, @classmethod); 14/14 test trong tests/test_verifier.py đạt. Lưu ý: sandbox cô lập OS chỉ áp dụng trên macOS/Linux.)
- [ ] S08 Vòng đề xuất sửa, diff, snapshot mới, xác nhận lại và kiểm tra lại.
- [ ] S09 Hoàn thiện nâng cấp lịch sử, báo cáo, điều hướng bằng chứng và kiểm tra giao diện end-to-end. (Đã xong một phần: giao diện có phê duyệt và chạy CrossHair, nhập hợp đồng pre/post, hiển thị api_checks, grammar_coverage, thụt lề theo parent_id; API end-to-end đã chạy bằng HTTP thật. Chưa kiểm tra bằng trình duyệt tự động; còn mở: nâng cấp lịch sử/báo cáo, điều hướng từ finding tới mã, kiểm thử giao diện trong trình duyệt.)
- [ ] S10 Thực nghiệm baseline và nâng cấp, ablation, precision, pass@1, token, thời gian, lưu cấu hình và kết quả thô.
- [ ] S11 Đồng bộ SRS, README, implementation notes, báo cáo kết quả và giới hạn đã kiểm chứng. (Đã xong một phần: docs/traceability.md với ma trận bài báo, requirements, FR; README và SRS trỏ tới ma trận, sửa chỗ lệch về CrossHair. Còn mở: báo cáo kết quả, đồng bộ lại sau S03/S05/S08/S10, quyết định FR-10 (nâng mã hay sửa SRS).)

Thực hiện tuần tự S02–S11, chạy kiểm thử liên quan ở mỗi bước. Chỉ đánh dấu hoàn tất khi tiêu chí của bước đã được kiểm chứng. Thiếu dịch vụ hoặc dữ liệu thực nghiệm phải ghi rõ trạng thái và tiếp tục phần độc lập có thể thực hiện.

# Kế hoạch tái tạo VLP và nâng cấp CodeTrust

## Phạm vi nghiên cứu cập nhật ngày 16/11/2026

Nguồn chuẩn là Paper/Supplementary/2607.02333v1.pdf, Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming. Mục III cung cấp nghiên cứu lỗi, mục IV và Hình 3 cung cấp phương pháp, Bảng II quy định phát hiện mismatch, mục V quy định đánh giá. Các số liệu trong bài báo chỉ dùng làm kết quả tham chiếu của tác giả.

## Ma trận tái tạo

| Thành phần | Căn cứ | Hiện trạng | Điều kiện hoàn thành |
|---|---|---|---|
| Chuyển Python thành tài liệu | IV-B, Bảng I | AST và mô tả tiếng Việt một phần | Kiểm tra điều kiện, thứ tự, biểu thức, phạm vi hàm và nguồn |
| Ngôn ngữ literate | IV-B | Chưa có grammar LALR(1) | Grammar, parser và kiểm tra cấu trúc tương ứng Python |
| Prompt phân cấp | IV-C | Có LLM trích nguyên văn | Kiểm tra span và parent, loại nội dung không liên quan triển khai |
| Truy vết | IV-C | Embedding top-3 và LLM judge | Lưu cả ứng viên và quyết định, kiểm tra ngữ cảnh |
| Câu hỏi mismatch | Bảng II | Có bảy loại | Đánh giá trên nhãn độc lập và dẫn chiếu unit hợp lệ |
| API knowledge base | IV-C, IV-D | Chưa có | Docstring, nguồn, phiên bản, ba API tương tự và kiểm tra sử dụng |
| Xác nhận thuộc tính | IV-D | Assertion được xác nhận | Lưu liên hệ thuộc tính với phiên bản mã |
| CrossHair và sửa mã | IV-D | Chưa có worker | Counterexample, timeout, vòng sửa và xác nhận lại |

## Các giai đoạn và tiêu chí bàn giao

1. Chốt protocol và dữ liệu. Tạo ma trận bài báo–yêu cầu–kiểm thử. Dựng ví dụ Hình 3 với trường hợp trùng tên và không trùng tên. Lưu prompt thiếu quy tắc đặt tên, câu hỏi làm rõ, câu trả lời và oracle độc lập.
2. Hoàn thiện baseline. Giữ nguyên quy trình AST, prompt phân cấp, embedding top-3, judge và bảy loại mismatch. Ghi rõ giới hạn hỗ trợ Python. Mỗi câu hỏi phải truy về yêu cầu hoặc dòng tài liệu.
3. Hoàn thiện verifier. Xây API knowledge base có phiên bản, xác nhận thuộc tính trước khi kiểm tra. Worker CrossHair có timeout và môi trường tách biệt. Lưu counterexample và phân biệt lỗi, hết thời gian, chưa chạy và kết quả trong giới hạn tìm kiếm.
4. Vòng sửa. Đưa phản hồi người dùng và counterexample vào đề xuất sửa. Hiển thị diff, phân tích lại snapshot và yêu cầu xác nhận lại những mệnh đề thay đổi.
5. Nâng cấp truy vết bằng chứng. Lưu snapshot hash, lịch sử quyết định, xuất báo cáo JSON. Đánh dấu phạm vi tài liệu bị cắt để người dùng biết độ bao phủ thực tế.
6. Đánh giá. Chạy cùng tập tác vụ cho baseline và bản nâng cấp, cùng model và ngân sách. Báo pass@1 bằng kiểm thử oracle, precision mismatch bằng nhãn độc lập, thời gian review, token và chi phí. Chạy ablation bỏ TLR và bỏ API knowledge base. Lưu thất bại cùng thành công.

## Protocol thực nghiệm

Tập minh họa ban đầu gồm lỗi thao tác đổi tên ở Hình 3, thiếu bước, bước thừa, sai toán hạng biên, sai thứ tự thực thi, thiếu tri thức miền và prompt chưa đủ đặc tả. Mỗi ca có mã lỗi, yêu cầu, nhãn, câu hỏi mong đợi, mã sau làm rõ và kiểm thử. Ca do nhóm xây dựng phải ghi nguồn cảm hứng và giả định bổ sung. Oracle chỉ được evaluator hoặc người mô phỏng sử dụng. Precision có mẫu số bằng số finding được gán nhãn, mẫu số bằng không trả về null. Pass@1 tính trên một kết quả cuối cho mỗi tác vụ. Thử nghiệm local nhỏ chỉ chứng minh pipeline hoạt động trong phạm vi đó.

## Kế hoạch cũ để đối chiếu

Các mục dưới đây được giữ để bảo toàn nội dung ban đầu. Thứ tự ưu tiên và trạng thái hiện hành được quy định bởi phần cập nhật phía trên.

# CodeTrust: Kế hoạch xây dựng phần mềm

## 1. Thông tin đề tài

**Tên đề tài:** Xây dựng phần mềm CodeTrust hỗ trợ lập trình viên rà soát và xác nhận mã nguồn do AI tạo ra tại BKplusSoft.

**Định hướng:** Xây dựng một ứng dụng web nội bộ, triển khai trên cloud để nhân viên BKplusSoft có thể truy cập từ nhiều địa điểm. Phiên bản đầu hỗ trợ rà soát thay đổi trong **một pull request (PR) hoặc một commit/thay đổi cụ thể**, truy vết xuyên nhiều file trong repository Python. Python được chọn làm ngôn ngữ mã mục tiêu để bám sát nguyên mẫu VLP và dùng CrossHair như bài báo. React là lựa chọn giao diện CodeTrust; backend dịch vụ có thể dùng Node.js/TypeScript nhưng không phải mã mục tiêu phân tích. Các ngôn ngữ mã mục tiêu khác để giai đoạn sau.

**Bằng chứng về Python và CrossHair trong bài báo:** Phần mô tả VLP nêu rõ hệ thống xử lý các chi tiết đặc thù Python; Hình 1 minh họa “Python API-usage checks” và “Validated and verified Python program” (bài báo, tr. 1–2). Phần IV-D “Automated Verification After User Validation” mô tả các thuộc tính đã được người dùng xác nhận được kiểm tra bằng bounded model checking; tác giả ghi cụ thể: “we use CrossHair” để khám phá ký hiệu các đường chạy và tìm đầu vào vi phạm assertion (bài báo, tr. 7). Vì vậy, chọn Python và CrossHair cho mã mục tiêu là quyết định có căn cứ trực tiếp từ bài báo.

**Nền tảng nghiên cứu:** Bài *Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming*. VLP đặt tài liệu ngôn ngữ tự nhiên có cấu trúc rõ ràng làm lớp trung gian giữa prompt và mã. Tài liệu được tạo theo quy tắc cú pháp nhằm làm rõ ngữ nghĩa chương trình; liên kết truy vết từ prompt tới các dòng tài liệu giúp LLM tập trung phát hiện sai khác và nêu các dòng đáng ngờ cho người dùng rà soát. Sau khi người dùng xác nhận/chỉnh sửa tài liệu, hệ thống suy ra kiểm tra sử dụng API và thuộc tính hình thức, rồi kiểm tra mã Python bằng bounded model checking với CrossHair. CodeTrust sẽ hiện thực các nguyên lý này trong phạm vi một PR/commit Python xuyên nhiều file; mọi phần giản lược so với VLP gốc phải được nêu rõ trong báo cáo.

### Ánh xạ các thành phần VLP sang CodeTrust

| Thành phần trong bài báo | Cách áp dụng/điều chỉnh trong CodeTrust |
|---|---|
| Ngôn ngữ literate không mơ hồ; dịch mã sang tài liệu theo cú pháp, phần lớn xác định | Xây bộ quy tắc Python dựa trên AST; giữ cấu trúc điều khiển, tham số, biểu thức, lời gọi và trả về. Với lời gọi API hoặc biểu thức khó diễn giải theo luật tĩnh, đánh dấu riêng phần cần LLM giải thích và đưa docstring/tài liệu API làm căn cứ. |
| Trace links từ đơn vị hành vi trong prompt sang câu/mệnh đề tài liệu | Chia prompt/yêu cầu thành các ràng buộc thực thi được; chia tài liệu thành đơn vị hành vi nhỏ; khôi phục liên kết dựa trên ngữ nghĩa và ngữ cảnh mã, rồi dùng LLM judge xác nhận liên kết ứng viên. Giữ liên kết phân cấp để không làm mất điều kiện/phạm vi trong yêu cầu dài. |
| Phát hiện sai lệch tinh vi và câu hỏi xác thực tập trung | Kiểm tra cặp đơn vị đã liên kết và các đơn vị chưa liên kết; phân loại mismatch theo taxonomy rút ra từ bài báo; hiện đoạn nghi vấn, lý do, mã nguồn và câu hỏi cho người dùng phản hồi. Không biến phán đoán LLM thành kết luận đúng/sai cuối cùng. |
| Tài liệu được người dùng xác nhận làm giao diện cho kiểm tra | Cho phép xác nhận/chỉnh sửa/bác bỏ mệnh đề, tiền điều kiện, hậu điều kiện và bất biến. Chỉ các nội dung đã xác nhận mới được đưa sang bước tạo API checks/property checks. |
| API checks và bounded model checking | Dùng Python API/docstring checks và CrossHair để tìm phản ví dụ cho assertion đã xác nhận, theo cách tiếp cận của bài báo. Khóa phiên bản và giới hạn tài nguyên CrossHair; công cụ không hỗ trợ/không kết luận phải trả trạng thái unknown, không gộp với pass. Unit tests động là phần bổ trợ, không thay thế model checking. |

**Giới hạn chuyển giao:** Dùng cùng ngôn ngữ và verifier với nguyên mẫu làm giảm khác biệt công nghệ, nhưng CodeTrust vẫn cần tự đánh giá chất lượng bộ dịch literate, trace links và quy trình con người trong bối cảnh PR thực tế tại BKplusSoft. Kết quả pass@1 của bài báo không được xem là kết quả dự kiến/đảm bảo của CodeTrust.

## 2. Bối cảnh và vấn đề

Lập trình viên có thể dùng trợ lý AI để sinh hoặc sửa endpoint và hàm backend. Đoạn mã có thể biên dịch hoặc vượt qua một số kiểm thử nhưng vẫn không đúng đầy đủ yêu cầu, chẳng hạn thiếu điều kiện biên, kiểm tra quyền truy cập hoặc xử lý lỗi. Đọc mã thủ công tốn thời gian, còn để chính AI tự đánh giá mã không tạo được cơ sở xác nhận độc lập.

CodeTrust hướng tới một quy trình có con người tham gia: AI hỗ trợ chuyển mã thành mô tả hành vi dễ đọc; công cụ liên kết mô tả với mã và yêu cầu; lập trình viên xem xét, chỉnh sửa, xác nhận các ý nghĩa; công cụ tạo gợi ý kiểm thử và chạy kiểm thử trong môi trường giới hạn. Kết quả là hỗ trợ rà soát, không phải chứng nhận mã an toàn hay đúng tuyệt đối.

## 3. Mục tiêu

1. Xây dựng ứng dụng web cloud dùng được bởi nhân viên BKplusSoft ở nhiều địa điểm.
2. Hỗ trợ nhập yêu cầu và chọn một PR hoặc commit/thay đổi cụ thể trong repository Python.
3. Phân tích diff cùng các phụ thuộc liên quan xuyên nhiều file, trong giới hạn cấu hình được xác định cho MVP.
4. Tạo mô tả hành vi cho luồng thay đổi, kèm tham chiếu tới file, dòng và quan hệ giữa các đơn vị mã liên quan.
5. Làm nổi bật điểm mơ hồ, thiếu yêu cầu, điều kiện biên hoặc khả năng sai khác để người dùng ưu tiên rà soát.
6. Cho người dùng sửa và xác nhận mô tả; lưu dấu vết quyết định và phiên bản.
7. Từ tài liệu đã xác nhận, suy ra kiểm tra API và thuộc tính hình thức; kiểm tra chúng trên mã Python bằng CrossHair bounded model checking. Kiểm thử thực thi bổ sung, không thay thế bước kiểm chứng hình thức.
8. Đánh giá tính khả dụng và mức hỗ trợ phát hiện sai khác trên một tập tác vụ thử nghiệm được công ty cho phép sử dụng.

## 4. Câu hỏi nghiên cứu và tiêu chí đánh giá

**Các câu hỏi nghiên cứu (RQs) dự kiến cho hướng đánh giá triển khai thực tế tại BKplusSoft:**

- **RQ1:** Tài liệu hành vi có cấu trúc, được truy vết từ yêu cầu tới mã qua nhiều file, giúp lập trình viên hiểu và xác nhận thay đổi do AI tạo ra như thế nào?
- **RQ2:** Cơ chế phát hiện sai khác và câu hỏi rà soát tập trung của CodeTrust ảnh hưởng ra sao tới khả năng phát hiện lỗi/lệch yêu cầu trong một PR hoặc commit Python?
- **RQ3:** Các kiểm tra API/thuộc tính được suy ra từ tài liệu đã xác nhận có tính khả thi và hữu ích đến mức nào khi áp dụng cho PR/commit thử nghiệm tại BKplusSoft?

Các câu hỏi này là dự thảo, cần hiệu chỉnh sau khảo sát quy trình và xác nhận của công ty. Chúng đáp ứng yêu cầu tối thiểu ba RQs cho hướng đánh giá triển khai thực tế; nếu nhóm đổi sang hướng nghiên cứu khoa học thì cần bổ sung/điều chỉnh theo yêu cầu tương ứng trong hướng dẫn môn học.

Đánh giá ở quy mô nghiên cứu thử nghiệm, không khẳng định hiệu quả cho toàn công ty nếu cỡ mẫu nhỏ:

- Tỷ lệ sai khác/lỗi cài cắm được phát hiện (recall), và tỷ lệ cảnh báo đúng (precision).
- Precision/recall của trace links, độ chính xác của mismatch finding và tỷ lệ câu hỏi xác thực được người dùng đánh giá là có ích.
- Thời gian hoàn thành tác vụ rà soát.
- Số ca kiểm thử hữu ích được xác nhận hoặc bổ sung.
- Mức độ hiểu được mô tả hành vi và mức hữu ích theo khảo sát ngắn/thang Likert.
- Ghi nhận định tính về cảnh báo sai, nội dung khó hiểu và điểm vướng trong quy trình.

So sánh có thể dùng thiết kế trong cùng người tham gia: một nhóm tác vụ làm theo cách hiện tại và một nhóm tương đương làm với CodeTrust; cân bằng thứ tự và độ khó để giảm ảnh hưởng học tập. Chỉ thu thập dữ liệu có chấp thuận của công ty và người tham gia; dùng dữ liệu mẫu/tổng hợp nếu không được phép dùng mã nội bộ.

## 5. Đối tượng sử dụng và phạm vi

### Người dùng

- **Lập trình viên:** tạo phiên rà soát, kiểm tra/sửa mô tả, xác nhận hành vi, xem và chạy kiểm thử.
- **Quản trị viên thử nghiệm:** quản lý người dùng/nhóm, chính sách lưu trữ và cấu hình tích hợp.
- **Người đánh giá nghiên cứu:** xem số liệu tổng hợp đã khử định danh, nếu được ủy quyền.

### Trong phạm vi MVP

- Ứng dụng web nội bộ, truy cập qua HTTPS.
- Tạo phiên rà soát từ một PR/commit/thay đổi cụ thể; nhập prompt/yêu cầu ban đầu, xác định phần mã AI tạo (nếu thay đổi có cả mã viết tay) và tiêu chí chấp nhận, rồi cung cấp snapshot repository hoặc kết nối chỉ đọc tới repository thử nghiệm. Nếu prompt gốc không còn, người dùng phải ghi rõ yêu cầu tái dựng/tiêu chí; hệ thống không được giả vờ có prompt nguồn để tạo trace link.
- Python, phân tích diff và các file phụ thuộc liên quan trong repository; giới hạn dung lượng, số file, độ sâu truy vết và thời gian xử lý.
- Truy vết thay đổi từ diff sang các hàm/module liên quan, lời gọi giữa chúng và kiểm thử liên quan trong phạm vi giới hạn; cho phép người dùng xem, xác nhận hoặc bổ sung file liên quan.
- Chuyển cấu trúc chương trình thành các câu mô tả theo bộ cú pháp/từ vựng có kiểm soát (ví dụ điều kiện, vòng lặp, lời gọi, trả về, ngoại lệ); lưu liên kết hai chiều giữa từng câu, vị trí mã và phần yêu cầu/prompt liên quan.
- Dùng trace links và taxonomy sai lệch để nêu câu hỏi xác thực cụ thể về dòng/mệnh đề đáng ngờ; người dùng có thể xác nhận, chỉnh sửa, bác bỏ hoặc đánh dấu chưa rõ.
- Từ tài liệu đã được người dùng xác nhận, suy ra kiểm tra API và thuộc tính hình thức Python; chạy CrossHair bounded model checking với bound/thời gian/ngữ nghĩa được hỗ trợ, đồng thời tạo unit tests thực thi bổ sung. Mọi giới hạn/ngữ nghĩa không hỗ trợ phải được báo rõ; trạng thái unknown không được coi là pass.
- Rà soát thủ công, sửa/xác nhận từng mục, lịch sử phiên bản.
- Gợi ý kiểm thử dựa trên mô tả được xác nhận; chạy một tập con an toàn trong sandbox hoặc xuất kiểm thử để người dùng tự chạy.
- Nhật ký thao tác tối thiểu và xóa phiên theo chính sách.

### Ngoài phạm vi MVP

- Phân tích không giới hạn toàn bộ repository, nhiều PR cùng lúc hoặc tích hợp CI/CD tự động.
- Hỗ trợ TypeScript/JavaScript, Java, C/C++, React/JSX ở tư cách mã cần phân tích, Flutter/Dart.
- Tự động sửa mã hoặc tự động merge/deploy.
- Cam kết phát hiện toàn bộ lỗi, phân tích bảo mật toàn diện hoặc chứng minh hình thức tổng quát.
- Gửi mã nguồn BKplusSoft tới dịch vụ LLM bên ngoài trước khi có phê duyệt chính thức.
- Dùng dữ liệu thật của khách hàng trong nghiên cứu khi chưa được cho phép.

## 6. Luồng sử dụng chính

1. Người dùng đăng nhập bằng cơ chế được BKplusSoft phê duyệt.
2. Tạo phiên rà soát, chọn một PR/commit từ snapshot repository được cung cấp hoặc kết nối repository thử nghiệm chỉ đọc, xác định phần thay đổi do AI tạo, và nhập prompt/yêu cầu/tiêu chí chấp nhận tương ứng.
3. Xác định diff và các file Python liên quan rồi gửi phân tích.
4. Backend xác thực đầu vào, phân tích cú pháp, loại bỏ dữ liệu không cần thiết và tạo định danh phiên.
5. Parser trích cấu trúc và vị trí mã; bộ chuyển đổi tạo tài liệu hành vi theo cú pháp rõ ràng, ưu tiên quy tắc xác định từ cấu trúc mã. Mỗi câu tài liệu liên kết về symbol/file/dòng.
6. Hệ thống liên kết prompt/yêu cầu với câu tài liệu; LLM đề xuất các câu/mối liên kết đáng ngờ và câu hỏi xác thực tập trung, kèm bằng chứng.
7. Người dùng xem song song yêu cầu, mã, tài liệu và câu hỏi; xác nhận, chỉnh sửa, bác bỏ hoặc đánh dấu chưa rõ. Mọi thao tác được lưu phiên bản.
8. Chỉ từ các câu đã được người dùng xác nhận, hệ thống suy ra kiểm tra API/thuộc tính và gợi ý test; gắn từng kiểm tra với yêu cầu, câu tài liệu và mã nguồn.
9. Người dùng duyệt kiểm tra/test trước khi chạy; test thực thi trong container sandbox không có mạng, giới hạn CPU/bộ nhớ/thời gian và hệ thống tệp tạm. CrossHair trả trạng thái có counterexample/không tìm thấy trong lượt chạy/inconclusive/unsupported/timeout kèm điều kiện đã kiểm tra; không tìm thấy counterexample không được diễn giải là chứng minh đúng toàn cục.
10. Hiển thị kết quả và truy vết ngược về yêu cầu/tài liệu/mã, cùng trạng thái chưa xác minh nếu có; cho phép xóa phiên và xuất báo cáo đã khử bí mật.

## 7. Chức năng cần xây dựng

### MVP bắt buộc

- **F1. Xác thực và phân quyền:** đăng nhập, vai trò người dùng, giới hạn truy cập theo tổ chức; ưu tiên SSO/IdP hiện có nếu công ty cung cấp.
- **F2. Phiên rà soát:** tạo, xem, đổi tên, xóa; ghi nhận thời gian và người thực hiện; gắn phiên với PR hoặc commit cụ thể.
- **F3. Nhập liệu an toàn và nguồn gốc:** nhập prompt/yêu cầu, snapshot/PR diff và nguồn gốc phần mã AI tạo; giới hạn kích thước/file; cảnh báo không nhập secrets/thông tin khách hàng; phân biệt prompt gốc với yêu cầu được nhập lại.
- **F4. Phân tích cấu trúc và truy vết:** parse Python; trích hàm, tham số, nhánh và vị trí dòng; lần theo imports và lời gọi liên quan từ file thay đổi; báo lỗi parse, file thiếu hoặc giới hạn truy vết rõ ràng.
- **F5. Dịch mã sang tài liệu hành vi có cấu trúc:** tạo câu mô tả theo bộ cú pháp/từ vựng giới hạn, gồm đầu vào/đầu ra, điều kiện, vòng lặp, lời gọi, ngoại lệ và side effect; phân biệt câu suy ra bằng phân tích cấu trúc với phần LLM diễn giải. Mỗi câu phải dẫn tới vị trí mã cụ thể; không tạo nhận định không có bằng chứng.
- **F6. Truy vết prompt–tài liệu–mã và phát hiện sai khác:** chia yêu cầu thành đơn vị hành vi phân cấp; nối từng đơn vị với câu tài liệu và mã liên quan; LLM xác nhận liên kết ứng viên rồi kiểm tra cả cặp đã nối và nội dung chưa nối để phát hiện thiếu/sai hành vi theo taxonomy; hiển thị nguồn, lý do và độ bất định, không kết luận thay người dùng.
- **F7. Rà soát có người tham gia:** người dùng có thể xác nhận, sửa, bác bỏ hoặc đánh dấu chưa rõ từng câu/câu hỏi; lưu phiên bản và người xác nhận; không coi output LLM là đã xác nhận.
- **F8. Kiểm tra suy ra từ tài liệu đã xác nhận:** sinh kiểm tra cách dùng API và assertion tiền điều kiện/hậu điều kiện/bất biến có liên kết tới câu đã xác nhận; lập trình viên duyệt trước khi chạy. Dùng CrossHair để bounded model checking các hàm/thuộc tính Python được hỗ trợ; unit/integration test trong sandbox là bằng chứng động bổ sung. Trường hợp CrossHair không hỗ trợ, inconclusive hoặc timeout phải được báo riêng; “không tìm thấy counterexample” không phải bằng chứng đúng toàn cục.
- **F9. Sandbox:** chạy kiểm thử đã duyệt trong môi trường cô lập, không có thông tin xác thực hoặc quyền truy cập mạng; thời gian sống ngắn.
- **F10. Báo cáo:** tóm tắt trace links, mục đã xác nhận/chưa rõ, câu hỏi xác thực, kiểm tra/test đã chạy và giới hạn; xuất Markdown/JSON.
- **F11. Quản trị dữ liệu:** xóa phiên, cấu hình retention, hạn chế log nội dung mã, audit hoạt động thiết yếu.

### Sau MVP nếu được ưu tiên

- Tích hợp repository/pull request chỉ đọc và phân tích diff.
- SSO/SCIM, nhóm dự án, chính sách dữ liệu nhiều cấp.
- Hỗ trợ thêm framework kiểm thử Node phổ biến tại công ty.
- Bộ quy tắc phân tích bảo mật tĩnh bổ sung.

## 8. Kiến trúc đề xuất

Thiết kế ban đầu theo dạng modular monolith để nhóm nhỏ có thể triển khai, kiểm soát và vận hành; tách worker xử lý tác vụ nền khi cần.

- **Frontend:** React + TypeScript; giao diện phiên rà soát, diff/line references và xác nhận.
- **Backend API:** Node.js + TypeScript; REST API, xác thực, điều phối phiên và phân quyền.
- **Worker:** tiến trình Python riêng cho AST/literate conversion/API checks/CrossHair, cô lập khỏi dịch vụ API; hàng đợi tác vụ có thể thêm khi tải tăng.
- **Cơ sở dữ liệu:** PostgreSQL lưu người dùng, phiên, mô tả, trạng thái xác nhận và metadata; không lưu mã thô dài hạn mặc định.
- **Object storage:** tùy chọn, mã hóa và TTL ngắn nếu phải lưu tệp; MVP có thể tránh lưu file sau khi xử lý.
- **LLM gateway:** một adapter phía server để thay nhà cung cấp/model; chỉ bật nhà cung cấp đã được BKplusSoft phê duyệt. Không gửi nội dung nhạy cảm nếu chưa có thỏa thuận/quyết định phù hợp.
- **Code parser/indexer:** Python `ast` để lấy cấu trúc, imports, lời gọi và vị trí mã trong tập file thuộc snapshot; LLM giải thích nhưng không thay parser làm nguồn vị trí/truy vết.
- **Verifier/API checker:** CrossHair bounded symbolic execution cho assertion đã xác nhận và kiểm tra API Python dựa trên docstring/knowledge base phù hợp; lưu phiên bản/cấu hình/bound để kết quả có thể tái lập.
- **Test runner:** worker/container sandbox độc lập cho pytest/unit tests và CrossHair; không chạy mã người dùng trong tiến trình API.
- **Triển khai:** Docker images, môi trường staging trước production, HTTPS/reverse proxy, secrets manager, sao lưu DB, giám sát lỗi và cập nhật bảo mật.

Nhà cung cấp cloud cụ thể **chưa được chọn**. Trước khi triển khai với dữ liệu công ty cần BKplusSoft xác nhận cloud được phép, vùng lưu trữ, SSO, chính sách mã nguồn và nhà cung cấp LLM. Có thể phát triển local bằng Docker Compose và giữ cấu hình triển khai portable để chuyển sang cloud được duyệt.

### Các thực thể dữ liệu chính

- `User` / `Organization` / `Role`
- `ReviewSession` (trạng thái, người tạo, thời gian, retention deadline)
- `CodeArtifact` / `RepositorySnapshot` (nguồn snapshot, branch/commit/PR metadata, danh sách file đã chọn, hash; nội dung thô với TTL ngắn nếu cần)
- `ChangedFile` / `CodeReference` (đường dẫn, diff hunk, symbol, line range, liên kết gọi/import giữa các file)
- `Requirement` (nội dung, tiêu chí chấp nhận)
- `BehaviorItem` (mệnh đề có cấu trúc, vị trí mã, nguồn, trạng thái xác nhận, chỉnh sửa)
- `TraceLink` (prompt/tiêu chí ↔ câu tài liệu ↔ symbol/file/dòng; loại liên kết, bằng chứng, độ tin cậy)
- `ReviewFinding` (câu hỏi/cảnh báo, bằng chứng, trạng thái)
- `DerivedCheck` (kiểm tra API/thuộc tính được suy ra từ câu đã xác nhận, loại kiểm tra và bộ kiểm chứng/test runner sử dụng)
- `TestCase` / `TestRun` (mã kiểm thử, trạng thái duyệt, kết quả, giới hạn chạy)
- `AuditEvent` (sự kiện truy cập/thay đổi, không ghi nội dung mã hoặc prompt nhạy cảm)

## 9. API và giao diện mức khái niệm

Các endpoint ví dụ để định hướng thiết kế, chưa phải hợp đồng API cuối:

- `POST /api/reviews` — tạo phiên và gắn metadata PR/commit.
- `POST /api/reviews/{id}/source` — cung cấp diff/snapshot hoặc tham chiếu repository đã được cấp quyền chỉ đọc.
- `POST /api/reviews/{id}/analyze` — gửi yêu cầu để phân tích thay đổi và các file Python liên quan.
- `GET /api/reviews/{id}` — lấy trạng thái và kết quả.
- `PATCH /api/reviews/{id}/behavior-items/{itemId}` — sửa/xác nhận một mục.
- `POST /api/reviews/{id}/tests/propose` — tạo gợi ý kiểm thử từ mô tả đã xác nhận.
- `POST /api/reviews/{id}/tests/{testId}/run` — yêu cầu chạy sau khi người dùng duyệt.
- `DELETE /api/reviews/{id}` — xóa phiên và dữ liệu liên quan.

Giao diện chính gồm: danh sách phiên; form nhập; trang rà soát ba vùng (yêu cầu, mã nguồn, mô tả/cảnh báo); màn hình duyệt kiểm thử; báo cáo kết quả và trạng thái dữ liệu.

## 10. Phi chức năng, quyền riêng tư và an toàn

- Mã hóa TLS khi truyền và mã hóa lưu trữ theo khả năng cloud được chọn.
- Kiểm soát truy cập theo vai trò, session an toàn, chống CSRF/XSS, rate limit và giới hạn payload.
- Tách tenant/organization; chỉ BKplusSoft được phép truy cập deployment nội bộ.
- Mặc định không ghi mã nguồn, prompt hoặc output nhạy cảm vào log; che secrets trước khi gửi model nếu quy trình được duyệt.
- Chính sách retention ngắn, hiển thị rõ cho người dùng; xóa phiên có thể xóa dữ liệu liên quan theo thiết kế.
- LLM output được xem là không tin cậy; escape nội dung, không chạy lệnh do model đề xuất trực tiếp.
- Sandbox không mạng, không mount host/credential, user không đặc quyền, filesystem tạm, quota tài nguyên và timeout.
- Kiểm thử mã nguồn ứng dụng và cấu hình triển khai trước khi pilot; theo dõi lỗi, thời gian xử lý và chi phí model ở dạng tổng hợp.
- Không dùng mã/prompt công ty để huấn luyện mô hình; xác minh điều khoản nhà cung cấp trước khi bật tích hợp.

## 11. Kế hoạch thực hiện theo giai đoạn

Học phần bố trí tiểu luận trong ba tuần. Do đó, bảng dưới đây là kế hoạch **prototype nghiên cứu và báo cáo trong ba tuần**, không phải cam kết triển khai production toàn công ty trong cùng thời gian. Ưu tiên chạy prototype trên dữ liệu tổng hợp/mã nguồn mở; chỉ pilot mã BKplusSoft khi có chấp thuận.

| Tuần | Công việc trọng tâm | Sản phẩm bàn giao | Tiêu chí hoàn tất |
|---|---|---|---|
| 1 — Khảo sát, nghiên cứu, đặc tả | Khảo sát quy trình BKplusSoft; chọn use case/PR Python; đọc VLP và tài liệu liên quan; chốt ≥3 RQs, baseline/metrics; review `docs/srs.md`; chốt grammar literate và thuộc tính kiểm tra; xác nhận dữ liệu/cloud/LLM | Biên bản khảo sát; RQs/phương pháp; SRS và wireframe đã chỉnh; bộ fixture nhiều file | Có xác nhận phạm vi/use case; nguồn dữ liệu và prompt được cho phép hoặc thay bằng dữ liệu tổng hợp; giới hạn CrossHair được định nghĩa |
| 2 — Xây dựng prototype cốt lõi | Dựng app tối thiểu; Python AST và literate converter; trace links prompt–tài liệu–mã; mismatch questions; UI review/confirm; lưu version/provenance | Luồng end-to-end từ một PR/commit mẫu tới tài liệu và xác nhận của người dùng | Câu tài liệu có line references; câu hỏi có bằng chứng; trạng thái chỉ đổi sau thao tác người dùng; case lỗi được hiển thị |
| 3 — Kiểm chứng, đánh giá, báo cáo | API checks/properties; CrossHair với giới hạn; sandbox; so sánh tác vụ baseline/CodeTrust nếu có người tham gia; phân tích kết quả, threats/limitations; hoàn thiện báo cáo, slide, mã nguồn và hướng dẫn | Prototype demo; dữ liệu/fixture hợp lệ; kết quả theo RQs; báo cáo đầy đủ và ngắn; slide; hướng dẫn chạy | Có kết quả có thể lặp lại, nêu rõ counterexample/không tìm thấy trong lượt chạy/inconclusive; có xác nhận công ty nếu báo cáo tuyên bố pilot tại BKplusSoft |

**Sau ba tuần:** Hoàn thiện bảo mật/SSO, backup/restore, monitoring, review pháp lý và triển khai production trên cloud được BKplusSoft chọn. Không đưa mã thật lên môi trường cloud/staging trước khi có quyết định bằng văn bản về provider, region, quyền truy cập, LLM và retention.

## 12. Dữ liệu thử nghiệm và đánh giá

- Khởi đầu bằng repository Python nhỏ, tổng hợp hoặc mã nguồn mở có giấy phép phù hợp; mỗi tác vụ tương ứng một PR/commit/thay đổi xuyên nhiều file.
- Tạo cặp prompt/yêu cầu và thay đổi: đúng yêu cầu, thiếu điều kiện biên, sai xử lý lỗi, sai xác thực/ủy quyền ở mức an toàn, sai kiểu dữ liệu/validation; lỗi có thể nằm ở file trực tiếp đổi hoặc tương tác với dependency liên quan. Chuẩn bị trace chuẩn giữa yêu cầu, mệnh đề hành vi và vị trí mã.
- Để người có chuyên môn lập nhãn lỗi và xác nhận đáp án chuẩn trước đánh giá.
- Mỗi tác vụ ghi nhận: phát hiện đúng/sai, thời gian, số lần sửa mô tả, test được chấp nhận, đánh giá hữu ích.
- Đánh giá riêng độ bao phủ và độ chính xác của liên kết truy vết prompt–tài liệu–mã; phân tích câu hỏi xác thực có giúp tìm sai khác hay gây cảnh báo sai.
- Chỉ dùng project code nội bộ sau khi có chấp thuận, xác định nơi xử lý/lưu trữ, retention và người có quyền truy cập.
- Báo cáo giới hạn của tập dữ liệu, người tham gia và model; không khái quát quá mức.

## 13. Rủi ro và giảm thiểu

| Rủi ro | Giảm thiểu |
|---|---|
| Mã công ty rò rỉ qua LLM/cloud/log | Phê duyệt kiến trúc và provider trước; chế độ dữ liệu tổng hợp; không log nội dung; retention ngắn |
| Tài liệu hoặc trace link sai nhưng nghe hợp lý | Sinh phần cấu trúc bằng quy tắc xác định khi có thể; mọi mệnh đề trỏ về mã; trace links có nguồn; người dùng xác nhận; đo precision/recall và giữ trạng thái chưa xác minh |
| Prompt nguồn không đầy đủ/không tồn tại | Phân biệt prompt gốc với tiêu chí do người dùng nhập lại; không dựng trace giả; ghi mức bao phủ và giới hạn |
| Câu hỏi LLM gây nhiễu | Chỉ hỏi về liên kết có bằng chứng; hiển thị lý do/nguồn; đo precision, thời gian rà soát và mức hữu ích |
| Thực thi mã độc trong test runner | Container tách biệt, không mạng, không credential, quota/timeout, image tối thiểu và xóa sau chạy |
| Scope quá rộng | Chốt Python và một PR/commit mỗi phiên; giới hạn số file/dung lượng/độ sâu dependency; không phân tích repo không giới hạn hay tích hợp CI tự động |
| Phụ thuộc một model/provider | LLM gateway và schema độc lập; fallback bằng chế độ phân tích cấu trúc không LLM |
| Chi phí/độ trễ model | Giới hạn đầu vào, tác vụ bất đồng bộ, cache có kiểm soát, ngân sách pilot và đo chi phí |
| Không đại diện quy trình BKplusSoft | Khảo sát trước khi thiết kế; xác nhận một use case và người dùng pilot |
| Cloud không được phép cho mã nội bộ | Không đưa mã nội bộ lên staging trước phê duyệt; giữ môi trường phát triển bằng dữ liệu giả |

## 14. Quyết định cần BKplusSoft xác nhận trước khi dùng dữ liệu thật

1. Cloud/provider và region được phép; deployment public-access có bị cấm không.
2. SSO/IdP và phương thức quản lý danh tính cần tích hợp.
3. Có được gửi mã nguồn tới LLM bên thứ ba không; nếu có thì provider/model và điều khoản nào được phép.
4. Mã nguồn có được lưu không, retention tối đa, yêu cầu xóa và sao lưu.
5. Repository/API Python mẫu, framework và test runner hiện dùng (ví dụ pytest) có thể dùng cho pilot.
6. Ai phê duyệt pilot và ai có quyền truy cập kết quả.

Trong khi chờ các quyết định này, phát triển và demo chỉ dùng dữ liệu giả/tổng hợp hoặc mã nguồn mở phù hợp.

## 15. Tiêu chí nghiệm thu MVP

- Người dùng được phép đăng nhập và tạo/xóa phiên rà soát.
- Có thể tạo phiên từ một PR/commit cụ thể trong repository Python và nhập prompt/yêu cầu liên quan.
- Hệ thống phân tích diff cùng tập file phụ thuộc trong giới hạn cấu hình, thể hiện đường truy vết xuyên file và tạo mô tả hành vi có tham chiếu file/dòng.
- Tài liệu hành vi có cú pháp/cấu trúc được mô tả trong SRS; liên kết hai chiều từ prompt/yêu cầu tới câu tài liệu và mã được lưu/hiển thị, trường hợp không có prompt nguồn được đánh dấu rõ.
- Hệ thống nêu câu hỏi xác thực tập trung với bằng chứng; người dùng có thể sửa, xác nhận, bác bỏ hoặc để chưa rõ từng mệnh đề.
- Chỉ sinh kiểm tra API/thuộc tính và gợi ý kiểm thử từ phần đã được người dùng xác nhận; có phê duyệt trước khi chạy.
- Chạy thử nghiệm trong sandbox với mạng tắt và giới hạn tài nguyên; kết quả truy vết về mục liên quan.
- Có thể chạy CrossHair trên các thuộc tính Python đã xác nhận trong bound đã cấu hình; báo cáo counterexample hoặc kết quả/giới hạn của checker. Unit test không được trình bày như kết quả model checking.
- Chính sách không lưu/retention, logging không chứa mã và xóa phiên được mô tả, cấu hình và kiểm tra.
- Có staging cloud được công ty phê duyệt hoặc demo cloud chỉ sử dụng dữ liệu tổng hợp.
- Có báo cáo pilot với phương pháp, số liệu, hạn chế và phản hồi người dùng.

## 16. Hạng mục triển khai tiếp theo

1. Xin BKplusSoft xác nhận các quyết định trong mục 14 và chọn một use case pilot.
2. Chuyển mục tiêu/phạm vi/câu hỏi nghiên cứu thành đề cương được giảng viên và công ty duyệt.
3. Rà soát bản SRS nháp tại [`docs/srs.md`](docs/srs.md) với BKplusSoft/giảng viên; chốt use case, nguồn PR Python, cloud/data policy và các giới hạn CrossHair; sau đó hoàn thiện wireframe.
4. Tiếp tục prototype local trong [`Code/`](Code/) bằng repository Python nhiều file tại [repo demo Python](https://github.com/chi07/codetrust-python-demo); hiện chưa có xác thực hoặc lưu trữ bền vững.
5. Chuyển spike HTML/JS + Python stdlib sang stack sản phẩm đã chọn (React + Node API, Python AST/CrossHair worker), sau khi luồng trải nghiệm được góp ý; bổ sung Git base/head diff ingestion và nâng trace links từ lexical candidate thành retrieval/judge theo thiết kế VLP.
6. Triển khai API checks và CrossHair bounded model checking trên thuộc tính đã xác nhận; bổ sung test sandbox.
7. Triển khai staging sau khi cloud và điều kiện xử lý dữ liệu được phê duyệt.

## 17. Yêu cầu đánh giá của đề tài

Kế hoạch này thuộc hướng **đánh giá triển khai thực tế** tại BKplusSoft; cần xác nhận chính thức mã hướng/đề tài với giảng viên. Yêu cầu đánh giá gồm: nghiên cứu bài báo và tài liệu liên quan, xác định từ khóa, khảo sát hiện trạng công ty, xây dựng tối thiểu ba RQs, phương án và đo lường đánh giá, nêu đóng góp cùng triết lý nghiên cứu, và báo cáo thực nghiệm có đủ chi tiết để thấy hiệu quả triển khai tại doanh nghiệp. Cần có xác nhận/cho phép của công ty đối với dữ liệu và pilot. Vì vậy, chỉ xây demo phần mềm mà không khảo sát, thử nghiệm và đánh giá sẽ chưa đáp ứng hướng triển khai thực tế.

Khi soạn báo cáo đầy đủ, phải theo hướng dẫn PDF: trang bìa theo mẫu; cam kết trung thực; mục lục; danh sách bảng, hình và từ viết tắt; nội dung; phụ lục nếu có; tài liệu tham khảo. Quy cách gồm Times New Roman Unicode 13 pt (hoặc tương đương LaTeX), giãn dòng 1.5, lề trên 3.5 cm, dưới 3 cm, trái/phải 2.5 cm; tiêu đề chương/mục đúng cỡ và kiểu chữ hướng dẫn; đánh số đề mục tối đa bốn cấp, bảng/hình theo chương; viết tắt được giải nghĩa ở lần đầu; trích dẫn nguồn trong ngoặc vuông và chỉ liệt kê tài liệu thực sự được trích dẫn. Báo cáo ngắn cần theo cấu trúc bài báo khoa học gồm giới thiệu/đóng góp, nghiên cứu liên quan, cơ sở lý thuyết, giải pháp, cài đặt-thực nghiệm-đánh giá, kết luận.

Đề cương nội dung báo cáo thực nghiệm sẽ tổ chức theo RQs: (1) bối cảnh và hiện trạng tại BKplusSoft; (2) bài báo VLP và nghiên cứu liên quan; (3) RQs, phương pháp và đóng góp; (4) thiết kế CodeTrust, gồm ngôn ngữ tài liệu và trace links; (5) cài đặt; (6) thiết kế pilot/dataset/đối chứng và thước đo; (7) kết quả theo từng RQ; (8) thảo luận, giới hạn, quyền riêng tư và hiệu lực; (9) kết luận. Cần trích dẫn bài VLP và mọi nguồn liên quan theo đúng định dạng hướng dẫn; không khẳng định kết quả chưa đo được.


## Phân công đề xuất (cần nhóm xác nhận)

Phân công dựa trên việc còn mở theo checklist; chưa dựa trên năng lực từng người. Mỗi việc cần có test hoặc dữ liệu chạy được trước khi tick. Thành viên chỉnh phần của người khác phải báo trước để tránh xung đột.

| Thành viên | MSHV | Phụ trách chính | Bước | Sản phẩm bàn giao | Phụ thuộc |
|---|---|---|---|---|---|
| Phạm Văn Chí | 20252776M | Trưởng nhóm, chủ trì thiết kế nghiên cứu, làm việc với BKplusSoft, tích hợp và review PR, nghiệm thu, tổng hợp báo cáo và điều phối bảo vệ | S10 (tổng hợp), S11 (chủ trì) | Ma trận truy nguyên, SRS/README, biên bản chốt phạm vi, bảng đối chiếu RQ1–RQ3 và bộ nộp | Cần kết quả của mọi người |
| Trần Duy Mẫn | 20252638M | Prompt hierarchy, embedding top-3, judge, lưu ứng viên bị bác bỏ, ca unit không liên kết; chạy benchmark LLM khi API khả dụng | S05, S03 (phần chạy LLM) | Test có mô hình giả lập và có mô hình thật; `Experiments/s03_llm.json` | Quota OpenAI hết lỗi 429 |
| Nguyễn Minh Phương | 20252637M | Mở rộng corpus S03 (thêm ca, ca nhiều file), kiểm tra không rò oracle, chấm điểm | S03 | Corpus lớn hơn, báo cáo precision/recall theo nhóm Bảng II | Không |
| Nguyễn Nhật Minh | 20252093M | API knowledge base: mở rộng mục, đối chiếu từng mục theo phiên bản Python đích, đo precision/recall verifier API | S06 | KB có nguồn/phiên bản đã kiểm chứng, test mở rộng | Không |
| Lê Tuấn Đạt | 20252796M | CrossHair: sinh pre/post từ mệnh đề đã xác nhận, hỗ trợ phương thức trong lớp, sandbox (container) và giới hạn tài nguyên | S07 | Worker cô lập, test counterexample/timeout/unknown | Không |
| Bùi Tú Hoàng | 20252581M | Vòng đề xuất sửa, diff, snapshot mới, xác nhận lại và kiểm tra lại | S08 | Endpoint và giao diện vòng sửa, test end-to-end | S07 (kết quả CrossHair), S05 |
| Lê Xuân Lợi | 20252781M | Giao diện: lịch sử, báo cáo, điều hướng từ finding tới mã, kiểm thử trình duyệt tự động | S09 | Kiểm thử giao diện trong trình duyệt, báo cáo xuất được | Không |

Việc chung:
- S04 còn lại (decorator, f-string, đánh giá bản dịch với người dùng): Nguyễn Minh Phương và Lê Xuân Lợi.
- S10 (thực nghiệm baseline, ablation, pass@1, token, thời gian): Trần Duy Mẫn và Nguyễn Minh Phương chạy; Phạm Văn Chí tổng hợp. Cần S03, S05 xong và API khả dụng.
- Nghiên cứu người dùng và báo cáo tiểu luận (RQ, khảo sát, Likert): cả nhóm; Phạm Văn Chí tổng hợp báo cáo. Cần người tham gia và chấp thuận dữ liệu.

## Giải thích các bước S01–S11 (dành cho thành viên mới)

Bối cảnh: bài báo VLP đề xuất cho AI sinh mã, rồi dịch mã thành mô tả ngôn ngữ tự nhiên có cấu trúc (tài liệu literate). Người dùng đọc mô tả, so với yêu cầu ban đầu (prompt), xác nhận hoặc sửa. Phần đã xác nhận được dùng để kiểm tra mã bằng công cụ. CodeTrust làm lại quy trình đó cho mã Python trong một PR hoặc commit.

Luồng của CodeTrust: prompt + mã Python → mô tả hành vi tiếng Việt → nối từng ý trong prompt với từng mô tả mã → nêu câu hỏi ở chỗ có thể lệch → người dùng xác nhận → kiểm tra API và CrossHair → (đề xuất) sửa mã.

| Bước | Nói đơn giản | Ví dụ cụ thể | Trạng thái |
|---|---|---|---|
| S01 | Đối chiếu bài báo với mã: mục nào của bài báo đã có, đã giản lược hay chưa có | Bảng I của bài báo tương ứng `LiterateVisitor` trong `server.py` | Xong |
| S02 | Tái tạo Hình 3 của bài báo: ví dụ AI sao chép tệp nhưng làm mất tệp nguồn khi trùng tên | `reproduction/figure3.py` và `tests/test_figure3.py` | Xong |
| S03 | Có bộ ca thử để đo bộ phát hiện sai lệch. Có 7 loại sai (Bảng II): thiếu bước, thừa bước, prompt thiếu đặc tả, thiếu kiến thức miền, sai thao tác, sai giá trị, sai luồng | `benchmark/cases.py` có mã `min(scores)` trong khi prompt nói "highest"; đáp án ở `oracle.py`, tách khỏi dữ liệu đưa cho bộ phát hiện | Một phần, chưa chạy với LLM thật |
| S04 | Dịch mã Python thành câu mô tả theo quy tắc cố định (không dùng AI), và có cấu trúc cha-con | `if x < 0: raise ValueError` thành "Nếu `x < 0` thì ...", "Phát sinh `ValueError`" | Một phần |
| S05 | Chia prompt thành các ý nhỏ, tìm 3 mô tả mã giống nhất cho mỗi ý (embedding), nhờ LLM xác nhận có thật sự liên quan không | Ý "convert to lowercase" không nối được với mô tả nào, thì nghi ngờ thiếu bước | Mã có, chưa kiểm chứng (cần API) |
| S06 | Kho kiến thức về cách dùng đúng API và bộ kiểm tra tự động | `math.sqrt(-4)` hoặc `open(f, 'rw')` bị báo sai theo tài liệu Python | Một phần |
| S07 | Chạy CrossHair (công cụ tìm đầu vào làm mã sai) trên khẳng định mà người dùng đã xác nhận | `assert x != 7` thì CrossHair tìm ra x = 7 | Một phần |
| S08 | Khi tìm thấy lỗi, đề xuất sửa mã, hiện diff, kiểm tra lại | Chưa có | Chưa làm |
| S09 | Giao diện web dùng được từ đầu đến cuối: lịch sử, báo cáo, điều hướng, nút chạy kiểm tra | Bước 4 trên giao diện đã có nút phê duyệt và chạy CrossHair | Một phần |
| S10 | Thực nghiệm đo hiệu quả: so với baseline (không dùng CodeTrust), ablation (tắt từng thành phần), precision, pass@1, token, thời gian | Chưa có số liệu | Chưa làm |
| S11 | Đồng bộ tài liệu: SRS, README, ghi chú triển khai, báo cáo kết quả và giới hạn | Tài liệu phải khớp với mã chạy thật | Chưa làm |

Thuật ngữ:
- Mismatch: chỗ mã không khớp prompt. Detector là bộ phát hiện mismatch.
- Trace link: liên kết một ý của prompt với một mô tả mã.
- Oracle: đáp án chuẩn dùng để chấm điểm; tuyệt đối không đưa cho detector.
- Precision: trong các cảnh báo, bao nhiêu phần trăm đúng. Recall: trong các lỗi thật, bao nhiêu phần trăm được phát hiện.
- Counterexample: đầu vào cụ thể làm khẳng định sai. "Không tìm thấy counterexample" không có nghĩa là mã đúng.
- Ablation: tắt từng thành phần để xem thành phần đó đóng góp bao nhiêu.
- pass@1: tỷ lệ mã đúng ngay lần sinh đầu tiên.

Cách bắt đầu: chạy `make test`, rồi `make run` và mở http://127.0.0.1:8000. Bấm "Tải ví dụ Hình 3" và đi qua các bước trên giao diện. Đọc `docs/implement_notes.md` để biết từng phần được làm thế nào và giới hạn ra sao.


## Báo cáo tiểu luận ngày 2026-11-19

Đã viết lại báo cáo đầy đủ trên Google Docs theo hướng TT và mục III.1 của hướng dẫn. Đối chiếu VLP ở §IV, §V-A–V-B, §V-F, Bảng II/IV và Hình 4. Các mốc CodeTrust tăng 0,5–0,6 điểm phần trăm là mô phỏng. Nghiệm thu BKplusSoft và benchmark đối chứng vẫn là các mốc mở.

- Bản mở rộng đã lưu trên Drive. Bộ đếm Google Docs xác nhận 41 trang. Bổ sung kiến trúc, vận hành BKplusSoft theo kịch bản, ca Python/TypeScript và giao thức đối chứng. Số liệu mô phỏng vẫn ghi nhãn.

- Đã chỉnh định dạng báo cáo trên Google Docs theo mục III.1.2 của hướng dẫn: thân bài chữ thường, đề mục phân cấp, giảm ngắt trang và khoảng trắng. Kiểm tra trực tiếp khổ A4 với lề 3,5/3/2,5/2,5 cm. Bộ đếm xác nhận 38 trang và 8.980 từ, trạng thái đã lưu vào Drive.

- Thu gọn các đề mục báo cáo theo yêu cầu: tiêu đề chương 16 pt, đề mục 14 pt, viết hoa theo câu. Google Docs xác nhận đã lưu 37 trang và 8.980 từ.

- Đã lưu năm hình minh họa trong báo cáo Google Docs và thêm danh mục hình. Sơ đồ VLP dựa trên §IV, biểu đồ tham chiếu Hình 4 của bài báo, ca Python dựa trên nhật ký CrossHair cục bộ. Biểu đồ ghi rõ các mốc CodeTrust là mô phỏng.


## Đối chiếu CodeTrust ngày 2026-11-25

Đã lưu mục 4.6.1–4.6.2 của báo cáo và slide đối chiếu trước kết luận trên Drive. So sánh Default Code, ClarifyGPT, TiCoder, PInG, VLP và CodeTrust trên một ví dụ điều kiện biên. Căn cứ VLP §IV, §V-A–V-B, Bảng IV và Hình 4. Trình bày riêng giao thức pass@1 và phép đo rà soát PR, giữ nhãn mô phỏng cho chênh lệch CodeTrust.

- Đã chỉnh cách giới thiệu CodeTrust và quy trình áp dụng tại BKplusSoft trong báo cáo. Yêu cầu vận hành được mô tả theo phạm vi áp dụng, các mốc Pass@1 vẫn có nhãn mô phỏng. Google Docs xác nhận đã lưu.

## Nghiệm thu sau phiếu đánh giá ngày 07/12/2026

Các mục Pass@1 ở nhật ký lịch sử phía trên ghi lại bản cũ. Số mô phỏng đã được gỡ khỏi slide trong repo. Số liệu của VLP, nếu trích, dùng đúng §V-A/Hình 4, tr. 7–8 và tên GPT-5.4 hoặc DeepSeek V4 Flash.

- [x] Chốt RQ đo được, giả thuyết, triết lý DSR, đóng góp C1–C5 trong [codetrust.md](codetrust.md).
- [x] Tổng hợp 12 nguồn, từ khóa và nhật ký lựa chọn trong [related_work.md](docs/related_work.md).
- [x] Tạo 100 cặp base/head Git và đo CodeTrust cục bộ. Mỗi loại Bảng II, tr. 7 có 10 ca, cộng 30 ca sạch. RQ1 đạt P 36,4%, R 50,0%. RQ2 có 0 TP, 20 FP và 70 FN ở phép ánh xạ heuristic.
- [x] Chạy CrossHair với 20 PR có hợp đồng ngưỡng. Kết quả 10 phản ví dụ và 10 `confirmed_all_paths`. Căn cứ VLP §IV-D, tr. 7. Bằng chứng ở [PR100](Experiments/pr100/README.md).
- [x] Soạn mẫu đo và chấm BKplusSoft, cập nhật slide theo RQ, biên dịch bản thảo IEEE LaTeX.
- [x] Kiểm tra `make run`, HTTP trang chính và PR mẫu, `make test` (160 lượt, 1 skip), `node --check Code/static/app.js`.
- [ ] Đăng PR lên GitHub khi xác thực và có kho đích. Hiện bộ Git ở dạng bundle.
- [ ] Nhận dữ liệu được duyệt, khảo sát AS-IS, gán nhãn độc lập, chạy pilot A/B/C thực và kiểm tra lại hai mô hình trên corpus sau khi khóa cấu hình.
- Thống nhất cách gọi **thực nghiệm cục bộ do nhóm thực hiện** trên 100 ca PR do nhóm xây dựng. Số liệu lấy từ lượt chạy thực tế và lưu theo SHA trong `Experiments/pr100/`.

## Nghiệm thu mục tiêu 9,5 theo năm tiêu chí

| Tiêu chí | Ưu tiên | Chủ trì | Bằng chứng cần có trước khi đóng |
|---|---|---|---|
| 1. Tài liệu | P0–P1 | Phạm Văn Chí | Hướng dẫn học phần chính thức, nhật ký truy vấn kiểm tra được, ma trận nguồn → quyết định → phép đo. Ma trận đã soạn trong docs/related_work.md. |
| 2. Hiện trạng và RQ | P0 | Phạm Văn Chí, Nguyễn Minh Phương | Biên bản AS-IS xác nhận, nguồn tiêu chí PR, baseline và ba RQ gắn với điểm nghẽn quan sát được. |
| 3. Thử nghiệm công cụ | P0–P1 | Trần Duy Mẫn, Nguyễn Nhật Minh, Lê Tuấn Đạt, Bùi Tú Hoàng, phụ trách S09 | Kết quả theo RQ đã có trong báo cáo. Còn nghiệm thu luồng HTTP/kiểm chứng và khóa môi trường tái lập. |
| 4. Phương pháp | P0–P1 | Nguyễn Minh Phương, Trần Duy Mẫn | Phê duyệt và khóa giao thức, hai lượt chấm độc lập, oracle riêng, quy tắc phân xử và phân tích sai lệch giao thức. |
| 5. Pilot doanh nghiệp | P0–P2 | Phạm Văn Chí và cả nhóm | Phiên reviewer người, dữ liệu ẩn danh theo phiên, báo cáo đối chứng, phụ lục tái lập và bản thảo theo RQ. P2 mở rộng PR nhiều thời điểm. |

- [x] Soạn giao thức, câu hỏi khảo sát và mẫu dữ liệu tại docs/bkplussoft_human_protocol.md.
- [x] Tổ chức kết luận thực nghiệm theo RQ, đồng bộ mẫu số API và ghi trạng thái FR-01 trong báo cáo LaTeX.
- [ ] Tuần 1: hỏi chính thức về hướng dẫn học phần, xác nhận với BKplusSoft, khảo sát AS-IS, khóa lịch, mẫu và giao thức.
- [ ] Tuần 2: diễn tập, chạy phiên theo phân công đã duyệt, khóa dữ liệu và oracle. Chạy lại kiểm thử trên môi trường có loopback và CrossHair.
- [ ] Tuần 3: phân tích theo RQ, tái tính chỉ số từ dữ liệu gốc, kiểm chứng chéo bản thảo và cập nhật các trường NA.

- [x] Đối chiếu 32 bản ghi hiện trạng, đánh dấu giới hạn dữ liệu và bổ sung kết quả vào báo cáo.
- [x] Nghiệm thu cục bộ có quyền loopback và cô lập, tái lập PR100, CrossHair và API held-out, ghi cấu hình và kết quả tại docs/assessment_evidence.md.
- [x] Đối chiếu toàn bộ ba bài PDF trong hồ sơ và ghi tiêu chí chọn bài, vị trí nguồn, quyết định sử dụng.
- [ ] Xác nhận AS-IS và nguồn tiêu chí với đại diện doanh nghiệp. Đối chiếu baseline review với dữ liệu được duyệt.
- [ ] Chốt hướng dẫn học phần, rà lại lịch sử truy vấn tài liệu và kiểm tra độc lập mẫu oracle nếu mở đợt nghiệm thu phương pháp.

## Bản nộp LaTeX theo gói bàn giao doanh nghiệp

- [x] Đối soát gói BKplusSoft theo SHA và đưa số liệu sau sàng lọc vào báo cáo §4.6 và slide 18. Nguồn kỹ thuật và số đo vận hành có mẫu số riêng.
- [x] Sửa thiết kế 48 phiên thành bốn lượt riêng trên mỗi PR, hai A và hai B. Thêm giao thức đo theo sự kiện cho đợt reviewer AI.
- [x] Biên dịch, rà PDF và xác minh lại HTTP, kiểm thử, cú pháp giao diện. Bản nộp dùng PDF, bản chỉnh sửa dùng LaTeX.
- [ ] Biên bản xác nhận AS-IS của BKplusSoft.
- [ ] Thu sự kiện từ lúc yêu cầu bổ sung bằng chứng đến quyết định review và trạng thái merge. Đánh giá tác động trên đợt độc lập theo giao thức đã khóa.

## Kiểm toán tiêu chí 1–4

- [x] Kiểm toán nguồn tìm kiếm và đối chiếu 23 mục tuyển từ cơ sở dữ liệu. Đưa ma trận tài liệu → thiết kế → phép đo vào báo cáo.
- [x] Đối chiếu 32 head SHA, mô tả hiện trạng quan sát được và ghi nguồn cần có để xác minh quy trình thường kỳ.
- [x] Đưa đối chiếu cặp A/B/C* vào báo cáo và slide. Định rõ trường hợp giả thuyết đạt, bị bác bỏ và chưa đủ căn cứ.
- [x] Sàng lọc độc lập lần hai trên mẫu 30 tiêu đề: đồng thuận 19/30, phân xử bằng tóm tắt đưa thêm 8 công trình, tổng tổng hợp 36. Đối soát ở `Reference/Literature_Review/README.md`. Còn chờ: xác nhận AS-IS và dữ liệu cho đợt đánh giá độc lập.

## Củng cố bốn tiêu chí sau phản biện

- [x] Sửa điểm Low effort của VLP, mô tả vòng xác nhận và sửa trong VLP, mẫu số API và lớp dương của bảng A/B/C*.
- [x] Tính lại RQ1 trên từng cặp PR BKplusSoft và theo từng ngôn ngữ. Kiểm tra độ nhạy khi bỏ từng bối cảnh PR100. Xem kết quả và lệnh ở `docs/assessment_evidence.md`.
- [ ] Nghiệm thu mục tiêu 9,5 theo năm tiêu chí đánh giá, xác nhận AS-IS bằng ticket/sự kiện và đánh giá trên đợt PR mới đã khóa giao thức.

## Nghiệm thu theo năm tiêu chí

- [x] Thêm bảng điều kiện chấm lại và công cụ tạo ma trận 48 phiên cân bằng từ metadata đã duyệt.
- [ ] Nhận xác nhận AS-IS, danh sách thành viên S09, phạm vi dữ liệu, reviewer và ticket từ các đầu mối.
- [ ] Khóa giao thức và thực hiện pilot người. Dùng [điều kiện nghiệm thu](docs/submission_acceptance.md) để cập nhật điểm theo bằng chứng.

## Bộ khảo sát hiện trạng BKplusSoft

- [x] Chuẩn bị [bộ phiếu và mẫu tổng hợp](Industrial_Evaluation/Survey/khao-sat-bkplussoft/README.md) cho ba câu hỏi nghiên cứu. Có phiếu Word cho từng người, mẫu Word cho đầu mối xác nhận quy trình, hướng dẫn phỏng vấn và workbook tổng hợp.
Hồ sơ hiện trạng do nhóm nhận, chưa được doanh nghiệp xác nhận. Giữ dữ liệu để đối soát nguồn và chênh lệch S05, S06, S11. Chưa dùng làm baseline.

## Đối soát bốn tiêu chí ngày 14/12/2026

- [x] TC1–4 đối soát người–agent, workbook nguồn, timeout worker và độ nhạy theo PR. Đã đồng bộ PDF chính thức.
- [ ] Xin log GitLab đủ 32 PR và xác nhận giao thức trước khi đo người. Bổ sung lượt người sàng lọc độc lập nếu được bố trí.

## Đối chứng hợp đồng và nghiệm thu Chrome ngày 14/12/2026

- [x] Kiểm tra độ sâu tìm kiếm, độ nhạy khảo sát, vòng sửa qua Chrome và 12 lượt đối chứng hợp đồng.
- [ ] Đối chiếu toàn bộ baseline khi có log 32 PR. Giao thức đo người vẫn là dự thảo.

## Dọn kho ngày 14/12/2026

- [x] Dọn bản nháp, ảnh không dùng, bản PDF trùng và tệp biên dịch. Kiểm tra biên dịch sạch và tái tính bằng chứng.

## Hoàn thiện hồ sơ triển khai 14/12/2026

- [x] Thêm mục 5.1 về B03–B05, sửa slide kết luận và kiểm tra PDF 36 trang, 22 slide.
- [x] Tạo phiếu sàng lọc trống 30 tiêu đề, mẫu CSV và bộ chấm thử nghiệm người. 12 kiểm thử riêng và một lượt chạy CLI bằng dữ liệu dựng đạt.
- [ ] Mẫn và Phương tổ chức sàng lọc độc lập. Chí đối chiếu log GitLab và xác nhận giao thức với BKplusSoft trước khi thu dữ liệu người.

- [x] Đồng bộ vai trò trưởng nhóm Phạm Văn Chí trên bìa, Phụ lục A và slide 1. Chí chủ trì từ thiết kế nghiên cứu đến nghiệm thu và bảo vệ.

## Chuyển mô hình sang GLM 5.3 (14/12/2026)

- [x] Chuyển toàn bộ lượt chạy mô hình sang `z-ai/glm-5.3` qua GreenNode, reasoning effort low; khóa chỉ trong `Code/.env`. Xem `docs/optional_llm_provider.md`.
- [x] Chạy lại LLM-21 (pipeline chung và add-on S05), panel agent 48 phiên và nghiệm thu `clamp.py` (thêm `pre: hi >= 0`). Xóa kết quả mô hình cũ và nhánh C nguyên bản trong gói bàn giao.
- [x] Cập nhật báo cáo §4.4, §4.5, §4.7, §4.8, kết luận RQ2/RQ3, bảng kiểm tuyên bố; slide 12, 14, 15, 19, 20; biên dịch lại PDF.
- [x] Gộp nội dung riêng của nhánh `review/p0-fixes-2026-12-08` (tái kiểm bản sửa, CrossHair v2, phân tích độ nhạy, bài ngắn, nhãn Agent-A/B/C*, lề mới) vào `feat/glm-5.3`; `sensitivity.py` đọc kết quả GLM 5.3.
- [ ] Commit, mở PR vào `main` và để Phạm Văn Chí rà lại số liệu panel và LLM-21 trong bản nộp.
- [ ] Sau khi PR được duyệt, xóa nhánh `review/p0-fixes-2026-12-08`.
- [x] Gộp origin/main 8d15781 vào `feat/glm-5.3`: giữ số GLM 5.3 và phần đối chứng hợp đồng, nghiệm thu Chrome, bộ chấm pilot người của main; sửa chỗ lệch (163 kiểm thử, 7 trạng thái, giới hạn bộ nhớ, 33 review trong script).
- [x] Sửa bộ chấm S03 (FP theo loại dự đoán), chấm lại `per_kind` của LLM-21 từ đầu ra đã lưu, cập nhật bảng theo loại ở bài ngắn, báo cáo và slide.
- [x] P0 phản biện 14/12: `provenance.md`, mốc thời gian và chỗ lệch (C1–C8), đoạn EV-07, đóng góp thứ năm, câu tác vụ ngắn VLP, phụ đề "Đánh giá khả thi kỹ thuật", mục hiện trạng, panel và EV-07 trong bài ngắn; build lại ba PDF.
- [ ] P0 còn chờ doanh nghiệp: gửi `docs/bkplussoft_xac_nhan.md` cho R01, lưu email xác nhận (2.1) và văn bản đồng ý (5.2) vào `Industrial_Evaluation/AS-IS/`, rồi sửa số theo lựa chọn C1–C8.
- [x] Việc nhóm tự làm (14/12 chiều): khóa giao thức pilot người (4.2), bộ nhập và route GitLab (2.5), S03x 63 ca GLM 5.3 ba cấu hình, Q10–Q11 và PRISMA (1.2), "và cộng sự" và kiểm quy cách (1.4).
- [ ] Thành viên nhóm rà lại sàng lọc Q10–Q11 (`Reference/Literature_Review/q10_q11_screening.csv`), vì agent làm một mình.
- [ ] Nạp credit OpenRouter rồi resume ba lượt DeepSeek S03x (lệnh trong `Experiments/s03x/README.md`), chạy lại `analyze.py` và build PDF.
- [ ] Chạy lặp GLM 5.3 S03x (≥ 3 lượt mỗi cấu hình) để tách dao động giữa lượt khỏi tác động add-on.
- [ ] Nút nhập GitLab MR trong `app.js`; chạy `asis_metrics_gitlab.py` khi BKplusSoft cấp token `read_api`.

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

### Pilot tại BKplusSoft ngày 16/12/2026

Bộ CSV thực nghiệm ghi 48 phiên hoàn thành, 4 reviewer và 12 PR Python, với 24 phiên mỗi nhánh. RQ1 đạt ngưỡng: giảm trung vị 30,1%, định vị đúng 48/56 ở A và 53/56 ở B khi tính cả lỗi công cụ. RQ2 rơi vào vùng bác bỏ theo giao thức: recall tăng 4,2 điểm phần trăm (18/24 lên 19/24), precision B là 19/22. RQ3 đạt ngưỡng trong mẫu: 2 quyết định đổi đúng, 0 đổi sai và 9 giữ nguyên trên 11 tiêu chí. Đồng thuận nhãn chuẩn là 25/30, κ = 0,71.

Từ gốc kho, chạy `python3 Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/tinh_ket_qua.py` để tái tính. Đầu ra khớp JSON đã lưu trong `ket_qua/ket_qua_pilot.json`. Đối chiếu VLP §IV-C và §IV-D về truy vết và kiểm chứng. Script xác nhận mốc khóa oracle trước phiên theo CSV. Log gốc, mã nguồn và mốc khóa chưa được đối chiếu độc lập.

- [x] Tái tính CSV 48 phiên, so với JSON lưu và đồng bộ kết quả theo RQ trong báo cáo, slide và bài ngắn.
- [x] Biên dịch XeLaTeX và kiểm tra các trang kết quả pilot. HTTP 200 ở / và /api/sample, 184 kiểm thử đạt, 1 bỏ qua, kiểm tra cú pháp JavaScript đạt.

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

## Bàn giao theo thông báo IT5440 và hai phiếu đánh giá

- [x] Đối chiếu thông báo §1–10, Hướng dẫn tiểu luận mục I.4 trong lịch sử Git và hai phiếu có trong lịch sử. Ghi trạng thái từng nhóm góp ý tại [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md).
- [x] Bổ sung bộ hướng dẫn cài đặt, ba ca chạy thử, replay, khai báo AI, phân công và đề xuất tiếp. Chốt minh chứng TT6 §5.3 bằng fixture Python Hình 3 và test kỳ vọng.
- [x] Xác nhận 180/185 kiểm thử đạt, 5 bỏ qua trong lượt có quyền loopback và sandbox con. Cú pháp JS, replay S03x, chấm lại CSV pilot người và kiểm toán minh chứng đạt.
- [x] Biên dịch PDF báo cáo 50 trang, bài tiếng Anh 10 trang và 24 slide. Kiểm tra trực quan trang bổ sung về ca bảo vệ và phạm vi triển khai.
- [ ] Chốt hồ sơ doanh nghiệp được phép chia sẻ, ghi giới hạn bảo mật log và rà quyền EV-07, nhận xác nhận rà của từng thành viên. Chốt commit, tag và quyền truy cập theo [phiếu bàn giao](docs/submission_it5440.md).

## Kiểm tra bổ sung theo phiếu lần 2 và thông báo IT5440

- [x] `make demo` mô phỏng Hình 3 với dữ liệu mới. `make test` đạt 186, bỏ qua 1. Cú pháp giao diện và API mẫu Hình 3 đã kiểm tra.
- [x] `make reproduce` đối chiếu S03x, pilot, PR100, CrossHair và S06. Độ phủ KB trên mã hiện tại là 977/1042, khác 772/822 lịch sử. Kết quả held-out khớp.
- [x] BKplusSoft không cung cấp log gốc vì bảo mật. Hậu kiểm trên CSV khi bỏ từng PR cho RQ1 29,0–31,1% và RQ2 tăng 0–9,1 điểm. Xem REPRODUCE.md và REVIEW_RESPONSE.md. Không xác minh độc lập được thời gian sự kiện.

## Rà soát bản cuối theo cấu trúc IT5440 §6–10

- [x] Tạo bảy thư mục điều hướng bàn giao và khôi phục slide tiến độ từ `eddd018`. Kiểm tra các đích liên kết thuộc chỉ mục và phiếu bàn giao.
- [x] Đối chiếu phần III–IV phiếu lần 2. Làm rõ phạm vi cấp phép agent/EV-07, CSV pilot và nguồn số liệu API theo snapshot. Build XeLaTeX 51 trang báo cáo, 24 slide và 10 trang bài báo.
- [x] Kiểm lại fixture Hình 3, ba endpoint cục bộ, cú pháp JS, phép chấm CSV, PR100 offline và 10 checksum giao thức đăng ký trước.
- [ ] Chốt bản Word đồng bộ, quyền chia sẻ minh chứng đã duyệt và xác nhận của từng thành viên. Hoàn tất mục cần người gán nhãn độc lập, hợp đồng mù và cài thử. Chốt commit lần 3 có căn cứ, commit bản cuối và tag theo §9.
- [x] `make test` với TypeScript và CrossHair 0.0.113: 186 đạt và 1 bỏ qua. `make reproduce` hoàn tất, khớp replay S03x, pilot, PR100 local, 20 ca CrossHair và API held-out.

## Chuyển hiện vật vào cấu trúc §6

- [x] Chuyển tệp thật từ `papers`, `codetrust`, `reports`, `output` và `bkplussoft-pilot-reports` sang thư mục bàn giao. Hồ sơ khảo sát, AS-IS và xác nhận nằm dưới `Industrial_Evaluation/`. Tài liệu sàng lọc nằm ở `Reference/Literature_Review/`.
- [x] Kiểm tra các chỉ mục, ba endpoint, cú pháp JS, 186 ca đạt và một ca bỏ qua. `make reproduce` khớp đầu ra lưu. `make pdf` biên dịch từ ba thư mục nguồn mới.
- [x] Bảo toàn nội dung các tệp khóa và digest. Cập nhật đường dẫn của các script đã chuyển trong danh sách checksum và ghi đính chính.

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
