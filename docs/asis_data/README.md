# Dữ liệu hiện trạng BKplusSoft

Chỉ đặt dữ liệu thật đã được doanh nghiệp duyệt. Khi có đủ, chạy:

    python3 docs/asis_ingest.py

Sinh `output/latex/asis_results.tex` (đã \input trong report.tex) và `summary.json`.

| Tệp | Nguồn | Trạng thái |
|---|---|---|
| `metrics_api-*.json` | `python3 docs/asis_metrics.py BKplusSoftInc/<repo>` | **đã có** — hai kho pilot, 10/12/2026 |
| `survey.csv` | Xuất Forms, tên cột S1..S12 theo `docs/asis_survey.md` | chờ BKplusSoft phát phiếu |
| `interviews.csv` | Biên bản theo `docs/asis_interviews.md` | chờ 3 cuộc phỏng vấn + xác nhận đầu mối |

Lưu ý về metrics hiện có: hai kho là kho pilot tạo theo yêu cầu (32 PR sinh
trong 7 phút). Các chỉ số thời gian review phản ánh đợt sàng lọc nộp review
ngày 10/12, không phải quy trình review thường kỳ của doanh nghiệp.
