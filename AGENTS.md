# CodeTrust

- Đọc requirements.md, CONTEXT.md, checklist trong plan.md và docs/srs.md trước khi sửa. Đối chiếu với papers/2607.02333v1.pdf và hướng dẫn tiểu luận.
- Dùng mã nguồn và kết quả chạy để xác nhận trạng thái. Ghi vị trí trong bài báo, giả định và bằng chứng vào tài liệu.
- Giữ oracle ngoài payload gửi mô hình. Chạy cục bộ mặc định và chỉ dùng dịch vụ ngoài khi có quyền.
- Cập nhật plan.md, CONTEXT.md và docs/implement_notes.md sau mỗi mốc đã kiểm chứng.
- Từ thư mục gốc, chạy make run để mở ứng dụng và make test để kiểm thử. Chạy node --check codetrust/static/app.js để kiểm tra cú pháp giao diện.
- Kiểm tra git status --short trước và sau khi sửa. Bảo toàn thay đổi đang có.

- Báo cáo/slide LaTeX: `cd output/latex && latexmk -xelatex report.tex slides.tex`.
