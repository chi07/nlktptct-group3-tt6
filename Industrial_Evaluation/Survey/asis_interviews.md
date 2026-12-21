# Bộ phỏng vấn hiện trạng (AS-IS) tại BKplusSoft

**Trạng thái:** Mẫu, chưa có buổi phỏng vấn nào. Không điền số liệu khi chưa có người trả lời và xác nhận.

Mục đích: xác nhận quy trình review đang vận hành, nguồn tiêu chí chấp nhận và điểm nghẽn, để làm baseline cho chế độ A của pilot ([giao thức](../../docs/bkplussoft_human_protocol.md), Cổng 1). Mỗi buổi khoảng 20 phút, một người phỏng vấn và một người ghi.

## Đối tượng

| Vai trò | Số người tối thiểu | Ghi chú |
|---|---:|---|
| Tác giả PR có dùng công cụ AI | 1 | Ưu tiên người đã mở PR trong 4 tuần gần nhất |
| Reviewer | 1 | Người có quyền approve trên kho được chọn |
| Người phụ trách quy trình (tech lead hoặc BA) | 1 | Người quyết định chính sách merge hoặc chốt tiêu chí |

## Câu hỏi

Hỏi theo thứ tự. Mỗi câu xin một ví dụ cụ thể đã xảy ra, không hỏi ý kiến chung.

| # | Câu hỏi | Vai trò | Bằng chứng nên xin |
|---|---|---|---|
| Q1 | Tiêu chí chấp nhận của một thay đổi được viết ở đâu (ticket, mô tả PR, checklist) và chốt lúc nào? | cả ba | Một ticket hoặc PR đã ẩn danh |
| Q2 | Khi mở PR, anh/chị có ghi phần nào do AI sinh không? Ghi thế nào? | tác giả | Mô tả PR mẫu |
| Q3 | Khi review, anh/chị đọc theo thứ tự nào: diff, ticket, test, CI? Dùng công cụ gì? | reviewer | Ảnh chụp màn hình một lượt review đã ẩn danh |
| Q4 | Lần gần nhất anh/chị phải hỏi lại tác giả vì diff không đủ ngữ cảnh là khi nào? Mất bao lâu? | reviewer | Luồng comment |
| Q5 | Một PR thường qua mấy vòng review trước khi approve? Ai quyết định merge? | reviewer, phụ trách | Quy tắc branch protection |
| Q6 | Lỗi nào từng lọt qua review và bị phát hiện sau merge? Vì sao review không bắt được? | phụ trách | Issue liên kết SHA |
| Q7 | Dữ liệu nào được phép đưa ra khỏi máy nội bộ hoặc gửi tới mô hình ngoài? | phụ trách | Chính sách dữ liệu |
| Q8 | Nếu có công cụ chỉ ra dòng mã ứng với từng tiêu chí, anh/chị sẵn sàng bỏ thêm bao nhiêu phút mỗi PR? | cả ba | Không cần |

## Biên bản

```csv
interview_id,date,role,alias,question,answer_summary,evidence_ref,interviewer,confirmed_by,confirmed_at
```

Ví dụ một dòng (minh họa định dạng, không phải dữ liệu thật):

```csv
I01,2026-12-10,reviewer,R-A,Q4,"Hỏi lại tác giả về điều kiện bằng 0 trong luồng đặt hàng; chờ khoảng nửa ngày",PR-xxx comment #3,Chí,R-A,2026-12-11
```

## Sơ đồ AS-IS

Sau phỏng vấn, vẽ luồng `ticket → code → PR → review → approve → merge`. Ghi ở từng bước: vai trò, công cụ, thời lượng điển hình kèm nguồn, và điểm nghẽn được nêu. Đánh dấu nơi dự kiến chèn CodeTrust.

## Xác nhận của doanh nghiệp

| Trường | Giá trị |
|---|---|
| Đầu mối BKplusSoft | |
| Phạm vi kho được dùng | |
| Dữ liệu được phép dùng trong báo cáo | |
| Ngày xác nhận biên bản và sơ đồ | |
| Chữ ký hoặc email xác nhận (lưu nội bộ) | |
