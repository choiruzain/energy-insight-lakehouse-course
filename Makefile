# Uses the Spark installed in .venv, even if SPARK_HOME points to another copy.
# Spark 4 needs Java 17 or newer. On a Mac: brew install openjdk@21
BREW_JAVA := /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home
ifneq ($(wildcard $(BREW_JAVA)),)
export JAVA_HOME := $(BREW_JAVA)
endif
PY := env -u SPARK_HOME .venv/bin/python

.PHONY: setup data test run chart
setup:
	python3.12 -m venv .venv
	.venv/bin/pip install -r requirements.txt
data:
	$(PY) scripts/download_data.py
test:
	$(PY) -m pytest -q
run:
	$(PY) local/run_pipeline.py
chart:
	$(PY) local/spike_chart.py

# 14-day sprint tools (see sprint/ and docs/labs/)
SK := env -u SPARK_HOME PYTHONPATH=src .venv/bin/python -m sprint_kit
.PHONY: curriculum
curriculum:
	$(SK) curriculum
.PHONY: lab
lab:  ## make lab DAY=1
	$(SK) lab $(DAY)
.PHONY: site
site:  ## rebuild personal-site/public/lakehouse from sprint/progress.json
	$(SK) site
