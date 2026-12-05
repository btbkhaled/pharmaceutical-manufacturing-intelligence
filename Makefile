.PHONY: all data calibrate models validate optimize oos export dashboard test lint typecheck docker

all: data calibrate models validate optimize oos export

data:
	uv run python scripts/prepare_data.py

calibrate:
	uv run python -m pharma_intel.calibration

models:
	uv run python -m pharma_intel.models

validate:
	uv run python -m pharma_intel.validation

optimize:
	uv run python -m pharma_intel.optimization

oos:
	uv run python -m pharma_intel.oos

export:
	uv run python -m pharma_intel.export_dashboard

dashboard:
	uv run streamlit run app/Home.py

test:
	uv run pytest

lint:
	uv run ruff check .

typecheck:
	uv run mypy src

docker:
	docker build -t pharma-intel:local .

budget:
	uv run python scripts/check_data_budget.py
