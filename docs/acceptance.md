# V1 acceptance checklist

Status: **19 / 20 evidenced**, with 1 pending at the time of writing. The checklist is kept
honest: a criterion is only PASS when the evidence is in the repository.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Phase 0 audit with counts, licences and GO/NO-GO | ✅ PASS | `docs/phase0_data_audit.md` |
| 2 | Data budget ≤ 1.9 GB | ✅ PASS | `docs/phase0_data_audit.md`, `scripts/check_data_budget.py` |
| 3 | Provenance separation real / literature / benchmark / simulated | ✅ PASS | `source_type`, `dataset_id`, dashboard badges |
| 4 | Mechanistic simulator with documented equations | ✅ PASS | `src/pharma_intel/simulator.py`, `docs/assumptions.md` |
| 5 | Calibration with leave-one-formulation-out metrics | ✅ PASS | `reports/benchmarks/calibration.json` |
| 6 | External validation on Riga | ✅ PASS (negative absolute result) | `reports/benchmarks/simulator_validation.json` |
| 7 | Quality models for five CQAs | ✅ PASS | FDT hardness/friability/DT; Lek tensile/dissolution/RSD |
| 8 | Baselines and ablations | ✅ PASS | Dummy, Ridge, RF, XGBoost; `fdt_metrics.json`, `lek_metrics.json` |
| 9 | Group / temporal / external splits without leakage | ✅ PASS | GroupKFold by API; temporal 70/30; LOFO; Riga external |
| 10 | Uncertainty quantification | ✅ PASS | Bootstrap 95% CI + 90% cross-conformal interval + Monte Carlo |
| 11 | Explainability | ✅ PASS | SHAP + partial dependence + global Sobol + mechanistic sign checks |
| 12 | Multi-objective optimisation with constraints | ✅ PASS | 4,000 trials, Pareto front, robust candidates |
| 13 | OOS scenario simulation and risk ranking | ✅ PASS | 9 scenarios, probability heatmap, risk ranking |
| 14 | Interactive dashboard | ✅ PASS | 9 Next.js routes, live in-browser simulator, provenance badges |
| 15 | Technical report and model/data cards | ✅ PASS | `reports/technical_report.md`, `docs/model_cards`, `docs/data_cards` |
| 16 | Tests | ✅ PASS | 15 Python tests; production Next.js build |
| 17 | CI (lint, typecheck, tests) | ⏳ PENDING | `.github/workflows/ci.yml` will run on the next push |
| 18 | Docker image and smoke test | ✅ PASS | Next.js standalone image built and smoke-tested on port 3001 |
| 19 | Regulatory crosswalk and no-GMP disclaimer | ✅ PASS | `docs/regulatory_crosswalk.md`, README, app |
| 20 | Marketing kit and public deployment | ✅ PASS | `marketing/dashboard`, <https://pharmaceutical-manufacturing-intell.vercel.app> |

## Evidence details

- **FDT:** 1,982 formulations, 124 APIs, 5-fold GroupKFold by API.
- **Lek:** 1,005 batches, 70/30 temporal holdout (302 test batches).
- **Zenodo:** 13 density–pressure formulations, 12 RD parameter sets, 435 LOFO points.
- **Riga:** 5 formulations × 5 replicates = 25 tablets, external only.
- **Optimisation:** 4,000 trials, 2,544 Pareto points, 10 feasible.
- **OOS:** 9 scenarios × 250 Monte Carlo samples.

## Negative findings retained

- FDT hardness and friability do not beat the mean baseline.
- Riga absolute tensile scale does not transfer; rank does.
- Lek dissolution R² is unstable; MAE improves only slightly.
- No real OOS events are available.

These are not failures to hide. They define the applicability domain and the validation roadmap.
