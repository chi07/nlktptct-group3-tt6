# Bàn giao CodeTrust

Mục tiêu là tái tạo VLP, áp dụng cho rà soát Python và đánh giá cải tiến. Nguồn chuẩn gồm requirements.md, papers/2607.02333v1.pdf và docs/course/HuongDanTieuLuan 2026.pdf. Theo dõi tiêu chí tại plan.md và đặc tả tại docs/srs.md.

- S01–S02 đã có bằng chứng. Mẫu Hình 3 qua GET /api/sample/figure3 tải riêng hàm lỗi, mô hình tệp trong bộ nhớ. Oracle và bản sửa ở reproduction/figure3.py và tests/test_figure3.py. Hậu tố tăng dần là giả định minh họa.
- Bước tiếp theo S03. Bổ sung corpus có ca dương và âm, có oracle độc lập cho từng nhóm Bảng II, sau đó đo kết quả detector. Bộ lọc đã loại finding thiếu cả hai ID bằng chứng hoặc có nhãn ngoài taxonomy.
- S04–S11 còn mở. Chưa có nghiệm thu grammar, API verifier, CrossHair, vòng sửa hay đánh giá benchmark. Giao diện nút tải mẫu đã qua kiểm tra cú pháp và chưa chạy trên trình duyệt. Chạy mô hình thực cần quyền gửi dữ liệu và API khả dụng. Nghiên cứu người dùng cần người tham gia.
- Từ codetrust chạy python3 server.py và mở http://127.0.0.1:8000. Chạy python3 -m unittest discover -s tests. Kết quả gần nhất 11 đạt. Chạy riêng ca tái tạo bằng python3 -m unittest discover -s tests -p test_figure3.py. Chưa có lệnh benchmark đầy đủ.
- Workspace có repository con codetrust với thay đổi chưa commit. Xem git -C codetrust status --short. Tài liệu bàn giao nằm ở thư mục cha.
