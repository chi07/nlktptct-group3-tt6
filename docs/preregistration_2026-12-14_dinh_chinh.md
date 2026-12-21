# Đính chính liên kết trong bản đăng ký trước 14/12/2026

Bản đăng ký `docs/preregistration_2026-12-14.md` và giao thức `docs/bkplussoft_human_protocol.md` được khóa bằng `docs/preregistration_2026-12-14.sha256`. Hai tệp này được giữ nguyên để mã băm còn khớp (`shasum -a 256 -c docs/preregistration_2026-12-14.sha256`).

Ngày 16/12/2026, nhóm dọn các tệp chỉ dùng để gửi và xin ký với BKplusSoft. Hai liên kết trong bản khóa vì vậy không còn trỏ tới tệp trong cây làm việc. Nội dung gốc vẫn xem được trong lịch sử Git tại commit `8d9f6d9`.

| Tệp đã khóa | Liên kết | Xem bản gốc | Tài liệu hiện dùng |
|---|---|---|---|
| `docs/preregistration_2026-12-14.md`, mục ngưỡng | `docs/bkplussoft_xac_nhan.md`, mục E4–E6 | `git show 8d9f6d9:docs/bkplussoft_xac_nhan.md` | Phiếu đã ký `Industrial_Evaluation/Confirmation/XacNhanBKplus.pdf`; đối chiếu ở `Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md` |
| `docs/bkplussoft_human_protocol.md`, dòng 7 | `bkplussoft_pilot_template.md` | `git show 8d9f6d9:docs/bkplussoft_pilot_template.md` | Dữ liệu pilot ở `Industrial_Evaluation/codetrust-human-review/` |

Việc dọn tệp không đổi ngưỡng, thiết kế hay cách chấm của giao thức, nên không phải sai lệch giao thức theo mục 9.

Sau khi sắp xếp lại kho theo §6, hai script phân công và chấm nằm ở `Experiments/prepare_human_pilot.py` và `Experiments/score_human_pilot.py`. Thay tiền tố `reports/` bằng `Experiments/` khi chạy lệnh của bản khóa. Danh sách checksum cập nhật đường dẫn của ba tệp Python đã chuyển, giữ nguyên digest và nội dung các tệp khóa.
