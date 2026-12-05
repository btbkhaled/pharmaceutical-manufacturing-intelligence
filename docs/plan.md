# Project 03 — detailed plan and delivered scope

**Status:** V1 delivered. This document records the plan that was executed, not a future wish list.

## 1. Objective

Build a research-grade direct-compression digital twin that predicts tablet CQAs from formulation
and process parameters, quantifies uncertainty, optimises trade-offs and explores OOS risk, without
claiming GMP validation.

## 2. Evidence tiers

| Tier | Data | Role |
|---|---|---|
| T1 | Zenodo 13 formulations + Riga 5 formulations | Mechanistic calibration and external validation |
| T2 | FDT 1,982 formulations, 124 APIs | Formulation-only models with group CV |
| T3 | Lek 1,005 production batches | Process-to-quality models with temporal validation |
| Application | Virtual 25% paracetamol tablet | Optimisation and OOS scenarios |

## 3. Data budget

1.47 GB downloaded, 1.9 GB cap. Full 16.9 GB Zenodo archive refused. See
`docs/phase0_data_audit.md`.

## 4. Work packages

1. Audit and GO/NO-GO.
2. Ingestion, schema and provenance.
3. Mechanistic simulator and calibration.
4. Quality models and baselines.
5. External validation.
6. Explainability.
7. Multi-objective optimisation.
8. OOS scenarios and risk ranking.
9. Next.js 16 / Vercel dashboard with live in-browser simulation.
10. Technical report, model cards, data cards and acceptance checklist.
11. Tests, CI, Docker and marketing.

## 5. Success criteria

See `docs/acceptance.md`. The key scientific criteria were pre-specified: group/temporal/external
splits, baselines, bootstrap CIs, and explicit negative findings.

## 6. Deliberate exclusions

Raw blends, raw crushing, tomography, optical microscopy, DEM/FEM, PAT, clinical claims and GMP
validation. Each exclusion is justified in `docs/phase0_data_audit.md` or `docs/limitations.md`.
