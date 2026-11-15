PYTHON ?= ./.venv/bin/python
CLI = PYTHONPATH=src $(PYTHON) -m dossier.cli

.PHONY: help venv install validate requirements trace fmea roadmap dossier check test clean

help:
	@echo "make install       create .venv and install dependencies"
	@echo "make validate      validate the YAML model"
	@echo "make dossier       regenerate every generated artifact"
	@echo "make check         validate + strict gates + stale-doc gate + tests"
	@echo "make test          run pytest with coverage"

venv:
	python3.11 -m venv .venv

install: venv
	./.venv/bin/pip install --upgrade pip
	./.venv/bin/pip install -r requirements.txt
	./.venv/bin/pip install -e .

validate:
	$(CLI) validate --model model/

requirements:
	$(CLI) requirements --model model/ --out docs/generated --docs docs

trace:
	$(CLI) trace --model model/ --out docs/generated --docs docs --strict

fmea:
	$(CLI) fmea --model model/ --out docs/generated --strict

roadmap:
	$(CLI) roadmap --model model/ --out docs/generated --strict

dossier:
	$(CLI) build --model model/ --out docs/generated --docs docs

check:
	$(CLI) validate --model model/
	$(CLI) trace --model model/ --out docs/generated --docs docs --strict
	$(CLI) fmea --model model/ --out docs/generated --strict
	$(CLI) roadmap --model model/ --out docs/generated --strict
	$(CLI) build --model model/ --out docs/generated --docs docs --check
	$(CLI) linkcheck --model model/
	$(PYTHON) -m pytest --cov=dossier --cov-report=term-missing

test:
	$(PYTHON) -m pytest --cov=dossier --cov-report=term-missing

clean:
	rm -rf .pytest_cache .coverage htmlcov src/*.egg-info
