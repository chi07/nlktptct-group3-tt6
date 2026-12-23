# Checklist CodeTrust

## Đã kiểm chứng

- [x] So sánh phân luồng B03 với baseline xem đầy đủ, phản kiểm bằng panel lưu và tính ngưỡng hòa vốn theo giả định. [Kết quả](Experiments/industrial_replay/README.md).

- [x] Đối chiếu trực tiếp hai phiếu góp ý. Thêm đối chứng chú giải đúng và lệch trên 20 tiêu chí tiếng Việt. Tái lập ngoại tuyến và kiểm thử 187/187 trên cả cây làm việc và bản sao tệp theo dõi cùng máy.

- [x] Đối chiếu góp ý cho gói 21/12, đồng bộ bốn PDF, bổ sung đối chứng truy vết PR100, cài lại và chạy bộ kiểm thử/tái lập trên bản sao nguồn cùng máy.

- [x] Bổ sung phạm vi bằng chứng doanh nghiệp theo biên bản và kiểm tra bản PDF đã biên dịch.

- [x] Có demo Hình 3, phân tích PR Python/TypeScript và vòng sửa tái kiểm. Xem [cách chạy](USAGE.md).
- [x] Tái lập PR100, CrossHair và API held-out. S03x được chấm lại từ kết quả lưu. Xem [REPRODUCE](REPRODUCE.md).
- [x] Rút kết luận về người dùng từ CSV chưa xác thực trên báo cáo, bài báo, slide và README. Xem [giải trình](docs/Giai_trinh_TT6.pdf).
- [x] Gộp tài liệu tổng quan và hướng dẫn rà độc lập. Giữ [bản đăng ký](docs/preregistration_2026-12-14.md) và [đính chính riêng](docs/preregistration_2026-12-14_dinh_chinh.md).

- [x] Đồng bộ báo cáo với phiếu ngày 23/12, tách panel AI và bộ RV, kiểm tra lại hồ sơ tái lập.

## Cần xác nhận cho bản nộp

- [x] Ghi giới hạn kiểm chứng C7, nguồn CSV RV, số tổng hợp QA và quyền GreenNode theo từng kho. Biên bản 23/12 là căn cứ cho dùng thử có hỗ trợ và C1/C2/C8. Xem [đối chiếu hai phiếu](REVIEW_RESPONSE.md#nội-dung-chốt-theo-hai-phiếu).
- [ ] Thành viên xác nhận từng hiện vật và phiên bản trong [phân công](CONTRIBUTIONS.md). Xác nhận commit, tag và quyền truy cập bản nộp.
- [ ] Thu nhãn độc lập cho 30 tiêu đề, cặp truy vết PR100 và tiêu chí trên 32 PR. Thực hiện hợp đồng mù và cài thử độc lập. Xem [quy trình rà](Experiments/README.md#rà-soát-độc-lập).

## Nghiên cứu tiếp

- [ ] Thu dữ liệu người theo giao thức được duyệt, tối thiểu 2 reviewer, 12 PR thật và 24 phiên.
- [ ] Lặp S03x trên các cấu hình và kiểm tra với mô hình thứ hai khi có quyền gọi dịch vụ và hạn mức.
- [ ] Đo chi phí kiểm tra báo nhầm, thử neo theo AST và đánh giá trong các sprint. Xem [đề cương](Research/BLUEPRINT.md).

- [x] Rà file đã theo dõi, đưa hồ sơ gốc BKplusSoft và bản góp ý về bộ hồ sơ cục bộ. Giữ bảng tổng hợp và mã phục vụ chấm.
