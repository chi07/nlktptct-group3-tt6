# Phiếu chốt bản nộp IT5440

| Trường trong thông báo §9 | Nội dung |
|---|---|
| Mã nhóm và đề tài | Nhóm 03 · TT6 CodeTrust |
| Tên đề tài | CodeTrust: Rà soát mã do AI tạo trên pull request dựa trên Verifiable Literate Programming |
| Tên bài báo | CodeTrust: Reviewing AI-Generated Code in Pull Requests with Verifiable Literate Programming |
| Công cụ, trưởng nhóm | CodeTrust V1.0 · Phạm Văn Chí |
| Repository | https://github.com/chi07/nlktptct-group3-tt6 |
| Bài báo, nguồn, báo cáo, slide | [PDF bài báo](../Paper/Manuscript.pdf), [LaTeX](../Paper/LaTeX/), [báo cáo](../Report/Bao_cao_tieu_luan.pdf), [slide](../Presentation/Final/Slides.pdf) |
| Mã và hướng dẫn | [Mã nguồn](../Code/), [cài đặt](../INSTALL.md), [chạy thử](../USAGE.md), [tái lập](../REPRODUCE.md) |
| Triển khai doanh nghiệp | [Hồ sơ pilot](../Industrial_Evaluation/), [đối chiếu phiếu](../Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md). Phần được cấp quyền gửi riêng khi cần. |
| Hướng tiếp theo và thành viên | [Blueprint](../Research/BLUEPRINT.md). Trưởng nhóm thu xác nhận đăng ký. |
| Git tag và commit SHA | Điền từ phiên bản đã chốt. Lần 3: `IT5440-R3-20261220`, 23h00 20/12/2026. Cuối: `IT5440-FINAL-20261223`, 23h00 23/12/2026. |
| Giải trình | [Bảng theo hai đợt và thông báo](../REVIEW_RESPONSE.md). |

Bảy thư mục theo §6 chứa các hiện vật chính thức và được nối từ README gốc. Từ gốc repository, chạy `make pdf` để biên dịch ba tài liệu từ vị trí mới. [Slide tiến độ](../Presentation/README.md) được khôi phục từ commit `eddd018`. Hồ sơ báo cáo hiện có PDF và nguồn LaTeX. Bản DOCX đồng bộ còn thiếu.

Trước khi phát hành, kiểm tra bản PDF và nguồn khớp, chạy các lệnh ở REPRODUCE, soát quyền truy cập giảng viên và kiểm tra phạm vi tài liệu được chia sẻ. Giữ tài liệu doanh nghiệp có dữ liệu cá nhân hoặc quyền hạn chế trong hồ sơ gửi riêng. Do yêu cầu bảo mật, doanh nghiệp chỉ bàn giao biên bản. Ghi rõ giới hạn kiểm chứng các số tổng hợp QA và giữ phạm vi nộp theo biên bản. Ghi rõ phạm vi GreenNode, rà độc lập của thành viên và phần chạy live còn mở. Công bố khoa học cần giảng viên thống nhất theo thông báo §2.


## Kiểm tra trước khi gắn tag

- Góp ý cho gói 21/12 ghi mốc 23h ngày 24/12, còn Thông báo trong kho ghi 23h ngày 23/12. Bảng trên giữ tên tag dự kiến của Thông báo. Nhóm trưởng điền mốc và tên tag theo chỉ dẫn học phần đã được xác nhận, cùng SHA sau khi chốt bản nộp.
- Đối chiếu commit lần 3 với bản nhóm đã giao. Giữ tag đã tồn tại nguyên vị trí. Lịch sử cục bộ có commit `fd176fd` trước hạn lần 3; riêng thời gian commit chưa đủ để xác nhận đây là bản đã nộp.
- Nhóm trưởng chốt các thay đổi cuối trên nhánh chính sau khi kiểm tra quyền và phạm vi chia sẻ. Kiểm tra hai mốc bằng `git rev-parse <tag>^{commit}`. Điền SHA của từng bản vào thông báo sau khi GitHub hiển thị đúng commit.
- Phạm vi xác nhận BKplusSoft xem ở [đối chiếu phiếu](../Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md). Báo cáo đã cập nhật phiếu ký 23/12, gồm trình diễn có hỗ trợ và đối chiếu C1/C2/C8. Phiếu ký ghi nhận phiên làm việc thực. Quan hệ giữa các phiên trong phiếu và từng dòng CSV chưa xác định trong phạm vi hồ sơ được phép sử dụng. CSV hiện chỉ dùng để thử bộ chấm. Chưa đủ bằng chứng đo tác động với người.

## Đối chiếu thang điểm §10

| Nội dung và điểm tối đa | Hiện vật để giảng viên kiểm tra | Bằng chứng còn thiếu |
|---|---|---|
| Tổng quan, khoảng trống, tính mới · 0,5 | [Nhật ký truy vấn và sàng lọc](../Reference/Literature_Review/), [bài báo §II](../Paper/Manuscript.pdf) | Phiếu sàng lọc 30 tiêu đề do người điền |
| Bài toán, RQ và nhu cầu · 1,0 | [Báo cáo Chương 1 và 3](../Report/Bao_cao_tieu_luan.pdf), [AS-IS/TO-BE](../Industrial_Evaluation/README.md) | Nguồn gốc và các trường AS-IS còn chênh |
| Lý thuyết, thuật toán, kiến thức IT5440 · 1,5 | [Ma trận truy vết](traceability.md), [fixture Hình 3](../Code/reproduction/figure3.py), [SRS](srs.md) | Phần mở rộng ngoài Python và API thư viện chuẩn |
| Thiết kế, phân tích, kiểm chứng · 1,5 | [Giao thức, dữ liệu và script](../Experiments/README.md) | Nhãn độc lập, hợp đồng mù và độ biến thiên S03x |
| Công cụ và tái lập · 2,0 | [Cài đặt](../INSTALL.md), [ba ca và dữ liệu mới](../USAGE.md), [tái lập bảng](../REPRODUCE.md), [kiểm thử](../Code/tests/) | Có nhật ký cài lại trên bản sao cùng máy; thử trên máy riêng của người ngoài nhóm còn mở |
| Triển khai, hiệu quả, xác nhận · 1,0 | [Pilot và phạm vi xác nhận](../Industrial_Evaluation/README.md) | Phạm vi quyền còn bỏ trống và số đo tích hợp vào quy trình vận hành |
| Bài báo · 1,0 | [Bản PDF tiếng Anh và nguồn](../Paper/README.md) | Giảng viên duyệt nội dung và phạm vi công bố |
| Toàn vẹn, truy xuất bằng chứng · 0,5 | [Bảng giải trình](../REVIEW_RESPONSE.md), [kiểm toán phép tính](../Experiments/verify_submission_evidence.py), [khai báo AI](../AI_USAGE.md) | Chốt SHA, tag và quyền truy cập của bản nộp |
| Năng lực bảo vệ và giải trình · 1,0 | [Phân công](../CONTRIBUTIONS.md), [câu hỏi bảo vệ](../REVIEW_RESPONSE.md#phần-iv-của-phiếu-lần-2--các-câu-hỏi-khi-bảo-vệ), [slide](../Presentation/README.md) | Từng thành viên diễn giải và xác nhận hiện vật phụ trách |

## Theo dõi hồ sơ bổ sung

| Hồ sơ | Ngày gửi thực tế | Người nhận và phản hồi |
|---|---|---|
| [Giải trình cho thầy](Giai_trinh_TT6.pdf) | Chờ nhóm ký | Chưa ghi nhận |
| Nhận xét và quyền | Biên bản 23/12 đã được cung cấp | Có phản hồi dùng thử và phạm vi theo biên bản |
| Đối chiếu nguồn RV | Biên bản 23/12 đã được cung cấp | Kết luận định lượng với reviewer còn mở |

Thông báo trong kho ghi 23/12, góp ý riêng ghi 24/12 lúc 23h. Xác nhận hạn, học hàm và tên tag với giảng viên trước khi chốt.
