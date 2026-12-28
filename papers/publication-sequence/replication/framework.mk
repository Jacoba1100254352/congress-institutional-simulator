.DEFAULT_GOAL := check
JAVA_PROPS ?= -Dcongresssim.javaRelease=$(JAVA_RELEASE)
TEST_SOURCES := $(sort $(shell find src/test/java -name '*.java'))
APP_CP := $(APP_JAR)
.PHONY: test check rebuild framework-contrast-check typeset

test: build
	mkdir -p out/test
	javac --release $(JAVA_RELEASE) -cp $(APP_CP) -d out/test $(TEST_SOURCES)
	java $(JAVA_PROPS) -cp $(APP_CP):out/test congresssim.SimulatorTests

check:
	python3 verify.py
	python3 paper/scripts/framework_contrast.py
	python3 paper/scripts/reading_copy.py
	python3 check_framework.py

framework-contrast-check: build
	mkdir -p out/framework
	javac --release $(JAVA_RELEASE) -cp $(APP_CP) -d out/framework paper/scripts/FrameworkProbe.java
	java $(JAVA_PROPS) -cp $(APP_CP):out/framework FrameworkProbe out/framework > out/framework/cells.csv
	python3 paper/scripts/framework_contrast.py --replay out/framework/cells.csv
	python3 check_framework.py --replay

rebuild: check test framework-contrast-check
	python3 verify.py

# Typesetting uses locally installed templates. Keep outputs apart from the originals.
typeset:
	python3 check_framework.py --typeset
	python3 paper/scripts/check_word_count.py out/typeset/acm-ci-framework/acm-ci-framework.pdf --max 6000
	python3 verify.py
