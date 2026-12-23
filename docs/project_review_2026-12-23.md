# Nhận xét dự án CodeTrust — 23/12/2026

Phạm vi: đọc yêu cầu, CONTEXT, plan, SRS, ma trận truy vết, mã và kiểm thử; đối chiếu bài VLP trong `Paper/Supplementary/2607.02333v1.pdf`, thông báo `IT5440_Thong_bao_TT.pdf` và bản thảo `Paper/Manuscript.pdf`. Chạy kiểm chứng cục bộ, không gọi mô hình hay dịch vụ ngoài. Đây là rà soát kỹ thuật và bằng chứng nghiên cứu, không phải xác nhận hồ sơ doanh nghiệp hoặc đánh giá đầy đủ giao diện bằng trình duyệt. Không sửa mã ứng dụng.

## Nhận định tổng thể

CodeTrust là prototype nghiên cứu có pipeline và bộ bằng chứng tương đối đầy đủ: nhập snapshot PR/MR, AST → mô tả hành vi, truy vết yêu cầu, câu hỏi rà soát, xác nhận, kiểm tra API/hợp đồng và phiên con sau sửa. Đóng góp rõ nhất là tổ chức bằng chứng theo phiên bản mã và giữ mục tiêu kiểm chứng qua vòng sửa. Hiệu quả phát hiện sai lệch tự động và lợi ích đối với reviewer thật chưa được chứng minh đủ để coi đây là sản phẩm triển khai doanh nghiệp đã nghiệm thu.

Việc công bố cả kết quả âm là điểm tốt về phương pháp. Tuy nhiên, độ đầy đủ của hồ sơ và số lượng kiểm thử không thay cho độ chính xác của detector hoặc hiệu quả với người dùng.

## Đối chiếu phương pháp gốc

| Nguồn VLP | CodeTrust hiện có | Nhận xét |
|---|---|---|
| §III, Hình 2; §IV-C, Bảng II, tr. 3 và 6–7 | Taxonomy bảy loại; phân rã, top-3, judge và mismatch dùng LLM | Tái tạo cấu trúc phương pháp; pipeline và dữ liệu khác bản gốc. Heuristic cục bộ chỉ có proxy cho hai loại. |
| §IV-B, Bảng I, tr. 4–6 | Dịch AST theo quy tắc, vị trí nguồn, phân cấp và báo cấu trúc chưa hỗ trợ | Ưu điểm là dễ truy nguyên. Chưa có đánh giá độc lập mức trung thực ngữ nghĩa và mức dễ hiểu; chưa tái tạo toàn bộ literate language. |
| §IV-A, Hình 3, tr. 4–5 | Ca xung đột tên tệp; sửa một hàm Python, diff, duyệt và phiên con | CodeTrust nhận mã PR có sẵn. Quy tắc hậu tố `_1`, `_2` là giả định của nhóm. |
| §IV-D, tr. 7 | API checker tĩnh theo phiên bản và CrossHair trên hợp đồng đã duyệt | Là điều chỉnh đáng kể: API checker gốc dùng LLM, CodeTrust dùng luật tĩnh. CrossHair chỉ kiểm chứng hợp đồng và phạm vi được hỗ trợ. |
| §V-A–F, tr. 7–10 | PR100, S03x, API held-out và đối chứng kỹ thuật sau sửa | Không phải tái lập pass@1 trên BigCodeBench/QuantCodeEval; chưa đối chứng đầy đủ với các công cụ và người dùng của bài gốc. |

Không dùng số cải thiện pass@1 trong bài VLP để mô tả hiệu quả của CodeTrust.

## Kiểm chứng trong phiên rà soát

Môi trường: Linux, Python 3.10.18 trong `.venv`, Git 2.25.1, Node 23.11.0, CrossHair 0.0.113.

| Phép kiểm | Kết quả và phạm vi kết luận |
|---|---|
| `make test` | 187 ca, 180 đạt, 7 bỏ qua. Lần đầu có 7 lỗi mở socket do sandbox; chạy lại ngoài sandbox thành công. Các ca bỏ qua liên quan AST TypeAlias trên Python cũ, thiếu parser TypeScript đã cài và công cụ cô lập mạng. |
| `node --check Code/static/app.js` | Đạt; chỉ xác nhận cú pháp JavaScript. |
| `make run` và HTTP cục bộ | `/`, `/api/health`, `/api/sample` trả 200. POST phân tích snapshot mẫu trả 201, chế độ `local_heuristic`, 3 tệp, 14 mệnh đề, CrossHair `not_run`. Server đã dừng sau kiểm tra. |
| `make reproduce` | Hình 3: 6/6 đạt; S03x `--check`: khớp. Dừng ở dựng PR100 vì Git 2.25.1 không hỗ trợ cờ cần thiết; INSTALL đã yêu cầu Git 2.29+. Không coi lệnh tổng này là đạt. |
| PR100 từ bundle có sẵn | Clone bundle vào thư mục tạm, dùng `benchmark.pr_run.evaluate` với manifest đã lưu; `n`, `trace`, `mismatch`, `per_kind` khớp. TP/FP/FN truy vết: 80/140/80; sai lệch: 0/20/70. Bước này không tái kiểm tra bộ sinh commit mới. |
| CrossHair từ bundle | Chạy `benchmark.pr_contracts` trên bản sao manifest/bundle trong thư mục tạm. Khớp 10 `counterexample`, 10 `confirmed_all_paths`. |
| API held-out | Chạy `benchmark.api_run --seed-set heldout` ra `/tmp`; `seed_set`, `cases`, `seeds`, `results` khớp sau khi loại độ phủ mã hiện hành theo quy tắc của bộ tái lập. KB đầy đủ: 308 TP, 0 FP, 260 FN đối với nhãn lỗi. Oracle là kết quả CPython lưu sẵn; không chạy lại cả bốn phiên bản CPython. |
| Kiểm toán hiện vật | `python3 Experiments/verify_submission_evidence.py` và `python3 Experiments/audit_tt6.py` kết thúc mã 0. Chỉ kiểm tra dữ liệu lưu, không chứng thực nguồn gốc hoạt động doanh nghiệp. |

## Điểm mạnh

1. **Quy trình review có kiểm soát.** Snapshot giữ SHA và manifest; bản sửa có preview/diff, kiểm tra trạng thái cũ, phê duyệt và phiên con. Xác nhận bị vô hiệu hóa khi thay đổi; kiểm tra lại gắn với hợp đồng và phiên bản nguồn. Xem `server.py:1118` và `server.py:1179`.
2. **Tách bằng chứng khỏi kết luận quá mức.** Trạng thái timeout, lỗi công cụ và không tìm thấy phản ví dụ được phân biệt. Người dùng phải duyệt trước khi chạy CrossHair; oracle không nằm trong đầu vào detector của runner PR100.
3. **Thực nghiệm có khả năng đối soát.** Có dữ liệu thô, bundle Git, oracle, baseline API, ablation, replay LLM, khoảng tin cậy và kiểm định. Các kết quả chính đã kiểm tra lại cục bộ trong giới hạn nêu trên.
4. **Có điều chỉnh phù hợp với review PR.** Nhận mã có sẵn, nhiều tệp, base/head SHA và diff là hướng ứng dụng thực tế rõ ràng. TypeScript mở rộng phần AST/review nhưng chưa có khả năng kiểm chứng tương đương Python.

## Hạn chế và mức ưu tiên

### P1 — Chất lượng phát hiện còn yếu

PR100 exact-line precision 36,4%, recall 50,0%: 140/220 ứng viên không trùng nhãn chuẩn. Heuristic sai lệch có 0 TP, 20 FP và 70 FN theo proxy đã công bố. Kết quả này giới hạn cách dùng chế độ mặc định ở mức hỗ trợ định vị và đặt câu hỏi, chưa đủ làm detector bảy loại hoặc căn cứ chấp nhận PR. Đây là kết luận trên corpus tổng hợp, không phải tỷ lệ bỏ sót lỗi trên mọi PR thực tế.

S03x dùng đầu ra GLM lưu sẵn: cấu hình gốc P/R 55,0%/78,6%, toàn bộ add-on 50,8%/71,4%. Các kiểm định ghép cặp chưa ủng hộ lợi thế add-on. Mỗi cấu hình chỉ có một lượt đầy đủ, các ca do nhóm viết; mô hình thứ hai chưa hoàn tất. Cần đo lặp và gán nhãn độc lập trước khi khẳng định cải tiến.

### P1 — Chọn vùng phân tích chưa ưu tiên diff

`server.py` gắn `in_diff` cho mệnh đề, nhưng local tracing xét toàn bộ mệnh đề trong tệp thuộc phạm vi AI. `vlp.py:318–325` cũng lọc theo phạm vi AI rồi lấy `docs[:200]`, không ưu tiên dòng thay đổi. Có cảnh báo cắt nên không phải cắt ngầm, nhưng trọng tâm review có thể bị bỏ qua trong tệp dài.

Probe cục bộ với 201 mệnh đề, chỉ mệnh đề 201 có `in_diff=true`: mock mọi bước gọi mô hình, thu danh sách đưa vào truy hồi. Kết quả `analyzed_units=200`, `truncated=true`, ID 201 không có trong truy hồi. Đây là kiểm tra cách chọn tài liệu, không phải phép đo lỗi bỏ sót của mô hình thật. Nên ưu tiên mệnh đề trong diff và ngữ cảnh cần thiết trước khi áp dụng ngân sách.

### P1 — Thiếu bằng chứng hiệu quả với người thật

PR100 gồm các biến thể tương quan của 10 mẫu tác vụ. Panel agent và 32 PR tạo mẫu đo khả thi kỹ thuật; dữ liệu RV chưa xác thực chỉ dùng thử bộ chấm. Chưa suy ra được tiết kiệm thời gian, tăng tỷ lệ phát hiện hoặc chất lượng quyết định của reviewer. Theo thông báo IT5440 §5, đây là khoảng trống trực tiếp của hướng triển khai thực tế. Cần pilot có nguồn gốc, quyền sử dụng dữ liệu, nhãn độc lập và hợp đồng mù.

### P2 — Hạ tầng còn ở mức prototype

`server.py:38–42` lưu phiên và snapshot trong RAM; không có đăng nhập/phân quyền hay lưu trữ bền vững. `server.py` khoảng 1.280 dòng kết hợp dịch AST, nghiệp vụ và HTTP, gây khó bảo trì. `verifier.py:57–66` chỉ cô lập tốt nhất có thể: trên Linux, `unshare -n` có thể không khả dụng và không giới hạn ghi hệ thống tệp. Đã có cảnh báo và trường báo trạng thái cô lập; chưa đủ cho dịch vụ nhiều người dùng chạy mã không tin cậy.

### P2 — Giá trị của KB phiên bản chưa được tách biệt trên held-out

KB đầy đủ và KB bỏ dữ kiện phiên bản đều phát hiện 308/568 lỗi held-out. Đây là bằng chứng mở rộng KB tốt hơn baseline 10 mục, nhưng chưa là bằng chứng lợi ích tăng thêm của riêng dữ kiện phiên bản trên tập giữ riêng. Cần tập version-change held-out riêng và báo các cụm API/đột biến phụ thuộc. Precision 100% chỉ áp dụng nhãn lỗi trên bộ đo này; precision cảnh báo là 83,3%.

### P2 — Tài liệu trạng thái còn mâu thuẫn

`docs/traceability.md` còn đồng thời ghi 65 test, chưa có vòng sửa/UI và các trạng thái lịch sử, trong khi mã và tài liệu đầu mối đã mới hơn. SRS giữ cả phạm vi đích và bản nháp cũ; câu ghi chú trong `vlp.run_vlp` vẫn nói chưa có sửa mã. `Experiments/pr100/README.md` có lệnh `PYTHONPATH=codetrust` không khớp thư mục `Code/` hiện hành. Các điểm này làm người nghiệm thu khó xác định bản chuẩn. Nên có một bảng trạng thái hiện hành, đưa lịch sử sang phần riêng, rồi kiểm tra hướng dẫn trên máy sạch.

## Thứ tự cải thiện đề xuất

1. Chốt bản nộp và phạm vi kết luận: đồng bộ trạng thái, SHA/tag, quyền dữ liệu và các bằng chứng còn thiếu; không công bố hiệu quả với người khi chưa có dữ liệu xác thực.
2. Sửa chọn vùng diff trước giới hạn 200, giữ ngữ cảnh AST và hiển thị phần thay đổi chưa được phân tích. Đo lại chất lượng định vị và câu hỏi trên tệp dài.
3. Gán nhãn độc lập, chạy lặp S03x và dùng PR thật chưa tham gia tinh chỉnh; đo chi phí xử lý báo nhầm và thời gian reviewer cùng độ chính xác.
4. Kiểm tra cài đặt bằng môi trường tham chiếu, chạy đủ TypeScript và bộ tái lập tổng; ghi rõ điều kiện bỏ qua kiểm thử.
5. Khi chuyển sang dịch vụ nội bộ: bổ sung lưu trữ, danh tính, quyền truy cập và worker cô lập riêng; sau đó mới đánh giá vận hành nhiều người.

Trong phạm vi IT5440, phần công cụ và gói thực nghiệm có nền tảng tốt; phần xác nhận và đo hiệu quả triển khai doanh nghiệp vẫn cần bổ sung. Chưa đủ căn cứ chấm điểm cuối cùng hoặc công bố hoàn thành 100%.
