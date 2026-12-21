# Nghiệm thu bản nộp TT6 và điều kiện chấm lại

Mục tiêu đề xuất là 9,5/10 mỗi tiêu chí. Trạng thái dưới đây căn cứ vào hiện vật có thể kiểm tra. Dữ liệu doanh nghiệp cần lấy từ đợt đo được xác nhận và ghi NA khi chưa có.

| Tiêu chí | Bằng chứng hiện có | Điều kiện để chấm lại ở mức mục tiêu | Phụ trách |
|---|---|---|---|
| 1. Tài liệu | Chín truy vấn, 354 kết quả đã lưu, 36 công trình tổng hợp, sàng lọc độc lập lần hai trên mẫu 30 (đồng thuận 19, phân xử +8) | Ghép nguồn với quyết định và chỉ số triển khai; sàng lọc lần hai đã xong | Chí, Phương |
| 2. Hiện trạng và RQ | Ba RQ, catalog 32 PR mẫu, phiếu phỏng vấn | Biên bản xác nhận của ba vai trò, mẫu ticket/sự kiện đã ẩn danh, baseline có cửa sổ và mẫu số | Chí, Phương, đầu mối BKplusSoft |
| 3. Thử công cụ | PR100 và API held-out có lệnh tái lập, đầu ra AI pilot đã lưu | Chạy nghiệm thu trên bản khóa, log import → xác nhận → kiểm chứng → phiên con, báo lỗi và timeout theo nhánh | Mẫn, Nhật Minh, Đạt, Hoàng và phụ trách S09 |
| 4. Đo lường | DSR, quy tắc chấm, cổng phê duyệt và mẫu phân tích | Khóa giao thức, cân bằng A/B, nhãn độc lập và phân xử trước khi mở kết quả, phân tích độ nhạy theo reviewer và PR | Phương, Mẫn, Chí |
| 5. Doanh nghiệp | Hồ sơ thử khả thi BKPLUS-20261208-B, snapshot GitHub và replay | Đợt đối chứng được duyệt với reviewer người, tiêu chí từ ticket, log từng phiên và nhật ký quyết định, bản thảo có phụ lục tái lập | Chí điều phối, cả nhóm thực hiện |

## Chuẩn bị phân công đối chứng

Sau khi doanh nghiệp duyệt mẫu, tạo CSV metadata gồm 12 PR thật, mỗi PR một dòng:

```csv
pr_id,base_sha,head_sha,ticket_ref,language,difficulty
```

Dùng mã bí danh cho reviewer và ticket. Xáo trộn thứ tự bốn bí danh trước khi chạy, ghi cách xáo trộn vào giao thức. Công cụ phân tầng theo ngôn ngữ và độ khó, chia thành hai khối, xuất 48 phiên với hai lượt A và hai lượt B mỗi PR. Kiểm tra danh sách trước khi khóa và cấp cho mỗi reviewer các dòng được phân công. Oracle dùng nơi lưu riêng.

```sh
python3 Experiments/prepare_human_pilot.py approved-prs.csv R01 R02 R03 R04 > assignments.csv
```

Ghi kết quả vào biểu mẫu của [giao thức](bkplussoft_human_protocol.md) và áp dụng [kế hoạch phân tích](analysis_plan.md). Kết quả reviewer AI hiện có tiếp tục được báo trong nghiên cứu khả thi. Với dữ liệu người, ghi rõ bao nhiêu phiên được phân công, hoàn tất và chấm được.

## Trình tự bàn giao

1. Tuần 1. Xin xác nhận BKplusSoft. Chốt phạm vi, ticket, phiên bản công cụ, phân công và tên thành viên S09 theo danh sách lớp.
2. Tuần 2. Diễn tập ngoài mẫu, chạy nghiệm thu, thu phiên A/B và log quyết định. Hai người chấm độc lập và khóa oracle.
3. Tuần 3. Phân tích theo RQ, chốt kết luận theo dữ liệu và đồng bộ PDF. Kiểm tra số liệu, log công cụ, quyền chia sẻ và khả năng truy nguyên về head SHA.
