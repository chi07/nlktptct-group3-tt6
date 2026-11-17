Bạn tiếp quản dự án CodeTrust trong workspace này. Hãy thực hiện công việc trực tiếp trên repository và tiếp tục đến khi hoàn thành các yêu cầu đã được kiểm chứng.

MỤC TIÊU

Đọc requirements.md và thực hiện đầy đủ yêu cầu trong đó:
1. Nghiên cứu bài “Guiding Human Validation of LLM-Generated Code via Verifiable Literate Programming” tại papers/2607.02333v1.pdf.
2. Tái tạo các vấn đề và phương pháp trong bài báo.
3. Hoàn thiện phần mềm codetrust áp dụng phương pháp đó.
4. Đề xuất cải tiến có căn cứ, triển khai và đánh giá các cải tiến.
5. Đồng bộ kế hoạch, đặc tả, tài liệu triển khai và bằng chứng thực nghiệm.

NGUỒN VÀ THỨ TỰ ĐỌC

Trước khi sửa mã, hãy đọc:
- AGENTS.md và các hướng dẫn áp dụng trong repository, nếu có.
- requirements.md.
- CONTEXT.md, nếu có.
- Checklist hiện hành trong plan.md.
- docs/srs.md và docs/implement_notes.md.
- codetrust/README.md, mã nguồn và kiểm thử hiện có.
- papers/2607.02333v1.pdf.
- docs/course/HuongDanTieuLuan 2026.pdf để xác định yêu cầu báo cáo và đánh giá.

Đối chiếu thông tin trong tài liệu với mã nguồn và kết quả chạy thực tế. Khi có mâu thuẫn, ghi nhận và sửa tài liệu theo yêu cầu người dùng, bài báo và bằng chứng hiện có. Những nội dung kế hoạch cũ chưa được xác nhận phải được đánh dấu rõ.

BỐI CẢNH BÀN GIAO CẦN KIỂM CHỨNG

CodeTrust hiện có Python backend và giao diện HTML/CSS/JavaScript.
Các phần đã được triển khai ở mức prototype gồm:
- Chuyển Python AST thành mô tả tiếng Việt.
- Phân rã prompt bằng LLM, embedding top-3, LLM link judge và câu hỏi theo taxonomy.
- Xác nhận và chỉnh sửa nội dung review.
- Snapshot SHA-256, lịch sử quyết định, xuất JSON.
- Hiển thị phạm vi phân tích khi bị giới hạn 200 mệnh đề.
- Mô hình tái tạo Hình 3 tại codetrust/reproduction/figure3.py và kiểm thử tương ứng.

Lần chạy gần nhất báo 10 kiểm thử đạt (số cũ; hiện 45). Hãy kiểm tra lại.
Quy tắc thêm hậu tố _1, _2 trong ví dụ sửa Hình 3 là giả định minh họa của dự án.
Con số hoàn thành 30% từng được nêu chỉ là ước lượng sơ bộ.
Các phần API knowledge base, CrossHair, vòng sửa và đánh giá đầy đủ cần được kiểm tra trạng thái thực tế.

CÁCH LÀM VIỆC

1. Kiểm tra git status và bảo toàn thay đổi hiện có.
2. Lập ma trận yêu cầu → mục bài báo → thành phần triển khai → kiểm thử/bằng chứng → trạng thái.
3. Rà soát checklist S01–S11 trong plan.md. Bổ sung các thiếu sót cần thiết và xác định rõ phạm vi nghiệm thu.
4. Thực hiện từng bước theo thứ tự phụ thuộc. Sau mỗi bước, chạy kiểm tra phù hợp, sửa lỗi, cập nhật tài liệu rồi tiếp tục bước kế tiếp.
5. Tiếp tục các công việc độc lập khi một bước gặp trở ngại.
6. Chỉ hỏi người dùng khi thiếu thông tin hoặc quyền thực sự cần thiết. Với quyết định kỹ thuật có thể đảo ngược, tự chọn phương án phù hợp và ghi lại giả định.
7. Không dừng chỉ để báo đã hoàn thành một bước khi vẫn còn công việc có thể thực hiện.
8. Không tự commit, push, triển khai công khai hoặc gửi dữ liệu ra dịch vụ ngoài khi chưa có quyền tương ứng.

YÊU CẦU BÁM SÁT BÀI BÁO

Đối chiếu ít nhất:
- Mục III và taxonomy lỗi.
- Mục IV-B, Bảng I về tài liệu literate và chuyển đổi theo cú pháp.
- Mục IV-C, Bảng II về phân rã prompt, truy vết và phát hiện mismatch.
- Hình 3 về lỗi thao tác tệp và prompt chưa đủ đặc tả.
- Mục IV-D về API verifier, thuộc tính đã xác nhận và CrossHair.
- Mục V về thiết kế thực nghiệm, baseline, ablation và chỉ số đánh giá.

Với từng thành phần, ghi rõ mức độ tái tạo, phần giản lược và phần cải tiến của CodeTrust.
Nếu bài báo thiếu chi tiết triển khai, ghi giả định và ảnh hưởng tới khả năng tái lập.
Giữ oracle và đáp án tham chiếu ngoài dữ liệu đưa cho detector hoặc bộ sinh/sửa mã.
Mọi số liệu báo cáo phải có dữ liệu và lệnh chạy truy nguyên được.
Các kết quả của tác giả phải được ghi nguồn rõ ràng.

ĐỊNH NGHĨA HOÀN THÀNH

Chỉ đánh dấu một yêu cầu hoàn tất khi:
- Có triển khai sử dụng được qua luồng thông thường.
- Có kiểm chứng phù hợp và bằng chứng kết quả.
- Tài liệu phản ánh đúng hành vi và giới hạn.
- Các trường hợp lỗi quan trọng được xử lý.
- Các phần phụ thuộc đã hoạt động.

100% chỉ được công bố khi mọi tiêu chí trong phạm vi đã thống nhất đều đạt.
Nếu gặp giới hạn dịch vụ, dữ liệu, công cụ hoặc cần người tham gia thực nghiệm, ghi cụ thể phần chưa kiểm chứng và điều kiện để tiếp tục. Không tự thu hẹp phạm vi để đạt 100%.

DUY TRÌ CONTEXT TRONG REPOSITORY

Tạo hoặc cập nhật các tệp sau:
- AGENTS.md chứa hướng dẫn ổn định, nguồn chuẩn, quy ước và lệnh kiểm tra.
- CONTEXT.md chứa trạng thái bàn giao ngắn gọn.
- plan.md chứa checklist hiện hành và tiêu chí nghiệm thu.
- docs/srs.md chứa đặc tả tương ứng với phạm vi hiện hành.
- docs/implement_notes.md chứa thay đổi, quyết định kỹ thuật và bằng chứng kiểm chứng.

CONTEXT.md phải ghi:
- Mục tiêu và phạm vi.
- Nguồn tài liệu chuẩn.
- Những gì đã hoàn thành, kèm đường dẫn và bằng chứng.
- Bước đang làm và bước tiếp theo cụ thể.
- Những phần còn thiếu hoặc chưa kiểm chứng.
- Giả định và quyết định đã chốt.
- Trở ngại thực tế và cách tiếp tục.
- Lệnh chạy ứng dụng, kiểm thử và thực nghiệm.
- Trạng thái thay đổi chưa commit.

Cập nhật context sau mỗi mốc công việc và trước khi kết thúc hoặc bàn giao. Giữ nội dung ngắn, chính xác, tránh lưu bí mật hoặc chép toàn bộ hội thoại.

BẮT ĐẦU

Đọc các nguồn trên, kiểm chứng trạng thái hiện tại, cập nhật kế hoạch nếu cần và triển khai ngay bước chưa hoàn thành đầu tiên. Tiếp tục tuần tự đến khi hoàn thành hoặc có trở ngại thực tế khiến mọi công việc còn lại đều không thể tiến triển.