PYTHON ?= $(if $(wildcard .venv/bin/python),$(CURDIR)/.venv/bin/python,python3)

.DEFAULT_GOAL := run
.PHONY: run test check-source

check-source:
	@test -f codetrust/server.py || { echo "Thiếu repo codetrust/ cạnh Makefile. Xem README.md."; exit 1; }

run: check-source
	cd codetrust && "$(PYTHON)" -u server.py

test: check-source
	cd codetrust && "$(PYTHON)" -m unittest discover -s tests

.PHONY: demo reproduce
demo: check-source
	cd codetrust && "$(PYTHON)" -m reproduction.figure3

reproduce: check-source
	"$(PYTHON)" reports/reproduce.py
