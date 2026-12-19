# Giải trình góp ý IT5440

Đã đối chiếu [bản đánh giá lần 2](DanhGia_Nhom3_TT6_CodeTrust_Lan2.docx), gồm bảng so sánh hai lần và câu hỏi ở phần IV. Bản gốc đọc từ lịch sử Git: đợt 1 ngày 07/12, `eddd018:docs/DanhGia_Nhom3_TT6_CodeTrust.docx`; đợt 2, `8d9f6d9:output/Feedback_Prof.docx`. Đối chiếu thêm Hướng dẫn tiểu luận, mục I.4, trang 4–5, từ `5199a12:docs/course/HuongDanTieuLuan 2026.pdf`. Các mục theo thông báo dùng [IT5440_Thong_bao_TT.pdf](IT5440_Thong_bao_TT.pdf). Trạng thái dưới đây phản ánh phạm vi hiện vật có thể kiểm lại.

| Nhận xét | Nội dung xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Đ1 · Thiếu bộ từ khóa, tìm kiếm và tài liệu ngành | Công bố truy vấn, sàng lọc và ma trận liên hệ doanh nghiệp; mở rộng lượt IEEE/ACM trong OpenAlex | [Tìm kiếm](docs/lit_search/), [bài báo §II](output/latex/paper.tex) | Có hiện vật; rà độc lập của người còn mở |
| Đ1 · RQ dự thảo, thiếu AS-IS/TO-BE | Ba RQ có đơn vị đo; đối chiếu khảo sát, quy trình sáu bước, điểm chèn B03–B05 | [Báo cáo Chương 1 và 3](output/report.pdf), [đối chiếu phiếu](docs/asis_data/confirmation_2026-12-15.md) | Có quy trình và số liệu; một số trường nguồn còn mở |
| Đ1 · Slide chưa trả lời theo RQ, quá dài phần VLP, nhãn ngôn ngữ chưa rõ | Dẫn kết quả theo RQ, kết luận từng RQ, tách AST TypeScript khỏi verifier Python | [Slide](output/slides.pdf), [USAGE](USAGE.md) | Có |
| Đ1 · Chưa nêu triết lý và đóng góp kiểm chứng | Nêu DSR, chỉ số, benchmark và đóng góp gắn với RQ | [Báo cáo Chương 1](output/report.pdf), [REPRODUCE](REPRODUCE.md) | Có |
| Đ1 · Gỡ Pass@1 mô phỏng và nhãn GPT/Opus sai | Chỉ dẫn số VLP từ Hình 4 với GPT-5.4/DeepSeek V4 Flash; CodeTrust dùng phép đo review riêng | [Phần kết quả VLP trên slide](output/slides.pdf) | Có |
| Đ1/Đ2 · Thiếu pilot người | Dữ liệu 48 phiên, 4 reviewer, 12 PR Python. RQ2 dưới ngưỡng đã khóa; báo RQ1/RQ3 theo mẫu | [CSV và bộ chấm](bkplussoft-pilot-reports/codetrust-human-review/Codetrust_RQ3/) | Tái tính được; log gốc hạn chế |
| Đ2 · Workbook dựng bằng script, lệch nguồn và ngày | Phiếu xác nhận ghi công ty cấp nội dung, nhóm lập tệp; liệt kê trường xác nhận và trường còn chờ | [Đối chiếu phiếu và C1–C8](docs/asis_data/confirmation_2026-12-15.md) | Một phần. Loại các trường chưa phân giải khỏi căn cứ kết luận hiệu quả |
| Đ2 · Quyền gửi diff qua GreenNode | Tách panel agent khỏi pilot cục bộ, ghi rõ ô cấp phép còn trống | [Phạm vi xác nhận trang 5](docs/asis_data/confirmation_2026-12-15.md) | Mở; không suy diễn quyền |
| Đ2 · Thiếu khai báo AI và người rà | Liệt kê công cụ, việc AI hỗ trợ, phép kiểm và đầu mối | [AI_USAGE](AI_USAGE.md), [CONTRIBUTIONS](CONTRIBUTIONS.md) | Có khai báo; xác nhận từng thành viên còn mở |
| Đ2 · P11/P12 hợp đồng viết sau oracle | Giới hạn kết luận vào tái kiểm một lỗi đã biết trên harness | [Bài báo RQ3](output/latex/paper.tex), [log v2](reports/bkplus_crosshair/results_v2.json) | Có giới hạn; hợp đồng mù còn mở |
| Đ2 · Rà người với oracle, truy vết và tài liệu; lặp S03x | Tạo phiếu rà, đối soát bằng chạy offline; tách lượt DeepSeek dang dở | [Rà độc lập](reports/README_independent.md), [S03x](reports/s03x/README.md) | Chờ người và hạn mức được duyệt |
| Đ2 · Tệp phụ lỗi thời, bản Anh ngắn; Docker | Chỉ mục bàn giao, tài liệu cài đặt và bản thảo mở rộng; giữ Dockerfile đang dùng | [README](README.md), [INSTALL](INSTALL.md), [bản Anh](output/paper.pdf) | Có bản bàn giao; cần người ngoài nhóm cài thử |
| Thông báo §3–4 và §5.3 · V1.0, ba ca chạy thử, live/replay và Hình 3 | Viết hướng dẫn cài, chạy, đối chiếu bảng offline; thêm đường mở Hình 3 từ giao diện | [USAGE](USAGE.md), [REPRODUCE](REPRODUCE.md), [mã fixture](codetrust/reproduction/figure3.py) | Có lệnh và tiêu chí đối chiếu |
| Thông báo §6–10 · Điều hướng, đóng góp, đề xuất tiếp | Dùng README làm chỉ mục, dùng hiện vật tại đường dẫn hiện hành; ghi hồ sơ cần chốt | [README](README.md), [Research Blueprint](Research/BLUEPRINT.md) | Bàn giao cục bộ; chốt phiên bản, quyền truy cập và gửi thông báo còn mở |

## Phần IV của phiếu lần 2 · Các câu hỏi khi bảo vệ

| Câu hỏi | Trả lời trong giới hạn bằng chứng |
|---|---|
| Ai nhận tệp, vì sao metadata gần mẫu trắng, ai phỏng vấn? | TL-01/TL-02 ghi doanh nghiệp cấp nội dung để nhóm lập tệp. Metadata phản ánh khâu lập tệp. Chưa xác minh được người nhận, kênh chuyển hay trình tự từng phút. Giữ nguyên dữ liệu phỏng vấn và đánh dấu chênh ngày C7. |
| Ai tạo kho, ai cho phép gửi diff? | Tổ chức sở hữu kho không chứng minh ai tạo kho hoặc ai cho phép. Trang 5 chưa xác nhận quyền gửi ra ngoài. Chỉ trình diễn cục bộ trên mẫu. |
| Nếu bỏ bốn lỗi cùng họ? | Không còn tiêu chí dương để ước lượng recall trong tập 32 PR. Bằng chứng còn lại về truy vết và khả năng vận hành không chứng minh phát hiện lỗi mới. Pilot người có mẫu và oracle riêng. |
| P11/P12 có bắt được khi viết mù? | Chưa biết. Hợp đồng viết sau oracle chỉ kiểm tra lại điều kiện đã biết. |
| EV-07 cần mô hình cỡ nào? | Chưa có phép đo để chốt cấu hình LLM nội bộ. Demo cục bộ chạy quy tắc và hợp đồng. Replay đọc đầu ra đã lưu. |
| Từng người chứng minh phần việc thế nào? | Mở [bảng phân công](CONTRIBUTIONS.md), chỉ tệp đầu vào, diễn giải một kết quả và trình bày một giới hạn do chính mình kiểm tra. |

BKplusSoft không cung cấp log gốc vì bảo mật theo thông tin nhóm nhận được. Các mốc QA chỉ làm bối cảnh. [Phép thử bỏ từng PR](reports/stats/pr_sensitivity.py) kiểm tra độ nhạy của kết luận từ CSV. Không có xác nhận bổ sung về tính đầy đủ của sự kiện. Xem slide 21 và mục pilot người trong báo cáo.
