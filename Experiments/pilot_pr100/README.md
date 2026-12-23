# Pilot người A/B trên PR100 (người tham gia ngoài BKplusSoft)

Gói này chạy phương án rút gọn của [giao thức đã đăng ký](../../docs/preregistration_2026-12-14.md): 2 hoặc 4 reviewer, 12 PR, mỗi PR có lượt A (chỉ đọc mã và diff) và lượt B (thêm CodeTrust và CrossHair). PR lấy từ tập PR100 do nhóm dựng nên không dùng mã doanh nghiệp. Kết quả chỉ được báo là **pilot với người tham gia ngoài doanh nghiệp, trên PR tổng hợp**.

## Khác biệt so với giao thức 14/12 (ghi vào mục Sai lệch giao thức)

- PR lấy từ PR100 thay cho PR thường kỳ của BKplusSoft, vì doanh nghiệp không cung cấp thêm người và PR.
- Oracle là nhãn của tác giả PR100, chưa có người gán độc lập. Chạy bước gán nhãn κ bên dưới để bổ sung.
- Bộ chấm giữ nguyên `Experiments/score_human_pilot.py`; mã băm của bộ chấm và của `pilot.py` được khóa trong `LOCK.json`.

## Điều phối viên

```sh
PILOT_CORPUS=Experiments/pr_hard .venv/bin/python Experiments/pilot_pr100/pilot.py build pilot_kit RV1 RV2   # khuyến nghị tập khó; bỏ biến để dùng PR100
git add pilot_kit/coordinator/LOCK.json && git commit -m "Khóa pilot PR100"   # trước phiên đầu tiên
```

- Dùng bí danh, không ghi tên thật trong CSV. Giữ bảng bí danh–người và phiếu đồng ý riêng.
- Người tham gia chưa từng làm việc với PR100 hoặc oracle, và không phải thành viên nhóm.
- Không mở `pilot_kit/coordinator/` hay `Experiments/pr100/oracle.json` trên máy người tham gia.
- Ghi lại ngày, giờ, máy và người giám sát của mỗi buổi vào biên bản.

## Người tham gia (mỗi phiên tối đa 15 phút, khoảng 1–1,5 giờ cho 6–12 phiên)

```sh
PILOT_CORPUS=Experiments/pr_hard .venv/bin/python Experiments/pilot_pr100/pilot.py session pilot_kit RV1-01
```

1. Đọc tiêu chí, mở thư mục mã được in ra (gồm `PR.diff`) trong trình soạn thảo, rồi nhấn Enter. Đồng hồ bắt đầu.
2. Ở lượt B, CodeTrust in liên kết gợi ý, câu hỏi và các mệnh đề trên dòng thay đổi. Gợi ý có thể sai.
3. Gõ dòng thể hiện tiêu chí dạng `path:line`. Thời gian định vị được ghi ngay lúc này.
4. Kết luận `met`, `unmet` hoặc `abstain`.
5. Ở lượt B, có thể tự viết hậu điều kiện cho CrossHair (ví dụ `__return__ == (quantity >= 1)`), xem kết quả rồi kết luận lại. Nhấn Enter để bỏ qua.

Mọi mốc giờ do script ghi (UTC, mili giây) trong `pilot_kit/logs/<phiên>.json`. Một phiên chỉ chạy được một lần.

## Chấm

```sh
PILOT_CORPUS=Experiments/pr_hard .venv/bin/python Experiments/pilot_pr100/pilot.py score pilot_kit
```

Lệnh kiểm mã băm trong `LOCK.json`, ghép `sessions.csv` (phiên chưa chạy ghi `absent`), gọi bộ chấm khóa và lưu `result.json` kèm mã băm từng log. Báo đúng mẫu số. RQ3 chỉ kết luận khi `rq3_minimum_sample_met` là true.

## Gán nhãn độc lập và κ (tiêu chí 1 và 4)

```sh
python3 Experiments/independent_labels.py prepare /tmp/phieu   # 30 liên kết PR100, 30 tiêu đề, phiếu 32 PR BK
```

Hai người làm riêng `trace.csv` và `titles.csv` (một người có thể là thành viên chưa tham gia sàng lọc lần đầu). Chấm trước khi thảo luận:

```sh
python3 Experiments/independent_labels.py trace A/trace.csv B/trace.csv
python3 Experiments/independent_labels.py titles A/titles.csv B/titles.csv
```

## Kiểm thử gói

```sh
cd Experiments && ../.venv/bin/python -m unittest test_pilot_pr100
```
