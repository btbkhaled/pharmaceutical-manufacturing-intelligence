.PHONY: all data calibrate models validate optimize oos export dashboard test lint typecheck docker

all: data calibrate models validate optimize oos enrich export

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

enrich:
	uv run python -m pharma_intel.enrichment

export:
	uv run python -m pharma_intel.export_dashboard

dashboard:
	cd dashboard && pnpm dev

build-dashboard:
	cd dashboard && pnpm build

test:
	uv run pytest

lint:
	uv run ruff check .

typecheck:
	uv run mypy src

docker:
	docker build -t pharma-intel-dashboard:local .

budget:
	uv run python scripts/check_data_budget.py
