# Kế hoạch phân tích pilot reviewer người

**Trạng thái:** Nhóm khóa ngày 14/12/2026 trong [`preregistration_2026-12-14.md`](preregistration_2026-12-14.md), kèm mã băm SHA-256. Ngưỡng còn chờ BKplusSoft xác nhận; thay đổi trước phiên đầu tiên được ghi là sửa đổi trước thu thập, thay đổi sau đó là sai lệch giao thức.

## Thiết kế

- Thiết kế chính: 4 reviewer của BKplusSoft × 12 PR thật có tiêu chí lấy từ ticket. Thiết kế tối thiểu nếu doanh nghiệp chỉ bố trí được hai người: 2 reviewer × 12 PR, 24 phiên, mỗi PR một lượt A và một lượt B.
- Mỗi reviewer xem 6 PR ở chế độ A (quy trình hiện hành) và 6 PR ở chế độ B (thêm CodeTrust cục bộ), thứ tự đối xứng AB/BA. Tổng 48 phiên ở thiết kế chính, 24 phiên ở thiết kế tối thiểu, tối đa 15 phút mỗi phiên.
- Ở thiết kế chính, mỗi PR có bốn lượt, hai A và hai B, do bốn reviewer khác nhau thực hiện. Ở thiết kế tối thiểu, mỗi PR có một lượt A và một lượt B. Không ai xem lại một PR.
- Một lượt diễn tập trên PR ngoài mẫu trước phiên chính thức.
- Oracle: hai người gán nhãn độc lập trên mã tại head SHA, ghi đồng thuận trước phân xử (Cohen's kappa), người thứ ba phân xử. Reviewer và công cụ không thấy oracle.

## Chỉ số và ngưỡng

| RQ | Chỉ số chính | Giả thuyết | Bác bỏ khi |
|---|---|---|---|
| RQ1 | Trung vị `locate_seconds` trên các lượt định vị đúng; tỷ lệ định vị đúng | B giảm ít nhất 20%, tỷ lệ đúng không giảm | Giảm dưới 10% hoặc tỷ lệ đúng giảm quá 5 điểm |
| RQ2 | Recall và precision phát hiện tiêu chí không đạt | Recall tăng ít nhất 0,15, precision ≥ 0,7 | Recall tăng dưới 0,05 hoặc precision < 0,5 |
| RQ3 | Số quyết định đổi đúng/sai sau khi chạy verifier, trên tiêu chí có hợp đồng | ≥ 1 đổi đúng trên 10 tiêu chí, 0 đổi sai | 0 đổi đúng hoặc ≥ 1 đổi sai |

Ngưỡng do nhóm đề xuất, cần đầu mối BKplusSoft xác nhận.

## Phân tích

- Báo số phiên phân công, bắt đầu, hoàn tất, chấm được; lý do mất phiên.
- Thời gian: trung vị và khoảng tứ phân vị theo chế độ; chênh lệch ghép cặp theo reviewer.
- Với 4 cụm reviewer, không báo p-value. Thay vào đó báo phân tích độ nhạy bỏ từng reviewer (leave-one-reviewer-out) và từng PR.
- Phiên hết giờ: tính là không định vị được. Phiên lỗi công cụ: loại và báo riêng.
- Kết quả là thăm dò; kết luận chính thức cần mở rộng mẫu.

## Biểu mẫu

Dùng ba tiêu đề CSV trong [giao thức](bkplussoft_human_protocol.md), Cổng 3.

## Theo dõi vận hành reviewer AI tại BKplusSoft

**Trạng thái:** Giao thức đề xuất cho đợt kế tiếp. Kết quả tại `bkpussoft-pilot-reports/operation-evidence/` là đối chiếu bằng chứng đã lưu.

1. Chọn một cửa sổ thu thập trước khi chạy. Ghi toàn bộ PR đủ điều kiện, lý do loại, nguồn tiêu chí từ ticket và SHA lúc phân luồng. Khóa cấu hình công cụ và phiên bản prompt. Đầu mối ghi phạm vi dữ liệu được phép lưu.
2. Ghi sự kiện từ nguồn gốc tại mỗi bước. Một quyết định theo tiêu chí cần bằng chứng cùng SHA. Nếu head thay đổi, tạo bản ghi mới và liên kết lần trước. Ghi riêng quyết định reviewer, trạng thái GitHub và quyết định merge.
3. So sánh A/B trên cùng bộ PR nếu mục tiêu là ước lượng tác động của CodeTrust. Giữ cùng model, ngân sách, tiêu chí và phạm vi diff. Dùng phiên độc lập, hoán đổi thứ tự cấu hình; nếu một mô hình có tính ngẫu nhiên, ghi seed nếu hỗ trợ và số lần lặp. Người phân xử không xem cấu hình. Đợt trên kho đang vận hành ghi kết quả theo dõi riêng với đối chứng offline.
4. Báo tổng PR, số yêu cầu bổ sung, số có bằng chứng mới hợp lệ, số có quyết định và số còn chờ ở thời điểm chốt. Báo trung vị và P75 của thời gian yêu cầu → nhận đủ và yêu cầu → quyết định trên các ca có hai mốc. Ghi riêng số ca chưa kết thúc. Tỷ lệ hoàn tất bằng chứng lấy số yêu cầu có bằng chứng mới hợp lệ chia số yêu cầu đã gửi trong cùng cửa sổ theo dõi. Báo tỷ lệ khớp oracle và các trường hợp đổi quyết định sau khi xem verifier.

```csv
pilot_id,pr_id,head_sha,criterion_id,criterion_source,arm,event,event_utc,evidence_ref,review_decision,github_review_state,merge_state
```

Giá trị `event` gồm `evidence_requested`, `evidence_received`, `evidence_verified`, `review_decided`, `merge_state_observed`. Trường chưa có để trống trong log và báo NA kèm lý do khi tổng hợp. Hai người kiểm tra độc lập khóa nhãn trước khi xem kết quả đối chứng.

### Phân công cân bằng và quy tắc diễn giải

Chia 12 PR thành hai khối 6 PR có phân bố độ khó và ngôn ngữ gần nhau. Hai reviewer dùng A cho khối thứ nhất và B cho khối thứ hai. Hai reviewer còn lại dùng B cho khối thứ nhất và A cho khối thứ hai. Trong mỗi cặp reviewer, đảo thứ tự hai khối để cân bằng A/B và AB/BA. Khóa thứ tự PR trong mỗi khối sau khi chốt mẫu; reviewer không đọc lại cùng PR. Ghép kết quả theo PR cùng head SHA và kiểm tra độ nhạy khi bỏ từng reviewer hoặc PR. Nếu độ phủ theo khối thay đổi do mất phiên, báo kết quả cả mẫu phân công và mẫu có đủ lượt.

Với mỗi RQ, kết luận báo một trong ba trạng thái: đạt ngưỡng ủng hộ, chạm điều kiện bác bỏ hoặc chưa đủ căn cứ. Mẫu không có tiêu chí không đạt thì recall RQ2 là NA. Mẫu RQ3 dưới 10 tiêu chí có hợp đồng được báo mô tả, chưa áp dụng ngưỡng thành công. Khoảng thời gian RQ1 loại lượt định vị sai khỏi trung vị và vẫn tính chúng vào mẫu số độ đúng. Phân tích hiệu quả theo PR không sử dụng kết quả replay của các ca đã biết oracle làm dữ liệu kiểm định.

## Quy tắc tính đề xuất trước khi khóa đợt người

- RQ1 bắt đầu khi mở diff, kết thúc khi gửi vị trí đầu tiên. Chấm đúng theo tiêu chí, đường dẫn và dòng đã khóa tại cùng SHA. Mỗi reviewer có đủ hai nhánh và trung vị A dương đóng góp một giá trị (A − B)/A từ hai trung vị trên lượt đúng. Báo trung vị các giá trị này và số reviewer hợp lệ. Báo thêm tỷ lệ đúng trên tất cả lượt bắt đầu và phân tích gán 900 giây cho lượt sai hoặc hết giờ. Lỗi công cụ báo riêng và tính thêm kịch bản coi là thất bại.
- RQ2 ghép từng PR theo SHA. Tính TP/FP/FN trên cặp phiên và tiêu chí với lớp dương là không đạt. Thiếu bằng chứng trên ca dương là FN. Precision có mẫu số 0 ghi NA. So sánh cả tỷ lệ từ số đếm gộp và trung bình chênh lệch recall theo PR có ca dương. Giữ các ca cùng họ trong một nhóm khi thử loại từng họ.
- RQ3 lấy quyết định trước và sau khi xem kết quả trên cùng phiên, tiêu chí và SHA. Báo theo lượt và theo số tiêu chí phân biệt. Để tránh đếm lặp, dùng phiên B có thứ tự phân công nhỏ nhất cho mỗi tiêu chí (hòa thì theo mã reviewer), khóa trước khi chạy. Chỉ kết luận theo ngưỡng khi đủ 10 tiêu chí có hợp đồng và hai quyết định. Báo riêng lỗi môi trường, timeout và số phiên thiếu quyết định.
- Ghi SHA của giao thức, danh sách phân công và oracle tại thời điểm khóa, ngày giờ và người xác nhận. Phân tích ghép PR trên panel agent ở báo cáo là phân tích hậu nghiệm.
