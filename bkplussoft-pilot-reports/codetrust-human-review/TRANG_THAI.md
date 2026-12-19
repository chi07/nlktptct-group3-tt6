# Trạng thái bộ dữ liệu A/B 48 phiên (cập nhật 19/12/2026)

Bộ tệp trong `Codetrust_RQ3/` do BKplusSoft gửi và vào kho ở commit `8d9f6d9` (16/12/2026 16:33 +07). Nhóm giữ nguyên các tệp đã nhận, không sửa nội dung hay mốc thời gian.

**Trạng thái: chờ công ty xác nhận. Chưa dùng để trả lời RQ1–RQ3** trong báo cáo, bài ngắn và slide.

## Điểm chưa khớp

| # | Quan sát | Vị trí |
|---|---|---|
| 1 | Chú thích đầu script ghi "CSV đi kèm là đầu vào của kịch bản giả định", script không sinh lịch hay nhật ký phiên. Báo cáo PDF có tiêu đề "Kết quả trong kịch bản thực nghiệm". | `tinh_ket_qua.py` dòng 7; `ReportCodeTrust.pdf` trang 1 |
| 2 | Sáu phiên ghi giờ bắt đầu 17:09–17:48 ngày 16/12, sau thời điểm commit 16:33. Phiên cuối kết thúc 17:53. | `phan_cong.csv`: RV-39-10..12, RV-82-10..12 |
| 3 | Oracle ghi khóa 15:10–17:30 ngày 14/12, trước phiếu ngày 15/12 đề nghị công ty cử người xây đáp án. 17 khoảng cách giữa hai mốc khóa liên tiếp bằng đúng 181 giây. | `oracle.csv` cột `locked_at`; `output/XacNhanBKplus.pdf` trang 6 |
| 4 | Giờ bắt đầu phiên của cả bốn reviewer theo cùng một lưới (:03/:21/:39 và 12:03/12:21/12:39, lệch 3 phút giữa các cặp). | `phan_cong.csv` |
| 5 | Cả 12 PR có cùng ba tiêu chí AC-LIMIT, AC-NET, AC-UNIT và cùng phép tính `total - used` ở các miền khác nhau. Oracle ghi "Bản mã minh họa thiếu giao diện". | `criteria.csv`, `oracle.csv` |
| 6 | Mã ticket trong CSV là `CTX-OPS-*`, trong báo cáo PDF là `BKPLUS-OPS-*`. | `prs.csv`; `ReportCodeTrust.pdf` |
| 7 | `tinh_ket_qua.py --check` cần `ReportCodeTrust.docx`, không có trong kho. Chạy không tham số tái tạo được các chỉ số chính. | `tinh_ket_qua.py` |
| 8 | Chưa có log gốc của phiên, danh sách MR nội bộ hoặc bằng chứng độc lập về người tham gia. | — |

Trưởng nhóm đồng thời là nhân sự của BKplusSoft, nên bộ dữ liệu này không phải nguồn độc lập với nhóm.

## Việc cần để dùng bộ dữ liệu

Mục B của phiếu đề nghị ngày 19/12/2026 (`output/PhieuDeNghiXacNhan_19-12-2026.pdf`) hỏi công ty bản chất của đợt này và giải thích từng điểm trên. Nếu công ty xác nhận đây là phiên thật, nhóm cần nhận log gốc, đối chiếu log với CSV, rồi mới đưa kết quả vào phần trả lời RQ. Nếu công ty xác nhận đây là kịch bản, bộ dữ liệu được giữ làm bản diễn tập giao thức chấm.

## Mã SHA-256 của các tệp đã nhận

```
e62fbf872c06dbab105426873fe80b68acd08d051d9ddd55c397963e3327a467  Codetrust_RQ3/ReportCodeTrust.pdf
8118a974434cce266148c81c4506b4c1ef35a52baf63c8f848c180c1ef88af4d  Codetrust_RQ3/tinh_ket_qua.py
5ec44464e18afcd5746eab18b1f4bff6ed4dc8c5f6a1bcd0cd65995c33a2e13c  Codetrust_RQ3/ket_qua/criteria.csv
b2abd135af50c0f973bcc47db5bc7b9f920801864d8fb2c22bf78bf4f0c5b25b  Codetrust_RQ3/ket_qua/oracle.csv
1a343bfe0911f6be689ebf75e9cf04ab49aee919b3f0ff8892a39f3e099396f1  Codetrust_RQ3/ket_qua/phan_cong.csv
21ce6f41b3688685ce597ff1c6b02780561e637daea0ab304047c0494a78b8dd  Codetrust_RQ3/ket_qua/prs.csv
e6875de4bb74b2586e1732f0681a1b5e6fc31fee5a97d2583ba030a5e58fe443  Codetrust_RQ3/ket_qua/sessions.csv
e56d0447e546bdc64f9998926708f22e0d1d21f651878782929d50f9512d5556  Codetrust_RQ3/ket_qua/verifier.csv
f9e13192353689864467743f104a36aa944cacb7878a6189151bd6d54fac738e  Codetrust_RQ3/ket_qua/ket_qua_pilot.json
```
