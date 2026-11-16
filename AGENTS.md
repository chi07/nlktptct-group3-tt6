# CodeTrust

- Đọc requirements.md, CONTEXT.md, checklist trong plan.md và srs.md trước khi sửa. Đối chiếu với papers/2607.02333v1.pdf và hướng dẫn tiểu luận.
- Dùng mã nguồn và kết quả chạy để xác nhận trạng thái. Ghi vị trí trong bài báo, giả định và bằng chứng vào tài liệu.
- Giữ oracle ngoài payload gửi mô hình. Chạy cục bộ mặc định và chỉ dùng dịch vụ ngoài khi có quyền.
- Cập nhật plan.md, CONTEXT.md và implement_notes.md sau mỗi mốc đã kiểm chứng.
- Từ codetrust, chạy python3 server.py để mở ứng dụng, python3 -m unittest discover -s tests để kiểm thử và node --check static/app.js để kiểm tra cú pháp giao diện.
- Kiểm tra git -C codetrust status --short trước và sau khi sửa. Bảo toàn thay đổi đang có.
