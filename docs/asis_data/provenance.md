# Nguồn gốc dữ liệu hiện trạng BKplusSoft

**Trạng thái (14/12/2026):** chưa có xác nhận bằng văn bản từ địa chỉ công ty. Phiếu đề nghị xác nhận đã soạn ở [`docs/bkplussoft_xac_nhan.md`](../bkplussoft_xac_nhan.md), hạn phản hồi đề nghị 18/12/2026. Khi nhận email của R01, lưu bản đã che thông tin cá nhân vào `docs/asis_data/consent_<ngày>.pdf` (hoặc `.eml`) và điền các ô "chờ R01" dưới đây.

Cho tới khi có xác nhận, báo cáo, slide và bài ngắn ghi các số liệu ở đây là **do BKplusSoft cung cấp, chưa được xác nhận bằng văn bản**.

## 1. Tệp nhận từ doanh nghiệp

| Tệp gốc (lưu ở `output/`) | Nội dung | Người cung cấp | Kênh | Ngày nhóm nhận | Công cụ tạo tệp (siêu dữ liệu) |
|---|---|---|---|---|---|
| `Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx` | 5 sheet: Tong hop, Phieu (R01–R10), Quy trinh (B01–B06), Su kien PR, Phong van (I01–I07) | BKplusSoft, đầu mối R01 | chờ R01 (Phần A) | 08/12/2026 | `openpyxl`, tạo 08/12/2026 11:12 UTC |
| `02_Mau_quy_trinh_hien_tai_da_dien.docx` | Phiếu quy trình AS-IS 6 bước, ca PR-1042 / TICKET-884, đồng ý phạm vi dùng | BKplusSoft, đầu mối R01 | chờ R01 (Phần A) | 08/12/2026 | `python-docx` |
| Số baseline 28 PR GitLab (sheet Su kien PR) | Trung vị 4,2 giờ tới review đầu (n = 28), 18,5 giờ tới approve (n = 27), cửa sổ 01/10–15/11/2026; 4 PR trích (PR-101–PR-104) | BKplusSoft tổng hợp từ log GitLab nội bộ | trong workbook | 08/12/2026 | không có tệp trích log; nhóm không tự tính lại được |

Ngày nhận 08/12/2026 lấy theo lịch sử Git: bộ dữ liệu vào kho ở commit `2b1a1c5` (08/12/2026 18:20 +07). Bản báo cáo commit lúc 14:49 cùng ngày (`2d5c5b5`) chưa có dữ liệu này.

Workbook do script (`openpyxl`) xuất và phiếu quy trình do `python-docx` sinh. Hai tệp không có ảnh chữ ký. Trạng thái "Đã xác nhận" trong hai tệp là chữ trong tệp, không phải chữ ký. Vì vậy báo cáo dùng từ "xác nhận", không dùng "ký".

## 2. Tệp nhóm chép lại

| Tệp trong kho | Chép từ | Người chép | Cách kiểm | Trường nhóm thêm |
|---|---|---|---|---|
| `survey.csv` | Sheet Phieu | Nhóm 3 | `python3 reports/audit_tt6.py` so từng dòng với sheet Phieu | — |
| `interviews.csv` | Sheet Phong van | Nhóm 3 | so 7 dòng với sheet Phong van | `interviewer`, `confirmed_by`, `confirmed_at`. Workbook chỉ ghi "1 người hỏi, 1 người ghi chép và gửi lại đầu mối duyệt", không ghi tên người hỏi (xem C4) |
| `process_steps.csv` | Sheet Quy trinh | Nhóm 3 | so 6 dòng với sheet Quy trinh | — |
| `summary.json`, `output/latex/asis_results.tex` | ba CSV trên | `python3 docs/asis_ingest.py` | chạy lại script, so `git diff` | — |
| `docs/evidence_catalog.md` | Phiếu quy trình (mã EV) | Nhóm 3 | đối chiếu mã EV-01–EV-07 trong phiếu | mô tả loại tài liệu; chưa có chứng từ ẩn danh đính kèm |

Giữ nguyên giá trị như trong tệp gốc. Khi hai nguồn của doanh nghiệp lệch nhau, nhóm không tự sửa tệp chép. Chỗ lệch được ghi ở mục 4 và hỏi lại R01.

## 3. Mốc thời gian

| Mốc | Ngày | Nguồn |
|---|---|---|
| Cửa sổ áp dụng quy trình được mô tả, quan sát minh chứng EV | 10/11 – 04/12/2026 | Phiếu quy trình |
| Mời khảo sát | 17/11 – 25/11/2026 | Sheet Tong hop |
| Nhận 10 phiếu hợp lệ | 18/11 – 24/11/2026 | Sheet Tong hop, Phieu |
| Phỏng vấn PV-01 (R01, R02) | 24/11/2026 | Sheet Phong van (phiếu quy trình nhắc "25–26/11", xem C7) |
| R01 xác nhận quy trình AS-IS | 26/11/2026 | Phiếu quy trình (sheet Quy trinh ghi 25/11, xem C3) |
| Cửa sổ baseline GitLab | 01/10 – 15/11/2026 | Sheet Su kien PR |
| BKplusSoft giao bộ tệp cho nhóm | 08/12/2026 | Lịch sử Git (`2b1a1c5`) |
| Nhóm đưa vào báo cáo | 08/12/2026 | Commit `2b1a1c5`; ghi chú tổng hợp trong `implement_notes.md` viết ngày 10/12 |

## 4. Chỗ lệch giữa các nguồn của doanh nghiệp

| # | Chỗ lệch | Báo cáo đang dùng | Lý do | Đã hỏi R01 |
|---|---|---|---|---|
| C1 | S06: phiếu từng người 9/10 dựa vào ticket Jira; sheet Tong hop và ghi chú I01 ghi 8/10 | 9/10 | Ưu tiên phiếu từng người (tính lại được) | Có |
| C2 | S05 mức 26–50%: phiếu từng người 6/10; sheet Tong hop 7/10 | 6/10 | Như trên | Có |
| C3 | Ngày R01 xác nhận quy trình: sheet Quy trinh 25/11; phiếu quy trình 26/11 | 26/11 | Phiếu quy trình là văn bản xác nhận | Có |
| C4 | Người hỏi ở PV-01: workbook không ghi; CSV ghi Phạm Văn Chí (Nhóm 3) | giữ CSV, chờ xác nhận | Nhóm thêm khi chép | Có |
| C5 | Ngày nhóm nhận dữ liệu: ghi chú nội bộ cũ ghi 10/12 | 08/12 | Lịch sử Git | Có |
| C6 | PV-01 mới có 2 vai trò; kế hoạch phỏng vấn cần thêm tác giả PR | ghi rõ 2 vai trò | — | Có (E3) |
| C7 | Ngày phỏng vấn: sheet Phong van 24/11; phiếu quy trình nhắc "biên bản phỏng vấn ngày 25–26/11" | 24/11 | Sheet Phong van ghi ngày cho từng dòng | Có |
| C8 | S11: sheet Tong hop ghi 6/10 cấm; phiếu từng người cho 4 cấm, 3 có điều kiện, 3 không rõ | 4/3/3 | Phiếu từng người | Gộp trong B.1 |

## 5. Phạm vi dùng

Phiếu quy trình (mục "Ngoại lệ và xác nhận") ghi cho phép dùng số liệu tổng hợp ẩn danh, quy trình 6 bước, mốc thời gian log PR và ví dụ sai lệch đã lược tên dự án, và cấm gửi mã nguồn ra công cụ AI công cộng (I07, EV-07). Chưa có văn bản riêng cho việc dùng agent reviewer trên 32 PR thử nghiệm và gửi diff 12 PR tới GreenNode. Phiếu đề nghị hỏi việc này ở D3 và D4.
