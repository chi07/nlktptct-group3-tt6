# Bộ nộp chính thức

| Tệp | Vai trò | Ngày |
|---|---|---|
| `report.pdf` | Báo cáo chính thức (biên dịch từ `latex/report.tex`, 45 trang) | 16/12/2026 |
| `slides.pdf` | Slide chính thức (biên dịch từ `latex/slides.tex`, 23 slide) | 16/12/2026 |
| `paper.pdf` | Bài ngắn tiếng Anh, 8 trang (biên dịch từ `latex/paper.tex`) | 16/12/2026 |

Minh chứng doanh nghiệp: `XacNhanBKplus.pdf` (phiếu xác nhận đã ký 15/12), `RaSoatNoiBo.pdf` (tự rà soát của nhóm, do trưởng nhóm ký), workbook và phiếu quy trình BKplusSoft gửi, mẫu trắng ở `khao-sat-bkplussoft/`.

Phiếu đề nghị xác nhận lần 2: `PhieuDeNghiXacNhan_19-12-2026.pdf` (nguồn `latex/phieu_de_nghi_xac_nhan.tex`), gửi đại diện BKplusSoft không phải thành viên nhóm để đánh dấu, ký và đóng dấu. Khi nhận lại bản ký, lưu bản scan cạnh tệp này và ghi biên bản đối chiếu như `docs/asis_data/confirmation_2026-12-15.md`.

Biên dịch lại bộ chính thức:

```bash
cd output/latex && latexmk -xelatex report.tex slides.tex paper.tex
cp report.pdf slides.pdf paper.pdf ../
```

Bản 19/12 chuyển bộ A/B 48 phiên sang trạng thái chờ xác nhận và gỡ khỏi phần trả lời RQ ([lý do](../bkplussoft-pilot-reports/codetrust-human-review/TRANG_THAI.md)), khai báo vai trò của trưởng nhóm tại BKplusSoft, thêm khai báo AI vào bài ngắn và bỏ cụm "báo cáo bàn giao / chủ dự án". Build bằng tectonic 0.15.0.

Bản 16/12 thêm kết quả A/B 48 phiên, 4 reviewer và 12 PR theo dữ liệu công ty gửi.

Bản 15/12 dùng XeLaTeX, chuyển phần hiện trạng thành kế hoạch và thêm khai báo AI ở Phụ lục A.

Bản 14/12/2026 (chiều) build bằng tectonic 0.17.0 từ nhánh `feat/glm-5.3`; nguồn LaTeX và PDF nằm trong commit `4b0691b` (trên `c85f622`), gồm các sửa P0 theo phản biện 14/12 và các việc nhóm tự làm (S03x 63 ca, Q10–Q11, bộ nhập GitLab, khóa giao thức pilot người, danh mục "và cộng sự"). Báo cáo dùng `latex/IEEEtran-vi.bst` (bản sửa của IEEEtran 1.14: "và cộng sự", "và"); bảng S03x `latex/s03x_results.tex` sinh bởi `reports/s03x/analyze.py`.
