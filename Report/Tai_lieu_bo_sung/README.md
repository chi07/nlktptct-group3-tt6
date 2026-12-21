# Bộ nộp chính thức

| Tệp | Vai trò | Ngày |
|---|---|---|
| [Báo cáo PDF](../Bao_cao_tieu_luan.pdf) | Báo cáo chính thức (biên dịch từ [nguồn LaTeX](../LaTeX/report.tex), 51 trang) | Bản theo thông báo IT5440 |
| [Slide PDF](../../Presentation/Final/Slides.pdf) | Slide chính thức (biên dịch từ [nguồn LaTeX](../../Presentation/Final/LaTeX/slides.tex), 24 slide) | Bản theo thông báo IT5440 |
| [Bài báo PDF](../../Paper/Manuscript.pdf) | Bản thảo tiếng Anh, 10 trang (biên dịch từ [nguồn LaTeX](../../Paper/LaTeX/paper.tex)) | Bản theo thông báo IT5440 |

Minh chứng doanh nghiệp: `XacNhanBKplus.pdf` (phiếu xác nhận đã ký 15/12), `RaSoatNoiBo.pdf`, workbook và phiếu quy trình do nhóm lập từ nội dung BKplusSoft cung cấp, mẫu trắng ở `khao-sat-bkplussoft/`.

Xem [bảng giải trình của hai đợt](../../REVIEW_RESPONSE.md) và [gói tái lập](../../REPRODUCE.md).

Từ gốc repository, biên dịch lại bộ chính thức bằng lệnh sau.

```bash
make pdf
```

Bản 16/12 cập nhật kết quả thực nghiệm A/B tại BKplusSoft với 48 phiên, 4 reviewer và 12 PR. [Dữ liệu, báo cáo thực nghiệm và bộ chấm](../../Industrial_Evaluation/codetrust-human-review/Codetrust_RQ3/).

Bản 15/12 dùng XeLaTeX, chuyển phần hiện trạng thành kế hoạch và thêm khai báo AI ở Phụ lục A.

Bản 14/12/2026 (chiều) build bằng tectonic 0.17.0 từ nhánh `feat/glm-5.3`; nguồn LaTeX và PDF nằm trong commit `4b0691b` (trên `c85f622`), gồm các sửa P0 theo phản biện 14/12 và các việc nhóm tự làm (S03x 63 ca, Q10–Q11, bộ nhập GitLab, khóa giao thức pilot người, danh mục "và cộng sự"). Báo cáo dùng `latex/IEEEtran-vi.bst` (bản sửa của IEEEtran 1.14: "và cộng sự", "và"); bảng S03x `latex/s03x_results.tex` sinh bởi `Experiments/s03x/analyze.py`.
