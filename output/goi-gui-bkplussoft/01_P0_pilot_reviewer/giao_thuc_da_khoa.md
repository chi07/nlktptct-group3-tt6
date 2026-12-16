# Bản khóa giao thức pilot reviewer người tại BKplusSoft

**Ngày khóa:** 14/12/2026. **Người khóa:** Nhóm 03 (điều phối: Phạm Văn Chí; chấm: Trần Duy Mẫn; giữ oracle: Nguyễn Minh Phương).
**Dữ liệu người tại thời điểm khóa:** chưa có phiên nào. Chưa chọn PR, chưa có oracle.

Bản này cố định thiết kế, chỉ số, ngưỡng, quy tắc tính và mã chấm **trước khi thu dữ liệu**. Mã băm SHA-256 của mọi tệp liên quan nằm trong [`preregistration_2026-12-14.sha256`](preregistration_2026-12-14.sha256). Từ thư mục gốc, kiểm tra bằng:

```bash
sha256sum -c docs/preregistration_2026-12-14.sha256
```

Mã băm chỉ cho biết tệp có bị đổi sau ngày khóa hay không. Nó không chứng thực người phê duyệt. Để có dấu thời gian độc lập, commit tệp này và tệp `.sha256` trước phiên đầu tiên, rồi ghi SHA của commit vào mục 9.

## 1. Thay đổi được phép và cách ghi

| Thời điểm | Loại thay đổi | Cách ghi |
|---|---|---|
| Trước phiên chính thức đầu tiên | BKplusSoft sửa ngưỡng, RACI hoặc phạm vi PR (phiếu xác nhận, mục E4–E6) | Mục 9 "Sửa đổi trước thu thập": ngày, người đề nghị, nội dung, mã băm mới |
| Sau phiên chính thức đầu tiên | Bất kỳ thay đổi nào ở mục 2–7 | Mục 9 "Sai lệch giao thức". Báo cáo nêu cả kết quả theo giao thức gốc |

## 2. Thiết kế

| | Thiết kế chính | Thiết kế tối thiểu |
|---|---|---|
| Reviewer | 4 người của BKplusSoft | 2 người |
| PR | 12 PR thật, tiêu chí lấy từ ticket | 12 PR thật, tiêu chí lấy từ ticket |
| Phiên | 48 (mỗi PR 2 lượt A, 2 lượt B) | 24 (mỗi PR 1 lượt A, 1 lượt B) |
| Phân công | `reports/prepare_human_pilot.py prs.csv R1 R2 R3 R4` | `reports/prepare_human_pilot.py prs.csv R1 R2` |

- A: công cụ và thông tin review hiện hành (Jira, diff GitLab, CI). B: như A, thêm CodeTrust chạy cục bộ (mệnh đề, truy vết, câu hỏi, hợp đồng đã duyệt). Không dùng mô hình bên ngoài, theo EV-07.
- Chia 12 PR thành hai khối 6 PR theo tầng (ngôn ngữ, độ khó). Thứ tự khối đối xứng AB/BA. Không reviewer nào xem một PR hai lần.
- Mỗi phiên tối đa 15 phút. Có một lượt diễn tập trên PR ngoài mẫu trước phiên chính thức.
- Ít hơn 2 reviewer hoặc ít hơn 12 PR đủ điều kiện: không chạy kiểm định theo ngưỡng. Khi đó chỉ báo mô tả và ghi rõ lý do.

## 3. Chọn PR và oracle

- PR lấy từ quy trình thường kỳ trên GitLab nội bộ, có ticket Jira chứa tiêu chí chấp nhận. Mỗi PR ghi `base_sha`, `head_sha`, ngôn ngữ, độ khó và họ lỗi trong `prs.csv` và `criteria.csv` trước khi phân công.
- Điều phối viên chọn PR trước khi xem kết quả phiên. Không thay PR sau khi đã phân công, trừ khi PR không truy cập được. Khi đó ghi là sai lệch.
- Oracle: hai người gán nhãn độc lập (`met`, `unmet`, `pending`) trên mã tại head SHA. Ghi đồng thuận trước phân xử (Cohen's κ). Người thứ ba phân xử. Oracle khóa (`locked_at`, mã băm) trước khi mở `sessions.csv`. Reviewer và CodeTrust không thấy oracle.

## 4. Chỉ số và ngưỡng

| RQ | Chỉ số chính | Ủng hộ khi | Bác bỏ khi |
|---|---|---|---|
| RQ1 | Trung vị `locate_seconds` trên các lượt định vị đúng; tỷ lệ định vị đúng | B giảm ít nhất 20%, tỷ lệ đúng không giảm | Giảm dưới 10%, hoặc tỷ lệ đúng giảm quá 5 điểm |
| RQ2 | Recall và precision phát hiện tiêu chí không đạt (lớp dương là `unmet`) | Recall tăng ít nhất 0,15, precision ≥ 0,7 | Recall tăng dưới 0,05, hoặc precision < 0,5 |
| RQ3 | Quyết định đổi đúng / đổi sai sau khi chạy verifier, trên tiêu chí có hợp đồng | ≥ 1 đổi đúng trên 10 tiêu chí, 0 đổi sai | 0 đổi đúng, hoặc ≥ 1 đổi sai |

Mỗi RQ báo một trong ba trạng thái: ủng hộ, bác bỏ, hoặc chưa đủ căn cứ. RQ2 không có tiêu chí `unmet` thì recall là NA. RQ3 dưới 10 tiêu chí có hợp đồng thì chỉ báo mô tả.

## 5. Quy tắc tính

Áp dụng nguyên văn mục "Quy tắc tính đề xuất trước khi khóa đợt người" trong [`analysis_plan.md`](analysis_plan.md) và Cổng 3 trong [`bkplussoft_human_protocol.md`](bkplussoft_human_protocol.md), ở phiên bản có mã băm trong tệp `.sha256`. Tóm tắt:

- RQ1 tính từ lúc mở diff tới vị trí gửi đầu tiên. Vị trí đúng khi trùng đường dẫn và một dòng oracle tại cùng SHA. Mỗi reviewer có đủ hai nhánh đóng góp một giá trị (A − B)/A. Phân tích độ nhạy gán 900 giây cho lượt sai, hết giờ hoặc lỗi công cụ.
- RQ2: hết giờ tính là `abstain`; bỏ sót hoặc `abstain` trên ca `unmet` tính FN; `pending` loại khỏi phép chấm; lỗi công cụ loại khỏi kết quả chính và báo riêng.
- RQ3: mỗi tiêu chí dùng phiên B có thứ tự phân công nhỏ nhất (hòa thì theo mã reviewer). Không thay bằng phiên sau nếu phiên này thiếu dữ liệu.
- Trạng thái phiên: `complete`, `timeout`, `tool_error`, `absent`. Phiên vắng vẫn giữ dòng.

## 6. Dừng thu thập

Cửa sổ thu thập là 14 ngày kể từ phiên chính thức đầu tiên. Phiên chưa chạy khi hết cửa sổ ghi `absent`. Không thêm phiên ngoài lịch phân công.

## 7. Phân tích

- Chấm bằng `reports/score_human_pilot.py` ở phiên bản đã khóa, sau khi `sha256sum -c` đạt.
- Với 2 hoặc 4 cụm reviewer, không báo p-value. Báo trung vị, tứ phân vị, số đếm và mẫu số, kèm độ nhạy bỏ từng reviewer và từng PR.
- Kết quả là thăm dò. Phân tích ghép PR trên panel agent trong báo cáo (§4.8) là hậu nghiệm và không dùng làm kiểm định.

## 8. Phần chưa được doanh nghiệp xác nhận

Ngưỡng ở mục 4 và quy trình đích (RACI) do nhóm đề xuất, đã gửi BKplusSoft trong phiếu xác nhận (`docs/bkplussoft_xac_nhan.md`, mục E4–E6). Nếu doanh nghiệp đề xuất khác trước phiên đầu tiên, ghi ở mục 9 và tạo mã băm mới.

## 9. Nhật ký

| Ngày | Loại | Nội dung | Mã băm hoặc commit |
|---|---|---|---|
| 14/12/2026 | Khóa | Bản đầu | `preregistration_2026-12-14.sha256` |
