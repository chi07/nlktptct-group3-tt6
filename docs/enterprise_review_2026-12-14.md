# Phản biện TT6 CodeTrust — hướng triển khai thực tế tại doanh nghiệp

Ngày đánh giá: **14/12/2026**. Chấm hồ sơ hiện hành tại HEAD `454360d1d3556b09395d8e040adc4ee23de38abc` **cùng các thay đổi chưa commit**, đặc biệt bản sửa bộ chấm S03. Năm tiêu chí có trọng số bằng nhau. Không dùng điểm tự chấm 9/10 của pilot AI để thay điểm học phần.

**Kết luận:** CodeTrust có prototype hoạt động, nghiên cứu có căn cứ và nhiều phép đo tái kiểm chứng được. Hồ sơ đủ làm nghiên cứu khả thi trên tập kiểm soát và kho pilot của doanh nghiệp. Chưa đủ chứng minh cải thiện quy trình review thường kỳ, tiết kiệm thời gian reviewer hoặc giảm lỗi sau merge tại BKplusSoft. Điểm phản biện đề xuất: **7,7/10**.

| Tiêu chí | Điểm /10 | Căn cứ chấm chính |
|---|---:|---|
| 1. Tài liệu, từ khóa, căn cứ áp dụng thực tế | **8,5** | Có quy trình tìm, 36 nguồn, ma trận áp dụng và đối chiếu VLP; độ bao phủ và sàng lọc bởi người còn hạn chế. |
| 2. ≥3 RQ, khảo sát và quy trình doanh nghiệp | **7,5** | Có ba RQ đo được, 10 phiếu, PV-01 và AS-IS/TO-BE; baseline toàn mẫu chưa tái tính được, phỏng vấn mới hai người. |
| 3. Trình bày theo RQ, thử công cụ | **8,0** | Công cụ chạy và có kết quả âm tính minh bạch; kết quả còn xếp theo dataset, tích hợp pipeline và môi trường triển khai còn thiếu. |
| 4. Đóng góp, triết lý, đo lường | **8,0** | DSR, đóng góp, held-out, ablation, oracle riêng; cần thống nhất đơn vị chấm và kiểm soát thiên lệch/độc lập. |
| 5. Thực nghiệm doanh nghiệp, khả năng thành bài báo | **6,5** | Có 32 PR trên kho BKplusSoft, log và reviewer AI; chưa có đối chứng độc lập trong quy trình thường kỳ hay bản article như kế hoạch. |
| **Trung bình** | **7,7** | **(8,5 + 7,5 + 8,0 + 8,0 + 6,5) / 5 = 38,5 / 5** |

## 1. Phạm vi nguồn và mức xác minh

### Nguồn đã xem

| Nhóm nguồn | Tệp/mục đã đối chiếu | Cách sử dụng |
|---|---|---|
| Bản nộp chính thức | [report.pdf](../output/report.pdf), **36 trang PDF**; [slides.pdf](../output/slides.pdf), **22 slide**; `output/latex/report.tex`, `slides.tex`, `asis_results.tex`, `references.bib`; `output/README.md` | Đọc nội dung chính thức và đối chiếu nguồn LaTeX. Trang PDF tính cả bìa/phụ lục, khác số trang nội dung. |
| Bản cũ và phản biện cũ | `output/report-nlvktptct-group3-tt6.pdf` (32 trang), `output/Slide_Group3_Verifiable_Vibe_Coding.pdf` (21 trang), `audit/DanhGia_Nhom3_TT6_CodeTrust.docx` ngày 07/12; `docs/lecturer_review_2026-12-14.md` | Dùng để nhận diện lịch sử. Bản DOCX ngày 07/12 chỉ đọc mã; không dùng các nhận định cũ làm trạng thái hiện tại. Hai PDF cũ không phải bộ nộp theo README. |
| Bài gốc | [2607.02333v1.pdf](../papers/2607.02333v1.pdf), 12 trang, SHA-256 `d760e10f…a9607b5`; §III–V, Bảng I–V, Hình 1–6 | Đọc nội dung và xem trực tiếp hình trang 8 để xác nhận các nhãn số của Hình 4–5. Metadata công khai khớp [arXiv](https://arxiv.org/abs/2607.02333). |
| Hai bài phụ | `papers/2607.21641v1.pdf` (Tool-Guided Repair), `papers/3832783.3837467.pdf` (HyTri) | Đối chiếu tóm tắt và phương pháp: sửa C bằng tín hiệu công cụ/truy hồi; phân cụm lỗi CI bằng tín hiệu ngữ nghĩa và thay đổi. Chỉ chuyển giao ý tưởng thiết kế, không chuyển số đo sang CodeTrust. |
| Yêu cầu và bàn giao | `AGENTS.md`, `requirements.md`, `CONTEXT.md`, checklist và §17/phân công trong `plan.md`, `docs/srs.md`, `implement_notes.md`, `traceability.md`, hai README, `codetrust.md` | Phân biệt yêu cầu đích, hiện thực và nhật ký lịch sử. |
| Văn liệu | `docs/related_work.md`, `search_log.csv`; `docs/lit_search/search.py`, `raw/Q1..Q9.json`, `counts.csv`, `included.csv`, `second_screening_sample.csv`, `screening_reconciliation.csv`, `selected_meta.json`, `selected_abstracts.json`, `source_decision_matrix.md` | Đọc thiết kế/lý do tuyển, kiểm đếm lưu trữ và đối soát bằng script. Không đọc toàn văn 36 bài vì phần lớn toàn văn không có trong hồ sơ. |
| AS-IS gốc và bản xuất | `output/02_Mau_quy_trinh_hien_tai_da_dien.docx`; workbook `output/Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx` (các tab **Tong hop, Phieu, Quy trinh, Su kien PR, Phong van**); `docs/asis_data/{survey,interviews,process_steps}.csv`, `summary.json`, `metrics_api-*.json`; `docs/evidence_catalog.md` | Đọc dữ liệu phiếu/tóm tắt và đối chiếu số đếm, vai trò, mốc thời gian. Bộ `output/khao-sat-bkplussoft/` là mẫu và hướng dẫn khảo sát. |
| Mã ứng dụng | `codetrust/{server,vlp,vlp_extras,vlp_patch,llm_provider,github_pr,snapshot,apikb,apikb_versions,verifier,repair}.py`, `static/`, parser TypeScript, `reproduction/figure3.py`, các bộ test | Lần theo luồng nhập PR → phân tích → xác nhận → hợp đồng → worker → phiên con; phân biệt mã mặc định và add-on. |
| Thực nghiệm cục bộ | `codetrust/benchmark/`; `reports/pr100/` (bundle, manifest, oracle, local, CrossHair), `reports/s06_results.md`, JSON dev/held-out/oracle/probe, `apikb_version_diff.csv`, ba JSON S03 LLM, `reports/s03_rescore_2026-12-14/`, `reports/stats/` | Đọc thiết kế, kiểm số đếm; chạy lại PR100, checker và bộ chấm API; chấm lại nhãn S03 đã lưu. |
| Thực nghiệm trên kho BKplusSoft | `bkpussoft-pilot-reports/README.md`, báo cáo pilot, giao thức, catalog và 32 JSON snapshot; `codetrust-ai-comparison/` (A/B/C/C*, hai oracle và phân xử, điểm, triage); `operation-evidence/` (decision-log, snapshot GitHub, review-submit, followup và script) | Ghép PR/head SHA, kiểm số đếm và phân biệt hai thời điểm snapshot. Chưa truy cập lại GitHub/GitLab của doanh nghiệp trong lượt này. |
| Panel/nghiệm thu/giao thức tiếp theo | `reports/agent_panel/` (assignments, 48 dòng sessions, score, runner), `reports/acceptance/` (API, browser, clamp, taxonomy), `reports/bkplus_crosshair/`, `docs/{analysis_plan,bkplussoft_human_protocol,submission_acceptance,assessment_evidence}.md` | Kiểm đếm toàn bộ log panel, đọc log API/browser và tái chạy 12 đối chứng clamp. Kế hoạch người chưa phải dữ liệu người. |

Không coi “có đường dẫn/có script” là đã chạy thành công. Bằng chứng của lượt phản biện này ở [reports/enterprise_review_2026-12-14/](../reports/enterprise_review_2026-12-14/README.md), gồm log, kết quả và hash đầu vào.

### Chạy lại trong lượt phản biện

| Kiểm tra | Kết quả hiện tại | Giới hạn |
|---|---|---|
| `make test` | **168 lượt, 165 đạt, 3 skip** sau khi có quyền loopback | Lượt sandbox đầu có 6 lỗi socket; đó là hạn chế môi trường. Hai skip TypeAlias cần Python ≥3.12, một skip isolation. |
| `make run` | `/`, health, `/api/sample`, `/api/sample/figure3`, `/api/sample/repair` đều **HTTP 200**; đã đóng server sau kiểm tra | Chỉ mở loopback. Health báo `local-demo-only`. Không nhập PR remote hay gọi LLM. |
| `node --check codetrust/static/app.js` | Đạt | Không thay thế thao tác trình duyệt. Lượt này chỉ xem artifact browser đã lưu. |
| PR100 qua bundle đã lưu | Trace **80/140/80**, mismatch **0/20/70** (TP/FP/FN), khớp số công bố | Dùng đúng SHA của bundle; chưa chạy lại lệnh sinh corpus vì Git 2.25.1 không hỗ trợ tùy chọn của generator. |
| CrossHair PR100 | **10 counterexample + 10 confirmed_all_paths**, trung vị lượt mới **0,3374 s** | 0,14045 s là thời gian lịch sử của nhóm; không thay bằng thời gian máy phản biện. Hợp đồng cho sẵn, kiểu int, 20 biến thể. |
| API held-out | KB gốc **44/0/524**; KB mới **308/0/260**; bỏ dữ kiện phiên bản vẫn **308/0/260** | Chấm với oracle bốn phiên bản đã lưu; chưa chạy lại mọi probe trên đủ năm CPython. |
| S03 từ đầu ra lưu | Tái tính đúng cả ba bảng per-kind sau sửa FP | Không tái sinh đầu ra mô hình; hai JSON local thiếu dòng finding nên chưa tái xác nhận localization. |
| Clamp | **12/12** bộ snapshot–contract–status khớp artifact | Chỉ fixture tin cậy; isolation lượt này báo mạng/ghi file không bị chặn, bộ nhớ có giới hạn. |
| Văn liệu/workbook/panel | Hai script audit chạy xong, số đếm chính khớp; kiểm riêng trung vị panel phát hiện sai lệch nhỏ | Script submission đọc snapshot cũ còn 0 review; decision-log là nguồn khác, mới hơn. |
| LaTeX | `latexmk -xelatex report.tex slides.tex` không chạy được: thiếu `latexmk` (exit 127) | Đã đọc PDF hiện có; không xác nhận build mới. |

Môi trường phản biện: Linux x86_64, Python 3.10.18, Git 2.25.1, Node v23.11.0, CrossHair 0.0.113. Mã/dữ liệu mô hình không được gửi tới AI ngoài. Chỉ tra metadata công khai của VLP và tìm tài liệu trên Drive kết nối; không tìm thấy nguồn phù hợp để đọc thêm.

### Nguồn còn thiếu hoặc chưa xác thực độc lập

1. **Bản hướng dẫn tiểu luận chính thức** được nhắc trong hồ sơ. DOCX phản biện không thay cho hướng dẫn học phần. Chưa thể chứng nhận đầy đủ quy cách nộp. LaTeX dùng lề 2,5/2,5/3/2 cm, khác 3,5/3/2,5/2,5 cm ghi tại `plan.md` §17; cần đối chiếu bản hướng dẫn thực, không tự chọn một bản làm chuẩn.
2. **Báo cáo Google Docs và slide trực tuyến/PPTX nguồn** được nhật ký nhắc tới. Chưa có bản nhận diện được trong nguồn kết nối; chỉ chấm bộ PDF/LaTeX cục bộ. Không khẳng định bản trực tuyến đã sạch số minh họa.
3. **Log GitLab đủ 32 PR**, 28 mốc review đầu và 27 mốc approve, cùng quy tắc loại mẫu. Workbook chỉ trích 4 PR. Chưa tái tính được 4,2h và 18,5h toàn mẫu.
4. **Chứng từ EV-01–EV-07 thực tế**: ticket/CI/thread/approve/Sentry/chính sách đã khử định danh, hoặc đầu mối cho phép kiểm tra tại chỗ. Catalog và dòng “đã xác nhận” là bằng chứng được trình bày trong hồ sơ, chưa phải xác thực độc lập danh tính/chữ ký/sự kiện gốc.
5. **Phiên review người hoặc đợt vận hành agent mới được khóa trước**, có thời gian, quyết định trước/sau verifier, lỗi sau merge, consent/phạm vi dữ liệu/retention và người phụ trách. Giao thức hiện còn dự thảo; pilot report còn nhiều ô NA.
6. **Model digest, cấu hình và commit lượt sinh đầy đủ cho hai JSON LLM local**; raw finding có vị trí và chi phí/token. Chấm lại không khôi phục được provenance chưa từng lưu.
7. **Bản article** `paper/main.tex`, `paper/main.pdf` và phụ lục theo kế hoạch hiện không có; `codetrust.md` đang có liên kết chết. Có tiểu luận LaTeX 36 trang, chưa có article IEEE/ACM 8–12 trang đề nghị trong phiếu cũ. Đây là sản phẩm của kế hoạch/phiếu phản biện, không phải quy định phổ quát của arXiv.

## 2. Chấm và nhận xét từng tiêu chí

### Tiêu chí 1 — 8,5/10

**Điểm mạnh.** Báo cáo §2.1–2.3 và slide 3–6 giải thích đúng chuỗi dịch cú pháp → truy vết → hỏi sai lệch → xác nhận → verifier. Có từ khóa Việt/Anh, chín truy vấn trên arXiv/OpenAlex; số đếm lưu là **2.140 lượt khớp → 354 mục lấy về → 305 tiêu đề khác nhau → 23 giữ + 5 trích dẫn ngược + 8 phân xử = 36 nguồn**. Có tài liệu công nghiệp (Microsoft, Google, RovoDev, BitsAI-CR, Ericsson) và `source_decision_matrix.md` nối tài liệu với thiết kế/chỉ số. Vai trò hai bài phụ đã được giới hạn, thay vì lấy kết quả C/CI làm hiệu quả CodeTrust.

**Thiếu sót.** 2.140 là tổng lượt khớp có trùng, chưa phải 2.140 bài đã đọc. Top 25 theo nguồn/truy vấn có thiên lệch xếp hạng; chưa chứng minh độ bao phủ văn liệu. Lượt kiểm thứ hai là **agent trên 30/305 tiêu đề**, đồng thuận 19/30, không phải hai người đọc độc lập toàn bộ 36 bài. Nhiều nguồn mới có metadata/tóm tắt. Bảng so sánh “review công nghiệp không neo tiêu chí” cần kiểm tra từng công cụ/phiên bản trước khi dùng như phát biểu tuyệt đối về tính mới. `related_work.md` còn khung 12 bài và README văn liệu còn mốc 28, cần phân tầng ngày cập nhật.

**Cải thiện.** Giữ quy trình hiện có, bổ sung một người đọc độc lập mẫu và toàn văn các nguồn ảnh hưởng trực tiếp; lưu quyết định/lý do, không chỉ tăng số tài liệu. Ví dụ dùng ngay: `VLP §IV-C → truy vết tương ứng, chưa chấm đúng sai → đối chứng hai prompt judge → P/R liên kết và recall lỗi trên cùng SHA`. Với quy trình doanh nghiệp, thêm nguồn nghiên cứu GitLab/Jira và chi phí dựng context ngoài diff.

### Tiêu chí 2 — 7,5/10

**Điểm mạnh.** Báo cáo §1.3–1.4, §3.6; slide 10–12 có **ba RQ đo được**, giả thuyết và ngưỡng đề xuất. Dữ liệu phiếu có **10/12 phản hồi**, gồm 4 tác giả PR, 3 reviewer, 2 tech lead, 1 BA. Tái tính được S04 trung vị **22 phút, n=9**; S06 **9/10 dùng ticket**; S07 trung vị **2/5**; S09 **4 lần/4 tuần**; S11 **4 cấm + 3 có điều kiện + 3 không rõ**. AS-IS sáu bước và TO-BE ở slide 11 xác định CodeTrust chèn trước approve, đúng vấn đề nghiệp vụ.

**Thiếu sót.** Tệp người dùng chỉ định `interviews.csv` có **7 mục I01–I07 trong một biên bản PV-01, hai người R01/R02**, không phải bảy người. Chưa phỏng vấn tác giả PR/BA/QA để kiểm chứng chéo. Ghi chú I01 còn nói S06 8/10 thay vì 9/10. CSV quy trình xác nhận 25/11, DOCX 26/11, phỏng vấn 24/11; các ngày có thể thuộc các bước xác nhận khác nhau nhưng chưa có lịch sử giải thích. Quy trình CSV cũng giản lược điều kiện 2 approve với module core so với DOCX. **4,2h (n=28), 18,5h (n=27)** là thống kê doanh nghiệp cung cấp; mới kiểm được phép trừ thời điểm của 4 PR trích xuất. Kho nội bộ là GitLab/Jira, sản phẩm hiện nhập GitHub; tính tương thích vận hành còn khoảng trống. 22 phút tự báo cáo không phải baseline thực đo thời gian định vị.

**Cải thiện.** Phỏng vấn thêm 2–3 đại diện tác giả/BA/QA, thu một tình huống thành công và một tình huống lỗi/ngoại lệ, giữ bản nguồn và bảng đính chính. Dùng sự kiện thật để tái tính baseline, ghi riêng thời gian chờ và thao tác. Ví dụ: `PR-101: mở 04/11 09:15 → review 13:40 = 4h25; approve 05/11 09:30 = 24h15`. Đây là một ca kiểm toán, chưa đại diện cho trung vị 28/27 PR. Giữ nguồn 4,2h/18,5h là “do đơn vị cung cấp, chưa tái tính toàn mẫu” đến khi có đủ log.

### Tiêu chí 3 — 8,0/10

**Điểm mạnh.** Có ứng dụng dùng được, API/HTML/JS, nhập PR, mệnh đề Python/TypeScript, SHA/diff, xác nhận, API KB, CrossHair và vòng sửa có diff/phiên con. `make test` hiện đạt 165/168 với ba skip được giải thích. Có bundle PR100, dữ liệu API, log HTTP, browser fixture và bản dịch Hình 3. Slide 13–20 công bố cả kết quả âm tính: **0/70** heuristic, **0/4** lỗi pilot, cấu hình C chỉ **7/32** lượt thành công. Báo cáo §4.11 trả lời từng RQ, không còn chỉ thuyết minh tính năng.

**Thiếu sót.** Phần kết quả chính và slide vẫn xếp chủ yếu theo dataset; người đọc phải tự ghép các phép đo của một RQ. Cải tiến relation-only judge/rejected/unlinked nằm ở `vlp_extras.py`; `server.py:29,624` vẫn gọi `run_vlp` gốc, chưa cài add-on trong luồng web. Không được lấy kết quả add-on để bảo chứng mặc định UI. Bản dịch tiếng Việt là bộ luật AST, **chưa có toàn bộ grammar LALR(1)/dịch ngược của VLP**; hỗ trợ parser TypeScript không đồng nghĩa có verifier TypeScript. Cần ngữ cảnh ngoài diff: API P11 thiếu dependency, trong khi harness nghiên cứu riêng có stub nên chạy được.

**Cải thiện.** Gom theo RQ: câu hỏi → dữ liệu → phương pháp → kết quả → câu trả lời và giới hạn. Ví dụ RQ3 đặt cạnh nhau ba dòng: API held-out 308/568; CrossHair 10/10 ca ngưỡng; pilot 4/16 tiêu chí hình thức hóa được. Nêu rõ hai luồng web mặc định và benchmark add-on, rồi chọn một cấu hình khóa để nghiệm thu. Demo phiên con phải giữ cùng hợp đồng/miền đầu vào và hiển thị source/requirements/property hash.

### Tiêu chí 4 — 8,0/10

**Điểm mạnh.** Báo cáo §1.4–1.5, slide 10, `codetrust.md` có DSR/hệ hình thực dụng, các đóng góp và giả thuyết có thể bị bác bỏ. S06 tốt nhất về thiết kế: nhãn thực thi độc lập với KB, dev/held-out, mốc đóng băng `fb687cc`, ablation, công bố giới hạn. Oracle tách khỏi payload detector trong các harness đã kiểm. Có báo NA khi không có dự đoán dương và phân tích phụ thuộc theo reviewer/PR/họ lỗi. Sửa FP S03 hiện hành đã được kiểm chứng; không tiếp tục kết luận lỗi phân bổ còn tồn tại.

**Thiếu sót quan trọng.**

- **Đơn vị đo chưa thống nhất:** báo cáo §4.1 nói chấm theo cặp (PR, loại), gộp trùng. Nhưng S03 `score_case` đếm TP/FN theo ca dương, FP theo từng finding, kể cả lặp. Nhãn FP đã đúng, song precision hiện hành là chỉ số của harness với đơn vị bất đối xứng; chưa đồng nhất với định nghĩa tập hợp trong báo cáo hay PR100. Nếu chỉ gộp nhãn theo ca để kiểm tra độ nhạy, Llama3 FP từ **86 còn 37**, Qwen FP từ **7 còn 6**. Đây là **phép tính chẩn đoán của người phản biện trên dự đoán lưu, giao thức khác**, không phải kết quả mô hình mới hoặc thay số công bố. Cần lưu cả số đếm theo ca–loại và tải cảnh báo theo finding.
- **Khoảng tin cậy:** 4 phiên bản của một đột biến, 10 biến thể PR100 và nhiều phiên trên cùng PR phụ thuộc nhau. Wilson từng tỷ lệ chỉ mô tả, và so hai khoảng không chồng lấn chưa thay thế đối chứng ghép cặp/thiết kế độc lập. Với S03 còn thêm vấn đề đơn vị TP/FP. Bỏ một bối cảnh PR100 mà P/R không đổi phản ánh khuôn sinh lặp, không chứng minh khả năng khái quát.
- **Oracle/đối chứng:** hai agent oracle đồng thuận **26/32, κ=0,351**; cả bốn nhãn không đạt ban đầu đến từ một agent. C* được chọn sau thăm dò, có thêm agent và khác reviewer. Hợp đồng doanh nghiệp viết sau khi biết oracle. Chưa thể quy chênh lệch cho CodeTrust hay xem đây là phát hiện mù.
- **Trung vị panel:** runner dùng `sorted(seconds)[n//2]`; với 48 phiên đó là **43,88 s**. Hai phần tử giữa là 43,74 và 43,88, trung vị thông thường **43,81 s**. Slide 19 nên ghi 43,8 s nếu giữ một chữ số thập phân. Sai lệch nhỏ, nhưng công thức phải đúng.
- C4 về judge là giả thuyết thiết kế có ví dụ, chưa là cải thiện định lượng được xác lập bằng ablation. “186/186 khớp probe” cũng không có nghĩa mọi dữ kiện đều đo được: S06 §1 còn **28 chữ ký nhập tay** và một số facts chỉ từ tài liệu.

**Cải thiện.** Khóa đơn vị chấm, lớp dương, xử lý abstain/lỗi và quy tắc gộp trước lượt mới; gắn phiên bản metric trong artifact. Hai người gán nhãn độc lập và một người phân xử, reviewer không thấy oracle. Đối chứng hai judge với cùng model/embedding/corpus/ngân sách. Báo số cụm và độ nhạy theo họ lỗi; với bốn người dùng, ưu tiên mô tả/ghép cặp và giới hạn, không cố tìm p-value có ý nghĩa.

### Tiêu chí 5 — 6,5/10

**Điểm mạnh.** Hồ sơ doanh nghiệp đã có hiện vật, không còn đúng nếu nói “hoàn toàn chưa có dữ liệu BKplusSoft”. Catalog có **32/32 PR**, 1.476 mệnh đề, 92 trace ứng viên, 117 câu hỏi, trung vị **4,6035 s** nhập/phân tích. Có 96 lượt A/B/C*, bốn oracle còn mở, snapshot/head SHA và chuỗi quyết định. Decision-log lưu **33 review COMMENT trên 32 PR ngày 08/12**, P11 có một lượt lặp; không có merge trong snapshot. CrossHair riêng trên bốn PR Python bổ sung phản ví dụ tái lập được cho logic đã chọn. Báo cáo có tóm tắt, phương pháp, kết quả, giới hạn và phụ lục.

**Thiếu sót quyết định điểm.** 32 PR do Codex sinh trong khoảng bảy phút, tiêu chí dựng lại từ tên PR; chưa đại diện dòng PR thường kỳ. Người review A/B/C* và panel là agent, không phải nhân viên trong các vai trò được đặt tên. A/B xác nhận cùng 3/24 tiêu chí đạt; cả A/B/C* bỏ sót 4/4 tiêu chí không đạt thuộc một họ lỗi. C* có thêm ghi chú và agent, không phải đối chứng chỉ thay công cụ. **50,8 ms** là replay xác minh vị trí oracle đã có, **25/29** là khả năng kết luận từ bằng chứng cũ; chưa phải thời gian xử lý yêu cầu mới hay tỷ lệ tác giả bổ sung chứng cứ. Chưa có lợi ích thời gian/chi phí người, quyết định trước–sau verifier, lỗi sau merge, vận hành nhiều người hoặc rollout/rollback được đánh giá. Báo cáo pilot còn mốc cũ “0 oracle”, “0/192 phiên”, “0 review” song song phần kết quả sau đó; cần phân phiên bản trạng thái.

Sản phẩm hiện chưa khớp một số điều kiện doanh nghiệp: nhập GitHub trong khi AS-IS GitLab, phiên/history trong RAM, chưa xác thực/lưu bền; worker cô lập best effort tùy OS. Báo cáo §3.7 nói có chặn mạng/ghi file và chưa giới hạn RAM, trong khi lượt Linux này **network_blocked=false, fs_write_restricted=false, memory_limited=true**. Do đó chỉ nghiệm thu một phạm vi pilot cục bộ được quản lý; chưa có căn cứ gọi là triển khai dùng chung toàn doanh nghiệp. Mốc tự chấm 9/10 về hồ sơ AI hoặc “đạt 9,5” trong nhật ký không chứng minh hiệu quả nghiệp vụ.

**Cải thiện.** Thực hiện đợt mới với tiêu chí từ ticket, thiết kế khóa trước và đủ log theo phiên. Ưu tiên giao thức hiện có **4 reviewer × 12 PR = 48 phiên A/B**, có người thật; nếu doanh nghiệp chọn agent làm đối tượng chính, phải đổi câu hỏi sang chất lượng/chi phí vận hành agent và vẫn có người thẩm định nhãn/quyết định, không kết luận về năng suất người. Viết article từ kết quả thật, tổ chức theo RQ, công bố âm tính và phạm vi dữ liệu được chia sẻ. Đăng arXiv là bước truyền đạt sau duyệt, không phải bằng chứng chất lượng hay điều kiện thay thực nghiệm.

## 3. Nguồn gốc và đối chiếu các kết quả trên slide

Quy ước: **BB** = công bố của bài báo; **N** = nhóm đo trên dữ liệu kiểm soát; **DN-KS** = phiếu/quy trình doanh nghiệp tự báo cáo/cung cấp; **DN-P** = phép đo kỹ thuật trên kho pilot doanh nghiệp; **MH** = ví dụ, giả định hoặc kế hoạch; **PB** = người phản biện tính/chạy lại. N và DN-P có thể dùng dữ liệu tổng hợp nhưng là **phép đo thực**, khác số minh họa tự đặt.

| Slide/khẳng định | Loại, nguồn cụ thể | Kết quả đối chiếu và cách được phép diễn giải |
|---|---|---|
| 2: PR-006, lỗi tại ngưỡng | N, `reports/pr100/{manifest,crosshair}.json` | Khớp ca ngưỡng. Đây là PR tổng hợp của nhóm, không phải lỗi thực địa BKplusSoft. |
| 3: 2.140/354/305/36; 19/30; top10 25/31 | N, `docs/lit_search/raw/`, hai CSV sàng lọc; `reports/audit_tt6.py` | Khớp số đếm lưu. Tổng lượt khớp có trùng; sàng lọc thứ hai người–agent và độ nhạy chỉ trên danh mục lưu. |
| 4–5: ba bước VLP và bảy loại | BB, VLP §IV-B–D, Bảng I–II, tr.4–7 | Khớp mô tả phương pháp. Ví dụ đơn hàng ở bảng là MH của nhóm, không phải ca nguyên văn của bài báo. |
| 6: Pass@1 28,7–73,2 → 65,4–93,5% | BB, tóm tắt; Hình 4 tr.8 | Khớp. Là người dùng mô phỏng tương tác trong quá trình sinh/sửa, không phải CodeTrust hay một lần sinh ban đầu không phản hồi. |
| 6: GPT-5.4 93,5/91,9/92,1; PInG BCB-Hard 47,3; DeepSeek BCB-Hard 66,2 vs 30,4 | BB, Hình 4 tr.8; 91,9/66,2 còn ở §V-F tr.10 | Đã xem hình, khớp nhãn. Bài có Opus 4.7 trong nghiên cứu lỗi §III, nhưng đánh giá pass@1 chính dùng GPT-5.4/DeepSeek V4 Flash. Không có căn cứ cho GPT-6.2-Sol/Opus 5.5 ở phản biện cũ. |
| 6: 8 người; bug finding 4,6; hiểu mã 4,1 vs PInG 4,2; low effort 2,4 vs 1,7 | BB, Bảng III/Hình 5 tr.8, §V-B/D | Khớp hình; 10 người tuyển gồm 2 pilot + 8 chính thức. Điểm cao là thuận lợi hơn. Văn xuôi §V-D nói VLP cao nhất về hiểu mã nhưng hình không ủng hộ; slide dùng đúng hình. |
| 6: 7,66 lần token; 2,33–6,99 lần hiệu quả chi phí | BB, §V-E tr.10 | Khớp phát biểu của tác giả. Không suy ra CodeTrust rẻ hơn hay nhanh hơn ở BKplusSoft. |
| 7–8: SHA/diff/phiên con; local mặc định; oracle ngoài payload | N/thiết kế, `server.py`, `snapshot.py`, `repair.py`, tests | Có mã và test. Đầu vào chỉ file thay đổi còn thiếu context; tách oracle xác nhận trong harness đã kiểm, chưa chứng minh toàn bộ lịch sử tương tác của agent không rò thông tin. |
| 9: 186 mục, 6 facts sửa, 772/822=93,9% | N, `reports/s06_results.md` §1/3.3, probe/diff JSON/CSV | Có artifact. 772/822 là lượt quét mã lịch sử, không phải độ phủ toàn stdlib; một số signatures/facts vẫn chỉ dựa tài liệu. |
| 9: held-out 44/568 → 308/568, P=100% | N, `s06_api_benchmark_heldout.json`, `s06_api_oracle_heldout.json` | Khớp khi chấm lại. 185 đột biến × 4 phiên bản = 740 cặp; **568** là cặp mang nhãn lỗi. P=100% chỉ cho nhãn lỗi; cảnh báo có **20 TP, 4 FP, 2 FN**, P=83,3%. |
| 10: “160 đạt, 1 bỏ qua”; DSR đánh giá 32 PR/48 phiên AI | N/DN-P/MH, test log và kế hoạch | Số test là mốc lịch sử, cần gắn ngày/môi trường hoặc cập nhật 165 đạt/3 skip. Không biến DSR “đã đánh giá” thành đã kiểm định giả thuyết hiệu quả với người. |
| 11: 10/12 phiếu; 22 phút; 4 lần; 7/10 cấm/hạn chế | DN-KS, workbook tab Phieu và `survey.csv` | Khớp dữ liệu tự báo cáo. S10 có **4 phiếu Có**, gồm R06 nghiệp vụ; “3 ca kỹ thuật” là nhóm con, chưa xác nhận nguyên nhân do AI. |
| 11: 4,2h/18,5h, nghẽn 2–4h | DN-KS, tab Tong hop/DOCX; tab Su kien PR có 4 PR minh họa | Chưa tái tính được toàn mẫu 28/27; 2–4h là nhận định đầu mối, chưa là trung bình tính từ chuỗi sự kiện. |
| 12–13: PR100 100/70/30; trace 80/140/80; mismatch 0/20/70 | N, bundle/manifest/oracle và `local.json` | Khớp lượt mới; bảy loại ở thiết kế, heuristic chỉ ánh xạ hai loại, nhiều biến thể chung khuôn. |
| 13: CrossHair 10/10 lỗi, 0 báo nhầm, 0,14s | N, `pr100/crosshair.json` | Khớp lượt lịch sử; tái chạy cùng trạng thái, tốc độ khác máy. Mẫu số báo nhầm là 10 đối chứng; hợp đồng cho sẵn và kiểu int. |
| 14: Llama3 7/86/7, Qwen 6/7/8 | N, hai JSON local và S03 rescore | Tái đếm khớp giao thức hiện hành. FP đã sửa theo nhãn dự đoán. Cần chú thích bất đối xứng đơn vị TP/FP; chưa có model digest đầy đủ hay corpus mở rộng. |
| Ngoài slide: Groq 7/6/7, P=53,8%, R=50% | N, `s03_groq_qwen3.8-27b_addons.json` | Lượt sinh cũ bằng dịch vụ ngoài + add-on/embedding lexical. Chấm lại offline không phải một lần chạy model sau merge hay phép đo local. |
| 15–17: 32 PR, 1.476/92/117, 4,60s; A/B 3/0/21, C* 7/0/17 | DN-P, catalog 32 snapshot, A/B/C*, oracle-scores | Khớp. 24 nhãn đạt/4 không đạt trong 28 tiêu chí chấm được; precision 100% là **xác nhận đạt**, không phải phát hiện lỗi. Lớp “không đạt” có TP=0, FP=0, FN=4, precision NA. |
| 15: C hoàn tất 7/32; oracle 26/32, κ=0,35 | DN-P, `review-C.json`, oracle-r1/r2, stats | Khớp: 21 lỗi định dạng, 3 kết nối, 1 HTTP400; κ tái tính 0,351. Hai agent cùng họ, không phải hai chuyên gia độc lập. |
| 16: 4 PR Python; P11/P12 phản ví dụ | DN-P, `reports/bkplus_crosshair/results.json`, `build_and_run.py` | Năm harness trên 4 PR; ba phản ví dụ ở 2 PR lỗi, P04/P08 là **no_counterexample**, chưa chứng minh sạch. Hợp đồng hậu nghiệm, CSDL stub. API P11 thực tế lại thiếu dependency; hai phép thử không cùng môi trường. |
| 18: 3/32 đủ bằng chứng, 25/29 có thể kết luận, 50,8ms | DN-P/replay, `triage-replay.json`, `followup-replay.json` | Khớp; **không phải** 86,2% tác giả phản hồi yêu cầu bổ sung thành công hay thời gian reviewer. |
| 18: snapshot 0 review → 33 COMMENT, 0 merge | DN-P, hai snapshot cũ; `decision-log.csv`, `review-submit.json`, metrics mới | Phù hợp các thời điểm lưu. 32 dòng/33 review ngày 08/12, có lượt lặp. Chưa kiểm tra lại remote; không dùng script đọc snapshot cũ để kết luận trạng thái sau cùng. |
| 19: panel 48 phiên, 36 đạt/10 thiếu/2 không đạt, A/B 9/12, 0/8 | DN-P, `sessions.jsonl`, `score.json`; PB kiểm đủ 48 dòng | Đúng số đếm. **9/12 là xác nhận đúng trong 12 lượt oracle đạt mỗi nhánh**. Độ đúng quyết định trên mọi lượt có nhãn là **9/20** mỗi nhánh; 8/8 lượt trên ca lỗi bị xác nhận nhầm. Không phải 9/12 PR đúng. |
| 19: trung vị 43,9s | DN-P + PB, runner dòng tính median | Cần sửa: median chuẩn **43,81s → 43,8s**, score đang lưu 43,88 vì lấy giữa phía trên. Không phải thời gian reviewer người. |
| 20: clamp và log HTTP/verifier | N, acceptance logs, browser evidence, clamp-contracts | Hợp đồng cũ bỏ `hi>=0`: phản ví dụ sau sửa ngoài miền. 12 đối chứng khớp; constant-0 qua range nhưng trượt đặc tả đầy đủ. Browser dùng **mô hình giả + CrossHair thật**; không là đo chất lượng sinh bản sửa. |
| 21: “thu log GitLab đủ 32 PR” | MH/kế hoạch | Cần ghi **32 PR GitLab thường kỳ**; tách khỏi 32 PR GitHub pilot đã có head/log. |

**Số minh họa và kế hoạch:** hậu tố `_1,_2` ở bản làm rõ Hình 3, ví dụ đơn hàng trong taxonomy, số vòng sửa mặc định 3 và ngưỡng 20%/0,15/1-trên-10 đều do nhóm chọn. Chúng không phải kết quả được bài báo chứng minh. Các cột Pass@1 CodeTrust tự đặt từng bị phiếu 07/12 phê bình không xuất hiện trong bộ PDF chính thức hiện hành; chỉ giữ nhật ký lịch sử có nhãn. Không có phép đo Pass@1 CodeTrust trên BCB/QCE để so hơn VLP.

## 4. Đối chiếu mức hiện thực với VLP

| Căn cứ bài báo | CodeTrust có gì | Phần giản lược/mở còn lại |
|---|---|---|
| §III tr.3–4; Bảng II tr.7 | Bảy nhãn trong `vlp.MISMATCH_TYPES`, corpus/oracle | Bảy nhãn không có nghĩa heuristic phát hiện đủ bảy loại. |
| §IV-B/Bảng I tr.4–6 | AST tiếng Việt, vị trí/parent, grammar coverage; parser TS | Chưa toàn bộ grammar LALR(1), đảm bảo dịch hai chiều hay đánh giá faithfulness/readability với người. |
| §IV-C tr.6–7 | Prompt quote/span/hierarchy, embedding top3/judge trong đường LLM | Add-on relation-only/trace chưa mặc định web; embedding lexical ở một số lượt; chưa nhãn trace người độc lập. |
| Hình 3 tr.5 | `reproduction/figure3.py`, sample API, test nguồn không bị mất và xung đột | Mô hình filesystem trong bộ nhớ; quy tắc hậu tố là giả định của nhóm, không phải đặc tả nguyên tác. |
| §IV-D tr.7 | KB phiên bản, static checker, hợp đồng được duyệt, CrossHair | KB/versioning là đóng góp riêng. Static API chạy ngay khi analyze, khác kiểm chứng sau xác nhận; hợp đồng phần lớn nhập tay/nháp AST, chưa pipeline sinh property như bài báo. |
| §IV-A/D tr.4/7 | Candidate diff, apply duyệt, child pending, hợp đồng cần xác nhận lại | Sửa snapshot trong RAM, không sửa PR thật; bản sửa giới hạn một hàm đồng bộ cấp module. |
| §V-A–F tr.7–10 | PR100/S03/API/pilot, chi phí máy và kết quả âm tính | Đơn vị khác bài gốc; chưa tái lập pass@1, ablation TLR/KB theo pass@1, hoặc nghiên cứu người có lợi ích thực tế. |

## 5. Kế hoạch hoàn thiện cả năm tiêu chí

P0: cần hoàn thành để bảo vệ các kết luận trong bản nộp hiện tại. P1: củng cố giá trị và khả năng tái lập. P2: mở rộng sau khi điều kiện P0 ổn định. Mục mới là kế hoạch, chưa đánh dấu đã làm. Tên/vai trò theo `plan.md` phần phân công; dùng **Lê Xuân Lợi**, không dùng tên Lê Văn Lợi trong phiếu cũ.

| ID / tiêu chí | Ưu tiên | Công việc và sản phẩm bàn giao | Ví dụ dùng ngay | Chủ trì/phối hợp |
|---|---|---|---|---|
| T1.1 | P0 | Khóa danh mục nguồn/phiên bản; đối soát mọi số BB; một bảng nguồn → quyết định → phép đo, thống nhất mốc 12/28/36 nguồn | `VLP, p8 Fig5, Low effort, 2.4/1.7, nguồn BB, không là số đo CodeTrust` | Chí + Phương |
| T1.2 | P1 | Một người kiểm lại mẫu 30 tiêu đề và toàn văn 10–15 bài quyết định thiết kế; lưu nhận/loại/lý do, bổ sung bối cảnh GitLab/Jira | `record_id,reader_id,decision,fulltext_section,reason,locked_at` | Phương + Lợi |
| T1.3 | P2 | Chạy truy vấn bổ sung trên ACM/IEEE khi có quyền, phiên bản hóa `.bib` và sơ đồ lọc | Lưu truy vấn nguyên văn/ngày/phạm vi; không gọi 2.140 là số bài đã đọc | Phương |
| T2.1 | P0 | Hoàn thiện nguồn AS-IS: 2–3 phỏng vấn bổ sung, bảng đính chính CSV/workbook, biên bản phiên bản và phạm vi dữ liệu | `PV-02, tác giả PR, Q4, link ticket/AC, evidence_ref, confirmed_at`; sửa chú thích S06 8/10 thành 9/10 bằng erratum | Chí + đầu mối DN; Phương kiểm |
| T2.2 | P0 | Thu event GitLab đủ mẫu hoặc ghi giới hạn “thống kê đơn vị cung cấp”; bảng baseline có số đủ/thiếu/loại | `pr_alias,event,event_utc,head_sha,event_ref,exclusion_reason`; tách 4h25 chờ tới review khỏi phút thao tác | Chí + Phương |
| T2.3 | P1 | TO-BE có RACI, đầu vào/đầu ra, ngoại lệ và điểm bàn giao; chốt phạm vi thử local và đường nhập GitLab được phép | `B03: reviewer mở AC tại ticket → đọc CodeTrust → thiếu context trả B04 → chỉ approve theo chính sách kho` | Chí + Lợi |
| T2.4 | P2 | Đối chiếu thêm repo/sprint; khảo sát theo vai trò, không gộp hai kho pilot thành baseline thường kỳ | Lặp cửa sổ 4–8 tuần với cùng định nghĩa sự kiện | Chí |
| T3.1 | P0 | Sắp báo cáo/slide theo ba RQ; bảng feature→RQ→artifact; sửa các chú thích mẫu số/median/test/isolation hiện còn lệch | Một slide RQ2: `0/70 heuristic; Qwen 6/14 lỗi; pilot 0/4; kết luận chưa đáp ứng vai trò detector` | Lợi + Hoàng, Chí duyệt |
| T3.2 | P0 | Khóa một build và cấu hình pipeline; đo judge add-on và UI đúng cấu hình; nghiệm thu same-contract parent/child trên code tin cậy | Artifact ghi `git_sha,dirty_patch_hash,addons,model_digest,snapshot_hash,property_hash` | Mẫn S05 + Hoàng S08 + Đạt S07 |
| T3.3 | P1 | Gói môi trường tái lập, ghi phiên bản Git/Python; demo 3–5 phút và log HTTP/browser; phương án context dependency | Video clamp + P11 dependency_error + TS unsupported, phân biệt fake/real model | Hoàng + Lợi + Đạt |
| T3.4 | P2 | Adapter GitLab chỉ đọc và kiểm chứng trên repo được cấp quyền; tiếp tục parser/third-party API theo nhu cầu | Ghi base/head, manifest và ticket ID như GitHub, không tự động merge | Chí tích hợp + Lợi/Mẫn |
| T4.1 | P0 | Đặc tả metric v3: lớp dương “không đạt”, chấm một lần/ca–loại; báo tải cảnh báo riêng; chấm cùng dự đoán theo v2/v3 và sửa median | `case01: truth missing_steps; pred wrong_operand_value → FN missing, FP wrong_operand`; `median([43.74,43.88])=43.81` | Phương S03 + Mẫn |
| T4.2 | P0 | Corpus mới ≥60 ca, ≥6 dương/loại; chia theo họ lỗi, ca sạch đối xứng; ≥2 model trên bản khóa; A/B hai judge cùng ngân sách | Tối thiểu 42 ca lỗi độc lập + 18 ca sạch; oracle người tách riêng, không chỉ đổi tên biến của 7 khuôn | Phương corpus/oracle + Mẫn chạy |
| T4.3 | P0 | Khóa giao thức pilot, ngưỡng, cách xử lý thiếu/lỗi/hết giờ; nhãn độc lập trước mở kết quả; lưu thay đổi giao thức | RQ1 thời gian mở nhiệm vụ→vị trí đúng; hết 900s ghi thất bại; RQ2 precision mẫu số 0 ghi NA | Phương + Chí; người gán nhãn ngoài người review |
| T4.4 | P1 | Ablation version facts trên held-out có lỗi phiên bản; nhãn trace người; phân tích ghép cặp/nhạy theo cụm; định tính chủ đề PV | Bổ sung một ca đổi API mới, khóa trước và không sửa KB sau khi xem kết quả | Nhật Minh S06 + Phương |
| T4.5 | P2 | Đo chi phí mô hình/CPU/token, ngân sách theo PR và số cảnh báo hữu ích | `human_minutes + local_model_seconds + checker_seconds`, tính riêng từng loại chi phí | Mẫn + Nhật Minh |
| T5.1 | P0 | Đợt đối chứng độc lập tại DN; 4 reviewer người ×12 PR thật, 48 phiên A/B; khóa ticket/SHA và phân công; công bố số thực thu | A/B cùng quyền xem ticket/context, mỗi người mỗi PR một lần; hai A + hai B/PR, không đưa oracle | Chí điều phối; Lợi log; cả nhóm hỗ trợ |
| T5.2 | P0 | Dữ liệu theo phiên và quyết định trước/sau checker; giữ lại ca lỗi/không hỗ trợ; danh mục quyền chia sẻ/retention và chủ trách nhiệm | `session_id,pr,sha,criterion,mode,locate_s,review_s,verdict,before_check,after_check,tool_status` | Lợi S09 + Đạt S07 + Hoàng S08 |
| T5.3 | P0 | Article IEEE/ACM 8–12 trang theo kế hoạch và tiểu luận/slide đồng bộ; bảng chỉ số sinh từ dữ liệu; remove link chết, giữ bản nguồn | Results gồm RQ1/2/3; Abstract ghi đúng “feasibility” nếu chưa có số đo người; Data Availability nêu phần private | Chí chủ biên + Nhật Minh thực nghiệm + cả nhóm |
| T5.4 | P1 | Theo dõi PR tới review/merge và lỗi hồi quy trong cửa sổ xác định; runbook pilot, lỗi phụ thuộc, rollback; ưu tiên lưu bền nếu thử nhiều phiên | `evidence_requested→received→verified→review_decided`; chưa kết thúc ghi censored/pending | Chí + Lợi + Đạt |
| T5.5 | P2 | Đợt đa repo/sprint, tích hợp CI, SSO/lưu bền/worker cô lập để dùng chung; nộp preprint sau duyệt | Chỉ kết luận năng suất khi có đối chứng thích hợp; không cần chuyển React/cloud để hoàn thành tiểu luận | Chí + các chủ module |

### Ba mẫu nhóm có thể dùng ngay

**Mẫu câu kết luận theo RQ (chỉ dùng số đã có):**

- RQ1: “Trên PR100, liên kết cục bộ đạt precision 36,4% (80/220), recall 50,0% (80/160). Chưa đo thời gian định vị của reviewer người.”
- RQ2: “Heuristic có 0/70 lỗi được phát hiện; reviewer AI A/B/C* cùng bỏ sót 4/4 tiêu chí không đạt của pilot. Tập lỗi thực địa chỉ gồm một họ, chưa suy rộng.”
- RQ3: “KB phát hiện 308/568 lỗi API held-out, không báo sai nhãn lỗi trong tập này. CrossHair cho phản ví dụ trên 10 ca ngưỡng có hợp đồng cho sẵn; 4/16 tiêu chí Python pilot được hình thức hóa bằng harness có stub.”

**Mẫu dòng sổ nguồn số liệu:**

```csv
claim_id,kind,value,numerator,denominator,unit,source,section_or_slide,run_id,limitations
API-R,error-detection,0.5423,308,568,mutation-version,reports/s06_api_benchmark_heldout.json,slide9,S06-heldout,oracle runtime saved; correlated versions
```

**Mẫu log thực nghiệm mới** (header, không điền dữ liệu giả):

```csv
session_id,reviewer_alias,pr_id,head_sha,ticket_ref,criterion_id,mode,order,start_utc,locate_seconds,location_correct,review_seconds,verdict,decision_before_check,decision_after_check,verifier_status,exclusion_reason
```

Khóa oracle ở nơi khác với đầu vào của reviewer/công cụ. Bảng mapping bí danh và consent để nội bộ, bản nộp chỉ số tổng hợp/nguồn được phép.

## 6. Lộ trình ba tuần và phân công

Lịch tính từ lúc nhóm/đơn vị chốt kế hoạch, không tự coi doanh nghiệp đã đồng ý tham gia. Nhân sự theo vai trò hiện có trong `plan.md`.

| Tuần | Việc theo ngày và vai trò | Sản phẩm/cổng kiểm tra cuối tuần |
|---|---|---|
| **1 — Khóa câu hỏi, nguồn và thiết kế** | Ngày 1–2: Chí nhận hướng dẫn học phần, xác nhận phạm vi/retention/lịch reviewer; Lợi/Hoàng sửa bố cục, các chú thích sai. Phương/Chí hoàn thiện PV, đính chính workbook/CSV và yêu cầu event GitLab. Ngày 3–5: Phương khóa corpus/oracle, Mẫn khóa model/judge; Nhật Minh khóa KB/metrics; Đạt ghi môi trường/isolation. Lợi chuẩn bị ghi thời gian. | Hồ sơ AS-IS có nguồn/giới hạn, ba RQ và ngưỡng được chốt; hash code/config/corpus/oracle; danh sách 12 PR/ticket và phân công 48 phiên. Nếu không có người/dữ liệu, ghi rõ thiếu và điều chỉnh phạm vi với giảng viên, không tự tạo phiên. |
| **2 — Đo và khóa dữ liệu** | Ngày 6: diễn tập ngoài mẫu, xử lý lỗi thao tác trước khóa cuối. Ngày 7–10: Mẫn chạy ≥2 model/2 judge trên corpus mới; Nhật Minh chấm API; Đạt/Hoàng chạy verifier/vòng sửa. Chí điều phối 4 reviewer, Lợi ghi 48 phiên; người gán nhãn không review chính PR của mình. Lưu mọi phiên lỗi và sai lệch giao thức. | Raw log theo SHA; đủ phân công/đã bắt đầu/hoàn tất/chấm được; oracle có hai phiếu và phân xử; bản metric v2/v3 không trộn; log trước/sau checker. Mẫu không đủ vẫn báo số thực, không nhân bản phiên. |
| **3 — Phân tích, viết và nộp** | Ngày 11–12: Phương/Mẫn tính kết quả theo RQ, phân tầng người/agent, real/synthetic và lỗi; Nhật Minh kiểm chéo bảng. Ngày 13–14: Chí biên tập tiểu luận/article, Lợi/Hoàng slide và video; Đạt hoàn thiện runbook. Ngày 15: một thành viên khác chạy tái lập từ bản khóa, kiểm nguồn từng số, quyền chia sẻ và PDF cuối. | Tiểu luận + article + 20–25 slide có kết luận mỗi RQ; dữ liệu thô/manifest/hash, hướng dẫn tái lập, checklist ký kiểm. Chỉ tuyên bố lợi ích nào thực nghiệm mới đo được. |

Nếu tiếp tục **A/B/C sáu người** theo gợi ý trong phiếu cũ, phải khóa lại lịch, ngân sách và hoán vị; không trình bày 48 phiên A/B như thể đã thực hiện thiết kế đó. A/B bốn người là phương án khả thi đang có giao thức, vẫn là pilot thăm dò.

## 7. Checklist trước khi nộp

- [ ] Nhận diện đúng bản nộp: report/slides chính thức, số trang/phiên bản/hash; bản cũ được ghi rõ.
- [ ] Có hướng dẫn học phần gốc và đối chiếu bìa, lề, font, đánh số, trích dẫn; không chứng nhận dựa vào nhật ký.
- [ ] Mỗi số có nguồn, mẫu số, đơn vị, ngày/run/config; tách BB, nhóm đo, DN tự báo cáo, DN pilot, minh họa và kế hoạch.
- [ ] Không có Pass@1 CodeTrust tự đặt; số BB đúng model/hình; Hình 5 hiểu mã 4,1 vs4,2, low effort 2,4 vs1,7.
- [ ] S03 metric v2/v3 rõ, FP đúng nhãn dự đoán, gộp trùng nhất quán; tải cảnh báo báo riêng; median dùng công thức đúng.
- [ ] AS-IS có phân biệt 7 câu/1 biên bản/2 người; ngày xác nhận có lịch sử; S06=9/10, S10=4 phiếu Có; không ghi quan hệ nhân quả AI nếu chưa điều tra.
- [ ] Baseline 28/27 PR tái tính được hoặc ghi rõ doanh nghiệp cung cấp; không dùng GitHub pilot thay cho GitLab thường kỳ.
- [ ] Ba RQ đều có dữ liệu, phương pháp, kết quả, câu trả lời và giới hạn; chỉ số người chưa đo ghi NA.
- [ ] Reviewer người/agent, lớp đạt/không đạt, PR/phiên/finding được phân biệt; panel 9/12 oracle đạt khác 9/20 độ đúng chung.
- [ ] Pilot mới khóa trước, ticket/SHA truy nguyên được, consent/phạm vi chia sẻ/retention rõ; oracle riêng và có nhãn độc lập/phân xử.
- [ ] Không diễn giải 25/29 replay hoặc 50,8ms thành hiệu quả vận hành; 33 COMMENT không phải approve/merge.
- [ ] CrossHair ghi đúng raw status, hợp đồng, precondition, bounds, dependency/stub, isolation thực áp dụng; không coi no_counterexample là chứng minh.
- [ ] Mô hình giả trong browser không dùng làm chất lượng sửa LLM; phiên con chạy lại cùng thuộc tính/miền đã duyệt.
- [ ] Bộ nộp giải thích GitHub/GitLab, RAM/history, quyền truy cập và phạm vi pilot; không tuyên bố readiness vượt hiện thực.
- [ ] `make test`, `make run`/HTTP, `node --check` chạy trên bản khóa; skip/lỗi môi trường được ghi; LaTeX build và rà PDF ở máy có đủ công cụ.
- [ ] Article và Data Availability có thật; link nội bộ/private được xử lý đúng; có Threats to Validity và kết quả âm tính.
- [ ] `CONTEXT.md`, `plan.md`, `implement_notes.md`, README/SRS, báo cáo và slide thống nhất; loại các tự chấm điểm khỏi bằng chứng nghiệm thu.

Kết quả kiểm chứng trong tài liệu này đánh giá bản hiện hành; các việc trong kế hoạch và checklist chưa làm không được suy thành kết quả đã có.
