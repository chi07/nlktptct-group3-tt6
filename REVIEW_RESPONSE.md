# Giải trình góp ý IT5440

**Đối chiếu bản góp ý về gói 21/12:** đã đọc trực tiếp `GopY_Nhom3_TT6_CodeTrust.docx` trong Downloads và lập [bảng đối chiếu từng mục](docs/feedback_crosscheck_2026-12-23.md). Các PDF hiện tại đã rút kết luận từ pilot RV, khai báo sai lệch giao thức và có phép thử 20 cặp Việt–Anh. Chứng cứ gửi giải trình, phản hồi cấp phép, xác nhận cá nhân, nhãn người độc lập, cài máy sạch và SHA/tag bản nộp vẫn chưa đủ. Không đồng nhất “đã có biểu mẫu” với “đã nghiệm thu”.

Đã đối chiếu bản đánh giá lần 2 lưu nội bộ, gồm bảng so sánh hai lần và câu hỏi ở phần IV. Bản gốc đọc từ lịch sử Git: đợt 1 ngày 07/12, `eddd018:docs/DanhGia_Nhom3_TT6_CodeTrust.docx`; đợt 2, `8d9f6d9:output/Feedback_Prof.docx`. Đối chiếu thêm Hướng dẫn tiểu luận, mục I.4, trang 4–5, từ `5199a12:docs/course/HuongDanTieuLuan 2026.pdf`. Các mục theo thông báo dùng [IT5440_Thong_bao_TT.pdf](IT5440_Thong_bao_TT.pdf). Trạng thái dưới đây phản ánh phạm vi hiện vật có thể kiểm lại.

| Nhận xét | Nội dung xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Đ1 · Thiếu bộ từ khóa, tìm kiếm và tài liệu ngành | Công bố truy vấn, sàng lọc và ma trận liên hệ doanh nghiệp; mở rộng lượt IEEE/ACM trong OpenAlex | [Tìm kiếm](Reference/Literature_Review/), [bài báo §II](Paper/LaTeX/paper.tex) | Có hiện vật; rà độc lập của người còn mở |
| Đ1 · RQ dự thảo, thiếu AS-IS/TO-BE | Ba RQ có đơn vị đo; đối chiếu khảo sát, quy trình sáu bước, điểm chèn B03–B05 | [Báo cáo Chương 1 và 3](Report/Bao_cao_tieu_luan.pdf), [đối chiếu phiếu](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Có quy trình và số liệu; một số trường nguồn còn mở |
| Đ1 · Slide chưa trả lời theo RQ, quá dài phần VLP, nhãn ngôn ngữ chưa rõ | Dẫn kết quả theo RQ, kết luận từng RQ, tách AST TypeScript khỏi verifier Python | [Slide](Presentation/Final/Slides.pdf), [USAGE](USAGE.md) | Có |
| Đ1 · Chưa nêu triết lý và đóng góp kiểm chứng | Nêu DSR, chỉ số, benchmark và đóng góp gắn với RQ | [Báo cáo Chương 1](Report/Bao_cao_tieu_luan.pdf), [REPRODUCE](REPRODUCE.md) | Có |
| Đ1 · Gỡ Pass@1 mô phỏng và nhãn GPT/Opus sai | Chỉ dẫn số VLP từ Hình 4 với GPT-5.4/DeepSeek V4 Flash; CodeTrust dùng phép đo review riêng | [Phần kết quả VLP trên slide](Presentation/Final/Slides.pdf) | Có |
| Đ1/Đ2 · Thiếu pilot người | CSV chưa xác thực chỉ dùng làm kịch bản thử bộ chấm. Chưa đo tác động với người. | [Giải trình](docs/Giai_trinh_TT6.pdf) | Đã rút kết luận về người. Chờ chứng cứ nguồn và bàn giao |
| Lịch và bộ chấm RV | Lịch cân bằng nhưng khác ít nhất 40/48 phiên so với lịch sinh. Sau ánh xạ 11 verdict, còn 5 tiêu chí RQ3 đủ dữ liệu. | [Phép kiểm](Experiments/replay_scenario.py), [kết quả](Experiments/scenario_audit.json) | Đã đối chiếu. Chưa có hồ sơ duyệt sai lệch |
| Đ2 · Workbook dựng bằng script, lệch nguồn và ngày | Phiếu xác nhận ghi công ty cấp nội dung, nhóm lập tệp; liệt kê trường xác nhận và trường còn chờ | [Đối chiếu phiếu và C1–C8](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Một phần. Loại các trường chưa phân giải khỏi căn cứ kết luận hiệu quả |
| Đ2 · Quyền gửi diff qua GreenNode | Tách panel agent khỏi pilot cục bộ, ghi rõ ô cấp phép còn trống | [Phạm vi xác nhận trang 5](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md) | Mở; không suy diễn quyền |
| Đ2 · Thiếu khai báo AI và người rà | Liệt kê công cụ, việc AI hỗ trợ, phép kiểm và đầu mối | [AI_USAGE](AI_USAGE.md), [CONTRIBUTIONS](CONTRIBUTIONS.md) | Có khai báo; xác nhận từng thành viên còn mở |
| Đ2 · P11/P12 hợp đồng viết sau oracle | Giới hạn kết luận vào tái kiểm một lỗi đã biết trên harness | [Bài báo RQ3](Paper/LaTeX/paper.tex), [log v2](Experiments/bkplus_crosshair/results_v2.json) | Có giới hạn; hợp đồng mù còn mở |
| Đ2 · Rà người với oracle, truy vết và tài liệu; lặp S03x | Tạo phiếu rà, đối soát bằng chạy offline; tách lượt DeepSeek dang dở | [Rà độc lập](Experiments/README.md#rà-soát-độc-lập), [S03x](Experiments/s03x/README.md) | Chờ người và hạn mức được duyệt |
| Đ2 · Tệp phụ lỗi thời, bản Anh ngắn; Docker | Chỉ mục bàn giao, tài liệu cài đặt và bản thảo mở rộng; giữ Dockerfile đang dùng | [README](README.md), [INSTALL](INSTALL.md), [bản Anh](Paper/Manuscript.pdf) | Có bản bàn giao; cần người ngoài nhóm cài thử |
| Thông báo §3–4 và §5.3 · V1.0, ba ca chạy thử, live/replay và Hình 3 | Viết hướng dẫn cài, chạy, đối chiếu bảng offline; thêm đường mở Hình 3 từ giao diện | [USAGE](USAGE.md), [REPRODUCE](REPRODUCE.md), [mã fixture](Code/reproduction/figure3.py) | Có lệnh và tiêu chí đối chiếu |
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

Hai mốc QA chỉ mô tả hiện trạng. Nhóm cần log ẩn danh và bằng chứng bàn giao để xác minh nguồn.

## Hạng mục cần chốt từ Phần III của phiếu lần 2

| Ưu tiên | Hạng mục cần chốt | Bằng chứng đủ để đóng |
|---|---|---|
| P0 | Nguồn gốc AS-IS và phạm vi pilot | Xác nhận được người nhận, kênh chuyển, trường còn chênh và quyền dùng từng minh chứng. Phiếu 15/12 xác nhận từng phần. Log gốc pilot chưa đối chiếu độc lập. Các mốc QA 4,2 giờ và 18,5 giờ chỉ làm bối cảnh. |
| P0 | Kiểm tra giao thức A/B | Chỉ 5 tiêu chí đủ điều kiện, dưới mức 10. Rút kết luận về người. | [Chấm lại](Experiments/replay_scenario.py) |
| P1 | Rà độc lập truy vết và oracle | Một người ngoài nhóm biên soạn tập dữ liệu gán lại 20–30 liên kết PR100 và một bộ nhãn độc lập cho 32 PR. Lưu dữ liệu gán nhãn và báo κ người–người. |
| P1 | Sàng lọc tài liệu | Một thành viên điền 30 tiêu đề trong [phiếu rà người](Reference/Literature_Review/human_screening_blank.csv), kèm quyết định và lý do. |
| P1 | CrossHair với hợp đồng mù | Người viết hợp đồng nhận tiêu chí, mã và phạm vi hỗ trợ. Oracle được giữ riêng cho đến khi khóa hợp đồng và kết quả. |
| P1 | S03x và DeepSeek | Khi có quyền gọi API và hạn mức, chạy ít nhất ba lượt cho từng cấu hình, lưu metadata, báo dao động và hoàn tất các lượt DeepSeek còn thiếu. |
| P2 | Cài đặt độc lập, Docker và mở rộng KB | Có hướng dẫn, Dockerfile và bản thảo tiếng Anh 10 trang. Bằng chứng còn thiếu gồm nhật ký cài đặt của người ngoài nhóm và phép đo KB ngoài thư viện chuẩn. |
