PY ?= python

.PHONY: all demo grader-demo test lint check figures site clean

all: lint check test

demo:
	$(PY) -m runner --dry-run --scripted-agent-apply-reference --trial-id trial-make-demo --out-dir demo-out

grader-demo:
	$(PY) scripts/demo_grader.py

test:
	$(PY) -m pytest runner/tests tests analysis -q

lint:
	ruff check .

check:
	$(PY) scripts/check_readme_numbers.py

figures:
	$(PY) analysis/models_figure.py

site:
	$(PY) analysis/site.py

clean:
	rm -rf demo-out/ out/ out2/ .pytest_cache/
