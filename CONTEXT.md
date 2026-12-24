# Bàn giao CodeTrust

- Bộ pilot reviewer người nằm ở [Industrial_Evaluation/Pilot](Industrial_Evaluation/Pilot/human-review/README.md). Panel agent PR100 và PR-hard nằm ở [Experiments/raw_results](Experiments/raw_results/agents-review/README.md). Chạy lại hai bộ chấm trên bản sao cục bộ cho kết quả tổng hợp khớp.

- Phân tích hồ sơ doanh nghiệp bổ sung so sánh chính sách B03 trên 32 PR và panel 12 PR trùng mẫu. B và đồng thuận A/B/C* phân luồng giống nhau. Trên panel, hai trong bốn tiêu chí được đồng thuận báo đạt có nhãn oracle không đạt. Dùng thử có hỗ trợ dẫn biên bản 23/12, hiệu quả với reviewer người ghi NA. [Tái lập](Experiments/industrial_replay/README.md).

- Bản cập nhật theo hai phiếu góp ý đưa baseline từ khóa lên slide PR100, ghi precision ở panel AI và bổ sung phép thử chú giải thuật ngữ tại B03. Trên 20 getter tổng hợp, tiêu chí tiếng Việt đúng hạng nhất 1/20, thêm thuật ngữ đúng đạt 20/20 và dùng thuật ngữ lệch đạt 0/20. Phạm vi kết luận doanh nghiệp là khảo sát, số tổng hợp được dẫn nguồn và dùng thử có hỗ trợ. [Đối chiếu góp ý](REVIEW_RESPONSE.md#nội-dung-chốt-theo-hai-phiếu).

- Bản xử lý góp ý 21/12 đã đồng bộ PDF báo cáo, bài báo, slide và giải trình 48 mã phiên. Đối chứng PR100 cho recall khớp dòng 81,25% với tìm từ khóa trong diff và 50,0% với mệnh đề CodeTrust. Bản sao cài mới cùng máy đạt 187/187 và tái lập offline. Ngày 23/12 thêm từ điển miền cho truy vết tiếng Việt (191/191 kiểm thử) và gói pilot người trên PR100 tại `Experiments/pilot_pr100/` (chưa có dữ liệu người tham gia). Xem [giải trình](REVIEW_RESPONSE.md) và [nghiệm thu](docs/assessment_evidence.md).

- Báo cáo đã làm rõ giới hạn bảo mật: doanh nghiệp bàn giao biên bản xác nhận. Kết quả QA dẫn nguồn theo biên bản, kết quả kỹ thuật truy nguyên từ dữ liệu nhóm, còn CSV RV chỉ phục vụ kiểm tra cách chấm.

CodeTrust chuyển phương pháp VLP sang rà soát PR theo base/head SHA và vùng diff. Luồng hiện tại gồm AST, mệnh đề, truy vết, xác nhận của người rà soát và kiểm chứng. Sau khi sửa, phiên con chạy lại cùng hợp đồng. Xem [đóng góp](README.md#đóng-góp-có-bằng-chứng), [đặc tả](docs/srs.md) và [ghi chú triển khai](docs/implement_notes.md).

- [README](README.md) dẫn tới PDF báo cáo, bài báo, slide, khảo sát và hướng dẫn chạy.
- [REPRODUCE](REPRODUCE.md) và [gói thực nghiệm](Experiments/README.md) là điểm vào để kiểm tra các phép đo.
- [Báo cáo tiểu luận](Report/Bao_cao_tieu_luan.pdf) đã cập nhật hồ sơ ký ngày 23/12, kết luận RQ và phụ lục đối chiếu RV. Nguồn ở [LaTeX](Report/LaTeX/report.tex).
- [Giải trình](docs/Giai_trinh_TT6.pdf) ghi kết quả xác minh hồ sơ RV. CSV chỉ dùng thử bộ chấm.
- [Phiếu chốt bản nộp](docs/submission_it5440.md) ghi các mục cần xác nhận. Mẫu ký và bản nhận về nằm trong thư mục cục bộ `Industrial_Evaluation/Confirmation/BKplusSoft-local/` được Git bỏ qua.

Xem [checklist hiện hành](plan.md) để tiếp tục. Các mốc cũ có trong lịch sử Git.

**Phạm vi bản nộp.** Hồ sơ gốc và mẫu ký nằm ở đường dẫn cục bộ đã khai báo trong `.gitignore`. Git chứa bảng tổng hợp, giải trình, các bản PDF nộp và mã tái lập.

- Kiểm tra 12 ca PR-hard và chạy lại bộ thu. Báo cáo ghi thời lượng 7,213–254,504 giây và phân biệt cờ log với kết quả chấm. Ngưỡng 10 giây chưa được hiệu chỉnh.

- Bản báo cáo dùng biên bản BKplusSoft 23/12 và kết quả PR-hard 24/12 theo phạm vi từng minh chứng. RQ3 người chưa đủ dữ liệu. Bảng tự đánh giá theo năm tiêu chí của phiếu lần 2 nằm ở REVIEW_RESPONSE.md.

- Đối chiếu commit eb2585c và e1c39c2 của chi07, cập nhật phụ lục báo cáo và CONTRIBUTIONS.md về phần phát triển, kiểm thử và rà soát tính năng của Phạm Văn Chí.
