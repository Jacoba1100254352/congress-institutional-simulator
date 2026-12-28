ROOT := ../../..
OUT := $(ROOT)/out/portfolio-analysis
PYTHON ?= python3

.PHONY: check fixed summarize build rebuild
check: fixed
	$(PYTHON) code/check_panels.py
	$(PYTHON) code/compare.py --out $(OUT)
	cmp $(OUT)/comparison.csv results/comparison.csv

fixed:
	$(PYTHON) code/verify_replication.py --out $(OUT)
	cmp $(OUT)/replication-identities.csv results/replication-identities.csv
	cmp $(OUT)/fixed-denominators.csv results/fixed-denominators.csv
	cmp $(OUT)/fixed-portfolios.csv results/fixed-portfolios.csv

build:
	$(MAKE) -C $(ROOT) build

rebuild: build
	$(PYTHON) code/rebuild_fixed.py
	$(PYTHON) code/run.py
	$(PYTHON) code/run_burden.py
	$(MAKE) summarize

summarize: fixed
	$(PYTHON) code/aggregate.py --out $(OUT)
	$(PYTHON) code/burden.py --source $(OUT) --out $(OUT)
	$(PYTHON) code/check_panels.py --results $(OUT)
	$(PYTHON) code/compare.py --source $(OUT) --out $(OUT)
	diff -qr results $(OUT)
