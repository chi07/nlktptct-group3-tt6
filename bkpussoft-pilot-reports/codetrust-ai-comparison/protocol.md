# Giao thức pilot reviewer AI

Chủ dự án xác nhận AI là reviewer chính thức cho công cụ tự động. Phạm vi gồm toàn bộ 32 PR của hai repo, cố định base/head SHA theo danh mục. Đơn vị đo là một lượt đánh giá một tiêu chí đại diện của một PR trong một chế độ.

## Phân công

| Nhánh đo | Đầu vào | Số lượt |
|---|---|---:|
| A | Tiêu chí và diff | 32 |
| B | Cùng đầu vào A và bằng chứng heuristic của CodeTrust | 32 |
| C* | Cùng đầu vào B và ghi chú ngữ nghĩa do một agent khác tạo | 32 |
| C nguyên bản, đo độ ổn định | Bằng chứng VLP do CodeTrust sinh qua Ollama | 32 lượt thử riêng |

Mỗi nhánh chính có một AI reviewer riêng và bao phủ cùng 32 PR. A, B và C* được chọn làm các nhánh của phép đo AI sau lượt chạy thăm dò, có ghi rõ tính hồi cứu. C nguyên bản được giữ trong kết quả độ ổn định. C* có thêm một agent và được đánh giá với đúng cấu hình đó. Thiết kế này dùng để so sánh vận hành và mô tả kết quả. Cần hoán đổi reviewer và lặp lần chạy để tách hiệu ứng mô hình khỏi hiệu ứng công cụ.

## Oracle và chấm điểm

Hai agent oracle nhận tiêu chí và **toàn bộ cây mã ở head SHA**. Chúng làm việc độc lập với nhau và không xem kết quả các nhánh review. Chỉ khóa tiêu chí khi hai agent đồng thuận, dẫn nguồn hợp lệ ở head SHA và có thể xác nhận từ mã hoặc ca thử. Ca bất đồng hoặc thiếu căn cứ cần một lượt phân xử độc lập. Nếu vẫn chưa đủ bằng chứng thì giữ mở.

- Đo khả năng xác nhận **tiêu chí đạt** trên các oracle đã khóa. TP là dự đoán đạt trùng oracle đạt. FP là dự đoán đạt trên oracle không đạt. FN là oracle đạt mà reviewer kết luận không đạt hoặc thiếu bằng chứng. Báo riêng độ phủ kết luận, số lỗi chạy và độ phủ oracle. Báo NA khi mẫu số bằng 0.
- Đối chiếu vị trí reviewer dẫn với các dòng oracle dẫn ở đúng head. Chỉ số trùng dòng là thước đo nghiêm ngặt cho khả năng định vị. Tách chỉ số này khỏi đánh giá độ đúng của hành vi.
- Chỉ tính chỉ số phát hiện lỗi khi có oracle lỗi phù hợp. Khi tập đo chỉ có ca đạt, báo đúng giới hạn của mẫu. Thời gian review, kiểm chứng CrossHair và các chỉ số không thu được ghi NA.
- Đo ổn định C nguyên bản theo số đầu ra hợp lệ và nhóm lỗi. Kết quả này đứng riêng với bảng đánh giá C*.

## Điều kiện dùng kết quả

Dùng reviewer AI để sàng lọc và tạo bằng chứng cho các PR tự động. Lượt thiếu bằng chứng hoặc lỗi kỹ thuật cần bổ sung context hoặc kiểm thử trước khi quyết định. Kết quả pilot mô tả các tiêu chí được chọn trên hai repo và không suy rộng sang toàn bộ hành vi ứng dụng.
