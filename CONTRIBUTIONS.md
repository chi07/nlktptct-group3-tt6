# Đóng góp của Nhóm 03 – TT6 CodeTrust

Bảng theo phân công ở Phụ lục báo cáo và kế hoạch nhóm. Cột hiện vật dùng để thành viên đối chiếu khi bảo vệ. Việc xác nhận cá nhân theo từng phiên bản sản phẩm còn chờ từng thành viên ghi nhận.

| Thành viên | MSHV | Phần việc và hiện vật |
|---|---|---|
| Phạm Văn Chí | 20252776M | Trưởng nhóm (`chi07`), trực tiếp phát triển và rà soát tính năng CodeTrust. Tích hợp từ điển thuật ngữ vào máy chủ và giao diện, bổ sung kiểm thử (`eb2585c`). Rà soát hướng dẫn xử lý lỗi TypeScript và lệnh tái lập PR100 (`e1c39c2`). [Báo cáo](Report/LaTeX/report.tex), [giao thức](docs/preregistration_2026-12-14.md), [đối chiếu xác nhận](Industrial_Evaluation/AS-IS/confirmation_2026-12-15.md). |
| Trần Duy Mẫn | 20252638M | [Phân rã và truy vết](Code/vlp.py), [cấu hình và kết quả S03x](Experiments/s03x/README.md). |
| Nguyễn Minh Phương | 20252637M | [Corpus S03x](Code/benchmark/cases_s03x.py), [oracle](Code/benchmark/oracle_s03x.py), [chấm và phân tích](Experiments/s03x/analyze.py). |
| Nguyễn Nhật Minh | 20252093M | [KB và kiểm tra API](Code/apikb.py), [đánh giá S06](Experiments/s06_results.md). |
| Lê Tuấn Đạt | 20252796M | [Verifier và cô lập](Code/verifier.py), [đối chứng hợp đồng](Experiments/bkplus_crosshair/). |
| Bùi Tú Hoàng | 20252581M | [Vòng sửa và dấu vết hợp đồng](Code/repair.py), [nghiệm thu tái kiểm](Experiments/rq3_repair/). |
| Lê Xuân Lợi | 20252781M | [Giao diện và điều hướng bằng chứng](Code/static/app.js), [kiểm thử trình duyệt](Code/tests/browser_repair.cjs). |

## Xác nhận cá nhân cho bản sửa 23/12

Mốc đối chiếu chung 983e0f7 là cây trước đợt sửa. Mỗi người ghi phiên bản đã xem, tệp hoặc commit do mình thực hiện, kết quả rà và ngày. Các đầu mối dưới đây là đề xuất rà soát, chưa xác nhận tác giả.

| Thành viên | Tệp cần rà thêm | Phiên bản, kết quả và ngày xác nhận |
|---|---|---|
| Phạm Văn Chí | Hồ sơ CSV, docs/Giai_trinh_TT6.pdf, Paper/LaTeX/paper.tex | Chờ |
| Trần Duy Mẫn | Code/gitlab_pr.py, Reference/Literature_Review/ | Chờ |
| Nguyễn Minh Phương | Code/benchmark/pr_corpus.py và oracle PR100 | Chờ |
| Nguyễn Nhật Minh | Experiments/s06_results.md | Chờ |
| Lê Tuấn Đạt | Code/Dockerfile và Code/verifier.py | Chờ |
| Bùi Tú Hoàng | Code/repair.py và Experiments/rq3_repair/ | Chờ |
| Lê Xuân Lợi | Presentation/Final/LaTeX/slides.tex và Code/static/app.js | Chờ |


### Phiên bản tham chiếu để đối chiếu hiện vật

Các mã dưới đây dùng để mở hiện vật đã có trong Git. Bảng xác nhận cá nhân phía trên do từng thành viên điền.

| Hiện vật | Đầu mối theo phần việc | Phiên bản có thể mở |
|---|---|---|
| Giao thức và dữ liệu pilot | Phạm Văn Chí | `4b0691b:docs/preregistration_2026-12-14.md`, `334b61c:Industrial_Evaluation/codetrust-ai-comparison/` |
| Truy vết, GitLab và tổng quan | Trần Duy Mẫn | `334b61c:Code/vlp.py`, `334b61c:Code/gitlab_pr.py`, `334b61c:Reference/Literature_Review/` |
| Tập PR100 và oracle | Nguyễn Minh Phương | `334b61c:Code/benchmark/pr_corpus.py`, `334b61c:Code/benchmark/pr_oracle.py` |
| Kiểm tra API và bộ đo | Nguyễn Nhật Minh | `334b61c:Code/apikb.py`, `334b61c:Experiments/s06_results.md` |
| Verifier và Docker | Lê Tuấn Đạt | `334b61c:Code/verifier.py`, `334b61c:Code/Dockerfile` |
| Vòng sửa và hợp đồng giữ nguyên | Bùi Tú Hoàng | `334b61c:Code/repair.py`, `334b61c:Experiments/rq3_repair/` |
| Giao diện và slide | Lê Xuân Lợi | `334b61c:Code/static/app.js`, `8cf6608:Presentation/Final/LaTeX/slides.tex` |
| Bản thảo tiếng Anh | Phạm Văn Chí điều phối, các thành viên đối soát theo vai trò | `8cf6608:Paper/LaTeX/paper.tex` |
