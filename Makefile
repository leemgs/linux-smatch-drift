PYTHON ?= python3

.PHONY: all analyze test figures pdf clean

all: analyze test figures pdf

analyze:
	$(PYTHON) scripts/analyze_smatch.py

test:
	$(PYTHON) scripts/test_parser.py

figures: analyze
	$(PYTHON) scripts/make_figures.py

pdf:
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error main.tex \
	  && bibtex main \
	  && pdflatex -interaction=nonstopmode -halt-on-error main.tex \
	  && pdflatex -interaction=nonstopmode -halt-on-error main.tex

clean:
	rm -f paper/main.aux paper/main.log paper/main.blg paper/main.out paper/main.bbl
