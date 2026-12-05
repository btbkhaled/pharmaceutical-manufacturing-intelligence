# Pharmaceutical Manufacturing Intelligence

**Signature Project 03 — Pharmaceutical Manufacturing & Tableting**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![XGBoost](https://img.shields.io/badge/XGBoost-3.4-189FDD?logo=xgboost&logoColor=white)](https://xgboost.readthedocs.io)
[![Optuna](https://img.shields.io/badge/Optuna-4.9-4B8BBE)](https://optuna.org)
[![Research use only](https://img.shields.io/badge/research_use_only-not_GMP-b45309)](#limitations)

> **Status:** V1 complete · research use only  
> **Case study:** direct compression of a virtual 25% paracetamol immediate-release tablet  
> **Data budget:** 1.47 GB downloaded, 1.9 GB hard cap  
> **Live demo:** local `streamlit run app/Home.py` (deployment link to be added after publication)

An end-to-end, inspectable digital twin for direct-compression tablet quality. The platform links
formulation properties, compression-process parameters and five critical quality attributes in one
chain: public experimental calibration → data-driven quality models → multi-objective optimisation →
out-of-specification risk. It is explicitly **not** a GMP-validated system.

---

## What this is

- A **reduced-order mechanistic simulator** of direct compression: Heckel densification,
  Ryshkewitch–Duckworth tensile strength, Fell–Newton hardness, empirical friability/disintegration
  multipliers and a Weibull-style dissolution illustration.
- A **real-data benchmark** on 1,005 production batches and 1,982 literature formulations.
- A **multi-objective optimisation** of a virtual immediate-release tablet with a Pareto front and
  robustness analysis.
- A **risk explorer** for low force, high force, high lubricant, high speed and other failure modes.
- A **teaching-grade Streamlit application** with provenance badges and explicit limitations.

## What this is not

- Not a GMP-validated system, not a regulatory submission, not a batch-release tool.
- Not a clinical or therapeutic product.
- Not a DEM/FEM simulation, not a PAT/real-time control system.
- Not a claim that literature-only formulation descriptors predict tablet hardness across unseen APIs.
- Not a claim that mechanistic parameters transfer across equipment without re-calibration.

---

## Results at a glance

| Evidence | Result | Interpretation |
|---|---:|---|
| Production tensile strength (Lek, forward-in-time holdout) | **R² 0.76**, MAE 0.10 MPa | Strong process signal; useful for understanding, not release |
| Production dissolution (Lek) | MAE **2.44%** vs 2.71% baseline | Slight screening improvement; R² unstable |
| Production weight RSD (Lek) | **R² 0.11**, MAE 0.30% | Modest; useful only as a weak signal |
| FDT disintegration (group CV by API) | **R² 0.18**, MAE 24.8 s vs 28.2 s baseline | Modest but real formulation signal |
| FDT hardness | **No model beats the mean baseline** | Negative result: cross-study units dominate |
| FDT friability | **No model beats the mean baseline** | Negative result |
| Zenodo density (leave-one-formulation-out) | **R² 0.80**, Spearman 0.95 | Mechanistic trends transfer across formulations |
| Zenodo tensile (LOFO) | **R² 0.53**, MAE 0.77 MPa | Moderate; mixture-rule uncertainty is real |
| Riga external tensile ranking | **Spearman 0.87** | Ranking transfers |
| Riga external tensile absolute | **MAE 5.9 MPa** | Absolute scale does **not** transfer |
| Optimisation | 4,000 trials, 2,544 Pareto points, 10 feasible | In-silico hypotheses only |
| OOS risk | High-MgSt, low-force and high-force scenarios rank highest | Physically plausible, unvalidated against real OOS |

The negative results are part of the deliverable. They define the applicability domain and the
experiments needed next.

---

## The case study

A **virtual 25% w/w paracetamol immediate-release tablet**:

| Element | Value |
|---|---|
| Tablet weight | 300 mg |
| Diameter | 9 mm |
| API | Paracetamol 25% (poorly compactable model API) |
| Fillers | MCC 40.5%, lactose 30% |
| Disintegrant | Croscarmellose sodium 3% |
| Lubricant | Magnesium stearate 1% |
| Glidant | Colloidal silica 0.5% |
| Process | 12 kN, 40 rpm, 40 ms dwell (default) |
| Targets | Hardness 50–100 N, friability ≤ 1%, DT ≤ 900 s, Q30 ≥ 80%, RSD ≤ 2%, AV ≤ 15 |

The tablet has **not been manufactured**. All virtual predictions are exploratory.

---

## Presentation of the tool

<p align="center">
  <img src="marketing/assets/social-card.png" alt="Pharmaceutical Manufacturing Intelligence — from powder to tablet" width="100%" />
</p>

| Formulation explorer | Compression simulator |
|:---:|:---:|
| <img src="marketing/screenshots/03-formulation-explorer.png" alt="Formulation explorer" width="100%" /> | <img src="marketing/screenshots/04-compression-simulator.png" alt="Compression simulator" width="100%" /> |
| **Live mechanistic sandbox** — composition, CQA profile and 90% Monte Carlo band. | **Density–pressure curves** — public experiments, mixture rule and force sweep. |

| Quality prediction | Optimisation |
|:---:|:---:|
| <img src="marketing/screenshots/05-quality-prediction.png" alt="Quality prediction" width="100%" /> | <img src="marketing/screenshots/07-optimization.png" alt="Optimisation" width="100%" /> |
| **Real-data models** — Lek and FDT, baselines, bootstrap CIs and SHAP. | **Pareto landscape** — 4,000 NSGA-II trials, robust candidates. |

**→ [Open the full marketing gallery](marketing/README.md)**

---

## Data sources

| Dataset | Role | Rows / scope | Licence | Redistribution |
|---|---|---|---|---|
| **Lek Pharmaceuticals** | Real production, process → CQA | 1,005 batches, 2018–2021 | Article CC BY 4.0; Figshare record has no explicit dataset licence | Derived aggregates only |
| **Zenodo excipient characterisation** | Real experiments, mechanistic calibration | 13 density–pressure formulations, 12 RD parameter sets | CC BY 4.0 | Derived parameters only |
| **FDT formulations** | Literature-curated formulation → CQA | 1,982 formulations, 124 APIs | CC0 1.0 | Small curated table permitted with attribution |
| **Riga MCC/CaHPO₄** | External validation | 5 formulations × 5 replicates | CC BY 4.0 | Derived tables only |
| **Nat. Commun. 2026 source data** | Published benchmark | 546 validation points, ~30k simulations | Source Data CC BY 4.0; full repository CC BY-NC | Derived benchmark only |

The full 16.9 GB Zenodo archive was **not** downloaded. The selected 1.47 GB keeps the raw pure
compaction curves, preprocessed density–pressure tables, RD constants and particle data while
excluding raw blends, crushing archives and tomography. See `docs/data_licenses.md`.

---

## Dashboard

Nine pages:

1. **Overview** — question, evidence pyramid, headline results.
2. **Data provenance** — five sources, licences, budget, real/simulated separation.
3. **Formulation explorer** — live simulator, composition, CQA profile, force response.
4. **Compression simulator** — density–pressure curves, calibration metrics, force sweep.
5. **Quality prediction** — Lek and FDT models, baselines, bootstrap CIs, SHAP.
6. **Explainability** — SHAP, mechanistic sign checks, tornado sensitivity.
7. **Optimisation** — Pareto landscape, recommended candidates, robustness, re-ranking.
8. **OOS & risk** — scenario ranking, probability heatmap, distributions.
9. **Methods & limits** — equations, validation roadmap, regulatory crosswalk, limitations.

Every chart carries a provenance badge: `REAL`, `LITERATURE`, `BENCHMARK` or `SIMULATED`.

---

## Quick start

```bash
uv sync --extra dev
uv run python scripts/prepare_data.py
uv run python -m pharma_intel.calibration
uv run python -m pharma_intel.models
uv run python -m pharma_intel.validation
uv run python -m pharma_intel.optimization
uv run python -m pharma_intel.oos
uv run python -m pharma_intel.export_dashboard
uv run streamlit run app/Home.py
```

The processed artifacts are small. Raw downloads stay in `data/raw/` (gitignored). If the raw
archives are absent, `scripts/download_data.py` documents the exact URLs and the 1.9 GB cap.

### Quality checks

```bash
uv run ruff check .
uv run mypy src
uv run pytest
```

---

## Project structure

```text
.
├── app/                         # Streamlit application (Home + 8 pages)
│   ├── components/              # theme, charts, UI helpers, cached data
│   └── data/                    # compact JSON artifacts consumed by the app
├── config/                      # dataset, simulator, model and scenario configs
├── data/
│   ├── raw/                     # gitignored public downloads
│   ├── processed/               # compact analysis tables (gitignored)
│   └── manifests/               # provenance, licences, checksums
├── docs/                        # data cards, model cards, quality plan, limits
├── marketing/                   # screenshots, social card, launch copy
├── reports/
│   ├── benchmarks/              # metrics, calibration, optimisation, OOS
│   └── technical_report.md
├── scripts/                     # download, preparation, budget check
├── src/pharma_intel/            # simulator, calibration, models, validation
├── tests/                       # unit and integration tests
└── workflow/Snakefile           # reproducible DAG
```

---

## Reproducibility and leakage control

- **FDT:** `GroupKFold` by API. No formulation from a held-out API appears in training.
- **Lek:** forward-in-time 70/30 split by month and batch. Post-compression tablet, coating, yield
  and release columns are excluded from features.
- **Zenodo:** leave-one-formulation-out; the mixture rule is refitted without the held-out system.
- **Riga:** true external test; no Riga tensile or hardness data enter calibration.
- **Benchmarks:** bootstrap 95% confidence intervals for MAE and R².
- **Uncertainty:** Monte Carlo for process/material variability; local tornado sensitivity.
- **Seeds, versions, config hashes and dataset manifests** are stored with every artifact.
- **No test-set tuning.** Hyperparameters were fixed a priori.

---

## Limitations

- The Riga absolute transfer failure is a central result: the simulator ranks formulations but does
  not transfer absolute tensile strength across material grades and equipment.
- The FDT hardness and friability models do not beat the mean baseline across unseen APIs.
- The Lek dataset is one product family; the process model is not a general production model.
- Dissolution is a one-point production target plus an illustrative Weibull curve, not a full profile.
- No real OOS events are available; OOS probabilities are model-based and unvalidated.
- Capping/lamination is a heuristic index, not a mechanistic failure criterion.
- No DEM/FEM, no viscoelastic constitutive law, no PAT/real-time control.
- SHAP is attribution, not causation.
- **Research use only. Not a GMP-validated system.**

See `docs/limitations.md` and `docs/acceptance.md`.

---

## Licence and attribution

Code is released under the MIT licence. Data remain under their original licences:

- Lek: article CC BY 4.0; the Figshare dataset record has no explicit licence. Only derived
  aggregates are published.
- Zenodo: CC BY 4.0.
- FDT: CC0 1.0.
- Riga: CC BY 4.0.
- Nat. Commun. source data: CC BY 4.0; the full repository is CC BY-NC and is not redistributed.

If you use this work, cite the datasets and the methods papers listed in `CITATION.cff` and
`docs/data_licenses.md`.
