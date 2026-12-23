# Khai báo sử dụng AI

| Công cụ | Phạm vi hỗ trợ | Kiểm tra hiện có | Đầu mối theo phân công |
|---|---|---|---|
| Codex | Sinh 32 PR mẫu, hỗ trợ mã và tài liệu bàn giao | Snapshot và nhật ký theo SHA, bộ test và replay | Phạm Văn Chí |
| Devin, Claude | Sàng lọc và tổng hợp tài liệu | Nhật ký truy vấn và lý do giữ/loại lưu trong [lit_search](Reference/Literature_Review/). Phiếu sàng lọc người còn chờ hoàn thành | Trần Duy Mẫn, Nguyễn Minh Phương |
| GLM 5.3 và các agent review | Rà PR mẫu, đối chứng cấu hình, panel mô phỏng, đề xuất sửa | Chấm lại từ đầu ra lưu; phiên agent tách riêng phiên người. Quyền gửi diff kho thử nghiệm ra ngoài còn chưa rõ | Trần Duy Mẫn, Bùi Tú Hoàng |
| Agent gán nhãn | Oracle tham chiếu cho kho thử nghiệm | Đọc nhãn, ghi bất đồng và phân xử. Hợp đồng P11/P12 được viết sau khi biết oracle | Nguyễn Minh Phương, Lê Tuấn Đạt |
| Codex trong đợt hoàn thiện theo thông báo IT5440 | Đối chiếu hai phiếu, soạn tài liệu bàn giao, chỉnh replay, CLI Hình 3, phân tích bỏ từng PR và đề cương bảo vệ | Chạy lệnh đối soát và kiểm bản build. Thành viên phụ trách đọc lại và xác nhận phần mình | Theo [bảng đóng góp](CONTRIBUTIONS.md) |

Phiếu nội bộ hiện có ghi xác nhận tổng hợp, chưa đủ để chứng minh từng thành viên đã đọc từng phiên bản. Khi rà lần cuối, ghi họ tên, phiên bản/commit, tệp đã mở, phép kiểm và kết quả thực tế.

Ngày 23/12, Codex hỗ trợ sửa tài liệu, soạn phiếu, kiểm tra CSV và viết phép thử song ngữ tổng hợp. Các cặp dịch do AI soạn, tên thuộc tính tiếng Anh trùng từ khóa. Kết quả chỉ mô tả phép thử. Phiếu chờ người có thẩm quyền xác nhận.

Ngày 23/12, Codex hỗ trợ đối chiếu lịch RV, bổ sung kiểm thử tổng hợp, sửa câu chữ và biên dịch tài liệu. Nhóm cần rà lại phụ lục giải trình với lịch và hồ sơ gốc trước khi ký.
