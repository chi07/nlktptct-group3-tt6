# Bàn giao CodeTrust

CodeTrust chuyển phương pháp VLP sang rà soát PR theo base/head SHA và vùng diff. Luồng hiện tại gồm AST, mệnh đề, truy vết, xác nhận của người rà soát và kiểm chứng. Sau khi sửa, phiên con chạy lại cùng hợp đồng. Xem [đóng góp](README.md#đóng-góp-có-bằng-chứng), [đặc tả](docs/srs.md) và [ghi chú triển khai](docs/implement_notes.md).

- [README](README.md) dẫn tới PDF báo cáo, bài báo, slide, khảo sát và hướng dẫn chạy.
- [REPRODUCE](REPRODUCE.md) và [gói thực nghiệm](Experiments/README.md) là điểm vào để kiểm tra các phép đo.
- [Giải trình](docs/Giai_trinh_TT6.pdf) ghi kết quả xác minh hồ sơ RV. CSV chỉ dùng thử bộ chấm.
- [Phiếu chốt bản nộp](docs/submission_it5440.md) ghi các mục cần xác nhận. Mẫu ký và bản nhận về nằm trong thư mục cục bộ `Industrial_Evaluation/Confirmation/BKplusSoft-local/` được Git bỏ qua.

Xem [checklist hiện hành](plan.md) để tiếp tục. Các mốc cũ có trong lịch sử Git.

**Phạm vi bản nộp.** Hồ sơ gốc và mẫu ký nằm ở đường dẫn cục bộ đã khai báo trong `.gitignore`. Git chứa bảng tổng hợp, giải trình, các bản PDF nộp và mã tái lập.
