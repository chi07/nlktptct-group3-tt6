# Tài liệu liên quan đến đánh giá CodeTrust

## Từ khóa và nhật ký tìm kiếm

| Nhóm | Từ khóa tiếng Anh | Từ khóa tiếng Việt |
|---|---|---|
| Yêu cầu | requirements clarification | Làm rõ yêu cầu |
| Ý định | intent formalization | Hình thức hóa ý định |
| Nối yêu cầu với mã | requirements-to-code traceability | Truy vết yêu cầu tới mã |
| Mã do AI sinh | LLM-generated code validation | Xác nhận mã do mô hình sinh |
| Phản hồi | human-in-the-loop code generation | Sinh mã có phản hồi người dùng |
| Rà soát | modern code review / pull request review | Rà soát pull request |
| Công nghiệp | AI coding assistant field experiment | Thực nghiệm trợ lý lập trình tại doanh nghiệp |
| Kiểm chứng | symbolic execution / API misuse detection | Thực thi ký hiệu và phát hiện dùng sai API |

Ngày 07/12/2026, tìm theo chủ đề trên web và ưu tiên bản tác giả, DOI, arXiv, ACM/IEEE và trang công bố của tổ chức thực hiện. Các cụm tìm đã dùng gồm `modern code review Google Microsoft`, `ClarifyGPT TiCoder PInG`, `CodeReviewer automating code review large-scale pretraining`, `AI coding assistant enterprise randomized trial` và `design science research methodology Peffers`. Bổ sung bài VLP từ bản PDF nhóm đã lưu.

Tiêu chí đưa vào gồm công trình đề xuất hoặc đánh giá phương pháp liên quan trực tiếp tới phát hiện sai lệch, tương tác xác nhận, công cụ review, hoặc có quan sát tại doanh nghiệp. Loại bài phổ thông, nguồn thứ cấp, tài liệu trùng giữa DOI và arXiv, công trình chỉ bàn về sinh mã mà thiếu thiết kế đo liên quan. Giữ nghiên cứu nền tảng trước 2022 khi có dữ liệu trực tiếp từ doanh nghiệp. Chọn **12 công trình** dưới đây. Đây là rà soát có định hướng. Lượt tìm trả kết quả xếp hạng, chưa thu được tổng số truy vấn theo từng cơ sở dữ liệu và số loại ở từng vòng.

## Kết quả và khả năng áp dụng

| Công trình | Phương pháp và dữ liệu | Kết quả hoặc đóng góp chính | Áp dụng cho BKplusSoft |
|---|---|---|---|
| [VLP](../Paper/Supplementary/2607.02333v1.pdf) | AST, top-k và LLM judge, câu hỏi xác nhận, CrossHair. BigCodeBench, QuantCodeEval và nghiên cứu người dùng | Kết hợp diễn giải, truy vết và kiểm chứng | Nền tảng RQ1–RQ3, phân loại theo §IV-C Bảng II |
| [TiCoder, 2024](https://arxiv.org/abs/2404.10100) | Kiểm thử sinh từ yêu cầu, 15 lập trình viên và đánh giá ngoại tuyến | Hỗ trợ xác nhận ý định bằng ca kiểm thử | Dùng ca biên làm bằng chứng review |
| [ClarifyGPT, 2024](https://doi.org/10.1145/3660810) | Phát hiện kết quả không nhất quán rồi hỏi làm rõ yêu cầu | Dùng phản hồi để cải thiện yêu cầu trước khi sinh mã | Hỏi về tiêu chí còn mơ hồ trước khi chốt hợp đồng |
| [PInG, 2025](https://github.com/NecoraNyaru/PInG) | Chú thích từng dòng và tương tác hai chiều | Gắn phản hồi vào vùng mã tương ứng | So sánh mức chi tiết của mệnh đề theo diff |
| [CodeReviewer, 2022](https://arxiv.org/abs/2203.09095) | Tiền huấn luyện trên diff và review mã nguồn mở từ chín ngôn ngữ | Benchmark cho chất lượng thay đổi, sinh comment và sửa mã | Đối chiếu comment review theo diff với câu hỏi neo vào yêu cầu |
| [Code review ở Microsoft, 2013](https://www.cabird.com/pubs/bacchelli2013eoc.pdf#page=1) | Khảo sát, quan sát và phân tích review công nghiệp | Hiểu thay đổi và chuyển giao kiến thức là phần quan trọng của review | Đo khả năng hiểu và định vị, ngoài đếm lỗi |
| [Code review ở Google, 2018](https://research.google/pubs/modern-code-review-a-case-study-at-google/) | Phỏng vấn, khảo sát, log 9 triệu thay đổi | Mô tả quy trình review nhẹ và cách tổ chức | Kết hợp nhật ký PR và phỏng vấn cho khảo sát AS-IS |
| [RovoDev, 2026](https://arxiv.org/abs/2601.01129) | Đánh giá trực tuyến trợ lý review tại Atlassian | Cung cấp ví dụ đánh giá review có LLM tại doanh nghiệp | Ghi độ hữu ích của nhận xét và kiểm soát nhiễu |
| [Cui và cộng sự, 2026](https://doi.org/10.1287/mnsc.2025.00535) | Ba thí nghiệm ngẫu nhiên tại doanh nghiệp với 4.867 lập trình viên | Số tác vụ hoàn thành tăng trong phân tích gộp | Đo độc lập thời gian review thay vì dùng năng suất lập trình thay thế |
| [Paradis và cộng sự, 2025](https://doi.org/10.1109/icse-seip66354.2025.00060) | Thử nghiệm ngẫu nhiên trong môi trường doanh nghiệp | Ước lượng tác động tới thời gian phát triển | Cân bằng nhiệm vụ và kinh nghiệm khi đo thời gian |
| [Peng và cộng sự, 2023](https://arxiv.org/abs/2302.06590) | Thí nghiệm Copilot với bài triển khai HTTP server | Minh họa đo thời gian trên cùng một nhiệm vụ | Dùng làm đối chiếu thiết kế, ghi giới hạn chuyển sang review |
| [Peffers và cộng sự, 2007](https://doi.org/10.2753/MIS0742-1222240302) | Phương pháp Design Science Research | Sáu hoạt động từ xác định vấn đề đến truyền đạt | Cấu trúc hóa chu trình xây dựng và kiểm tra CodeTrust |

Hai bài Tool-Guided Repair và HyTri trong repo cung cấp bối cảnh sửa mã và triage. Các nghiên cứu về review theo diff và làm rõ yêu cầu ở trên gần với đơn vị đánh giá của CodeTrust hơn. Hiệu quả từ công trình khác không được dùng làm ước lượng hiệu quả tại BKplusSoft.

## Từ nguồn đến quyết định và phép đo

| Nguồn | Quyết định cho CodeTrust | Điều kiện và bằng chứng cần ở BKplusSoft |
|---|---|---|
| VLP §IV-B–C, Bảng I–II | Neo mệnh đề vào SHA và dòng diff. Dùng câu hỏi tại chỗ có sai lệch khả dĩ. | Kiểm tra có tiêu chí truy nguyên từ ticket. Đo định vị đúng và thời gian đến bằng chứng đúng theo RQ1. |
| VLP §IV-D và §V-F | Kiểm chứng thuộc tính đã xác nhận. Tách ablation của dữ kiện phiên bản khỏi đo hiệu quả review. | Ghi tỷ lệ tiêu chí lập được hợp đồng, bằng chứng tăng thêm, timeout và unsupported theo RQ3. |
| Microsoft và Google, modern code review | Dùng quy trình review đang vận hành làm baseline, ghi tìm ngữ cảnh và vòng trao đổi. | Xác nhận bằng phỏng vấn và nhật ký được duyệt. Tách thời gian xử lý của reviewer khỏi thời gian PR chờ. |
| TiCoder và ClarifyGPT | Chuẩn bị ca biên và hỏi làm rõ đặc tả khi bằng chứng chưa đủ. | Ghi bao nhiêu nhận xét có bằng chứng và bao nhiêu lượt phải hỏi lại theo RQ2. |
| Peffers và cộng sự | Nối vấn đề thực tế với thiết kế, phép đo và điều kiện phủ định giả thuyết. | Chốt ngưỡng ý nghĩa với đơn vị trước pilot. Báo kết quả âm tính cùng giới hạn hiệu lực. |

Khi cập nhật lượt tìm, lưu từng dòng theo mẫu `ngày | cơ sở dữ liệu | truy vấn nguyên văn | số tìm thấy | số sau bỏ trùng | số giữ | lý do loại | liên kết`. Số không còn truy nguyên được ghi NA. Nhật ký ngày 07/12 là rà soát có định hướng.

## Rà soát có thể lặp lại trên bộ PDF trong repo

Phạm vi bổ sung là toàn bộ ba PDF trong `Paper/Supplementary/` tại lần rà soát ngày 08/12/2026. Đây là rà soát hồ sơ cục bộ. Có 3 tài liệu đầu vào, 0 trùng, 3 giữ. Dùng tiêu chí: mô tả một bước trong luồng CodeTrust hoặc một đối chứng thiết kế liên quan đến sửa mã hay triage theo thay đổi.

| PDF | Vị trí và nội dung giữ | Quyết định áp dụng |
|---|---|---|
| [VLP](../Paper/Supplementary/2607.02333v1.pdf) | §IV-B và Bảng I về dịch cú pháp. §IV-C và Bảng II về truy vết và phân loại. §IV-D về verifier. §V-A–F về thiết kế đánh giá. | Nguồn trực tiếp cho chuỗi diễn giải, truy vết, xác nhận và kiểm chứng. Pass@1 chỉ là kết quả tham chiếu của thiết kế sinh mã. |
| [Tool-Guided Retrieval-Augmented Repair](../Paper/Supplementary/2607.21641v1.pdf) | Tóm tắt và phần phương pháp về vòng sửa mã C có tín hiệu công cụ. | Đối chiếu ý tưởng dùng tín hiệu kiểm tra để đề xuất bản sửa. Giữ SHA, diff và hợp đồng cố định khi kiểm tra lại. Giới hạn chuyển giao do ngôn ngữ, nhiệm vụ và đơn vị đo khác nhau. |
| [HyTri](../Paper/Supplementary/3832783.3837467.pdf) | Tóm tắt và phần phương pháp về triage lỗi CI bằng lập luận ngữ nghĩa và quy kết thay đổi. | Đối chiếu cách ưu tiên vị trí thay đổi. Đánh giá riêng việc định vị trong diff và việc kết luận hành vi đáp ứng tiêu chí. |

Các số liệu của nhật ký tìm web cũ chưa đủ để phục dựng từng vòng sàng lọc. Dùng ba PDF trên như bộ nguồn cục bộ đã xác định. Danh sách 12 công trình là rà soát có định hướng bổ sung.
