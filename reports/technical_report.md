# Pharmaceutical Manufacturing Intelligence — Technical Report

**Project:** Signature Project 03  
**Date:** 5 December 2026  
**Status:** V1 complete · research use only  
**Author:** Khaled

---

## Executive summary

This project asks whether tablet quality can be predicted from formulation and direct-compression
process parameters, with an honest account of uncertainty and applicability. It combines a
reduced-order mechanistic simulator, real production data, literature-curated formulations and a
multi-objective optimisation of a virtual immediate-release tablet.

The strongest positive result is on **real production data**: compression-process signals predict
tablet tensile strength on a forward-in-time holdout with **R² 0.76** and MAE **0.10 MPa**, versus a
mean-baseline MAE of 0.30 MPa. The mechanistic simulator captures **relative-density trends** across
13 unseen excipient formulations with **R² 0.80** and Spearman 0.95, and transfers **ranking** to an
independent Riga MCC/CaHPO₄ system (Spearman 0.87–0.92). However, its **absolute** tensile scale does
not transfer (MAE 5.9 MPa). Literature-only formulation descriptors do **not** beat the mean baseline
for reported hardness or friability across 124 APIs. These negative results are retained and
discussed; they define the limits of the evidence.

The deliverable is a reproducible research platform: nine-route Next.js dashboard, calibrated
simulator, quality models, Pareto optimisation, OOS risk scenarios, model/data cards and a proposed
experimental validation roadmap. It is **not** a GMP-validated system.

---

## 1. Question and hypotheses

**Primary question.** Can tablet critical quality attributes be predicted from formulation and
direct-compression process parameters, with quantified uncertainty, and can a robust operating window
be identified without claiming regulatory validation?

| ID | Hypothesis | Outcome |
|---|---|---|
| H1 | A calibrated mechanistic model predicts porosity/tensile strength on held-out formulations | **Partially supported.** Density R² 0.80; tensile R² 0.53; absolute Riga transfer fails |
| H2 | A hybrid model beats mechanistic-only and ML-only baselines | **Partially supported.** Production tensile is strong; FDT hardness/friability are negative |
| H3 | Effects are physically consistent | **Supported for sign checks**; SHAP is not causal |
| H4 | Multi-objective optimisation finds feasible robust candidates | **Supported in silico**; not experimentally tested |
| H5 | OOS scenarios are rankable by risk | **Supported in silico**; no real OOS events |

---

## 2. Data

| Dataset | Role | Verified size | Licence |
|---|---|---:|---|
| Lek production | Real production, process → CQA | 1,005 batches × 90 variables | Article CC BY 4.0; dataset record lacks explicit licence |
| Zenodo excipients | Real experiments, mechanistic calibration | 13 density–pressure formulations; 12 RD sets | CC BY 4.0 |
| FDT formulations | Literature formulation → CQA | 1,982 formulations; 124 APIs | CC0 1.0 |
| Riga MCC/CaHPO₄ | External validation | 5 formulations × 5 replicates | CC BY 4.0 |
| Nat. Commun. 2026 | Published benchmark | 546 validation points; ~30k simulations | Source Data CC BY 4.0; repo CC BY-NC |

The full 16.9 GB Zenodo archive was not downloaded. The selected 1.47 GB includes the raw pure
compaction archive, preprocessed density–pressure tables, RD constants, particle data, Lek time
series and the benchmark source data. Raw blends, crushing archives and tomography were excluded.

**Data quality.** FDT hardness units are heterogeneous; 30 API names were recovered by nearest
descriptor matching; zero-coded powder properties were treated as missing. Lek is one product family
and contains only released batches. Riga contains five formulations, not six as stated in the brief;
the sixth file is a PDF readme.

---

## 3. Methods

### 3.1 Mechanistic simulator

The simulator implements:

- Heckel densification: \(\ln(1/(1-D)) = KP + A\);
- Ryshkewitch–Duckworth tensile strength: \(\sigma_t = \sigma_0 \exp(-k_b\varepsilon)\);
- Fell–Newton diametral hardness: \(F = \sigma_t \pi D t / 2\);
- elastic recovery from Riga;
- empirical friability/disintegration elasticities from FDT;
- a Weibull-style Q30 illustration;
- a USP <905>-style acceptance value from a 10-tablet Monte Carlo sample;
- a heuristic capping/lamination index.

Material properties are mixed by mass fraction. The MCC/DCPD/PGS subspace uses the Zenodo mixture
rules; API and lactose use conservative literature anchors, not fitted parameters. The virtual
tablet is therefore an extrapolation and is labelled as such.

### 3.2 Calibration

- Heckel \(K\) and \(A\): 13 Zenodo formulations.
- \(\sigma_0\) and \(k_b\): 12 published RD parameter sets, robust Huber fit.
- Strain-rate exponent: fixed at 0.05 because the Riga dwell/force design cannot identify it
  independently of formulation.
- Elastic recovery: linear in MCC fraction and force, Riga.
- Friability/disintegration elasticities: FDT, cross-study.

### 3.3 Quality models

- **FDT:** GroupKFold by API (5 folds); features are formulation and powder properties only.
- **Lek:** forward-in-time 70/30 split by month and batch; post-compression, coating, yield and
  release columns excluded.
- **Models:** mean baseline, Ridge, Random Forest, XGBoost.
- **Metrics:** MAE, RMSE, R², Spearman; bootstrap 95% CIs (400 resamples).
- **No test-set tuning.** Hyperparameters fixed a priori.

### 3.4 Optimisation

Five-objective NSGA-II (Optuna) over six formulation fractions and three process variables; 4,000
trials; feasibility filter; weighted recommendation; 100-sample Monte Carlo robustness for the top
candidates.

### 3.5 OOS scenarios

Nine scenarios (baseline, low/high force, high speed, high MgSt, low MCC, low disintegrant, high API,
tooling wear), each with 250 Monte Carlo samples. Probabilities are model-based and exploratory.

---

## 4. Results

### 4.1 Production tensile strength (Lek)

| Model | MAE (MPa) | R² | Spearman |
|---|---:|---:|---:|
| Mean baseline | 0.301 | −0.63 | — |
| Ridge | 0.185 | 0.16 | 0.36 |
| Random Forest | 0.102 | 0.75 | 0.70 |
| XGBoost | **0.101** | **0.76** | **0.74** |

Bootstrap 95% CI for XGBoost MAE: **0.094–0.109 MPa**; R² **0.71–0.80**. This is the strongest
result of the project.

### 4.2 Production dissolution and weight RSD

| Target | Best model | MAE | Baseline MAE | R² |
|---|---|---:|---:|---:|
| Dissolution average | Random Forest | 2.44% | 2.71% | −0.03 |
| Weight RSD | Random Forest | 0.302% | 0.348% | 0.11 |

Dissolution MAE improves slightly, but R² is unstable because released-batch variance is small.
Weight RSD has a modest signal. Neither is release-grade.

### 4.3 FDT models

| Target | Best model | MAE | Baseline MAE | R² | Verdict |
|---|---|---:|---:|---:|---|
| Hardness | Mean baseline | 0.762 | 0.762 | −0.004 | **Negative** |
| Friability | Mean baseline | 0.260 | 0.260 | −0.004 | **Negative** |
| Disintegration | Random Forest | **24.8 s** | 28.2 s | **0.18** | Modest positive |

The disintegration model has a bootstrap 95% CI of 23.5–26.4 s MAE and R² 0.08–0.27. Literature-only
formulation data are not enough for absolute hardness/friability prediction across unseen APIs.

### 4.4 Mechanistic validation

| Evaluation | R² | MAE | Spearman |
|---|---:|---:|---:|
| Zenodo LOFO relative density | **0.80** | 0.050 | 0.95 |
| Zenodo LOFO tensile | 0.53 | 0.77 MPa | 0.78 |
| Riga external tensile | −2.09 | 5.9 MPa | **0.87** |
| Riga external hardness | −1.15 | 295 N | **0.92** |

The contrast is the key scientific finding: **ranking transfers, absolute scale does not.** A new
material/equipment system requires re-calibration.

### 4.5 Optimisation

4,000 trials produced 2,544 Pareto points, of which 10 were feasible under the illustrative QTPP.
The top robust candidate: MCC 41.4%, lactose 10.6%, DCPD 4.3%, CCS 4.6%, MgSt 0.26%, 11.5 kN,
42.5 rpm, 65 ms; predicted hardness 100.2 N, friability 0.21%, DT 30.6 s, Q30 97.4%, capping index
0.31. These are hypotheses, not manufacturing instructions.

### 4.6 OOS risk

Highest model-based risks: high MgSt (dissolution), low force (hardness/capping) and high force
(hardness above upper limit). The ranking is physically plausible but **not validated against real
OOS events**.

---

## 5. Negative findings

1. **FDT hardness does not beat the mean baseline.** Cross-study units and methods dominate.
2. **FDT friability does not beat the mean baseline.** Same reason.
3. **Riga absolute transfer fails.** The simulator ranks but does not calibrate a new system.
4. **Lek dissolution R² is unstable.** MAE improves slightly; variance is small.
5. **No real OOS events.** The risk model is exploratory.
6. **Virtual tablet is unmanufactured.** All virtual predictions are extrapolations.

These findings are not incidental; they are the main reason the project is scientifically useful.

---

## 6. Discussion

### What works

- Process signals carry strong information about tensile strength on a future production period.
- Mechanistic density trends transfer across excipient formulations.
- Ranking transfers to an independent MCC/CaHPO₄ system.
- Formulation descriptors carry a modest disintegration signal.
- Multi-objective optimisation produces a coherent trade-off surface.

### What does not

- Literature-only formulation data are too heterogeneous for absolute hardness/friability.
- Mechanistic parameters are equipment- and material-specific.
- One-point dissolution is not a profile.
- A virtual tablet is not a product.

### Implication

The right architecture is **hybrid and honest**: mechanistic structure for extrapolation, real-data
models for local prediction, explicit applicability domains, and experimental re-calibration before
any decision. The project is a template for that architecture, not a validated product.

---

## 7. Validation roadmap

A minimal experimental programme is proposed in `docs/validation_roadmap.md`: 3 robust candidates +
1 control, 3 forces, 3 replicates, ~76 tablets, pre-registered CQA limits, mixed-model analysis.
Success criteria: Spearman ≥ 0.7 and hardness MAE ≤ 15 N; failure would be reported and used to
revise the model.

---

## 8. Limitations

- No GMP validation, no regulatory submission, no batch release.
- Riga absolute transfer fails.
- FDT hardness/friability negative.
- Lek one product family; released batches only.
- Dissolution illustrative; no full profile.
- OOS probabilities unvalidated.
- Capping index heuristic.
- No DEM/FEM, no PAT.
- SHAP is not causal.

See `docs/limitations.md` for the full list.

---

## 9. Regulatory context

The project uses ICH Q8(R2), Q9(R1) and Q10 vocabulary to structure QTPP, risk and lifecycle. It does
not claim compliance, validation or regulatory acceptance. See `docs/regulatory_crosswalk.md`.

---

## 10. Reproducibility

- Python 3.12, `uv.lock`, pinned dependencies.
- Seeds and config hashes in artifacts.
- Group/temporal/external splits documented.
- Bootstrap CIs and Monte Carlo seeds.
- 15 Python tests and a production Next.js build.
- `make all` regenerates the pipeline.

---

## 11. Conclusion

The project delivers a scientifically honest direct-compression digital twin. It shows a strong
production process signal, moderate mechanistic transfer, and clear failures of literature-only and
absolute-transfer claims. The next step is not a larger model; it is a small, pre-registered
experimental DoE.

**Research use only. Not a GMP-validated system.**

---

## References

1. ICH Q8(R2), Pharmaceutical Development.
2. ICH Q9(R1), Quality Risk Management.
3. ICH Q10, Pharmaceutical Quality System.
4. USP <905> Uniformity of Dosage Units; <711> Dissolution; <1216> Tablet Friability.
5. Heckel, R.W. (1961). Density–pressure relationships in powder compaction.
6. Kawakita, K., & Lüdde, K.H. (1971). Powder Technology 4, 61–68.
7. Ryshkewitch, E. (1953). J. Am. Ceram. Soc. 36, 65–68.
8. Fell, J.T., & Newton, J.M. (1970). J. Pharm. Sci. 59, 688–691.
9. Žagar, J., & Mihelič, J. (2022). Scientific Data 9, 99.
10. Abbas, F. et al. (2026). Nature Communications 17, 4739.
11. Tait, T. et al. (2024). Int. J. Pharm. 662, 124475.
12. Momeni, M. et al. (2023). BMC Research Notes.
13. Kukuls, K., & Mohylyuk, V. (2025). RSU Dataverse, DOI 10.48510/fk2/mfmndr.
14. Characterisation data of common pharmaceutical excipient powders and tablets (2026), Zenodo 16732963.
