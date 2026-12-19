# Bộ nộp chính thức

| Tệp | Vai trò | Ngày |
|---|---|---|
| `report.pdf` | Báo cáo chính thức (biên dịch từ `latex/report.tex`, 50 trang) | Bản theo thông báo IT5440 |
| `slides.pdf` | Slide chính thức (biên dịch từ `latex/slides.tex`, 24 slide) | Bản theo thông báo IT5440 |
| `paper.pdf` | Bản thảo tiếng Anh, 10 trang (biên dịch từ `latex/paper.tex`) | Bản theo thông báo IT5440 |

Minh chứng doanh nghiệp: `XacNhanBKplus.pdf` (phiếu xác nhận đã ký 15/12), `RaSoatNoiBo.pdf`, workbook và phiếu quy trình do nhóm lập từ nội dung BKplusSoft cung cấp, mẫu trắng ở `khao-sat-bkplussoft/`.

Xem [bảng giải trình của hai đợt](../REVIEW_RESPONSE.md) và [gói tái lập](../REPRODUCE.md).

Biên dịch lại bộ chính thức:

```bash
cd output/latex && latexmk -xelatex report.tex slides.tex paper.tex
cp report.pdf slides.pdf paper.pdf ../
```

Bản 16/12 cập nhật kết quả thực nghiệm A/B tại BKplusSoft với 48 phiên, 4 reviewer và 12 PR. [Dữ liệu, báo cáo thực nghiệm và bộ chấm](../bkplussoft-pilot-reports/codetrust-human-review/Codetrust_RQ3/).

Bản 15/12 dùng XeLaTeX, chuyển phần hiện trạng thành kế hoạch và thêm khai báo AI ở Phụ lục A.

Bản 14/12/2026 (chiều) build bằng tectonic 0.17.0 từ nhánh `feat/glm-5.3`; nguồn LaTeX và PDF nằm trong commit `4b0691b` (trên `c85f622`), gồm các sửa P0 theo phản biện 14/12 và các việc nhóm tự làm (S03x 63 ca, Q10–Q11, bộ nhập GitLab, khóa giao thức pilot người, danh mục "và cộng sự"). Báo cáo dùng `latex/IEEEtran-vi.bst` (bản sửa của IEEEtran 1.14: "và cộng sự", "và"); bảng S03x `latex/s03x_results.tex` sinh bởi `reports/s03x/analyze.py`.
