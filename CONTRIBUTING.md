# Contributing

This is a research portfolio project. Contributions that improve scientific honesty, reproducibility
or documentation are welcome.

## Before opening a pull request

```bash
uv sync --extra dev
uv run ruff check .
uv run mypy src
uv run pytest
```

## Principles

- Do not add raw production, patient-level or restricted data.
- Keep the data budget under 1.9 GB.
- Every new claim needs a metric, a split and a limitation.
- Negative results are welcome; cherry-picking is not.
- Do not describe the platform as GMP-validated.
- Use the existing provenance labels: `real_production`, `real_experimental`, `literature_curated`,
  `published_benchmark`, `simulated`.

## Data contributions

New public datasets must include:

- DOI/URL and licence;
- checksum and access date;
- a data card;
- a redistribution decision.
