# Cài CodeTrust V1.0 cho IT5440

Dùng macOS hoặc Linux có Python 3.10+, Make và Git. Môi trường tham chiếu dành cho cả Python, TypeScript và CrossHair là Python 3.13, Node.js 22, CrossHair 0.0.113. Git 2.29+ cần cho benchmark PR100. CPU thông thường đủ cho chế độ cục bộ và replay. Chưa đo cấu hình RAM/đĩa tối thiểu. Không cần GPU cho hai chế độ này. Nếu dùng mô hình nội bộ, cấu hình máy phụ thuộc mô hình.

```sh
git clone https://github.com/chi07/nlktptct-group3-tt6.git
cd nlktptct-group3-tt6
python3 -m venv .venv
.venv/bin/python -m pip install -r codetrust/requirements-verifier.txt
npm ci --prefix codetrust
make test
node --check codetrust/static/app.js
make run
```

Mở <http://127.0.0.1:8000/>. Ở terminal thứ hai, chạy `curl -fsS http://127.0.0.1:8000/api/sample`. Kết quả mong đợi là HTTP 200 và JSON chứa PR mẫu. Cài đặt phân tích Python cơ bản chỉ cần Python; npm bật parser TypeScript, gói verifier bật CrossHair. Phiên bản TypeScript khóa trong [package-lock.json](codetrust/package-lock.json).

## Docker

```sh
docker build -t codetrust:v1.0 codetrust
docker run --rm -p 127.0.0.1:8000:8000 codetrust:v1.0
```

Bản build cần mạng để tải base image và phụ thuộc. Sau khi build có thể trình diễn phân tích cục bộ và replay với dữ liệu đã lưu. Chạy verifier trên mã đã duyệt ở môi trường kiểm thử và đọc trạng thái cô lập trong kết quả.

## Chế độ và xử lý lỗi

- **Local / replay:** không cần tài khoản mô hình. [USAGE.md](USAGE.md) có ba ca. [REPRODUCE.md](REPRODUCE.md) chạy lại bộ chấm từ dữ liệu lưu.
- **Live:** dùng [cấu hình nhà cung cấp](docs/optional_llm_provider.md) và [.env.example](codetrust/.env.example). Chỉ cấp token đọc kho cần thiết, giữ khóa trong môi trường cục bộ. Chỉ bật gửi dữ liệu khi phạm vi đã được cho phép.
- **Cổng bận:** thử `CODETRUST_PORT=8011 make run`. Nếu quyền bind loopback bị chặn, dùng terminal cho phép bind.
- **CrossHair trả error hoặc timeout:** xem lý do, dependency, interpreter và trạng thái cô lập. Giữ kết quả chưa kết luận nếu chưa chạy được trong môi trường phù hợp.
- **npm hoặc provider lỗi:** kiểm tra Node 22, lockfile, cấu hình endpoint và hạn mức. Dùng replay khi không có API key hoặc dịch vụ trả 402/429.
