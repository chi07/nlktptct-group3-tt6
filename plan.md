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
- [x] 23/12: Thêm từ điển miền cục bộ cho truy vết tiêu chí tiếng Việt (`glossary`, giao diện, `Code/tests/test_glossary.py`). `trace_language.py --check`: phủ 10/20 cụm cho 10/20, từ điển lệch 0/20. `make test` 191/191, `make reproduce` khớp.
- [x] 23/12: Gói pilot người rút gọn trên PR100 cho người tham gia ngoài BKplusSoft (`Experiments/pilot_pr100/`): khóa PR, lịch, oracle và mã băm bộ chấm; script ghi mọi mốc giờ; bước chấm dùng `score_human_pilot.py` đã khóa. Kiểm thử tổng hợp đạt. **Chưa có dữ liệu người tham gia.**
- [ ] Chạy pilot với 2–4 người ngoài nhóm, chạy `independent_labels.py` cho κ, rồi mới cập nhật báo cáo, bài báo, slide.
- [x] 23/12: Panel 4 agent (`agents-review/`) trên 12 PR khóa của gói pilot PR100: A và B đều 24/24 đúng dòng và kết luận, κ cặp 1,0 (hiệu ứng trần). Hợp đồng mù: 12/12 phản ví dụ trên PR lỗi, 6/6 báo nhầm trên PR `apply(log, reference)` do tham số không kiểu. Ghi là kết quả agent.
- [x] 23/12: Tập khó `Experiments/pr_hard/` (12 PR, tự kiểm nhãn bằng phép thử hành vi). Panel 4 agent vẫn 24/24 mỗi chế độ; hợp đồng mù phát hiện thật 8/12, báo nhầm 6/12 do thiếu tiền điều kiện. `pilot.py` nhận `PILOT_CORPUS` để chạy pilot người trên tập này.
- [x] 23/12: `human-review/`: bộ gửi người review gồm HTML offline ghi giờ bằng trình duyệt, chuỗi băm sự kiện, phiếu κ; `collect.py` gắn cờ (sửa tay, quá nhanh, rời trang, khoảng đều) rồi chấm bằng bộ chấm khóa. Đã thử trên trình duyệt: chuỗi băm khớp, sửa một kết luận bị phát hiện. Chưa có người tham gia.
