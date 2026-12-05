# Reproducibility

## Environment

- Python 3.12
- `uv` lockfile (`uv.lock`)
- Next.js 16.5, React 19.3, Recharts 3.11, Tailwind 4.3
- XGBoost 3.4, scikit-learn 1.9, Optuna 4.9, SHAP 0.54

## One-command pipeline

```bash
make all
```

Equivalent to:

```bash
uv sync --extra dev
uv run python scripts/prepare_data.py
uv run python -m pharma_intel.calibration
uv run python -m pharma_intel.models
uv run python -m pharma_intel.validation
uv run python -m pharma_intel.optimization
uv run python -m pharma_intel.oos
uv run python -m pharma_intel.enrichment
uv run python -m pharma_intel.export_dashboard
```

## Seeds

- Global seed: `20261205`
- GroupKFold: deterministic
- XGBoost/RF: `random_state=20261205`
- Optuna NSGA-II: `seed=20261205`
- Monte Carlo: explicit seed per scenario
- Bootstrap CIs: `numpy.random.default_rng(20261205)`

## Artifacts

| Artifact | Path |
|---|---|
| Dataset manifests | `data/manifests/` |
| Calibration | `reports/benchmarks/calibration.json` |
| FDT metrics / predictions | `reports/benchmarks/fdt_metrics.json`, `fdt_predictions.csv` |
| Lek metrics / predictions | `reports/benchmarks/lek_metrics.json`, `lek_predictions.csv` |
| Simulator validation | `reports/benchmarks/simulator_validation.json` |
| Optimisation | `reports/benchmarks/optimization*.json/csv` |
| OOS | `reports/benchmarks/oos.json`, `oos_ranking.csv` |
| Dashboard JSON | `dashboard/src/data/` |

## Raw data

Raw data are **not** committed. The public download URLs and the 1.9 GB cap are documented in
`scripts/download_data.py`. The processed tables can be regenerated from the raw archives.

## Tests

```bash
uv run ruff check .
uv run mypy src
uv run pytest
```

The test suite includes unit tests for the simulator and metrics, integration tests for the
processed artifacts and a production `pnpm build` for the Next.js dashboard.

## Determinism caveats

- `RandomForestRegressor` and XGBoost can show tiny floating-point differences across BLAS
  implementations.
- SHAP sampling is seeded but depends on the installed SHAP version.
- Browser rendering is not bit-for-bit reproducible; the data artifacts are.

## Licensing

Code: MIT. Data: original licences; see `docs/data_licenses.md`.
