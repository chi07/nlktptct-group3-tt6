# Biên bản kiểm tra 4 tệp kết quả pilot người (24/12/2026)

## Tệp

| Tệp | SHA-256 | Tạo trên máy | Trình duyệt lưu tệp (quarantine) |
|---|---|---|---|
| ket_qua_R1.json | 243de396…a9b | 14:43:12 | Brave |
| ket_qua_R2.json | 411c4fa8…a17 | 14:56:01 | Brave |
| ket_qua_R3.json | 5076baf0…2a2 | 15:06:46 | Brave |
| ket_qua_R4.json | a2cc6aa6…8eb | 15:19:02 | Chrome |

## Hợp lệ về kỹ thuật

- `kit_id` khớp bộ đã khóa (`7e5920513dae7c1b`); chuỗi băm sự kiện nguyên vẹn ở cả bốn tệp.
- Đồng hồ trình duyệt nhất quán (|Δat − Δt| ≤ 1,1 ms): mốc giờ do trình duyệt ghi.

- Chạy lại collect.py trong thư mục Pilot/human-review cho 1 phiên dưới 10 giây và 8 phiên mất focus hoặc ẩn tab quá 20 giây. Các cờ không loại phiên khỏi điểm. R1-02 là ca h12, tiêu chí hai khóa sắp xếp được thực thi bằng một dòng sorted. Ngưỡng 10 giây chưa được hiệu chỉnh theo tác vụ hoặc kinh nghiệm.
