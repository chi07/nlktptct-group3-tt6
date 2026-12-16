# Tệp gửi lại cho Nhóm 03

Chỉ gửi các tệp sau. Không gửi `du_lieu/`, `phan_cong.csv`, `baseline_day_du.json` hay bất kỳ mã nguồn nào.

| Tệp | Tạo bằng | Nội dung |
|---|---|---|
| `ket_qua_pilot.json` | `01_P0_pilot_reviewer/chay_tai_cho.sh cham` | Số đếm, thời gian, precision/recall theo nhánh A/B, không chứa SHA hay đường dẫn |
| `dong_thuan_oracle.json` | `01_P0_pilot_reviewer/chay_tai_cho.sh kappa` | Số tiêu chí, số đồng thuận, kappa |
| `baseline_tong_hop.json` hoặc bảng ở mục A | `03_P1_.../HUONG_DAN.md` | Chỉ số tổng hợp |
| Bản scan `PHIEU_EV07.md` và bảng C1, C2, G đã ký | Điền tay | |

Kèm một dòng xác nhận: SHA-256 của `ket_qua_pilot.json` (`shasum -a 256 ket_qua_pilot.json`), ngày chạy, người chạy (chức danh).
