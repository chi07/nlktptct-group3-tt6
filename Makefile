PYTHON ?= $(if $(wildcard .venv/bin/python),$(CURDIR)/.venv/bin/python,python3)

.DEFAULT_GOAL := run
.PHONY: run test check-source

check-source:
	@test -f Code/server.py || { echo "Thiếu repo Code/ cạnh Makefile. Xem README.md."; exit 1; }

run: check-source
	cd Code && "$(PYTHON)" -u server.py

test: check-source
	cd Code && "$(PYTHON)" -m unittest discover -s tests

.PHONY: demo reproduce
demo: check-source
	cd Code && "$(PYTHON)" -m reproduction.figure3

reproduce: check-source
	"$(PYTHON)" Experiments/reproduce.py

.PHONY: pdf
pdf:
	cd Paper/LaTeX && latexmk -xelatex -interaction=nonstopmode -halt-on-error paper.tex
	cd Report/LaTeX && latexmk -xelatex -interaction=nonstopmode -halt-on-error report.tex
	cd Presentation/Final/LaTeX && latexmk -xelatex -interaction=nonstopmode -halt-on-error slides.tex
	cp Paper/LaTeX/paper.pdf Paper/Manuscript.pdf
	cp Report/LaTeX/report.pdf Report/Bao_cao_tieu_luan.pdf
	cp Presentation/Final/LaTeX/slides.pdf Presentation/Final/Slides.pdf
