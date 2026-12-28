OUT := ../../../out/veto-transport
PYTHON ?= python3

.PHONY: check rebuild
check:
	mkdir -p $(OUT)/check
	cp results/contrasts.csv results/forecasts.csv results/scores.csv results/sums.csv $(OUT)/check/
	$(PYTHON) check.py --out $(OUT)/check
	diff -qr results $(OUT)/check

rebuild:
	$(PYTHON) transport.py --out $(OUT)/rebuild
	$(PYTHON) check.py --out $(OUT)/rebuild
	diff -qr results $(OUT)/rebuild
