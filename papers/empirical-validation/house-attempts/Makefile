# Standalone House analysis. Execute from this directory or use make -C.
ROOT := ../../..
PYTHON ?= python3
WORK := $(ROOT)/out/house-attempts
FIRST := $(WORK)/results
LATER := $(WORK)/corrected
JAR := $(ROOT)/out/congresssim.jar
TRIAL := java -cp "$(WORK)/classes:$(JAR)" HouseProcedureTrial

.PHONY: check rebuild trial-build ordered-grid paper paper-check

check:
	$(PYTHON) $(ROOT)/scripts/validation/write_house_procedure_source_audit.py --check
	$(PYTHON) $(ROOT)/scripts/validation/write_house_floor_attempt_pilot.py --check
	$(PYTHON) -m unittest discover -s code -p 'test_*.py'
	$(PYTHON) code/check_coverage.py
	$(PYTHON) code/same_day.py
	$(PYTHON) code/receipts.py
	$(PYTHON) code/check_errors.py
	$(PYTHON) code/check_errors.py --results corrected
	$(PYTHON) code/paper_checks.py

paper:
	$(PYTHON) code/manuscript.py
	$(PYTHON) code/paper_checks.py

paper-check:
	$(PYTHON) code/paper_checks.py
	$(PYTHON) code/manuscript.py --check

trial-build:
	$(MAKE) -C $(ROOT) build
	mkdir -p $(WORK)/classes
	javac --release 21 -cp $(JAR) -d $(WORK)/classes code/HouseProcedureTrial.java
	$(TRIAL) --check

ordered-grid: trial-build
	$(PYTHON) code/frozen.py --grid

rebuild: trial-build
	mkdir -p $(FIRST) $(LATER)
	$(PYTHON) code/frozen.py
	$(PYTHON) code/order_inputs.py
	$(PYTHON) code/retry_text.py $(WORK)/retry-text.csv
	$(PYTHON) code/additional_retry.py $(WORK)/additional-retry.csv
	$(PYTHON) code/authorities.py --out $(FIRST)
	$(PYTHON) code/rolls.py --out $(FIRST)
	$(PYTHON) code/ledger.py --out $(FIRST)
	$(PYTHON) code/details.py --out $(FIRST)
	$(PYTHON) code/outcomes.py --out $(FIRST)
	$(PYTHON) code/chronology.py --out $(FIRST)
	$(PYTHON) code/forecast.py --outcomes $(FIRST)/bill-outcomes.jsonl.gz --out $(FIRST)
	$(PYTHON) code/check_errors.py --results $(FIRST)
	$(PYTHON) code/corrected.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/benchmarks.py --ledger $(LATER) --out $(LATER)
	$(PYTHON) code/printing.py --base $(LATER) --out $(LATER)
	$(PYTHON) code/posted_text.py --base $(LATER) --out $(LATER)
	$(PYTHON) code/editions.py --out $(LATER)
	$(PYTHON) code/correction_text.py --out $(LATER)
	$(PYTHON) code/amendment_votes.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/additional_rules.py --out $(LATER)
	$(PYTHON) code/amendment_roles.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/reading.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/ballots.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/measurement.py --base $(FIRST) --out $(LATER)
	$(PYTHON) code/receipts.py --base $(FIRST) --out $(LATER)
	$(TRIAL) $(WORK)/trial-votes.csv
	$(PYTHON) code/paired.py $(WORK)/trial-votes.csv $(FIRST)
	$(PYTHON) code/compare.py $(WORK)
