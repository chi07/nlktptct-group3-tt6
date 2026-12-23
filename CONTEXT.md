# Bàn giao CodeTrust

CodeTrust chuyển phương pháp VLP sang rà soát PR theo base/head SHA và vùng diff. Luồng hiện tại gồm AST, mệnh đề, truy vết, xác nhận của người rà soát và kiểm chứng. Sau khi sửa, phiên con chạy lại cùng hợp đồng. Xem [đóng góp](README.md#đóng-góp-có-bằng-chứng), [đặc tả](docs/srs.md) và [ghi chú triển khai](docs/implement_notes.md).

- [README](README.md) dẫn tới PDF báo cáo, bài báo, slide, khảo sát và hướng dẫn chạy.
- [REPRODUCE](REPRODUCE.md) và [gói thực nghiệm](Experiments/README.md) là điểm vào để kiểm tra các phép đo.
- [Giải trình](docs/Giai_trinh_TT6.pdf) ghi kết quả xác minh hồ sơ RV. CSV chỉ dùng thử bộ chấm.
- [Phiếu chốt bản nộp](docs/submission_it5440.md) ghi các mục cần xác nhận. Mẫu ký và bản nhận về nằm trong thư mục cục bộ `Industrial_Evaluation/Confirmation/BKplusSoft-local/` được Git bỏ qua.

Xem [checklist hiện hành](plan.md) để tiếp tục. Các mốc cũ có trong lịch sử Git.

**Chuẩn bị sửa giải trình RV.** Có [hướng dẫn chi tiết](docs/huong_dan_sua_giai_trinh.md) và [bản nháp để người phụ trách hoàn thiện](docs/Giai_trinh_TT6_du_thao.md). Bản nháp phân biệt kết quả lưu với lần chấm mới, giờ trong lịch với sự kiện thực tế, và giữ các trường nguồn/chữ ký/ngày gửi chưa xác nhận. Chưa thay nguồn LaTeX/PDF chính thức hoặc ghi đã gửi. Máy thiếu CSV gốc và XeLaTeX/latexmk. Bước tiếp theo: người phụ trách điền thông tin có chứng cứ, rà/ký, dựng PDF và lưu việc gửi thực tế.

**Đối chiếu góp ý gói 21/12.** [Ma trận từng mục](docs/feedback_crosscheck_2026-12-23.md) ghi phần đã sửa trong PDF và phần còn thiếu chứng cứ. Phép Việt–Anh chạy lại khớp 1/20 và 20/20; 19 test thực nghiệm đạt; 10 checksum bản khóa khớp. Không chạy lại được RV vì checkout thiếu CSV gốc và hồ sơ ký. Ưu tiên tiếp: người phụ trách xác nhận/gửi giải trình, phản hồi BKplusSoft, bảy xác nhận cá nhân, rà người/cài độc lập, sửa lệnh phụ và chốt SHA/tag. Chỉ thay đổi tài liệu, giữ các chỉnh sửa rà soát trước chưa commit.

**Rà soát 23/12/2026.** [Nhận xét và bằng chứng](docs/project_review_2026-12-23.md): 187 test, 180 đạt/7 bỏ qua; HTTP mẫu và cú pháp JS đạt. PR100 từ bundle, CrossHair và API held-out khớp; `make reproduce` dừng vì Git 2.25.1 thấp hơn yêu cầu 2.29+. Probe xác nhận giới hạn 200 mệnh đề chưa ưu tiên diff. Không gọi dịch vụ ngoài, không sửa mã ứng dụng; thay đổi chưa commit chỉ là tài liệu rà soát và bàn giao. Bước tiếp theo: đồng bộ ma trận trạng thái, ưu tiên diff và hoàn tất bằng chứng độc lập/pilot theo checklist.

**Phạm vi bản nộp.** Hồ sơ gốc và mẫu ký nằm ở đường dẫn cục bộ đã khai báo trong `.gitignore`. Git chứa bảng tổng hợp, giải trình, các bản PDF nộp và mã tái lập.
