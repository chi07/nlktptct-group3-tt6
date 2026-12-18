# Bằng chứng phản biện triển khai doanh nghiệp — 14/12/2026

Kết luận và kế hoạch: [bản phản biện](../../docs/enterprise_review_2026-12-14.md).

Đầu vào là HEAD `454360d` **và working tree đã có thay đổi**, gồm bản sửa FP S03. Các artifact cũ được giữ nguyên. Lượt này chỉ bổ sung đánh giá và bằng chứng; không sửa ứng dụng, không gọi LLM hoặc gửi mã ra dịch vụ AI ngoài.

| Tệp | Vai trò |
|---|---|
| `verification.json` | Tổng hợp kiểm tra, giới hạn môi trường và hash artifact của lượt phản biện |
| `saved-evidence.json` | Kiểm đếm độc lập S03, panel, catalog/decision-log và AS-IS; hash nguồn chính |
| `check_saved_evidence.py` | Tính lại số đếm lưu, không gọi model, không ghi đè đầu vào |
| `tests.txt`, `tests-loopback.txt` | Lượt sandbox đầu lỗi socket; lượt đủ quyền loopback 168 test, 165 đạt, 3 skip |
| `http.json` | Trang chính/health/ba mẫu HTTP200; đã dừng server |
| `audit-tt6.txt`, `submission-evidence.txt` | Kết quả hai script đối soát có sẵn; script submission đọc snapshot cũ nên vẫn báo 0 review |
| `pr100-local.json`, `pr100-crosshair.json` | Chạy lại trên bundle và SHA đã lưu: trace 80/140/80, mismatch 0/20/70; checker 10+10 |
| `api-heldout.json` | Chấm lại API trên oracle bốn phiên bản lưu: KB mới 308/0/260; chưa rebuild oracle |
| `clamp-contracts.json` | 12 đối chứng khớp snapshot/contract/status artifact nhóm; isolation thực tế đi cùng từng kết quả |

Chạy lại kiểm đếm lưu từ gốc:

```sh
.venv/bin/python reports/enterprise_review_2026-12-14/check_saved_evidence.py > /tmp/tt6-saved-evidence.json
python3 reports/audit_tt6.py
python3 reports/verify_submission_evidence.py
```

Các lệnh runtime: `make test`, `CODETRUST_PORT=8047 make run`, `node --check codetrust/static/app.js`. Cần môi trường cho mở loopback. CrossHair trong lần phản biện chỉ chạy trên fixture tổng hợp tin cậy.

PR100 được kiểm bằng cách clone `reports/pr100/pr100.bundle` vào thư mục tạm, đọc `manifest.json`, gọi `benchmark.pr_run.evaluate(repo, cases)`. Để chạy `benchmark.pr_contracts`, sao chép bundle/manifest vào thư mục đầu ra mới rồi chạy:

```sh
PYTHONPATH=codetrust .venv/bin/python -m benchmark.pr_contracts /tmp/tt6-pr100-copy
PYTHONPATH=codetrust .venv/bin/python -m benchmark.api_run --seed-set heldout --out /tmp/tt6-api.json
PYTHONPATH=codetrust .venv/bin/python reports/acceptance/check_clamp.py > /tmp/tt6-clamp.json
```

Không chạy lệnh contract trên thư mục gốc nếu muốn bảo toàn thời gian lịch sử. Bộ sinh mới PR100 dùng tùy chọn Git chưa có trên Git 2.25.1; bundle tránh phụ thuộc đó.

**Phân biệt phép đo:** trường `diagnostic_case_kind_dedup_only` là kiểm độ nhạy do phản biện tính, khác giao thức S03 đang công bố. Không dùng trường này để thay số mô hình cũ. Trung vị panel tính chuẩn là 43,81s (hai giữa 43,74/43,88); runner đang dùng phía trên 43,88s. Kết quả mới chưa sửa số liệu nguồn.

Chưa tái chạy browser, LLM, probe đủ CPython hay truy cập GitHub/GitLab doanh nghiệp. LaTeX build không thành công vì thiếu `latexmk`. PDF được đánh giá là bản hiện có. Không tìm thấy hướng dẫn/báo cáo CodeTrust phù hợp qua Drive kết nối; không tải nội dung các kết quả không liên quan.
