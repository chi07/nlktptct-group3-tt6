# Bộ nộp chính thức

| Tệp | Vai trò | Ngày |
|---|---|---|
| `report.pdf` | Báo cáo chính thức (biên dịch từ `latex/report.tex`) | 14/12/2026 |
| `slides.pdf` | Slide chính thức (biên dịch từ `latex/slides.tex`) | 14/12/2026 |
| `paper.pdf` | Bài ngắn tiếng Anh, 5 trang (biên dịch từ `latex/paper.tex`) | 14/12/2026 |

Biên dịch lại bộ chính thức:

```bash
cd output/latex && latexmk -xelatex report.tex slides.tex paper.tex
cp report.pdf slides.pdf paper.pdf ../
```
