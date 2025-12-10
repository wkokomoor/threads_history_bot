VENV?=.venv
PYTHON=$(VENV)/bin/python
PIP=$(VENV)/bin/pip

.PHONY: venv install test lint format pre-commit

venv:
	python -m venv $(VENV)
	$(PIP) install --upgrade pip

install: venv
	$(PIP) install -r requirements.txt
	$(PIP) install -r requirements-dev.txt

test:
	$(PYTHON) -m pytest

lint:
	ruff check .
	black --check .
	isort --check-only .

format:
	black .
	isort .

pre-commit:
	$(PIP) install pre-commit
	pre-commit install
