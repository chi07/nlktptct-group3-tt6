# Hướng dẫn thu dữ liệu hiện trạng tại BKplusSoft

## Mẫu tin nhắn gửi doanh nghiệp

> Chào anh/chị, nhóm 3 đang tìm hiểu cách BKplusSoft rà soát pull request (PR), gồm cách tìm tiêu chí chấp nhận, xử lý điểm chưa rõ và quyết định khi nào PR đủ điều kiện hợp nhất. Nhờ anh/chị điền phiếu Word đính kèm trong khoảng 7 phút, dựa trên công việc thực tế. Việc tham gia và cung cấp ví dụ là tự nguyện. Anh/chị có thể bỏ qua câu không áp dụng hoặc nhạy cảm. Phiếu dùng mã người trả lời và nhóm tổng hợp theo vai trò cho tiểu luận. Vui lòng trả lại phiếu trước **[hạn]** qua **[kênh nhận riêng]**. Nhờ đầu mối điền thêm mẫu quy trình hiện tại và xác nhận những bước có thể mô tả trong báo cáo.

## Phát và nhận phiếu

1. Chí thống nhất đầu mối, phạm vi nhóm/kho được mô tả, khoảng thời gian thu và nơi nhận riêng. Đề nghị ít nhất một tác giả PR, một reviewer và một tech lead hoặc BA tham gia nếu doanh nghiệp sắp xếp được.
2. Gán mã như `R01` và gửi riêng bản Word. Nếu chuyển sang Forms, giữ mã S01–S12, lựa chọn và mốc thời gian, đồng thời kiểm tra tùy chọn thu email theo thỏa thuận với đầu mối.
3. Mỗi người gửi một phiếu. Nếu có bản cập nhật, xác nhận bản dùng để tổng hợp. Ghi số mời, số phản hồi hợp lệ, số theo vai trò và số trả lời từng câu. Ghi nhận 0 khi người trả lời xác nhận số bằng 0. Để trống ô số nếu thiếu và ghi lý do ở cột ghi chú.
4. Dùng mã tham chiếu như `EV-01` cho trích đoạn được phép. Chỉ chuyển ví dụ đã ẩn danh. Giữ bản gốc và xác nhận ở nơi doanh nghiệp đồng ý.

## Phỏng vấn xác nhận quy trình khoảng 20 phút

Dùng một PR đã ẩn danh để đi theo trình tự thực tế. Hỏi về nhánh trả lại và ngoại lệ nếu có. Một người hỏi, một người ghi. Đọc lại các bước và gửi đầu mối rà phần có thể đưa vào báo cáo.

| Mã | Hỏi | Người phù hợp |
|---|---|---|
| I01 | Ai chốt tiêu chí, ở đâu và tại thời điểm nào? Nếu tiêu chí đổi thì ai cập nhật? | BA, tác giả, reviewer |
| I02 | Khi mở PR cần thông tin gì? Nếu có hỗ trợ AI thì phạm vi được ghi ở đâu? | Tác giả |
| I03 | Reviewer mở tài liệu gì trước, đối chiếu bằng chứng ở đâu và dùng CI/test khi nào? | Reviewer |
| I04 | Kể một lần thiếu ngữ cảnh. Ai hỏi, ai trả lời, dùng kênh nào và khi nào review tiếp? | Reviewer, tác giả |
| I05 | Sau khi cập nhật PR, bước nào làm lại? Ai approve, ai merge, theo điều kiện nào? | Reviewer, tech lead |
| I06 | Nhóm theo dõi lỗi sau merge ra sao? Ví dụ nào có thể mô tả dưới dạng ẩn danh? | Tech lead, reviewer |
| I07 | Công cụ hỗ trợ được phép đọc dữ liệu nào? Ai duyệt ngoại lệ hoặc việc chuyển dữ liệu? | Đầu mối quy trình |

## Chốt kết quả

- Dùng workbook theo đúng loại bản ghi. `Phieu` chứa câu trả lời tự báo cáo. `Quy trinh` chứa các bước đã ghi nhận và trạng thái xác nhận. `Su kien PR` nối mốc PR bằng mã và head SHA hoặc mã phiên bản được duyệt. `Tong hop` ghi mẫu số, nguồn và giới hạn.
- Nếu có quyền dùng log, lấy thời gian từ lúc mở PR đến review đầu hoặc approve bằng các sự kiện có đủ hai mốc. Báo số ca thiếu mốc hoặc còn mở. Thời gian này gồm thời gian chờ. Câu S04 hỏi thời gian thao tác chủ động theo ước lượng.
- Câu số báo trung vị, tứ phân vị và số trả lời hợp lệ. Câu thang 1–5 báo phân bố, câu nhiều lựa chọn báo số người chọn trên số người trả lời. Với nhóm vai trò quá nhỏ, tổng hợp ở mức phù hợp để tránh nhận diện cá nhân.
- Gửi lại bảng quy trình cho đầu mối. Đánh dấu từng bước là đã xác nhận, chờ xác nhận hoặc có ý kiến khác. Nếu chưa thu được dữ liệu, ghi NA cùng lý do trong bản tổng hợp.

Mẫu Excel chuẩn bị sẵn 100 dòng nhập mỗi trang dữ liệu. Nếu thu hơn 100 phiếu, mở rộng vùng đếm tại ô B6 của trang `Tong hop`.
