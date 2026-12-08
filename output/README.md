# Bộ nộp chính thức

| Tệp | Vai trò | Ngày |
|---|---|---|
| `report.pdf` | Báo cáo chính thức (biên dịch từ `latex/report.tex`) | 10/12/2026 |
| `slides.pdf` | Slide chính thức (biên dịch từ `latex/slides.tex`) | 10/12/2026 |

Hai tệp còn lại là bản nháp trước đó, giữ để đối chiếu, **không dùng để nộp**:

- `report-nlvktptct-group3-tt6.pdf` — báo cáo phiên bản cũ.
- `Slide_Group3_Verifiable_Vibe_Coding.pdf` — slide phiên bản cũ.

Biên dịch lại bộ chính thức:

```bash
cd output/latex && latexmk -xelatex report.tex slides.tex
cp report.pdf slides.pdf ../
```
