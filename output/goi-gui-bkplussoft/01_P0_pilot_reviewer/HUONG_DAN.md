# P0 — Pilot với reviewer người (chạy hoàn toàn tại BKplusSoft)

Mục tiêu: đo xem CodeTrust có giúp reviewer tìm đúng dòng mã nhanh hơn và phát hiện tiêu chí không đạt tốt hơn không. Giao thức chi tiết ở `giao_thuc_da_khoa.md` (khóa ngày 14/12/2026, mọi thay đổi cần ghi vào mục 9 trước phiên đầu tiên).

**Dữ liệu nội bộ (mã PR, SHA, đường dẫn, tiêu chí, oracle, phiên) ở lại máy của công ty.** Công ty chỉ gửi lại hai tệp JSON tổng hợp trong thư mục `GUI_LAI/`.

## Thiết kế đã thống nhất

| | Đầy đủ | Tối thiểu |
|---|---|---|
| Reviewer | 4 (bí danh R1–R4) | 2 (R1–R2) |
| PR | 12 PR thật, tiêu chí từ ticket Jira | 12 PR thật |
| Phiên | 48 | 24 |
| Thời gian tối đa mỗi phiên | 15 phút | 15 phút |
| Cửa sổ thu thập | 14 ngày từ phiên chính thức đầu tiên | như trên |

- **Nhánh A:** review như hằng ngày (Jira, diff GitLab, CI).
- **Nhánh B:** như A, thêm CodeTrust chạy cục bộ (`make run`), không dùng mô hình bên ngoài (EV-07).
- Reviewer không xem một PR hai lần, không thấy oracle. Có một phiên diễn tập trên PR ngoài mẫu.

## Các bước

| Bước | Người làm | Tệp | Việc |
|---|---|---|---|
| 1 | Điều phối viên công ty | `du_lieu/prs.csv` | 12 dòng: `pr_id` bí danh (ví dụ PR-01), `base_sha` và `head_sha` đủ 40 ký tự thường, `ticket_ref` bí danh, `language` (python/typescript), `difficulty` (de/vua/kho). Chọn PR **trước** khi xem bất kỳ kết quả nào. |
| 2 | Điều phối viên | `du_lieu/criteria.csv` | Mỗi tiêu chí chấp nhận một dòng. `criterion_id` ví dụ PR-01-AC1. `requirement_source` = ticket. `assignment_group` = họ lỗi hoặc nhóm nghiệp vụ (bí danh). |
| 3 | Điều phối viên | — | `./chay_tai_cho.sh phan_cong R1 R2 R3 R4` (hoặc `R1 R2`). Không đổi phân công sau bước này. |
| 4 | Hai kỹ sư không làm reviewer | `nhan_nguoi_1.csv`, `nhan_nguoi_2.csv` | Gán nhãn **độc lập** từng tiêu chí tại `head_sha`: `met`, `unmet` hoặc `pending`, kèm tệp và dòng bằng chứng. Không trao đổi trước khi cả hai xong. |
| 5 | Điều phối viên | `GUI_LAI/dong_thuan_oracle.json` | `./chay_tai_cho.sh kappa`. |
| 6 | Người thứ ba phân xử | `du_lieu/oracle.csv` | Điền `labeler_1`, `labeler_2`, `adjudicated_label`, `evidence_path`, `evidence_lines` (các số dòng cách nhau bằng dấu phẩy), `verification_basis`, `locked_at` (ngày giờ khóa). **Khóa oracle trước khi mở dữ liệu phiên.** |
| 7 | Reviewer | `du_lieu/sessions.csv` | Mỗi phiên × tiêu chí một dòng, theo bảng cột bên dưới. Phiên vắng vẫn ghi dòng với `absent`. |
| 8 | Điều phối viên | `GUI_LAI/ket_qua_pilot.json` | `./chay_tai_cho.sh cham`. Nếu script báo lỗi, sửa dữ liệu theo thông báo, không sửa script. |

## Cột của `sessions.csv`

| Cột | Giá trị |
|---|---|
| `session_id`, `pr_id`, `head_sha`, `reviewer_id`, `mode`, `order` | Chép đúng từ `phan_cong.csv` |
| `criterion_id` | Từ `criteria.csv` |
| `session_status` | `complete`, `timeout`, `tool_error`, `absent` |
| `locate_seconds` | Giây từ lúc mở diff tới khi ghi vị trí đầu tiên |
| `review_seconds` | Giây từ lúc mở diff tới khi có kết luận |
| `verdict` | `met`, `unmet`, `abstain` |
| `evidence_path`, `evidence_line` | Tệp và một số dòng bằng chứng |
| `context_requests` | Số lần phải hỏi thêm người khác |
| `verifier_status` | Chỉ nhánh B: `counterexample`, `confirmed_all_paths`, `no_counterexample_found`, `not_run`, hoặc trạng thái lỗi CodeTrust hiển thị |
| `verifier_seconds` | Chỉ nhánh B |
| `decision_before_check`, `decision_after_check` | Chỉ nhánh B: kết luận trước và sau khi chạy kiểm chứng. Nhánh A để trống |
| `notes` | Ghi chú tự do, không ghi thông tin nhận dạng |

## Ngưỡng diễn giải (đã khóa)

| RQ | Ủng hộ | Bác bỏ |
|---|---|---|
| RQ1 | Thời gian tới dòng đúng giảm ≥ 20%, tỷ lệ đúng không giảm | Giảm < 10% hoặc tỷ lệ đúng giảm > 5 điểm |
| RQ2 | Recall tiêu chí không đạt tăng ≥ 0,15, precision ≥ 0,7 | Recall tăng < 0,05 hoặc precision < 0,5 |
| RQ3 | ≥ 1 quyết định đổi đúng trên 10 tiêu chí, 0 đổi sai | 0 đổi đúng hoặc ≥ 1 đổi sai |

Phiếu tự nguyện tham gia cho từng reviewer và người gán nhãn: `output/ky-bkplussoft/02_Tu_nguyen_tham_gia.pdf` (nhóm gửi kèm).
