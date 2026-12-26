PYTHON ?= python3
# Path of the extracted Linux 7.4 source tree, needed by scripts/analyze_linux74.py
# for the function-symbol presence check (e.g. make analyze LINUX74_TREE=../linux-7.4).
LINUX74_TREE ?=

.PHONY: all analyze analyze2012 analyze74 analyze_r4 analyze_arm64 test figures pdf clean

all: analyze test figures pdf

analyze: analyze2012
ifneq ($(LINUX74_TREE),)
	$(PYTHON) scripts/analyze_linux74.py --tree $(LINUX74_TREE)
endif
	$(PYTHON) scripts/analyze_r4_additions.py

analyze2012:
	$(PYTHON) scripts/analyze_smatch.py

analyze74:
	$(PYTHON) scripts/analyze_linux74.py --tree $(LINUX74_TREE)
	$(PYTHON) scripts/analyze_r4_additions.py

analyze_r4:
	$(PYTHON) scripts/analyze_r4_additions.py

analyze_arm64:
	$(PYTHON) scripts/analyze_arm64.py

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
