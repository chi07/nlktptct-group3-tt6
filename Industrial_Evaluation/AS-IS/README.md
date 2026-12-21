# Dữ liệu hiện trạng BKplusSoft

Chỉ đặt dữ liệu thật đã được doanh nghiệp duyệt. Khi có đủ, chạy:

    python3 docs/asis_ingest.py

Sinh `Report/LaTeX/asis_results.tex` (đã \input trong report.tex) và `summary.json`.

| Tệp | Nguồn | Trạng thái |
|---|---|---|
| `metrics_api-*.json` | `python3 docs/asis_metrics.py BKplusSoftInc/<repo>` | **đã có** — hai kho pilot, 10/12/2026 |
| `survey.csv` | Workbook, trang Phieu, tên cột S1..S12 theo `Industrial_Evaluation/Survey/asis_survey.md` | 10 phiếu hợp lệ, 12 lời mời |
| `interviews.csv` | Biên bản theo `Industrial_Evaluation/Survey/asis_interviews.md` | PV-01, 7 mục |

Lưu ý về metrics hiện có: hai kho là kho pilot tạo theo yêu cầu (32 PR sinh
trong 7 phút). Các chỉ số thời gian review phản ánh đợt sàng lọc nộp review
ngày 08/12, không phải quy trình review thường kỳ của doanh nghiệp.

Nguồn gốc từng tệp, mốc thời gian và các chỗ lệch giữa hai tệp doanh nghiệp giao: [`provenance.md`](../../Industrial_Evaluation/AS-IS/provenance.md). Xác nhận bằng văn bản của BKplusSoft: chưa có (14/12/2026).

Đối chiếu workbook nguồn bằng `python3 Experiments/audit_tt6.py`. Giữ nguyên bản nhận từ doanh nghiệp. Ưu tiên tab Phieu cho S05 (6/10 mức 26–50%), S06 (9/10 dùng ticket), S10 (4 phiếu Có gồm 1 nghiệp vụ), S11 (4 cấm, 3 có điều kiện, 3 không rõ). Tab Tong hop và ghi chú phỏng vấn có số sơ bộ khác. Tứ phân vị S09 dùng phương pháp exclusive. Chỉ có 4 PR trích xuất để kiểm tra mốc thời gian.
