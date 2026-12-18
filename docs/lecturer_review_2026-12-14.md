# Đối chiếu yêu cầu sửa sau đánh giá giảng viên — 14/12/2026

## Đã đóng mục FP S03 — 14/12/2026

Hai runner đã dùng chung bộ chấm FP theo loại dự đoán, có kiểm thử hồi quy. Đã chấm lại ba báo cáo LLM từ dự đoán lưu và cập nhật JSON hiện hành; bản gốc/hash, bảng theo loại trước–sau và giới hạn localization nằm tại [S03 rescore](../reports/s03_rescore_2026-12-14/README.md). Tổng TP/FP/FN và precision/recall micro không đổi; precision theo loại đã sửa (qwen3.6 missing_steps 100% → 16,7%). Không gọi lại mô hình. `make test` 165 đạt, 3 skip/168; JS/HTTP đạt và hai CLI local cho cùng điểm. Các phát hiện FP ở mốc kiểm tra bên dưới là lịch sử, không còn là lỗi hiện hành. Corpus mở rộng, judge, pilot người và article vẫn chưa hoàn tất.

## Kiểm tra lại sau khi pull main — HEAD 454360d

**Kết luận cập nhật: đã cải thiện bằng chứng và diễn giải, vẫn chưa đáp ứng hết.** So với mốc review `363eba4`, phần mới từ `a72e1b5` chủ yếu thay đổi tài liệu, script đối soát và thêm một test timeout. Không có thay đổi ở mã ứng dụng, bộ chấm S03, corpus S03 hoặc judge.

| Mục mới | Kết quả kiểm tra lại |
|---|---|
| Đối soát văn liệu | `reports/audit_tt6.py` tái tính được top 10 giữ 25/31, top 25 giữ 31/31; xác định rõ lượt sàng lọc thứ hai là agent. Đây là độ nhạy trên danh sách đã lưu, chưa đo độ bao phủ toàn văn liệu. |
| Khảo sát AS-IS | Đọc trực tiếp workbook: S5 có 6/10 ở mức 26–50%, S6 Ticket 9/10, S10 có **4 phiếu Có** (3 kỹ thuật, 1 nghiệp vụ). README dữ liệu đã cập nhật và nêu ưu tiên dòng phiếu thay cho nhận định sơ bộ. S04 bỏ từng phiếu cho trung vị 21–23,5 phút. |
| Baseline | Script tính được các khoảng thời gian của 4 PR trích xuất. Báo cáo đã nêu giới hạn thiếu log đầy đủ; chưa tái tính được thống kê 28/27 PR. PV-01 vẫn gồm hai người, chưa có thêm người/vai trò phỏng vấn. |
| Panel agent | Cùng SHA, cùng oracle, đủ 2 A + 2 B mỗi PR. Trên 10 PR chấm được, mỗi nhánh đúng 9/20 lượt; chênh lệch trung bình bằng 0, loại từng PR cho −5,56 đến +5,56 điểm phần trăm. Không phải dữ liệu reviewer người. |
| Vòng sửa clamp | **Đính chính nhận định lần đầu:** phản ví dụ sau sửa trong log cũ dùng `hi < 0`, ngoài miền yêu cầu `hi >= 0`. Chạy lại đủ **12/12** đối chứng cho cùng snapshot, hợp đồng và trạng thái với artifact mới. Khi giữ tiền điều kiện, bản sửa đạt cả kiểm tra khoảng và đặc tả clamp đầy đủ. Hàm hằng 0 qua kiểm tra khoảng nhưng bị đặc tả đầy đủ bác tại `(1,1)`. Không tiếp tục gọi bản sửa này là “chưa đủ” từ phản ví dụ ngoài miền. |
| Nghiệm thu trình duyệt | Đã có `reports/acceptance/browser/evidence.json` và ba ảnh 1440/768/390: mô hình giả cố định, CrossHair thật, cha counterexample → con confirmed_all_paths, cùng property hash. Lần kiểm tra lại này đọc bằng chứng lưu; chưa chạy lại browser vì chưa có Playwright trong môi trường. |
| Timeout và taxonomy | Có thêm test `wall=0` và test chạy đạt; tài liệu không còn đếm P08 thành worker timeout chỉ từ thời lượng 10,22 giây. Nhóm nguyên nhân và trạng thái thô đã phân biệt rõ hơn. |
| Báo cáo | PDF hiện là **36 trang**, slide 22 trang, không phải article IEEE/ACM 8–12 trang. `paper/` vẫn không tồn tại. Chưa build lại PDF tại máy này vì thiếu latexmk. |

**Các mục cũ vẫn mở:** FP theo loại ở cả hai runner S03 còn sai (phép thử `case_01 → wrong_operand_value` vẫn cộng FP vào `missing_steps`); S03 vẫn 21 ca, chưa chạy ≥2 mô hình trên corpus ≥60 ca; relation-only judge/trace chưa mặc định trong web; chưa có pilot người và thời gian/Likert; thiếu article 8–12 trang. Giao thức người được bổ sung quy tắc tính nhưng vẫn là dự thảo, chưa phải thực nghiệm đã hoàn thành.

Lượt kiểm tra lại: `make test` **158 đạt, 3 skip/161**, không lỗi; `node --check codetrust/static/app.js` đạt; `make run` và `/`, health, ba sample trả HTTP 200; hai script `audit_tt6.py`, `verify_submission_evidence.py` chạy xong. Ba skip vẫn là hai TypeAlias trên Python 3.10 và một isolation. Không gọi AI ngoài, không sửa mã ứng dụng, không chạy lại PR100/API held-out vì các đường mã đó không đổi.

Bằng chứng: [recheck-main-454360d](../reports/lecturer_audit_2026-12-14/recheck-main-454360d/). Căn cứ VLP §IV-C/Bảng II (tr. 6–7) và §IV-D (tr. 7): liên kết phải giữ mã có liên quan để xét mismatch; kết luận kiểm chứng luôn gắn với thuộc tính và miền đầu vào đã xác nhận. Các phần bên dưới ghi lại **mốc kiểm tra ban đầu**, được điều chỉnh bởi mục cập nhật này.

---

**Kết luận: chưa đáp ứng hết.** Prototype chạy được và phần trình bày đã sửa nhiều điểm, nhưng còn thiếu các thực nghiệm P0 và còn lỗi trong bộ chấm S03. Không có căn cứ từ lần kiểm tra này để công bố hoàn thành 100% hoặc tự xác nhận điểm 9,5.

Nguồn yêu cầu: `audit/DanhGia_Nhom3_TT6_CodeTrust.docx`, ngày 07/12/2026, Phần I và các bảng P0/P1/P2 ở Phần II. Đối chiếu HEAD `37c76ad`, mã hiện hành, hiện vật lưu và các lượt chạy cục bộ dưới đây. Thay đổi `.gitignore` đã có trước khi kiểm tra được giữ nguyên. Đây là đánh giá, không phải đợt sửa mã ứng dụng.

Quy ước: **Đạt** = có hiện vật phù hợp và bằng chứng kiểm tra; **Một phần** = đã làm nhưng thiếu một điều kiện; **Chưa đạt** = chưa có sản phẩm theo yêu cầu; **Chưa xác minh** = không có đủ nguồn hoặc môi trường. Các gợi ý số lượng trong phiếu được đánh giá theo đúng ngưỡng đã nêu, chưa giả định giảng viên đồng ý thay thiết kế.

## 1. Ma trận yêu cầu

| Yêu cầu trong phiếu | Mức | Trạng thái | Bằng chứng và phần còn thiếu |
|---|---|---|---|
| Gỡ Pass@1 CodeTrust tự đặt, sửa GPT-6.2-Sol/Opus 5.5 | P0 | Đạt trong bộ nộp cục bộ | `output/latex/report.tex` §4.10, `slides.tex` slide 6: chỉ trích GPT-5.4/DeepSeek V4 Flash từ VLP. Kiểm tra văn bản PDF chính thức và cả hai bản nháp không thấy nhãn sai cũ. Google Docs bên ngoài repo chưa kiểm tra. |
| Bộ từ khóa Anh–Việt, chuỗi truy vấn | P0 | Đạt | `docs/related_work.md`, `docs/lit_search/search.py`, `raw/Q1..Q9.json`. Tám nhóm, chín truy vấn arXiv/OpenAlex. |
| Quy trình tìm/lọc có số đếm và tiêu chí | P0 | Đạt trong phạm vi công bố | Script đối soát tính được 2.140 lượt khớp, 354 mục lưu, 305 tiêu đề khác nhau, 23 giữ từ cơ sở dữ liệu + 5 trích dẫn ngược + 8 sau phân xử. Chỉ xét top 25/nguồn/truy vấn, không phải rà soát toàn bộ kết quả hay ACM/IEEE. |
| Tổng hợp 10–15 nguồn liên quan | P0 | Đạt | Có bảng 12 nguồn ban đầu; danh mục tuyển mở rộng 36 công trình trong `included.csv`, tổng hợp theo chủ đề ở báo cáo §2.2. |
| 3–5 nguồn công nghiệp; làm rõ vai trò hai bài phụ | P1 | Đạt | Microsoft, Google, RovoDev, thử nghiệm trợ lý AI; ma trận nguồn–quyết định. Tool-Guided Repair/HyTri được nêu giới hạn chuyển giao. |
| Bibliography chuẩn dùng lại được | P2 | Đạt | `output/latex/references.bib` và `.bbl`; có trích dẫn trong báo cáo. |
| Ba RQ đo được, giả thuyết, biến/chỉ số | P0 | Đạt về đặc tả | Báo cáo §1.3–1.4, slide 10/12, `codetrust.md`, `docs/analysis_plan.md`. Chỉ số tự động đã đo; giả thuyết thời gian/lợi ích với người chưa kiểm định. |
| Phỏng vấn 3–5 người/ba vai trò | P0 theo kịch bản 2 | Một phần | Workbook gốc và `interviews.csv` có bảy mục I01–I07 thuộc một biên bản PV-01 với hai bí danh R01/R02 (Tech lead, Reviewer). Bảy dòng không phải bảy người hay bảy buổi; chưa đủ ba vai trò phỏng vấn. Khảo sát có 10 người nhưng không thay được phỏng vấn quy trình. |
| Khảo sát và baseline hiện trạng công ty | P0 | Một phần | Đã có DOCX quy trình điền sẵn, workbook 10/12 phiếu và ba CSV xuất khớp hàng dữ liệu. S4 trung vị 22 phút (n=9), S6 Ticket 9/10. Baseline 4,2 giờ (28 PR), 18,5 giờ (27 PR) là số tổng hợp được cung cấp; sheet sự kiện chỉ có 4 PR minh họa nên chưa tái tính được toàn bộ hai thống kê. Chưa xác thực độc lập nguồn doanh nghiệp/chữ ký từ mã nguồn. |
| AS-IS/TO-BE và điểm chèn CodeTrust | P0 | Đạt về mô tả | Báo cáo §3.6–3.8, sơ đồ và sáu bước B01–B06, `evidence_catalog.md`. Catalog EV là danh mục, không thay cho toàn bộ ticket/log gốc. |
| Slide/báo cáo theo RQ, kết luận trả lời từng RQ | P0 | Một phần | Có RQ, bảng dữ liệu/chỉ số và trả lời RQ1–RQ3 ở §4.11. Slide đã còn 22 trang, tập trung kết quả. Các kết quả vẫn chủ yếu xếp theo tập dữ liệu; chưa chia thành ba phần RQ, mỗi phần đủ câu hỏi → phương pháp → dữ liệu → kết quả → trả lời như phiếu đề nghị. |
| Ánh xạ tính năng → RQ → bằng chứng | P0 | Đạt | Báo cáo, `codetrust.md`, `docs/traceability.md` và các README thực nghiệm. |
| Sửa chính tả, rút phần VLP trùng, giới hạn tuyên bố adapter | P0/P1 | Đạt trong bản hiện tại | Không còn “insprise”, “Benmark”, GPT-6.2-Sol/Opus 5.5 trong PDF hiện tại. Phần VLP gọn hơn; README/slide nêu CrossHair chỉ cho Python, không tuyên bố đã kiểm chứng adapter thứ ba. |
| Video demo 3–5 phút | P1 | Chưa xác minh | Không tìm thấy video trong repo; chưa có bằng chứng video được bàn giao trong hồ sơ đã đọc. Có script/browser/API demo. |
| Chạy một lệnh bằng Docker | P2 | Chưa đạt theo sản phẩm đề nghị | Có `make run`; không tìm thấy Dockerfile. Không phải điều kiện P0. |
| Triết lý khoa học DSR/thực dụng/thực chứng | P0 | Đạt | Báo cáo §1.4, slide 10, `codetrust.md`; nêu DSR, giả thuyết bác bỏ và giới hạn CrossHair. |
| Đóng góp C1–C5 và `codetrust.md` | P0/P1 | Đạt về trình bày | Tệp đã có, liên hệ RQ/bằng chứng. C4 được ghi là quan sát thiết kế cần thực nghiệm, chưa phải hiệu quả đã chứng minh. |
| Ma trận đo và cách chấm TP/FP/FN theo loại dự đoán | P0 | Một phần | Có đặc tả chỉ số, oracle tách riêng. **Bộ chấm S03 gán FP nhầm nhóm**, xem mục 2.1; cần sửa/chấm lại trước khi dùng precision theo loại. |
| Nâng phát hiện judge và sáu dữ kiện API sai thành kết quả | P1 | Một phần | Đã giải thích trong tài liệu, KB có probe và ablation; chưa có so sánh hai prompt judge trên cùng corpus khóa, cải tiến judge chưa là mặc định luồng web. |
| Pilot A/B/C thật với người và số đo review/Likert | P0 | Chưa đạt | `protocol.md` mô tả reviewer AI; `reports/agent_panel/README.md` nêu bốn persona của cùng Qwen, không phải bốn người. Báo cáo §4.13 vẫn là kế hoạch pilot người. Không có dữ liệu thời gian review/Likert của người. Thiết kế A/B 4 người đề xuất cũng khác gợi ý A/B/C 6 người, chưa có bằng chứng chấp thuận thay thế. |
| Mở rộng S03 ≥60 ca, ≥6 ca dương/loại, ≥2 mô hình sau merge | P0 | Một phần, chưa đạt ngưỡng | Có hai báo cáo local llama3/qwen3.6 nhưng mỗi báo cáo chỉ 21 ca (14 dương, 2 mỗi loại). PR100 có 70 dương/100 ca nhưng chỉ chạy heuristic và là biến thể của 10 khuôn; chưa có hai lượt LLM trên corpus mở rộng đã khóa. Các báo cáo local 21 ca thiếu metadata khóa mã/model đủ để xác nhận điều kiện sau merge. |
| Nhãn trace độc lập và kappa | Phần đo RQ1/lộ trình | Một phần | Có oracle PR100 do tác giả quy định và hai lượt agent gán nhãn pilot; chưa có bộ trace do hai người gán độc lập. `reports/pr100/README.md` công bố rõ giới hạn này. |
| CrossHair/vòng sửa trên nhiều hàm, trạng thái và chi phí | Phần đo RQ3/lộ trình | Một phần | Tái lập 20 ca ngưỡng: 10 counterexample, 10 confirmed_all_paths. Có 4 PR BKplusSoft/5 harness, nhưng có stub và hợp đồng viết sau khi biết oracle. Log API PR P11 thiếu dependency, trả error; log sửa clamp bằng LLM thật vẫn counterexample sau sửa. Chưa đủ để kết luận vòng sửa hiệu quả trên nhiều hàm thực địa. |
| Bản bài báo LaTeX IEEE/ACM 8–12 trang | P0 | Chưa đạt | `output/latex/report.tex` dùng `extreport`, PDF 35 trang. `paper/main.tex`/`.pdf` mà `codetrust.md` trỏ tới không tồn tại. Có tiểu luận LaTeX và slide, chưa có bản article 8–12 trang. |
| Threats to Validity, Data Availability/tái lập | P1 | Đạt nội dung, một phần khả năng chạy | Báo cáo §4.14, phụ lục hồ sơ tái lập và các JSON/bundle. Lệnh sinh mới PR100 lỗi trên Git 2.25.1; biên dịch PDF chưa chạy được trong môi trường này vì thiếu LaTeX. |
| Pass@1 thật trên tập con nếu muốn so với VLP | P1, có điều kiện | Chưa thực hiện, đã giới hạn tuyên bố | Báo cáo nói rõ chưa so trực tiếp Pass@1; không cần tự đặt thêm số liệu. |
| Nộp arXiv sau duyệt | P2 | Chưa có bằng chứng | Không thực hiện xuất bản trong lần đánh giá này. |

## 2. Những vấn đề cần sửa trước

### 2.1. Bộ chấm S03 gán FP vào sai loại

`codetrust/benchmark/run.py:42` và `run_resumable.py:83` cộng cảnh báo sai vào `stats[kind]`, trong đó `kind` là nhãn oracle. Phiếu yêu cầu FP theo **loại dự đoán**. Phép thử cục bộ dùng `case_01` (đáp án `missing_steps`), detector giả chỉ trả `wrong_operand_value`: kết quả hiện tại là `missing_steps.fp=1`, `wrong_operand_value.fp=0`. Kết quả đúng phải chuyển FP sang `wrong_operand_value`, đồng thời giữ FN ở `missing_steps`.

Bằng chứng: [s03-fp-attribution.json](../reports/lecturer_audit_2026-12-14/s03-fp-attribution.json). Đây là lỗi bộ chấm, không phải lỗi mô hình. Tổng micro FP của ví dụ không đổi; precision theo loại thay đổi. Các bảng S03/LLM-21 cần chấm lại từ đầu ra gốc sau khi sửa cả hai runner; không tự coi tổng P/R đang báo là sai chỉ vì lỗi phân bổ này.

### 2.2. Cải tiến judge S05 chưa dùng trong luồng web thông thường

`server.py:29` nhập `run_vlp` gốc và gọi ở dòng 624, không cài `vlp_extras`. `vlp.py:230` vẫn hướng judge giữ liên kết khi hành vi “implements the quoted prompt requirement”. Relation-only judge và bookkeeping rejected/unlinked nằm ở add-on. `tests/test_vlp_extras.py` còn kiểm tra rõ không gọi install thì không có hai trường này. Có unit tests và triển khai tùy chọn không đồng nghĩa cải tiến đã hoạt động qua UI.

Chưa có thực nghiệm đối chứng hai prompt để lượng hóa C4. Không khẳng định từ đọc source rằng mọi mã sai đều bị bỏ liên kết: đó còn phụ thuộc câu trả lời mô hình; rủi ro và quan sát cũ đã được tài liệu S05 nêu.

### 2.3. Khảo sát có hiện vật, nhưng tài liệu và khả năng truy nguyên chưa đồng bộ

- DOCX điền sẵn và workbook gốc đã tồn tại trong `output/`; không còn đúng nếu nói repo hoàn toàn chưa có dữ liệu khảo sát. Tuy nhiên `docs/asis_data/README.md`, `asis_interviews.md`, `asis_survey.md`, `codetrust.md` và nhiều checklist cũ vẫn ghi đang chờ. Nhật ký có tiêu đề “Đạt mức 9.5” không thay cho chấm lại của giảng viên.
- `asis_ingest.py` đọc CSV đã xuất, không đọc trực tiếp workbook. Số người mời, ngày xác nhận, các tỷ lệ, baseline 4,2/18,5 giờ và nhiều câu “đã đối soát 100%” được viết cứng. Có script sinh bảng chưa đủ chứng minh script tính lại được mọi con số từ log.
- Workbook có phần tổng hợp cũ lệch dữ liệu dòng: S6 ghi 8/10 trong nhận định RQ1, trong khi đếm được 9/10; S5 ghi 7/10 mức 26–50%, trong khi có 6/10. Báo cáo hiện đã sửa hai số này; cần đồng bộ workbook/ghi chú diễn giải. Bảy mục phỏng vấn thuộc hai người, cần mô tả đúng cỡ mẫu.
- `verify_submission_evidence.py` chạy thành công nhưng đọc snapshot GitHub cũ và in `submitted_reviews=0`, còn `decision-log.csv`/`review-submit.json` ghi lượt nộp sau đó. Script không kiểm chứng toàn bộ trạng thái cuối hay baseline GitLab 28/27 PR. Cần ghi phiên bản/thời điểm từng nguồn khi dùng kết quả.

### 2.4. Khả năng tái lập và giới hạn triển khai

Lệnh PR100 được công bố gọi `git init --object-format=sha1 --initial-branch=main` (`pr_corpus.py:63`), không chạy trên Git 2.25.1 hiện tại (exit 129). Lần này dùng bundle đã lưu để kiểm tra đúng SHA và gọi lại `pr_run.evaluate`; số đếm khớp. Cần công bố phiên bản Git tối thiểu hoặc hỗ trợ lệnh tương thích.

CrossHair hiện chạy được nhưng máy này không có cơ chế chặn mạng/ghi ngoài thư mục: log ghi `network_blocked=false`, `fs_write_restricted=false`, `memory_limited=true`; test isolation bỏ qua. Đây là giới hạn môi trường phải giữ trong kết luận nghiệm thu. SRS cũng còn các yêu cầu đích chưa triển khai như đăng nhập, lưu bền và cloud; không dùng kết quả prototype để kết luận đã sẵn sàng triển khai nội bộ đầy đủ.

## 3. Kết quả kiểm chứng ngày 14/12

Các artifact mới ở [reports/lecturer_audit_2026-12-14](../reports/lecturer_audit_2026-12-14/). `environment.json` lưu HEAD, phiên bản công cụ và SHA-256 các đầu vào.

| Phép kiểm | Kết quả và phạm vi |
|---|---|
| `make test` | 160 lượt, **157 đạt, 3 skip**, không lỗi sau khi có quyền loopback. Hai skip TypeAlias cần Python ≥3.12, một skip thiếu công cụ isolation. Lượt sandbox đầu có 6 lỗi bind socket, được phân biệt với lỗi mã. |
| `make run` và HTTP | `/`, `/api/health`, ba API sample đều 200. Không nhập PR remote hoặc gửi mã tới mô hình ngoài. |
| `node --check codetrust/static/app.js` | Đạt. Không thay thế kiểm thử tương tác trình duyệt. Lần này chưa chạy lại browser acceptance. |
| PR100 từ bundle | Trace TP/FP/FN = **80/140/80**, P=36,4%, R=50%; mismatch **0/20/70**. Khớp artifact cũ. |
| CrossHair 20 PR100 | **10 counterexample, 10 confirmed_all_paths**, trung vị 0,3422 giây. Hợp đồng cho sẵn, không đo việc người dùng tự tạo/duyệt hợp đồng; không suy ra chứng minh toàn cục. |
| API held-out | KB đầy đủ TP/FP/FN **308/0/260**, P=100%, R=54,23%; bỏ dữ kiện phiên bản cùng số đếm trên held-out. KB v1 **44/0/524**. Dùng oracle bốn phiên bản đã lưu, không chạy lại đủ CPython 3.9–3.13. |
| Script đối soát hồ sơ | Chạy xong; phạm vi là các snapshot nó đọc, xem giới hạn mục 2.3. |
| PDF | Đã đọc text PDF hiện có: report 35 trang, slides 22 trang. `latexmk -xelatex report.tex slides.tex` chưa chạy được vì `latexmk`/`xelatex` chưa cài. Không đánh dấu build mới thành công. |

Căn cứ bài báo: §III (tr. 3–4) về taxonomy; §IV-B/Bảng I (tr. 4–6) về dịch cú pháp; §IV-C/Bảng II (tr. 6–7) về top-3, judge và mismatch; Hình 3 (tr. 5) về xung đột sao chép; §IV-D (tr. 7) về API/CrossHair sau xác nhận; §V-A–F và Hình 4–6 (tr. 7–10) về thiết kế, mô hình và cách đo. Thí nghiệm PR100/held-out là phép đo của CodeTrust, không phải tái lập Pass@1 VLP.

## 4. Điều kiện đóng các mục còn lại

1. Sửa cách phân bổ FP trong hai runner S03, chấm lại các đầu ra đã lưu và cập nhật bảng theo loại.
2. Khóa corpus mở rộng, oracle độc lập và cấu hình; chạy ≥2 mô hình trên ≥60 ca, đủ ≥6 ca dương/loại. Đo riêng hai prompt judge và ghi rõ add-on có được bật trong sản phẩm hay chỉ trong benchmark.
3. Hoàn tất phỏng vấn còn thiếu vai trò, đồng bộ trạng thái AS-IS; có log đủ mẫu hoặc giới hạn rõ baseline chỉ là thống kê doanh nghiệp cung cấp.
4. Thực hiện pilot người với thời gian/Likert và nhãn độc lập, hoặc có xác nhận thay phạm vi nghiệm thu từ giảng viên. Panel agent hiện tại không thay được bằng chứng này.
5. Tạo bản article 8–12 trang từ số liệu đã chốt; đồng bộ Google Docs nếu vẫn dùng và xác nhận hướng dẫn học phần. PDF hướng dẫn gốc không có trong repo để kiểm tra quy cách đầy đủ.
6. Chốt môi trường Git/LaTeX/isolation và chạy nghiệm thu trên bản khóa. Bổ sung video P1/Docker P2 nếu giữ các sản phẩm này trong phạm vi bàn giao.
