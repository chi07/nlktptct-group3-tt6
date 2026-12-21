# Câu hỏi nghiên cứu, hiện trạng và quy trình

| Câu hỏi nghiên cứu | Khảo sát hiện trạng thu gì? | Thực nghiệm cần đo gì? |
|---|---|---|
| **RQ1.** Mệnh đề từ AST và liên kết truy vết có chỉ đúng tệp, dòng thực hiện từng tiêu chí chấp nhận không? | Vị trí lưu tiêu chí, cách reviewer tìm bằng chứng, mức độ dễ tìm và thời gian review tự ước lượng. S04, S06–S07, I01–I03. | Khớp bộ ba tiêu chí, tệp, dòng với nhãn chuẩn. Báo precision/recall liên kết, tỷ lệ định vị đúng và thời gian tới vị trí đúng theo A/B nếu có pilot người. |
| **RQ2.** Câu hỏi và nhận xét theo bảy loại sai lệch của VLP phát hiện được bao nhiêu sai lệch thật, với bao nhiêu báo nhầm? | Mức dùng AI, số lần hỏi lại, ví dụ sai lệch và cách xử lý. S05, S09–S10, I02, I04, I06. | Chấm TP/FP/FN theo tiêu chí hoặc cặp PR và loại lỗi trên tập đã gán nhãn. Công bố rõ đơn vị, số ca chưa chấm được và số ca lỗi công cụ. |
| **RQ3.** Kiểm tra API theo phiên bản và CrossHair trên hợp đồng đã duyệt tìm được lỗi nào, và kết quả có tái lập trên bản sửa không? | Test/CI hiện dùng, cách xác nhận lại sau sửa, quyền approve/merge và giới hạn dữ liệu. S08, S11–S12, I03, I05–I07. | Báo số tiêu chí viết được hợp đồng trên tổng đủ điều kiện. Ghi kết quả từng kiểm tra trước/sau sửa theo SHA, gồm phản ví dụ, không tìm thấy trong lượt chạy, timeout, lỗi và không hỗ trợ. |

Câu trả lời khảo sát dùng để mô tả bối cảnh và chọn phép đo. Kết quả A/B và dữ liệu chạy verifier dùng để đánh giá CodeTrust.

## Điểm xuất phát của phần hiện trạng

Hồ sơ báo cáo đã ghi nhận metadata của 32 PR mẫu trên hai kho Python và TypeScript, với tiêu chí được dựng từ tiêu đề PR. Khi có phản hồi doanh nghiệp, bổ sung cửa sổ khảo sát, phạm vi theo vai trò, nguồn tiêu chí và các bước có xác nhận. Bảng quy trình hỏi mở từng bước, nên giữ cả ngoại lệ và đường vòng xảy ra trong thực tế. Nếu đề xuất chèn CodeTrust, trình bày vị trí đó dưới mục quy trình dự kiến riêng.

Nguồn đối chiếu [báo cáo §1.3, §3.6–3.7 và §4.11](../../../Report/LaTeX/report.tex), [kế hoạch phân tích pilot](../../../docs/analysis_plan.md) và [VLP §IV-C–D, Bảng II](../../../Paper/Supplementary/2607.02333v1.pdf).
