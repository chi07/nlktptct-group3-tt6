# Checklist CodeTrust

## Đã kiểm chứng

- [x] Soạn [hướng dẫn sửa giải trình RV](docs/huong_dan_sua_giai_trinh.md) và [bản nháp có trường cần xác nhận](docs/Giai_trinh_TT6_du_thao.md), bám từng câu hỏi góp ý và mã bộ chấm. Chưa coi bản nháp là bản ký/gửi hoặc xác thực nguồn.

- [x] Đọc bản `GopY_Nhom3_TT6_CodeTrust.docx` về gói 21/12 và [đối chiếu từng mục với PDF, mã và bằng chứng hiện hành](docs/feedback_crosscheck_2026-12-23.md). Xác nhận phép thử song ngữ, kiểm thử script và checksum; không coi đó là xác thực pilot RV.

- [x] Rà soát độc lập bằng mã và lệnh cục bộ ngày 23/12/2026: [kết quả, giới hạn môi trường và ưu tiên](docs/project_review_2026-12-23.md). Không đóng các mục nghiệm thu người dùng/doanh nghiệp từ phép rà soát này.

- [x] Có demo Hình 3, phân tích PR Python/TypeScript và vòng sửa tái kiểm. Xem [cách chạy](USAGE.md).
- [x] Tái lập PR100, CrossHair và API held-out. S03x được chấm lại từ kết quả lưu. Xem [REPRODUCE](REPRODUCE.md).
- [x] Rút kết luận về người dùng từ CSV chưa xác thực trên báo cáo, bài báo, slide và README. Xem [giải trình](docs/Giai_trinh_TT6.pdf).
- [x] Gộp tài liệu tổng quan và hướng dẫn rà độc lập. Giữ [bản đăng ký](docs/preregistration_2026-12-14.md) và [đính chính riêng](docs/preregistration_2026-12-14_dinh_chinh.md).

## Cần xác nhận cho bản nộp

- [ ] Theo bản góp ý gói 21/12: lưu chứng cứ người xác nhận và ngày gửi giải trình; sửa lệnh `PYTHONPATH=codetrust` còn trong tài liệu phụ và đường dẫn rút gọn ở phụ lục; ghi log test môi trường tham chiếu. Chốt tên tag/hạn nộp theo xác nhận của giảng viên. Xem [khoảng trống cụ thể](docs/feedback_crosscheck_2026-12-23.md).

- [ ] Nhận xác nhận từ BKplusSoft về hồ sơ dùng thử, C1/C2/C7/C8, nguồn CSV, log và quyền GreenNode. Ghi trạng thái thực tế tại [phiếu chốt](docs/submission_it5440.md).
- [ ] Thành viên xác nhận từng hiện vật và phiên bản trong [phân công](CONTRIBUTIONS.md). Xác nhận commit, tag và quyền truy cập bản nộp.
- [ ] Thu nhãn độc lập cho 30 tiêu đề, cặp truy vết PR100 và tiêu chí trên 32 PR. Thực hiện hợp đồng mù và cài thử độc lập. Xem [quy trình rà](Experiments/README.md#rà-soát-độc-lập).

## Nghiên cứu tiếp

- [ ] Ưu tiên mệnh đề trong diff và ngữ cảnh trước ngân sách 200; đo lại trên PR có nhiều mã không đổi. Đồng bộ ma trận truy vết với trạng thái mã và số test hiện hành.

- [ ] Thu dữ liệu người theo giao thức được duyệt, tối thiểu 2 reviewer, 12 PR thật và 24 phiên.
- [ ] Lặp S03x trên các cấu hình và kiểm tra với mô hình thứ hai khi có quyền gọi dịch vụ và hạn mức.
- [ ] Đo chi phí kiểm tra báo nhầm, thử neo theo AST và đánh giá trong các sprint. Xem [đề cương](Research/BLUEPRINT.md).

- [x] Rà file đã theo dõi, đưa hồ sơ gốc BKplusSoft và bản góp ý về bộ hồ sơ cục bộ. Giữ bảng tổng hợp và mã phục vụ chấm.
