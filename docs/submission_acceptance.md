# Nghiệm thu bản nộp TT6 và điều kiện chấm lại

Điều kiện nghiệm thu dưới đây căn cứ vào hồ sơ có thể kiểm tra. Bản nộp dùng biên bản đã nhận để mô tả hiện trạng và dùng thử có hỗ trợ. Số đo tác động với reviewer người ghi NA. Mục phân công đối chứng dành cho nghiên cứu tiếp theo.

| Tiêu chí | Bằng chứng hiện có | Việc xác minh tiếp | Phụ trách |
|---|---|---|---|
| 1. Tài liệu | 11 truy vấn, 417 lượt thu về, 352 tiêu đề sau bỏ trùng và 48 mục cuối. Lượt rà thứ hai do agent thực hiện trên mẫu 30, đồng thuận 19/30. | Rà độc lập bằng người theo phiếu sẵn có và lưu phân xử. | Chí, Mẫn, Phương |
| 2. Hiện trạng và RQ | Ba RQ, B01–B06, biên bản 15/12 và 23/12, số tổng hợp QA. | Ghi rõ C7, nguồn log QA và chuỗi sự kiện còn thiếu trong bản nộp. | Chí, Phương |
| 3. Thử công cụ | PR100 và API held-out có lệnh tái lập, đầu ra AI pilot đã lưu | Chạy nghiệm thu trên bản khóa, log import → xác nhận → kiểm chứng → phiên con, báo lỗi và timeout theo nhánh | Mẫn, Nhật Minh, Đạt, Hoàng và phụ trách S09 |
| 4. Đo lường | DSR, quy tắc chấm, cổng phê duyệt và mẫu phân tích | Khóa giao thức, cân bằng A/B, nhãn độc lập và phân xử trước khi mở kết quả, phân tích độ nhạy theo reviewer và PR | Phương, Mẫn, Chí |
| 5. Doanh nghiệp | Biên bản dùng thử có hỗ trợ, hồ sơ BKPLUS-20261208-B, snapshot GitHub và [so sánh phân luồng B03](../Experiments/industrial_replay/README.md). | Tái lập theo SHA, giải thích sai lệch ở panel và ngưỡng hòa vốn theo giả định. Tác động với reviewer người ghi NA. | Chí điều phối, cả nhóm thực hiện |

## Phân công đối chứng cho nghiên cứu tiếp theo

Sau khi doanh nghiệp duyệt mẫu, tạo CSV metadata gồm 12 PR thật, mỗi PR một dòng:

```csv
pr_id,base_sha,head_sha,ticket_ref,language,difficulty
```

Dùng mã bí danh cho reviewer và ticket. Xáo trộn thứ tự bốn bí danh trước khi chạy, ghi cách xáo trộn vào giao thức. Công cụ phân tầng theo ngôn ngữ và độ khó, chia thành hai khối, xuất 48 phiên với hai lượt A và hai lượt B mỗi PR. Kiểm tra danh sách trước khi khóa và cấp cho mỗi reviewer các dòng được phân công. Oracle dùng nơi lưu riêng.

```sh
python3 Experiments/prepare_human_pilot.py approved-prs.csv R01 R02 R03 R04 > assignments.csv
```

Ghi kết quả vào biểu mẫu của [giao thức](bkplussoft_human_protocol.md) và áp dụng [kế hoạch phân tích](analysis_plan.md). Kết quả reviewer AI hiện có tiếp tục được báo trong nghiên cứu khả thi. Với dữ liệu người, ghi rõ bao nhiêu phiên được phân công, hoàn tất và chấm được.

## Trình tự khi có đợt đối chứng mới

1. Tuần 1. Xin xác nhận BKplusSoft. Chốt phạm vi, ticket, phiên bản công cụ, phân công và tên thành viên S09 theo danh sách lớp.
2. Tuần 2. Diễn tập ngoài mẫu, chạy nghiệm thu, thu phiên A/B và log quyết định. Hai người chấm độc lập và khóa oracle.
3. Tuần 3. Phân tích theo RQ, chốt kết luận theo dữ liệu và đồng bộ PDF. Kiểm tra số liệu, log công cụ, quyền chia sẻ và khả năng truy nguyên về head SHA.
