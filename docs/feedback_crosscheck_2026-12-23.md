# Đối chiếu bản góp ý CodeTrust với dự án hiện tại

Ngày đối chiếu: 23/12/2026. Nguồn: `/home/hoangbui/Downloads/GopY_Nhom3_TT6_CodeTrust.docx`, đọc trực tiếp nội dung đoạn văn và bảng trong DOCX. Bản gốc được giữ ngoài repository. Cây mã tham chiếu: `684da45e5b6dabccaf23290a4f93571b5811a7b8`, cùng các tài liệu rà soát chưa commit của phiên trước.

Bản góp ý đánh giá gói ngày 21/12 gồm báo cáo 51 trang, bài báo 10 trang, slide 24 trang. Các PDF hiện tại lần lượt có **48, 9 và 24 trang**. Mọi số trang dưới đây là thứ tự trang PDF hiện tại, không phải số trang in trong chân trang. Không suy ra hoàn tất một yêu cầu chỉ từ việc đã có biểu mẫu hoặc câu giải trình.

## Nhận định chính

Các sửa đổi về **cách diễn giải kết quả** đã đáp ứng phần lớn góp ý: rút pilot RV khỏi kết luận về người, khai báo sai lệch giao thức, thay câu trả lời RQ bằng bằng chứng kỹ thuật, sửa đường dẫn chính và bổ sung phép thử Việt–Anh. Các yêu cầu về **chứng cứ nguồn và bàn giao** vẫn mở: người chịu trách nhiệm, thời điểm và kênh chuyển CSV, log thực tế, phản hồi cấp phép của công ty, xác nhận cá nhân, cài thử độc lập và phiên bản nộp.

Các lần nhắc “48 phiên” còn trong phần chính mô tả **panel agent AI**, được ghi rõ là thí nghiệm riêng; không nên xóa những đoạn này chỉ vì trùng số 48 với bộ RV.

## §2 — Bốn vấn đề về nguồn gốc pilot

| Góp ý | Đối chiếu hiện tại | Trạng thái và chứng cứ còn thiếu |
|---|---|---|
| 2.1. Ai viết mô tả “kịch bản giả định”, ngày lập và hồ sơ bàn giao? | [Giải trình](Giai_trinh_TT6.pdf), tr. 1 mục 1, thừa nhận chưa xác minh người viết/ngày lập/biên bản. | Có trả lời bằng văn bản và đã áp dụng phương án rút kết luận; **chưa có chứng cứ nguồn**. Cần người viết, người chuyển, ngày, kênh và danh mục tệp. |
| 2.2. Khoảng khóa nhãn 181 giây và giờ bắt đầu trùng lịch | Giải trình tr. 1 mục 2; [scenario_audit.json](../Experiments/scenario_audit.json) lưu 17/18 khoảng 181 giây, 48 phiên trùng giờ bắt đầu. | **Đã ghi nhận hiện tượng, chưa giải thích được cơ chế ghi giờ**. Cần log ẩn danh và người xác nhận cách ghi. |
| 2.3. Phiên đầu sáng 15/12 trong khi phiếu cùng ngày mới đề nghị bố trí | Giải trình tr. 1 mục 3 ghi lịch 09:03:02 và chưa có đầu mối xác nhận trình tự. | **Chưa xác minh**. Ngày ký không đủ chứng minh thời điểm bố trí thực tế. |
| 2.4. Cách chọn 12 PR cùng họ số dư và ticket PDF/CSV khác nhau | Giải trình tr. 1 mục 4 nêu AC-LIMIT, khác mã ticket, thiếu bảng ánh xạ và người chọn. | **Chưa xác minh nguồn PR thường kỳ**. Cần quyết định chọn mẫu, ticket gốc và ánh xạ mã. |

Phương án dự phòng tại §2 đã được thực hiện trong nội dung: bộ RV nằm ở Phụ lục B.1, báo cáo tr. 42, dưới tên “Dữ liệu kịch bản dùng để thử bộ chấm”; tóm tắt và kết luận không còn dùng RV để ước lượng tác động lên người. Tuy nhiên, bản giải trình còn trống người xác nhận và ngày ký; [phiếu chốt](submission_it5440.md), mục theo dõi hồ sơ, vẫn ghi chờ ký/chưa ghi nhận gửi. **Có PDF giải trình không chứng minh đã gửi thầy.**

## §3 — Năm việc trước hạn nộp

| TT trong góp ý | Bằng chứng hiện tại | Kết luận |
|---|---|---|
| 1. Chấm bằng bộ đăng ký, đổi pending → abstain, khai báo sai lệch | Báo cáo tr. 42 và giải trình tr. 1–2 nêu cả `tinh_ket_qua.py` và `score_human_pilot.py`, 11 verdict đổi trong bộ nhớ, 5 tiêu chí: 2 đổi đúng, 0 đổi sai, 3 giữ nguyên; dưới mức 10. `replay_scenario.py` gọi trực tiếp bộ chấm đăng ký. | **Đã đính chính số liệu và cách trình bày.** Lý do/người duyệt đổi script và lịch vẫn chưa rõ. Không chạy lại được RV tại checkout này do thiếu CSV gốc; chỉ kiểm được mã, kết quả lưu và kiểm thử. |
| 2. Sửa `PYTHONPATH=codetrust` trong REPRODUCE và Phụ lục B; chạy trên bản tải mới | [REPRODUCE](../REPRODUCE.md) §3 và báo cáo tr. 42 đã dùng `PYTHONPATH=Code`. Tài liệu phụ vẫn còn lệnh cũ, xem danh sách bên dưới. | **Một phần.** Chưa có nhật ký cài trên máy sạch của người ngoài nhóm; phép `make reproduce` trên máy hiện tại dừng vì Git 2.25.1 thấp hơn yêu cầu 2.29+. |
| 3. Gửi một trang cho BKplusSoft về công cụ, công bố, việc gửi diff; ghi ngày gửi | [Đối chiếu xác nhận](../Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) ghi đúng phạm vi còn trống. Báo cáo tr. 23–24 và slide 11 thừa nhận quyền GreenNode chưa được xác nhận. Phiếu chốt ghi “Chưa gửi”. | **Chưa có bằng chứng hoàn tất liên hệ/cấp phép.** Không có gói hồ sơ ký trong checkout hiện tại. Việc công ty sở hữu kho hoặc đồng ý phối hợp không thay cho phép công bố hay gửi mã ra ngoài. |
| 4. Từng thành viên tự xác nhận và bổ sung đầu mối | [CONTRIBUTIONS](../CONTRIBUTIONS.md) đã bổ sung tệp cần rà: CSV/paper, GitLab/tổng quan, PR100/oracle, Dockerfile, slide. Cả bảy ô kết quả và ngày đều là “Chờ”; tài liệu cũng ghi phân công chưa xác nhận tác giả. | **Một phần.** Đã có đầu mối đề xuất; chưa có bảy xác nhận cá nhân gắn phiên bản, commit/tệp và ngày. Phiếu một chữ ký cũ chưa giải quyết yêu cầu này. |
| 5. Chốt commit, dựng PDF, gắn tag theo tên xác nhận | HEAD hiện có, nhưng [phiếu chốt](submission_it5440.md) vẫn yêu cầu điền SHA/tag. `git tag --list` không có tag cục bộ. | **Chưa có bằng chứng chốt bản nộp.** Không kiểm tra remote, không kết luận GitHub không có tag. Tên tag và quyền truy cập giảng viên vẫn cần ghi nhận. |

Các lệnh cũ còn trong tài liệu đang dùng: `Experiments/pr100/README.md:15–16`, `Experiments/acceptance/README.md:45`, `docs/assessment_evidence.md:46–47`. Còn có docstring cũ trong `Code/benchmark/pr_run.py`, `Experiments/rq3_repair/run_repair_recheck.py` và `Experiments/acceptance/check_clamp.py`. Lần nhắc lệnh cũ trong tài liệu rà soát chỉ là dẫn lỗi, không phải hướng dẫn chạy.

## §4 — Câu chữ và hiện vật

| Mục góp ý | Vị trí mới và nội dung đã đối chiếu | Trạng thái |
|---|---|---|
| Tóm tắt báo cáo/bài báo: bỏ giảm thời gian 30,1% từ pilot | Báo cáo tr. 3, kết luận tr. 39; bài báo tr. 1; README và slide 11 ghi tác động lên người chưa đo. Không thấy chuỗi tỷ lệ 30,1% trong ba PDF hiện tại. | **Đã xử lý.** |
| Bỏ kết luận đạt ngưỡng RQ3 | Báo cáo tr. 42 chỉ nêu 5 tiêu chí dưới mức 10. Slide 10 trình bày ngưỡng là mục tiêu với người “chưa đo”. Giải trình tr. 1 ghi rút nhận định cũ. | **Đã xử lý cách kết luận.** |
| RQ1 dùng PR100 | Báo cáo tr. 37: P/R 36,4%/50,0%; dung sai một dòng 81,4%/87,5% khi tái dùng liên kết. Bổ sung ghép một-một 54,5%/75,0%. | **Đã xử lý**, có phân biệt cách chấm để tránh phóng đại. |
| RQ2 và RQ3 dùng các bộ còn lại | Báo cáo tr. 37: heuristic 0/70, S03x 63 ca; CrossHair 10 phản ví dụ/10 đối chứng, API held-out và tái kiểm sau sửa. Hợp đồng doanh nghiệp viết sau oracle được ghi giới hạn. | **Đã xử lý.** |
| Đường dẫn `docs/lit_search/` trong tổng quan và phụ lục | Báo cáo tr. 12 và tr. 45 dùng `Reference/Literature_Review/`; không còn đường dẫn cũ trong các PDF đã kiểm. | **Đã sửa đúng điểm được nêu.** Các đường dẫn phụ lục khác vẫn cần rà, xem bên dưới. |
| Thống nhất 160/181/185 thành số test bản cuối | Các vị trí chính dùng 187; Phụ lục B tr. 42 ghi 187/187 với Python 3.12 và CrossHair 0.0.113. | **Đã thống nhất câu chữ chính; chưa xác nhận lại 187/187 trên môi trường tham chiếu.** Lượt trước trong phiên này trên Python 3.10.18 là 187 ca, 180 đạt, 7 bỏ qua. Không thay số lịch sử chỉ vì khác môi trường; cần lưu log gắn phiên bản cuối. |
| Slide 10: bỏ số 175 đạt/6 bỏ qua cũ | Slide 10 hiện ghi 187/187. | **Đã sửa câu chữ**, giới hạn kiểm chứng như dòng trên. |
| Slide 23: sáu phép thử Hình 3 | Slide 23 hiện ghi sáu; bộ Hình 3 đã chạy 6/6 ở lượt rà soát trước. | **Đã xử lý.** |
| Bài báo: dùng “version 0.0.113” | Bài báo tr. 9 và BibTeX CrossHair dùng “version 0.0.113”. Số thứ tự tài liệu đã thay đổi. | **Đã xử lý.** |
| Tài liệu Al Mariz/Haider, DOI 10.69013/nw0187qm | Không còn tác giả/DOI này trong BibTeX dùng chung và ba PDF hiện tại. | **Đã chọn phương án bỏ trích dẫn.** Không đánh giá DOI có tồn tại hay không; không tra nguồn ngoài trong phiên đối chiếu. |
| Bổ sung hạn chế tiêu chí tiếng Việt | Báo cáo tr. 38, bài báo tr. 8, slide 21 có phép thử 20 cặp và giới hạn tên thuộc tính khớp tiếng Anh. | **Đã xử lý và chạy lại khớp**, xem phần kiểm chứng. |

Vẫn có ba đường dẫn rút gọn ở bảng bằng chứng, báo cáo tr. 45, không mở được nếu coi gốc repo là điểm bắt đầu: `bkplussoft_codetrust_pilot_report.md`, `operation-evidence/followup-replay.json`, `oracle-scores.json`. Tệp thật nằm lần lượt ở `Industrial_Evaluation/bkplussoft_codetrust_pilot_report.md`, `Industrial_Evaluation/operation-evidence/followup-replay.json`, `Industrial_Evaluation/codetrust-ai-comparison/oracle-scores.json`. Vì vậy chưa thể đánh dấu mục tự kiểm “các đường dẫn trong phụ lục mở được” là hoàn tất.

## §5 — Trước buổi bảo vệ

| Góp ý | Hiện trạng | Trạng thái |
|---|---|---|
| Người mới sàng lọc 30 tiêu đề, gán lại 20–30 liên kết, báo κ | Có `independent_labels.py`, hướng dẫn mù và công thức κ. Phiếu `human_screening_blank.csv` có 30 dòng, **0 dòng đủ người/nhãn/lý do/ngày**. Chưa tìm thấy cặp phiếu người hoàn tất cho PR100 trong checkout. Các κ agent–agent hoặc agent–oracle sẵn có không thay cho yêu cầu này. | **Chưa đủ bằng chứng thực hiện.** |
| Người ngoài nhóm cài máy sạch, lưu lỗi và thời gian | Có INSTALL, Dockerfile và kiểm tra kỹ thuật trước đây. Không thấy nhật ký của người cài độc lập. | **Chưa đủ bằng chứng.** |
| Khoảng 20 cặp tiêu chí Việt–Anh | Có `Experiments/trace_language.py`; chạy lại được Việt 1/20, Anh 20/20 ở đúng dòng hạng đầu. Cả hai có liên kết cho 20/20. Tập là các getter cùng khuôn, tên thuộc tính trùng từ tiếng Anh. | **Đã thực hiện phép thử tổng hợp**, chưa đo trên ticket thật. Không diễn giải thành tỷ lệ tổng quát cho tiếng Việt. |
| Làm rõ C1/C2/C8, C7 và dữ liệu tổng hợp/cá nhân | Tài liệu đối chiếu phiếu và slide 11 ghi C1/C2/C8 chưa chốt số, C7 lệch ngày. Phần hiện trạng BKplusSoft trong báo cáo tiếp tục ghi phạm vi nguồn. Hồ sơ gốc không có trong checkout này. | **Đã khai báo giới hạn, chưa giải quyết nguồn.** Cần phản hồi theo từng trường và phạm vi quyền đối với phiếu cá nhân. |

## §6 và §7 — Nghiên cứu tiếp và tự kiểm

Pilot thật tối thiểu 2 reviewer/12 PR và S03x tối thiểu ba lượt mỗi cấu hình, mô hình thứ hai đã có trong kế hoạch và [giải trình hiện hành](../REVIEW_RESPONSE.md). Chưa có bằng chứng hoàn thành; các lượt DeepSeek còn dang dở. Quyền công bố khoa học bằng văn bản còn mở.

| Tự kiểm theo bản góp ý | Kết quả đối chiếu |
|---|---|
| Giải trình đã gửi, có người viết/ngày | PDF có ngày soạn 23/12, nhưng ô xác nhận trống, chưa có biên nhận gửi. |
| Tìm “48 phiên”, “30,1%”, “đạt ngưỡng” | Đã bỏ tỷ lệ pilot và kết luận đạt ngưỡng. Các đoạn panel AI được phân biệt rõ; phần RV dùng thử bộ chấm. |
| Có “Sai lệch giao thức” | Có trong báo cáo tr. 42 và giải trình. |
| Mọi lệnh REPRODUCE chạy từ bản tải mới | Đã sửa tiền tố ở tài liệu chính, chưa có nghiệm thu máy sạch; tổng tái lập gặp giới hạn Git của môi trường hiện tại. |
| Các đường dẫn phụ lục mở được | Chưa hoàn tất; có đường dẫn rút gọn và hồ sơ hạn chế truy cập không đi kèm checkout. |
| Học hàm và tên tag được thầy xác nhận | Báo cáo/slide dùng GVCC.PGS.TS., bài báo dùng Assoc. Prof.; chưa có chứng cứ xác nhận tên tag. Góp ý ghi hạn 23h00 ngày **24/12/2026**, còn thông báo cũ và tag dự kiến ghi 23/12; phiếu chốt đang ghi nhận chênh lệch. |

## Lệnh và bằng chứng kiểm tra trong phiên này

- Đọc trực tiếp PDF bằng `pdftotext -layout`, đối chiếu cả nguồn LaTeX. Không dựng lại PDF trong lượt đối chiếu.
- `PYTHONPATH=Code .venv/bin/python Experiments/trace_language.py`: `vi top1 1 no link 0 total 20`; `en top1 20 no link 0 total 20`.
- `python3 -m unittest discover -s Experiments -p 'test_*.py'`: **19/19 đạt**. Đây là kiểm thử script, không phải 19 phiên người.
- `sha256sum -c docs/preregistration_2026-12-14.sha256`: **10/10 tệp khớp**, gồm bộ chấm và tài liệu đã khóa. Checksum không chứng minh CSV có nguồn thực.
- `python3 Experiments/replay_scenario.py --check`: dừng mã 2 vì thiếu CSV RV. Thư mục CSV, `Confirmation/BKplusSoft-local/` và hai scan xác nhận không hiện diện ở máy này. Điều này không chứng minh công ty/nhóm không có hồ sơ ở nơi khác.
- Kế thừa các kết quả đã chạy ở [rà soát trước](project_review_2026-12-23.md): HTTP mẫu và JS đạt; 180 đạt/7 bỏ qua trên 187 ca; PR100 từ bundle, CrossHair và API held-out khớp; `make reproduce` dừng vì phiên bản Git. Không chạy lặp toàn bộ khi mã không đổi.

## Thứ tự đóng các khoảng trống

1. Người phụ trách ký và gửi giải trình; lưu ngày, người nhận, danh mục tệp và bằng chứng gửi. Thu hồ sơ nguồn theo bốn dòng §2; duy trì việc loại RV khỏi kết luận khi chưa xác thực được.
2. Hoàn tất phản hồi BKplusSoft theo ba câu hỏi và C1/C2/C7/C8, ghi rõ quyền công bố và quyền đối với lần gửi diff trước đây.
3. Từng thành viên tự xác nhận hiện vật và phiên bản; hoàn tất phiếu người độc lập, κ và cài thử độc lập.
4. Sửa các lệnh/đường dẫn còn sót, ghi log test theo môi trường tham chiếu; dựng PDF từ phiên bản chốt, ghi SHA/tag theo tên đã xác nhận.

Phiên này chỉ đối chiếu và cập nhật hồ sơ theo dõi; không gửi thư, không gọi mô hình/dịch vụ ngoài, không tạo xác nhận thay thành viên hoặc doanh nghiệp.
