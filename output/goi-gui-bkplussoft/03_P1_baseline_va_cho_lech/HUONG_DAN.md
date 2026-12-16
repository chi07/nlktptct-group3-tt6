# P1 — Baseline thời gian review và các chỗ lệch C1, C2

## A. Baseline từ GitLab (chạy tại công ty)

Phiếu ngày 15/12 ghi hai mốc 4,2 giờ (mở PR → review đầu) và 18,5 giờ (mở PR → approve) theo báo cáo QA. Nhóm chưa có log gốc để tính lại. Công ty có thể tự tính trên GitLab nội bộ, nhóm không cần nhận log.

```bash
CODETRUST_GITLAB_TOKEN=<token read_api> python3 asis_metrics_gitlab.py \
  --base https://<gitlab-noi-bo> --project <nhom/du-an> --since 2026-10-01 --until 2026-11-15 > baseline_day_du.json
```

Tệp `baseline_day_du.json` chứa danh sách MR (`rows`), **giữ lại tại công ty**. Chỉ chép phần tổng hợp (mọi khóa trừ `base`, `project` và `rows`) vào `GUI_LAI/baseline_tong_hop.json`, hoặc điền bảng dưới.

| Chỉ số | n | Trung vị (giờ) | Q1 | Q3 | Cách tính tứ phân vị | Loại trừ (số PR và lý do) |
|---|---|---|---|---|---|---|
| Mở PR → review đầu | | | | | | |
| Mở PR → approve | | | | | | |
| Mở PR → merge | | | | | | |

Cửa sổ dữ liệu: từ ........ đến ........ Kho (bí danh): ........

Nếu số mới khác 4,2 / 18,5 giờ, xin ghi nguyên nhân (cửa sổ, quy ước mốc review đầu, loại hotfix...).

## B. Chọn giá trị cho các chỗ lệch còn mở

| # | Chỗ lệch | Phương án | Giá trị đúng | Căn cứ |
|---|---|---|---|---|
| C1 | S6 (dựa vào ticket Jira): phiếu từng người 9/10, sheet "Tong hop" 8/10 | 9/10 / 8/10 / khác | | |
| C2 | S5 (mức 26–50%): phiếu từng người 6/10, sheet "Tong hop" 7/10 | 6/10 / 7/10 / khác | | |
| G | PR-101–103: workbook và CSV ghi mốc khác nhau (ví dụ PR-101: review đầu 4,42 giờ so với 0,80 giờ) | Workbook / CSV / khác | | |
