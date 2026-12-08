# Tìm kiếm tài liệu có hệ thống (08/12/2026)

Tái lập: `python3 search.py` (cần mạng). Kết quả thô ở `raw/Q*.json`, số đếm ở `counts.csv`, danh sách giữ ở `included.csv`, metadata và tóm tắt của các bài bổ sung ở `selected_meta.json`, `selected_abstracts.json`.

## Nguồn và truy vấn

- arXiv API, trường `abs` (tóm tắt), không giới hạn năm.
- OpenAlex, bộ lọc `title_and_abstract.search` với cùng biểu thức, từ 01/01/2013.
- 9 truy vấn Q1–Q9 theo 8 nhóm từ khóa trong `../related_work.md` (tách "review" thành review dùng LLM và review công nghiệp).

| Mã | Chủ đề | arXiv | OpenAlex |
|---|---|---:|---:|
| Q1 | Làm rõ yêu cầu khi sinh mã | 4 | 6 |
| Q2 | Sinh mã có người trong vòng lặp | 19 | 91 |
| Q3 | Xác nhận/kiểm chứng mã do LLM sinh | 72 | 219 |
| Q4 | Truy vết yêu cầu tới mã bằng mô hình ngôn ngữ | 64 | 293 |
| Q5 | Review mã bằng LLM | 225 | 651 |
| Q6 | Modern code review trong công nghiệp | 10 | 60 |
| Q7 | Thực thi ký hiệu Python với hợp đồng | 2 | 13 |
| Q8 | Phát hiện dùng sai API | 40 | 140 |
| Q9 | Thực nghiệm trợ lý lập trình | 84 | 147 |
| **Tổng** | | **520** | **1.620** |

## Sàng lọc (sơ đồ PRISMA rút gọn)

1. Nhận diện: 2.140 bản ghi (520 arXiv + 1.620 OpenAlex).
2. Lấy 25 bản ghi đầu mỗi truy vấn và nguồn (arXiv theo độ liên quan, OpenAlex theo số trích dẫn): 354 bản ghi.
3. Bỏ trùng theo tiêu đề chuẩn hóa: 305 bản ghi.
4. Sàng lọc tiêu đề theo tiêu chí giữ/loại dưới đây: giữ 23.
5. Bổ sung theo trích dẫn ngược từ bài VLP và các bài đã giữ (snowballing): 5 (TiCoder, PInG, CodeReviewer, Paradis, Peffers).
6. Đưa vào tổng hợp: **28 công trình**.

Tiêu chí giữ: đề xuất hoặc đánh giá phương pháp về (a) làm rõ/xác nhận ý định với mã do LLM sinh, (b) truy vết yêu cầu–mã, (c) review mã có số đo, ưu tiên bối cảnh công nghiệp, (d) kiểm chứng hoặc phát hiện dùng sai API, (e) thực nghiệm đo tác động tại doanh nghiệp, (f) phương pháp luận nghiên cứu thiết kế.

Lý do loại chính: ngoài miền phần mềm (y tế, sinh thái, phần cứng), chỉ đề xuất mô hình sinh mã mà không đo xác nhận của người, chuyên về bảo mật mật mã ngoài phạm vi API thư viện chuẩn, bản trùng giữa arXiv và DOI.

## Giới hạn

- Một người sàng lọc tiêu đề; chưa có người thứ hai kiểm tra độc lập. Nên lấy ngẫu nhiên 30 tiêu đề cho người thứ hai và báo tỷ lệ đồng thuận.
- Chỉ đọc 25 kết quả đầu mỗi truy vấn; phần còn lại của 2.140 bản ghi chưa được xem.
- Chưa tìm trên IEEE Xplore, ACM DL, Scopus do cần quyền truy cập thư viện.
