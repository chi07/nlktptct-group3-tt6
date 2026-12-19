# Nguồn gốc dữ liệu hiện trạng BKplusSoft

**Cập nhật ngày 15/12/2026.** Nhóm nhận bản scan phiếu xác nhận gồm sáu trang và danh mục kèm theo. Trang 6 có chữ ký, chức danh Technical Leader và dấu công ty.

BKplusSoft đánh dấu cung cấp nội dung để nhóm lập hai tệp TL-01, TL-02. Đây là xác nhận nguồn nội dung. Xem [biên bản đối chiếu bản scan](confirmation_2026-12-15.md) để biết phạm vi xác nhận và các mục còn mở. Các bảng dưới đây lưu dấu vết đối chiếu trước khi nhận phản hồi.

## 1. Tệp đang lưu và nguồn cần xác minh

| Tệp (lưu ở `output/`) | Nội dung | Nguồn khai báo, chưa kiểm chứng | Kênh | Ngày vào kho | Công cụ tạo tệp (siêu dữ liệu) |
|---|---|---|---|---|---|
| `Ket_qua_khao_sat_hien_trang_PR_BKplusSoft.xlsx` | 5 sheet: Tong hop, Phieu (R01–R10), Quy trinh (B01–B06), Su kien PR, Phong van (I01–I07) | BKplusSoft, đầu mối R01 | chờ R01 (Phần A) | 08/12/2026 | `openpyxl`, tạo 08/12/2026 11:12 UTC |
| `02_Mau_quy_trinh_hien_tai_da_dien.docx` | Phiếu quy trình AS-IS 6 bước, ca PR-1042 / TICKET-884, đồng ý phạm vi dùng | BKplusSoft, đầu mối R01 | chờ R01 (Phần A) | 08/12/2026 | `python-docx` |
| Số baseline 28 PR GitLab (sheet Su kien PR) | Trung vị 4,2 giờ tới review đầu (n = 28), 18,5 giờ tới approve (n = 27), cửa sổ 01/10–15/11/2026; 4 PR trích (PR-101–PR-104) | BKplusSoft tổng hợp từ log GitLab nội bộ | trong workbook | 08/12/2026 | không có tệp trích log; nhóm không tự tính lại được |

Ngày đưa vào kho 08/12/2026 theo lịch sử Git: bộ dữ liệu vào kho ở commit `2b1a1c5` (08/12/2026 18:20 +07). Bản báo cáo commit lúc 14:49 cùng ngày (`2d5c5b5`) chưa có dữ liệu này.

Dấu vết openpyxl và python-docx chỉ cho biết công cụ ghi tệp. Chưa có bằng chứng độc lập về người điền, người phỏng vấn hoặc thời điểm bàn giao.

## 2. Tệp nhóm chép lại

| Tệp trong kho | Chép từ | Người chép | Cách kiểm | Trường nhóm thêm |
|---|---|---|---|---|
| `survey.csv` | Sheet Phieu | Nhóm 3 | `python3 reports/audit_tt6.py` so từng dòng với sheet Phieu | — |
| `interviews.csv` | Sheet Phong van | Nhóm 3 | so 7 dòng với sheet Phong van | `interviewer`, `confirmed_by`, `confirmed_at`. Workbook chỉ ghi "1 người hỏi, 1 người ghi chép và gửi lại đầu mối duyệt", không ghi tên người hỏi (xem C4) |
| `process_steps.csv` | Sheet Quy trinh | Nhóm 3 | so 6 dòng với sheet Quy trinh | — |
| `summary.json`, `output/latex/asis_results.tex` | ba CSV trên | `python3 docs/asis_ingest.py` | chạy lại script, so `git diff` | — |
| `docs/evidence_catalog.md` | Phiếu quy trình (mã EV) | Nhóm 3 | đối chiếu mã EV-01–EV-07 trong phiếu | mô tả loại tài liệu; chưa có chứng từ ẩn danh đính kèm |

Giữ nguyên giá trị như trong tệp gốc. Khi các tệp đang lưu lệch nhau, nhóm không tự sửa tệp chép. Chỗ lệch được ghi ở mục 4 để hỏi lại đầu mối.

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

| # | Chỗ lệch | Giá trị lưu để đối soát | Lý do | Có trong phiếu đề nghị |
|---|---|---|---|---|
| C1 | S06: phiếu từng người 9/10 dựa vào ticket Jira; sheet Tong hop và ghi chú I01 ghi 8/10 | 9/10 | Ưu tiên phiếu từng người (tính lại được) | Có |
| C2 | S05 mức 26–50%: phiếu từng người 6/10; sheet Tong hop 7/10 | 6/10 | Như trên | Có |
| C3 | Ngày R01 xác nhận quy trình: sheet Quy trinh 25/11; phiếu quy trình 26/11 | 26/11 | Ngày ghi trong phiếu, chưa xác minh | Có |
| C4 | Người hỏi ở PV-01: workbook không ghi; CSV ghi Phạm Văn Chí (Nhóm 3) | giữ CSV, chờ xác nhận | Nhóm thêm khi chép | Có |
| C5 | Ngày nhóm nhận dữ liệu: ghi chú nội bộ cũ ghi 10/12 | Chưa rõ | 08/12 chỉ là mốc Git | Có |
| C6 | PV-01 mới có 2 vai trò; kế hoạch phỏng vấn cần thêm tác giả PR | ghi rõ 2 vai trò | — | Có (E3) |
| C7 | Ngày phỏng vấn: sheet Phong van 24/11; phiếu quy trình nhắc "biên bản phỏng vấn ngày 25–26/11" | 24/11 | Sheet Phong van ghi ngày cho từng dòng | Có |
| C8 | S11: sheet Tong hop ghi 6/10 cấm; phiếu từng người cho 4 cấm, 3 có điều kiện, 3 không rõ | 4/3/3 | Phiếu từng người | Có (C8) |

## 5. Phạm vi dùng

Phiếu quy trình (mục "Ngoại lệ và xác nhận") ghi cho phép dùng số liệu tổng hợp ẩn danh, quy trình 6 bước, mốc thời gian log PR và ví dụ sai lệch đã lược tên dự án, và cấm gửi mã nguồn ra công cụ AI công cộng (I07, EV-07). Chưa có văn bản riêng cho việc dùng agent reviewer trên 32 PR thử nghiệm và gửi diff 12 PR tới GreenNode. Phiếu ngày 15/12 để trống bảng cấp phép ở trang 5. Phiếu ngày 19/12 hỏi lại ở mục C.

## 6. Vai trò của trưởng nhóm (bổ sung 19/12/2026)

Trưởng nhóm Phạm Văn Chí đồng thời là nhân sự của BKplusSoft. Trong hồ sơ, trưởng nhóm là:

- người nhận nội dung TL-01 và TL-02 (trang 1 phiếu ngày 15/12);
- người hỏi ở PV-01 theo `interviews.csv` (C4);
- người phụ trách 32 PR thử nghiệm do Codex sinh và hai kho thử nghiệm;
- người tổng hợp và ký `output/RaSoatNoiBo.pdf`.

Các xác nhận của công ty vì vậy không độc lập với nhóm. Báo cáo, bài ngắn và slide khai báo điều này ở phần đe dọa tính hợp lệ. Chức danh, phạm vi tham gia và đề nghị người ký không phải trưởng nhóm nằm ở mục A của `output/PhieuDeNghiXacNhan_19-12-2026.pdf`.

## 7. Bộ dữ liệu A/B 48 phiên

Xem `bkplussoft-pilot-reports/codetrust-human-review/TRANG_THAI.md`. Bộ tệp được giữ nguyên như đã nhận, kèm mã SHA-256, và chưa dùng để trả lời RQ cho tới khi có phản hồi mục B của phiếu ngày 19/12.
