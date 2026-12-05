# Changelog

All notable changes to this project are documented here.

## [0.1.0] — 2026-12-05

### Added
- Phase 0 data audit and 1.9 GB data budget.
- Processed data pipeline for Lek, Zenodo, FDT and Riga datasets.
- Reduced-order direct-compression simulator with Heckel, Ryshkewitch–Duckworth and Fell–Newton equations.
- Mechanistic calibration and leave-one-formulation-out validation.
- External Riga transfer test (ranking succeeds; absolute scale fails).
- Lek temporal models for tensile strength, dissolution and weight RSD.
- FDT group-CV models for hardness, friability and disintegration.
- Bootstrap 95% confidence intervals, 90% cross-conformal tensile intervals and SHAP attribution.
- Proxy low-tensile and high-RSD classifiers with ROC/AUPRC/Brier curves.
- Real Lek process trajectories and partial-dependence profiles.
- Global Sobol sensitivity analysis for the virtual tablet simulator.
- Five-objective NSGA-II optimisation of a virtual 25% paracetamol tablet.
- Nine OOS scenarios with Monte Carlo risk ranking.
- Nine-route Next.js 16 dashboard with a live in-browser TypeScript simulator, Recharts, provenance badges and responsive layout.
- Vercel production deployment and Open Graph card.
- Technical report, model cards, data cards, quality plan, risk register and validation roadmap.
- Unit and integration tests, plus a production Next.js build.

### Known limitations
- FDT hardness and friability do not beat the mean baseline.
- Riga absolute tensile transfer fails.
- The virtual tablet has not been manufactured.
- No real OOS events are available.
- Not GMP-validated.
