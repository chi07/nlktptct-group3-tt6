# Phản biện IT5440 · Nhóm 03 · TT6 CodeTrust

**Mốc xử lý theo góp ý riêng là 23h00 ngày 24/12/2026.** Bản đọc là cây làm việc có thay đổi trên HEAD `983e0f7`. Số trang tính từ bìa PDF. Báo cáo hiện có 48 trang, bài báo 9 trang, slide 24 trang. Không dùng số trang của bản 21/12.

## 1. Nhận xét chung

**Có thể bảo vệ kết quả khả thi kỹ thuật. Chưa đủ căn cứ kết luận hiệu quả với người rà soát.** Nhóm đã làm đúng khi rút các kết luận về người trong bản mới, giữ ca thất bại của heuristic, tách panel AI, cung cấp Git bundle, oracle, đối chứng sửa sai và lệnh chạy ngoại tuyến. Báo cáo tr.42 và `docs/Giai_trinh_TT6.pdf` tr.1 đã nêu vấn đề nguồn và cách chấm. Việc đầu tiên là bổ sung sai khác lịch phân công, làm rõ ai bàn giao bộ CSV và chặn việc dùng lại số cũ từ tài liệu phụ.

Có **hai bộ 48 phiên**. Bộ `Codetrust_RQ3` có mã RV và PR dạng !1847, toàn Python, nguồn sự kiện chưa xác minh. Bộ `Experiments/agent_panel/` dùng R1–R4, PR mã P/T, bốn vai của GLM 5.3 trên hai kho thử nghiệm. Không nối bảng, cộng số phiên hay dùng bộ này xác nhận bộ kia. Thêm một lớp riêng cho 32 PR thử nghiệm và các nhận xét COMMENT. Không suy ra triển khai thường xuyên từ số nhận xét.

**Hạn và phiên bản.** `GopY_Nhom3_TT6_CodeTrust.docx` phần mở đầu và §3 ghi 24/12. `IT5440_Thong_bao_TT.pdf` tr.1, 5, 9, 11 ghi 23h00 ngày 23/12, tag `IT5440-FINAL-20261223` và ngày 24/12 xem bài. Lưu văn bản gia hạn và xác nhận riêng tên tag, nhất là hạn hồ sơ doanh nghiệp. Nếu chưa có xác nhận thay đổi, gửi tình trạng ngay theo mốc sớm, giữ nguyên bản đã nộp và ghi SHA bản bổ sung.

### Những gì dữ liệu hiện có cho phép kết luận

| Câu hỏi | Đầu vào, phép chấm, kết quả đối chiếu | Giới hạn phải ghi |
|---|---|---|
| RQ1 định vị kỹ thuật · báo cáo tr.26, 37, bài tr.3–4, slide 13 | `Experiments/pr100/{pr100.bundle,manifest.json,oracle.json}`, `Code/benchmark/pr_run.py`. Chạy lại cho 80 TP, 140 FP, 80 FN, tức 80/220 dự đoán và 80/160 liên kết chuẩn. `Experiments/pr100/matching.py` ghép một-một ±1 dòng được 120 cặp, P 54,5%, R 75,0%. Cách cho dùng lại liên kết ở Bảng 4.3 cho 179/220 và 140/160. | Đơn vị là liên kết trên PR tổng hợp cùng base. Dung sai là phân tích bổ sung. Chưa đo thời gian hay kiểm tra độc lập ranh giới khối. Trên 28 tiêu chí có nhãn, A khớp 15, B khớp 17, hai ca thêm là P09 và T09 theo `verify_submission_evidence.py`. |
| RQ2 phát hiện sai lệch · báo cáo tr.26–29, 37, bài tr.4–5, slide 14 | PR100 theo cặp PR và loại lỗi cho TP/FP/FN 0/20/70. `Experiments/s03x/analyze.py --check` chấm lại đầu ra GLM trên 42 ca lỗi và 21 ca sạch. Theo thứ tự gốc, bổ sung không judge, bổ sung đầy đủ được 33/27/9, 32/28/10, 30/29/12. Số ca sạch bị báo lần lượt 8, 4, 5 trên 21. | Số FP theo phát hiện khác số ca sạch bị báo. LLM-21 cũ 10/15/4 và 12/11/2 theo bài tr.4. Trên 21 ca cũ chạy lại trong S03x là 12/11/2 và 11/14/3. Chưa thấy lợi ích ổn định. Không gộp 21 với 63. DeepSeek cấu hình gốc chỉ xong 27/63. |
| RQ2 trên kho thử · báo cáo tr.33, 37, bài tr.5, slide 19 | `Experiments/verify_submission_evidence.py` đếm 24 đạt, 4 không đạt, 4 còn mở trên 32 PR. A/B/C* đều phát hiện 0/4. `Experiments/audit_tt6.py` đối chiếu panel trên 10 PR có nhãn, 0/8 lượt phát hiện mỗi nhánh. | Các lượt lặp trên cùng bốn PR lỗi cùng họ. Chênh lệch B−A trung bình 0,05 theo PR của panel không phải mức tăng recall lỗi. Không suy rộng sang người. |
| RQ3 kiểm tra hợp đồng · báo cáo tr.26, 34, 37, bài tr.5–6 | `Code/benchmark/pr_contracts.py` và `Experiments/pr100/crosshair.json` cho 10 phản ví dụ, 10 confirmed_all_paths. `Experiments/rq3_repair/run_repair_recheck.py` chạy lại trên 10 ca lỗi, cùng hợp đồng, 10 bản đúng chuyển sang confirmed_all_paths, 10 bản sai còn phản ví dụ. | 20 lượt sửa có chủ đích trên 10 ca, không đo năng lực tự sinh bản vá hay thay đổi quyết định. `make reproduce` chỉ so số đếm trạng thái CrossHair, cần lệnh riêng cho bản sửa. |
| RQ3 kiểm tra API và kho thử · báo cáo tr.37, bài tr.5–6, slide 16 | `Code/benchmark/api_run.py` với heldout khớp `Experiments/s06_api_benchmark_heldout.json`, phát hiện 308/568 trường hợp lỗi, không ghi nhận FP trên bộ này. `Experiments/bkplus_crosshair/results_v2.json` lưu P11/P12 có phản ví dụ, P04 confirmed_all_paths, P08 unknown_within_limit. | Tách kiểm tra API khỏi CrossHair. Hợp đồng kho thử viết sau khi biết nhãn, kết quả trên mô hình hàm đã tách, P08 chưa kết luận. Chỉ đọc JSON kho thử, chưa chạy lại trên hệ thống doanh nghiệp. |

## 2. Các câu hỏi giải trình về pilot và chứng cứ cần nộp

Trong bảng, H là `Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/`, các CSV nằm ở `H/ket_qua/`. Giao thức là `docs/preregistration_2026-12-14.md` §§2–6, 9 cùng `docs/analysis_plan.md` và `docs/bkplussoft_human_protocol.md`. Cung cấp bản đã che thông tin qua kênh hạn chế. Có thể cho giảng viên đối chiếu tại chỗ nếu không được sao chép.

| Câu hỏi và vị trí | Quan sát kiểm chứng được | Chứng cứ cần nộp |
|---|---|---|
| Ai tạo, xuất và chuyển dữ liệu? | `H/tinh_ket_qua.py:7–8` gọi đây là kịch bản giả định, không chạy review, CI hay verifier. `H/ReportCodeTrust.pdf` tr.1 gọi là kịch bản, tr.3–5 mô tả thao tác. `Experiments/stats/human_pilot.py:1` lại ghi dữ liệu BKplusSoft gửi. Cột notes ghi tên công ty không chứng thực nguồn. | Văn bản người có thẩm quyền phân loại dữ liệu thật, diễn tập, tổng hợp hoặc hỗn hợp theo từng phần. Ghi người lập, xuất, gửi, nhận, thời điểm, kênh, danh sách tệp, SHA-256 bản gốc và bước ẩn danh. Nếu dựng kịch bản, nộp quy tắc hoặc mã tạo. |
| Phiếu nào xác nhận đợt RV? | `Industrial_Evaluation/Confirmation/XacNhanBKplus.pdf` tr.5 mô tả 48 lượt mô phỏng AI. Tr.6 ký 15/12, E1–E5 đồng ý đề nghị phối hợp, dòng người phụ trách, địa điểm và thời gian còn trống. `phan_cong.csv:2` ghi 09:03:02 ngày 15/12 +07. Không xác định được thứ tự ký và bắt đầu từ ngày ký. | Lịch duyệt có giờ, phân vai và đồng thuận đã ẩn danh, biên bản diễn tập ngoài mẫu, thời điểm cấp quyền, nhật ký mở và đóng đợt, người xác nhận. Đối chiếu `docs/submission_it5440.md` phần theo dõi gửi, hai phiếu bổ sung tr.1 còn chờ. |
| PR có thuộc quy trình thường kỳ theo §3? | `prs.csv:2–13` có 12 PR Python. Trong `oracle.csv`, cả 12 AC-LIMIT cùng xét used > total dù tệp từ study_hours.py đến travel/vouchers.py. `criteria.csv` lặp nhóm công thức, giới hạn, đơn vị. `verifier.csv` dùng miền 0..12 × 0..12. Cấu trúc này chưa cho biết phương pháp chọn. | Danh sách ứng viên trước chọn, cửa sổ, tiêu chí lấy/loại, người chọn và ngày khóa, lý do tập trung cùng họ, bảng PR–ticket–base/head–tiêu chí–họ lỗi, trích diff và CI đúng SHA. Tách riêng phần bổ sung có chủ đích. |
| Mã ticket có cùng nguồn? | `ReportCodeTrust.pdf` tr.3 ghi BKPLUS-OPS-318 cho !1847, `prs.csv:2`, `criteria.csv:2`, `phan_cong.csv:2` ghi CTX-OPS-318. Head có cùng tiền tố a7c43d6. | Quy tắc thay mã, bảng đối chiếu được xác nhận cho cả mẫu. Cho kiểm tra tại chỗ yêu cầu và dòng 12 tại đúng head của !1847. |
| Lịch nào đã thực sự sử dụng? | Cân bằng 6 A/6 B mỗi bí danh, 2 A/2 B mỗi PR. Tuy nhiên `Experiments/prepare_human_pilot.py:31–51` phân tầng rồi chia xen kẽ. Thử cả 24 hoán vị bí danh, ghép theo session_id, bỏ started_at, **ít nhất 40/48 phiên khác**. Ví dụ với thứ tự RV-64, RV-39, RV-82, RV-27, RV-64-02 dự kiến !1928, CSV ghi !1874. | Lệnh gốc, thứ tự bí danh, prs.csv đầu vào có hash, lịch xuất trước phiên, lịch thực thi, bảng thay đổi và phê duyệt có ngày. Điều kiện cân bằng mà `score_human_pilot.py:50–61` kiểm tra chưa chứng minh đúng lịch sinh. Không thay lịch hồi tố. |
| started_at là giờ hẹn hay giờ thao tác? | 120 dòng `sessions.csv` thuộc 48 phiên đều khớp giờ trong `phan_cong.csv` tới giây. `tinh_ket_qua.py:76` còn yêu cầu khớp trường này. `sessions.csv:2–4` cùng giờ mở cho ba tiêu chí RV-27-01. | Định nghĩa từng trường, log máy chủ mở diff, gửi vị trí đầu tiên, quyết định và kết thúc, múi giờ, quy tắc làm tròn và mã xuất. Tách scheduled_at và started_at. Không suy ra nguồn chỉ từ độ đều. |
| Ai khóa nhãn và khi nào? | `oracle.csv` có 30 nhãn, 2 pending, locked_at ngày 14/12 từ 15:10:12 đến 17:30:14 +07. Sắp trong từng PR có 17/18 khoảng 181 giây, một khoảng 3.419 giây. PDF tr.1 báo 25/30 đồng thuận, κ 0,71. §9 ghi tên manifest, chưa ghi SHA commit. | Hai phiếu độc lập trước phân xử, lý do bất đồng, người phân xử, log khóa theo tiêu chí/lô, hash oracle trước mở phiên, dấu thời gian độc lập và quyền truy cập. Đối chiếu commit `4b0691b` với bản đẩy từ xa. Hash giao thức không bao gồm oracle thực nghiệm. |
| Vì sao bộ chấm gốc từ chối CSV? | `sessions.csv:16` RV-27-06 AC-NET có verdict pending. `score_human_pilot.py:106–107` yêu cầu met/unmet/abstain cho lượt chấm được. `Experiments/replay_scenario.py` quy đổi trong bộ nhớ, thực tế đổi 11 verdict, không đổi trường trước/sau, giữ oracle. | Từ điển dữ liệu, lý do và ngày quyết định ánh xạ, bản gốc bất biến, bảng các dòng đổi, kết quả trước và sau. Phân biệt pending của oracle với việc người trả lời không kết luận. |
| Lỗi xảy ra ở cấp nào? | `sessions.csv:10` RV-27-03 có location_status tool_error, dòng 60 RV-64-12 có verifier_status tool_error, cả hai session_status complete. `tinh_ket_qua.py:108–124` cho B 53/55 khi bỏ lỗi định vị, 53/56 khi tính lỗi, PDF tr.2. `score_human_pilot.py:92–105` thấy 0 phiên lỗi, B 53/56. | Log lỗi theo từng thành phần, quy tắc xác định lượt đủ điều kiện và mẫu số từng chỉ số. Không tự chuyển cả phiên thành lỗi. |
| Quy tắc chọn B nào có hiệu lực? | PDF tr.2, 5 và `tinh_ket_qua.py:169–193` chọn giờ sớm nhất. §5 và `score_human_pilot.py:77,132–145` chọn min(order, reviewer_id), không thế lượt thiếu. Khác ở !1928, !1971, !1996, !2014, !2042, !2063, !2091. Ví dụ !1928 chọn RV-82-01 not_run thay vì RV-27-03. | Bảng hai cách chọn đủ 12 PR, log chạy, phiên bản verifier, hợp đồng duyệt trước, đầu vào và kết quả, cặp quyết định có thời điểm. Nộp phụ lục sai lệch có ngày, người quyết định, lý do và ảnh hưởng. Giữ nguyên bản khóa. |

### Kết luận phải rút nếu chưa xác minh

- **RQ1.** Chỉ ghi phép thử bộ chấm cho trung vị mức giảm theo bí danh 30,1% trên vị trí đúng, 32,8% khi phạt 900 giây, A 48/56 và B 53/56. Không nói reviewer làm nhanh hơn, tiết kiệm thời gian toàn phiên hay đạt mục tiêu doanh nghiệp 20%.
- **RQ2.** Trên kịch bản, A có TP/FP/FN 18/6/6, B 19/3/5. Recall từ 18/24 lên 19/24, tăng 4,2 điểm phần trăm, precision B 19/22. Chênh lệch gộp dưới cả mốc bác bỏ 5 điểm của §4, dù precision vượt 0,7. Theo 9 PR ghép đủ hai nhánh, trung bình chênh lệch recall bằng 0. Không dùng kết quả này để ủng hộ hoặc bác bỏ tác động trên người.
- **RQ3.** Cách chọn theo giờ cho 2 đổi đúng và 9 giữ nguyên trên 11. Theo lịch đã cung cấp và quy tắc đăng ký sau chuyển nhãn, 7 phiên chính ghi not_run, còn **5 tiêu chí, 2 đổi đúng, 0 đổi sai, 3 giữ nguyên**. Dưới 10, chỉ mô tả. Không báo đạt ngưỡng hay dùng 2/5 để ngoại suy. Ngay cả khi chứng thực được nguồn vẫn phải giải trình lịch và thiếu mẫu.
- Giữ bảng kỹ thuật ở mục 1, có điều kiện về quyền sử dụng. Không gán κ cho hai nhân sự đã được xác thực, không quy đổi thành ROI, tỷ lệ chấp nhận hay quyết định merge. Việc thiếu chứng cứ không cho phép kết luận về nguyên nhân.

## 3. Việc bắt buộc sửa trước hạn và phép nghiệm thu

| Việc cần chốt | Cách kiểm tra đã xong |
|---|---|
| Trưởng nhóm ký giải trình, bổ sung bảng khác lịch, hai loại lỗi, chuyển nhãn và quy tắc RQ3. Giữ nguyên bản khóa, lập phụ lục có ngày theo §9. | Mở `docs/Giai_trinh_TT6.pdf` tr.1 và phụ lục từ `REVIEW_RESPONSE.md`. Mỗi vấn đề có trạng thái, người xác nhận, bằng chứng hoặc ghi rõ chưa có. Dòng pilot hiện tại ở `REVIEW_RESPONSE.md:12` thiếu ô trạng thái riêng theo mẫu thông báo tr.8. |
| Cách ly kết quả lịch sử. Gắn cảnh báo ngay ở `Experiments/stats/human_pilot.py:1`, cạnh `human_pilot.json`, `pr_sensitivity.py` và trang dẫn đến PDF cũ. | Tìm “khớp giao thức 14/12” ở `plan.md:691`, `CONTEXT.md:301`, `docs/implement_notes.md:613`. Giữ lịch sử, đặt liên kết đính chính ngay tại từng dòng. Kiểm tra không còn đường đọc số cũ như kết quả về người. Không sửa hiện vật gốc do bên khác gửi. |
| Chốt quyền và phạm vi triển khai theo thông báo tr.5–7. Xác nhận riêng sử dụng tại lớp, công bố, EV-07, AI và chuyển diff ra ngoài theo từng kho P/T. | `XacNhanBKplus.pdf` tr.5 có ý kiến D1–D3 nhưng bảng P/T trống. Nộp văn bản có người duyệt, thời điểm hiệu lực, nhà cung cấp, dữ liệu, điều kiện lưu/xóa, đối chiếu log đã che. Chưa đủ giấy tờ thì báo tình trạng và minh chứng hiện có theo tr.6, giới hạn truy cập, dừng gửi mới, không phát hành phần chưa rõ quyền. Phiếu trống và chữ ký phối hợp chưa xác nhận kết quả ứng dụng. |
| Chốt số liệu bối cảnh. | Theo `Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md:8–14` và bản scan tr.2–3, xin làm rõ C1/C2/C8, thứ tự ngày C7, nguồn và mẫu số G1/G2. Nếu thiếu log, ghi 4,2 và 18,5 giờ là số QA cung cấp. Không dùng thời gian chờ duyệt làm thời gian thao tác. Đính kèm nhận xét thực tế của đơn vị về công cụ hoặc ghi rõ đang chờ. |
| Đồng bộ gói nộp và bản tái lập. | Đưa các tệp mới cần thiết vào phiên bản được nộp, đặc biệt `Experiments/replay_scenario.py`, `trace_language.py` và giải trình. `Report/Bao_cao_tieu_luan.docx` còn thiếu theo cấu trúc đề xuất tr.7. Bổ sung bản đồng bộ hoặc ghi rõ dùng nguồn LaTeX thay thế và xác nhận cách nộp. Giữ slide tiến độ. Kiểm tra README trên bản lấy từ tag, không dựa vào tệp chưa theo dõi. |
| Chốt trách nhiệm và phát hành theo thông báo tr.8–11. | Hoàn tất các dòng “Chờ” trong `CONTRIBUTIONS.md` bằng sản phẩm, phiên bản, kết quả và người xác nhận. Đối chiếu `AI_USAGE.md`. Bổ sung nguyện vọng thực tế ở `Research/BLUEPRINT.md` §7. Kiểm tra quyền giảng viên, tag hai lần nộp, SHA và thông báo theo mẫu. `git tag` ở bản kiểm tra không liệt kê tag cục bộ, chưa thể kết luận về remote. |

### Nhật ký kiểm tra cục bộ

Chạy từ gốc hoặc bản sao tạm của cây làm việc, dùng lại môi trường có sẵn. Python 3.12.14 và CrossHair 0.0.113 theo log recheck. Không dùng API ngoài. Lần đầu sandbox chặn một số kiểm thử, bản sao ban đầu thiếu thư mục Report và Reference. Sau khi bổ sung các thư mục và chạy với quyền tiến trình cục bộ, thu được kết quả sau. Không quy các lỗi chuẩn bị này cho gói nộp.

| Lệnh đã chạy | Quan sát |
|---|---|
| `git status --short`, `git rev-parse --short HEAD`, `git tag`, `shasum -a 256 -c docs/preregistration_2026-12-14.sha256` | Cây có thay đổi và tệp chưa theo dõi. Cả 10 mục hash khớp. Không chứng thực thời điểm thu thập. |
| `make test`, `node --check Code/static/app.js`, `CODETRUST_PORT=18476 make run`, `curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:18476/` | 187 kiểm thử OK, JS không báo lỗi cú pháp, server ghi GET / rồi được dừng chủ động. Chưa kiểm thử bằng người dùng trên trình duyệt. |
| `make pdf`, `pdftotext` và `diff -q` | Biên dịch lại sau khi thêm dòng chú thích LaTeX vào bản sao để tránh dùng cache. Văn bản trích từ cả ba PDF khớp bản đọc. Không coi phép so văn bản là kiểm định bố cục. |
| `make reproduce` | 6 test Hình 3 đạt. S03x khớp bảng, PASS PR100 local, CrossHair status_counts và API held-out. Cả ba cấu hình KB báo NOTE về độ phủ trên mã hiện hành. `Experiments/reproduce.py:16–29` bỏ trường codetrust_source trước so, không tuyên bố trùng toàn bộ JSON. |
| `python3 Experiments/verify_submission_evidence.py`, `python3 Experiments/audit_tt6.py` | Đếm lại từ hồ sơ lưu. 32 PR mở, 33 nhận xét theo log tổng hợp, 0 merge. Snapshot ghim có 0 review, cần chỉ rõ nguồn sự kiện bổ sung. Panel bỏ từng PR cho chênh lệch tỷ lệ đúng từ 0 đến 0,1111. |
| `python3 Experiments/pr100/matching.py`, `PYTHONPATH=Code .venv/bin/python Experiments/trace_language.py` | Ghép một-một ở dung sai 0/1/2 dòng được 80/120/130. Đúng hạng đầu 1/20 Việt và 20/20 Anh trên ca dựng có tên thuộc tính tiếng Anh. |
| `PYTHONPATH=Code .venv/bin/python Experiments/rq3_repair/run_repair_recheck.py` | 20 lượt trên 10 ca như mục 1. Chạy trên bản sao do script ghi results.json. Tương tự, matching.py ghi matching.json. |
| `.venv/bin/python Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/tinh_ket_qua.py --check`, `.venv/bin/python Experiments/replay_scenario.py` | JSON đi kèm khớp. Replay theo bộ chấm đăng ký sau ánh xạ cho rq3_n=5, rq3_minimum_sample_met=false. |
| `python3 Phan_bien_TT6/doi_chieu.py`, `python3 Experiments/stats/pr_sensitivity.py` | Script kèm góp ý chỉ đọc, in khác biệt lịch, mốc khóa và chấm đủ ba RQ. Bỏ từng PR trên kịch bản cho RQ1 29,0–31,1% và RQ2 0,0–9,1 điểm phần trăm. Không dùng phép thử độ nhạy để xác nhận nguồn. |

**Chưa kiểm tra được** máy sạch độc lập, quyền trên kho từ xa, log GitLab/Jira/CI và xuất dữ liệu gốc, nhân sự, tính độc lập của người gán nhãn, chi phí và log nhà cung cấp, nội dung thực gửi từng lần, phê duyệt và biên bản bàn giao. Chấm lại đầu ra lưu không xác nhận tính lặp lại của lần gọi mô hình mới. Giữ oracle ngoài payload, chỉ ghép sau khi khóa dự đoán.

## 4. Bảng sửa câu trong ba tài liệu

Cột giữa trích ngắn hoặc tóm ý của PDF đang có. Câu tiếng Anh có thể thay trực tiếp trong bản thảo.

| Vị trí | Đang viết | Nên viết |
|---|---|---|
| `Report/Bao_cao_tieu_luan.pdf` tr.26, 37 | “reviewer thường được đưa tới đúng khối”, “không do sai khối mã” | “Khi nới dung sai một dòng, số cặp khớp một-một tăng từ 80 lên 120. Phép đo chưa xác định hai dòng có cùng khối ngữ nghĩa hay người đọc tìm nhanh hơn.” |
| Báo cáo tr.33, §4.9 | “Panel agent 48 phiên trên 12 PR pilot” | “Bốn vai GLM 5.3 thực hiện 48 lượt trên 12 PR thử nghiệm P/T. Không vai nào phát hiện tiêu chí không đạt trong 8 lượt mỗi nhánh.” |
| Báo cáo tr.37, Bảng 4.13 | “81,4% và 87,5% với dung sai một dòng” | “Ở ±1 dòng, P/R là 81,4%/87,5% khi cho dùng lại liên kết và 54,5%/75,0% khi ghép một-một.” |
| Báo cáo tr.42, sai lệch giao thức | Đã rút kết luận về người, mới nêu khác cách chọn B | “Lịch CSV cân bằng A/B nhưng khác ít nhất 40/48 phiên so với lịch sinh từ prs.csv qua mọi thứ tự bí danh. Trên lịch CSV, sau chuyển verdict pending thành abstain, bộ chấm đăng ký chỉ có 5 tiêu chí RQ3 đủ dữ liệu.” |
| `Paper/Manuscript.pdf` tr.1 | “how many real mismatches” | “How many labelled mismatches does each configuration detect on each dataset, and how many clean cases does it flag?” |
| Bài báo tr.5 | “shows no net benefit of heuristic evidence” | “Neither condition detected an unmet criterion in eight attempts per condition. B correctly confirmed 8/12 met attempts versus 7/12 for A, but incorrectly confirmed 8/8 unmet attempts versus 6/8 for A.” |
| Bài báo tr.7 | “overlap is a proxy for localisation time” | “Line overlap measures agreement with reference locations. Its relationship to human localisation time remains untested.” |
| Bài báo tr.7, Bảng XII | “agreed to the main pilot thresholds” | “Item E4 records agreement with proposed targets. We have no verified human-session data with which to assess them.” |
| `Presentation/Final/Slides.pdf` tr.10 | “đổi đúng ít nhất 1/10 quyết định” | “Mục tiêu dự kiến cho người dùng, chưa đánh giá. RQ3 cần ít nhất 10 tiêu chí có hợp đồng đủ dữ liệu, ít nhất 1 đổi đúng trên 10 và 0 đổi sai.” |
| Slide 14 | “giảm còn 4–5/21 nhờ phân rã và gộp trùng” | “Trên đầu ra lưu, ba cấu hình báo nhầm lần lượt 8, 4 và 5 trong 21 ca sạch. Chưa tách riêng ảnh hưởng của từng thành phần.” |
| Slide 16 | “phản ví dụ / sạch”, “hết giờ” | “Trên mô hình hàm với hợp đồng đã biết nhãn, P11/P12 chuyển từ có phản ví dụ sang confirmed_all_paths sau sửa. P08 chưa kết luận trong giới hạn 10 và 60 giây.” |
| Slide 19 và 24 | “12 PR pilot”, chỉ dẫn chung tới Experiments/stats/ | “Panel AI trên 12 PR P/T. Kiểm tra bằng python3 Experiments/audit_tt6.py. Chạy make reproduce cho bảng kỹ thuật. Bộ RV chỉ dùng thử bộ chấm.” |

## 5. Việc nên làm trước buổi bảo vệ

1. **Trình diễn đúng TT6.** Theo thông báo tr.6, VLP `Paper/Supplementary/2607.02333v1.pdf` tr.5 Hình 3 và tr.6, báo cáo tr.39, slide 23, mở `/?sample=figure3`. Đưa ra dự đoán trước khi chạy ca đích trống, trùng tên và có sẵn hậu tố. Cho xem trạng thái trước/sau, mất nguồn, ghi đè và KeyError. Chỉ vào `Code/reproduction/figure3.py` và `Code/tests/test_figure3.py`. AST và thực thi Python là phần chạy thật, hệ tệp là dictionary, quy tắc hậu tố do nhóm bổ sung. Không nhận là tái lập pass@1 của VLP.
2. Nhờ người ngoài nhóm cài trên máy sạch theo INSTALL, nhập một ca mới, lưu phiên bản, lệnh, log và kết quả kỳ vọng/thực tế. Trình diễn replay khi không có khóa, mô tả cấu hình live và chỉ dùng dữ liệu được phép. Đưa một ca heuristic bỏ sót và một ca verifier chưa kết luận.
3. Chuẩn bị bảng ghép PR–SHA–review ID–nguồn log cho 33 nhận xét trên 32 PR. Phân biệt snapshot không có review và các sự kiện sau đó. Mở tại chỗ một dòng có thể kiểm tra. Giải thích vì sao phát hiện 0/4 và vì sao 0/8 mỗi nhánh không tăng số lỗi độc lập.
4. Nếu được đồng ý, dùng `Industrial_Evaluation/Confirmation/BKplusSoft-local/Dung_thu_CodeTrust.pdf` tr.1–2 để ghi buổi dùng thử trên mẫu cục bộ. Nộp biên bản thật kèm phiên bản, ai thao tác, nhận xét, quyền lưu. Mẫu trống hay một buổi trình diễn không thay cho thiết kế tối thiểu 2 người, 12 PR thật, 24 phiên.
5. Theo `Experiments/README_independent.md`, thu hai phiếu độc lập cho 30 tiêu đề và 30 cặp yêu cầu–dòng, khóa trước thảo luận, lưu bất đồng, κ và kết quả phân xử. Nếu chưa xong, đánh dấu đang chờ. Mẫu cặp truy vết không ước lượng recall toàn tập.

## 6. Hướng nâng bài báo sau học phần

- **Tách hai nghiên cứu.** Bài hiện tại tập trung vào định vị, sai lệch và kiểm tra lại cùng hợp đồng. Đối chiếu VLP Hình 3 tr.5, Bảng II tr.7 và Hình 4 tr.8 với đơn vị đo trên PR. Nghiên cứu người cần đăng ký mới, phê duyệt trước, lịch sinh có hash, log sự kiện độc lập, tiêu chí dừng và quy tắc xử lý lỗi. Không dùng bộ RV để ước lượng cỡ mẫu khi nguồn còn mở.
- **Đo khả năng khái quát.** Tách tập theo dự án và họ lỗi, chọn PR liên tiếp theo cửa sổ, khóa oracle độc lập, ghép một-một và báo theo PR. So từ khóa với neo AST trên yêu cầu Việt–Anh cân bằng tên định danh. Tách từng thành phần của S03x, lặp theo cấu hình, lưu chi phí và biến thiên.
- **Đo giá trị tăng thêm của verifier.** Người viết hợp đồng chưa thấy nhãn. Báo số tiêu chí có thể hình thức hóa trên toàn mẫu, số chạy được, timeout, phản ví dụ có thể tái hiện, hồi quy sau sửa và chi phí duyệt. Với người dùng, ghép theo PR và reviewer, tính độ bất định có xét lặp, báo cả quyết định xấu đi và tổng thời gian.
- Bổ sung kế hoạch chia sẻ dữ liệu thay thế có phép, công bố theo phạm vi doanh nghiệp duyệt. Bài 9 trang so với định hướng 10–12 trang ở thông báo tr.2. Ưu tiên dùng dung lượng cho phương pháp và độ bất định, không kéo dài chỉ để đủ trang.

## 7. Checklist tự kiểm trước khi nộp

- [ ] Có xác nhận hạn, tag, SHA, quyền giảng viên và bản nộp trước được bảo toàn.
- [ ] Giải trình có người chịu trách nhiệm, trạng thái từng chứng cứ, bảng lịch và hai cách chấm. Nếu thiếu nguồn, cả ba RQ về người đều ghi chưa đánh giá.
- [ ] Phân biệt RV, panel AI, 32 PR thử nghiệm, PR100, S03x và API held-out trong bảng, chú thích và lời nói.
- [ ] Mỗi tỷ lệ có tử số, mẫu số, đơn vị, phiên bản và đường dẫn tới đầu vào, bộ chấm, đầu ra. Ghi riêng lỗi, pending, abstain và timeout.
- [ ] Có hồ sơ quyền, phản hồi doanh nghiệp hoặc báo cáo phần còn thiếu. Kiểm tra cả lịch sử và tệp chia sẻ, không công khai dữ liệu cá nhân, mã nội bộ, khóa hay prompt chưa được phép.
- [ ] Từ bản phát hành sạch, chạy make test, node --check Code/static/app.js, make reproduce, make pdf, make run và phép thử bản sửa riêng. Lưu log, NOTE và kết quả ca mới.
- [ ] Đối chiếu ba PDF với nguồn, bản báo cáo chỉnh sửa được, slide tiến độ, README, INSTALL, USAGE, REPRODUCE và liên kết tương đối.
- [ ] Hoàn tất CONTRIBUTIONS, AI_USAGE, REVIEW_RESPONSE, Research Blueprint và thông báo nộp theo mẫu tr.9–10. Không đánh dấu hoàn tất thay người chưa xác nhận.
