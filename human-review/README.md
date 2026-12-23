# Bộ gửi người review (dành cho điều phối viên)

Thư mục này gom mọi thứ cần gửi cho người review thật. Kết quả của agent nằm riêng ở [`agents-review/`](../agents-review/README.md) và **không** được gửi kèm.

## 1. Tạo bộ (một lần, khi đã có người tham gia)

```sh
.venv/bin/python human-review/build.py RV1 RV2          # 2 hoặc 4 bí danh; mặc định tập khó PR-hard
git add human-review/coordinator && git commit -m "Khóa bộ pilot người"   # trước khi gửi
```

- `human-review/send/<bí danh>/` → **gửi đi**: `review_<bí danh>.html`, `HUONG_DAN.md`, `titles.csv`, `trace.csv`.
- `human-review/coordinator/` → **giữ lại**: oracle, lịch, `LOCK.json`, mã phiếu `kit_id.txt`, phiếu gốc.
- Dùng bí danh; bảng bí danh–tên thật và phiếu đồng ý giữ ngoài repo. Người tham gia không phải thành viên nhóm và chưa xem PR-hard hay oracle.

## 2. Người tham gia làm gì

Mở tệp HTML bằng trình duyệt (không cần mạng), làm 12 phiên, bấm **Xuất kết quả**, gửi lại `ket_qua_<bí danh>.json`. Phiếu κ (`titles.csv`, `trace.csv`) điền bằng Excel và gửi lại.

## 3. Nhận và chấm

Đặt các tệp nhận được vào `human-review/received/`, rồi:

```sh
.venv/bin/python human-review/collect.py
python3 Experiments/independent_labels.py trace  received/A_trace.csv  received/B_trace.csv
python3 Experiments/independent_labels.py titles received/A_titles.csv received/B_titles.csv
```

`collect.py` kiểm mã băm `LOCK.json`, ghi `received/checks.json` (cờ theo phiên), `received/sessions.csv` và `received/result.json` (bộ chấm `score_human_pilot.py` đã khóa).

## Cách nhận biết thời gian không đúng

Người tham gia không tự điền giờ. Trình duyệt ghi mọi mốc:

| Mốc | Cách ghi |
|---|---|
| Bắt đầu | Lúc bấm **Bắt đầu phiên**; mã chỉ hiện sau khi bấm |
| Định vị | Lúc bấm vào dòng mã (hoặc **Không tìm được**) |
| Kết thúc | Lúc bấm kết luận |
| Rời trang | Sự kiện ẩn tab, mất focus và quay lại |
| Tải lại | Mỗi lần mở lại trang giữa phiên |

`collect.py` gắn cờ:

| Cờ | Ý nghĩa |
|---|---|
| `hash_chain_broken` | Tệp kết quả bị sửa tay (mỗi sự kiện chứa SHA-256 của sự kiện trước) |
| `kit_id_mismatch` | Tệp không thuộc bộ đã phát |
| `too_fast` | Phiên dưới 15 giây, không đủ để đọc mã |
| `left_page` | Rời trang quá 30 giây trong phiên |
| `reloaded` | Tải lại hoặc bắt đầu lại phiên |
| `uniform_session_gaps` | Khoảng cách giữa các phiên gần như bằng nhau (độ lệch chuẩn < 2 giây), dấu hiệu điền theo lịch |
| `answer_differs_from_events` | Đáp án cuối khác chuỗi sự kiện |
| `not_finished` | Phiên mở nhưng chưa kết thúc (tính `absent`) |

Báo cáo phải nêu số phiên bị cờ và chấm cả hai cách: đủ phiên và loại phiên bị cờ.

**Giới hạn:** mã JavaScript nằm trong tệp HTML, nên một người cố ý vẫn có thể tính lại chuỗi băm hoặc chỉnh giờ máy. Chuỗi băm phát hiện sửa tay thông thường, không chống được giả mạo có chủ đích. Để chắc hơn, cho người tham gia làm trong một buổi có người giám sát (trực tiếp hoặc chia sẻ màn hình) và ghi biên bản ngày giờ. Ở bộ này, lượt B chỉ hiện gợi ý CodeTrust tính sẵn; bước CrossHair không chạy trong trình duyệt nên RQ3 với người không đo bằng bộ này.
