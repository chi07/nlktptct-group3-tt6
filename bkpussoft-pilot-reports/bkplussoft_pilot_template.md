# Phiếu thu thập và chấm pilot CodeTrust tại BKplusSoft

Trạng thái ban đầu: chờ dữ liệu. Điền `NA` kèm lý do cho trường chưa đo. Chỉ chốt kết quả sau khi đối soát từng dòng với nguồn bằng chứng.

## Phạm vi và phê duyệt

| Trường | Giá trị điền |
|---|---|
| Mã đợt đo, ngày, điều phối viên | |
| Kho/bộ phận bằng bí danh, cửa sổ thu thập, tiêu chí lấy mẫu | |
| Xác nhận cho phép sử dụng dữ liệu, phạm vi chia sẻ và thời hạn lưu | |
| Đồng ý tham gia, quyền rút lui, đầu mối liên hệ | |
| Phiên bản CodeTrust, SHA, Python/Node/CrossHair, cấu hình máy | |
| Cấu hình B/C, tên và phiên bản mô hình, endpoint nội bộ đã duyệt | |
| Thư mục lưu bằng chứng và người giữ oracle | |

Thông báo cho người tham gia về mục tiêu, thời lượng và dữ liệu lưu. Dùng mã reviewer thay tên. Lưu ánh xạ danh tính và oracle ở khu vực có quyền riêng. Chế độ C dùng mô hình cục bộ theo mặc định. Nếu chế độ C không khả dụng, ghi lý do và báo cáo A/B.

## Hiện trạng và quy trình

| Chỉ số (cửa sổ đề xuất 4–8 tuần) | Giá trị và mẫu số | Nguồn và cách tính |
|---|---|---|
| PR/tuần và dòng thay đổi trung vị | | PR được tạo theo tuần, cộng dòng thêm và xóa |
| Thời gian mở tới lần approve đầu, trung vị và P75 | | Timestamp hệ thống. Báo riêng PR chưa approve |
| Số vòng review và comment mỗi PR | | Sự kiện review, ghi quy tắc gộp theo vòng |
| PR có mã AI tạo | | Nhãn báo cáo hoặc ước lượng khảo sát, ghi rõ nguồn |
| Lỗi lọt sau merge | | Issue liên kết SHA, ghi số PR theo dõi và thời hạn |

Phỏng vấn 4–6 người theo vai trò BA, dev, reviewer, tester và trưởng nhóm nếu có. Hỏi cách ghi tiêu chí chấp nhận, một lỗi lọt điển hình, các bước và thời gian review, cách xác định phần mã AI, chính sách dữ liệu và điểm có thể tích hợp công cụ. Với mỗi câu trả lời lưu mã nguồn, chủ đề, đoạn dẫn đã ẩn danh và ngoại lệ.

**AS-IS cần xác nhận**  
`[Vai trò] tiếp nhận yêu cầu → [vai trò] mở PR → [vai trò] review → [vai trò] test → [vai trò] duyệt`  
Điền hệ thống sử dụng, đầu vào, đầu ra, thời lượng, nhánh sửa lại và bằng chứng cho từng bước.

**TO-BE đề xuất**  
BA chốt tiêu chí → dev ghi phạm vi AI và SHA → reviewer đối chiếu diff/mệnh đề và xác nhận → phê duyệt kiểm chứng → xử lý phản ví dụ → recheck cùng hợp đồng → lưu bằng chứng và quyết định.

## Phân công A/B/C

- A đọc diff và yêu cầu với công cụ hiện hành. B thêm CodeTrust cục bộ. C thêm CodeTrust với mô hình được duyệt. Giữ phạm vi yêu cầu, quyền truy cập và môi trường tương đương giữa phiên.
- Mục tiêu 6 reviewer, phân tầng kinh nghiệm. Chọn ba bộ X/Y/Z, mỗi bộ ba PR khác nhau và cân bằng độ khó, ngôn ngữ, tỷ lệ sạch khi có thể. Mỗi reviewer đọc 9 PR, không gặp lại cùng PR. Thử trước với ca ngoài mẫu và khóa phân công. Thời hạn 15 phút/PR, giữ các phiên hết giờ và gắn cờ.
- Bảng dưới cân bằng chế độ và bộ PR theo vị trí, đồng thời cân bằng chế độ theo bộ PR. Ghi điều chỉnh nếu số reviewer hoặc PR ít hơn dự kiến.

| Reviewer | Lượt 1 | Lượt 2 | Lượt 3 |
|---|---|---|---|
| R01 | X/A | Y/B | Z/C |
| R02 | X/A | Y/C | Z/B |
| R03 | Y/B | Z/A | X/C |
| R04 | Z/B | X/C | Y/A |
| R05 | Y/C | Z/A | X/B |
| R06 | Z/C | X/B | Y/A |

## Biểu mẫu dữ liệu

**Danh mục PR** (một dòng mỗi PR)

| PR ID | Bộ | Base SHA | Head SHA | Ngôn ngữ | Số file/dòng | Nguồn tiêu chí | Phạm vi AI và nguồn xác nhận | Trạng thái cấp quyền |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

**Oracle riêng** (một dòng mỗi lỗi hoặc một dòng xác nhận PR sạch)

| PR ID | Oracle ID | Yêu cầu | Nhãn Bảng II hoặc sạch | Tệp/dòng | Bằng chứng và ca phản ví dụ | Nhãn độc lập 1/2 | Phán quyết |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

**Phiên review** (một dòng mỗi reviewer × PR)

| Reviewer ID | PR ID | Lượt/chế độ | Bắt đầu/kết thúc | Giây review chủ động | Giây định vị | Đúng/tổng tiêu chí định vị | Approve/sửa/hết giờ | Lỗi hệ thống/loại trừ |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

**Phát hiện và kiểm chứng** (một dòng mỗi phát hiện hoặc lần chạy)

| Reviewer/PR/chế độ | Finding ID | Loại và tệp/dòng | Oracle ID khớp | TP/FP/FN/không chấm | Nguồn (review/API/CrossHair) | Hợp đồng, trạng thái, giây | Bằng chứng |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Quy tắc chấm và tổng hợp

Hai người gán nhãn độc lập trên cùng tập ứng viên trước khi phân xử. Ghi tỷ lệ đồng thuận và Cohen’s kappa nếu mẫu đủ biến thiên. Với RQ1, một trace đúng phải khớp mã tiêu chí, tệp và ít nhất một dòng trong vùng đã chốt. Với RQ2, ghép một-một theo hành vi, vị trí và loại lỗi. Gộp báo cáo trùng cùng một lỗi, ghi số gộp. Phát hiện ngoài oracle do người chấm độc lập xác minh theo quy tắc khóa trước. Báo cả các ca sạch, phiên thiếu kết quả và lỗi vận hành.

| Chỉ số | A | B | C | Chênh lệch và nguồn |
|---|---|---|---|---|
| RQ1: đúng/tổng tiêu chí, giây định vị, P/R trace | | | | |
| RQ2: TP, FP, FN, P/R/F1 chung và từng loại, thời gian review | | | | |
| RQ3: lỗi thêm so với A trên cùng PR, FP, thời gian verifier, tỷ lệ timeout/unsupported | | | | |
| Trải nghiệm: số người trả lời, trung vị từng câu Likert | | | | |

Tính P = TP/(TP+FP), R = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), mẫu số 0 ghi NA. Báo số đếm cạnh tỷ lệ. Khi đủ mẫu dùng khoảng tin cậy có xét cụm reviewer/PR và phân tích thời gian theo cặp trên trung vị từng reviewer theo chế độ. Với 6 người ưu tiên mô tả hiệu ứng và phân phối, dùng Wilcoxon thăm dò nếu đủ cặp khác 0. Phân biệt thời gian mở đến approve trong log hệ thống với thời gian review chủ động.

Sau mỗi chế độ, chấm 1–5 (1 hoàn toàn không đồng ý, 5 hoàn toàn đồng ý) cho khả năng xác định dòng triển khai, hiểu lý do cần sửa và tự tin vào quyết định. Ghi một điều hữu ích, một trở ngại, một đề nghị cải tiến. Điều phối viên điền kết luận theo từng RQ kèm cỡ mẫu, phạm vi áp dụng, sai lệch giao thức và bằng chứng.

## Rubric kiểm tra chất lượng bằng chứng (đề xuất)

Mỗi mục chấm 0 (thiếu), 1 (một phần), 2 (đủ bằng chứng). Tổng tối đa 10. Ghi tệp nguồn và lý do cạnh điểm. Rubric này dùng để tự kiểm tra hồ sơ pilot.

| Mục | Điều kiện đạt 2 | Điểm /2 | Bằng chứng |
|---|---|---|---|
| Quyền, phạm vi và hiện trạng | Có duyệt dữ liệu, đồng ý tham gia, mẫu baseline có nguồn và AS-IS đã xác nhận | | |
| Thiết kế và oracle | Phân công cân bằng, tiêu chí lấy mẫu, oracle khóa và gán độc lập | | |
| Thực hiện và tái lập | Có SHA, cấu hình, nhật ký phiên và trạng thái thiếu/lỗi | | |
| Đo và báo cáo theo RQ | Công thức và mẫu số rõ, chênh lệch theo chế độ, bằng chứng tới từng ca | | |
| Diễn giải và TO-BE | Nêu phạm vi áp dụng, giới hạn, quyết định áp dụng và người xác nhận | | |
