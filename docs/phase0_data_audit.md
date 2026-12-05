# Phase 0 — Data audit and GO decision

**Project:** Pharmaceutical Manufacturing Intelligence  
**Date:** 5 December 2026  
**Decision:** **GO** for the three-tier direct-compression case study.

---

## 1. Audit scope

The audit asked four questions:

1. Can we build a mechanistic direct-compression simulator from public experimental data?
2. Can we learn formulation → quality relationships from public formulations without leakage?
3. Can we learn process → quality relationships from real production batches with a temporal split?
4. Can we keep the public repository small, legally clean and reproducible under a 1.9 GB cap?

---

## 2. Verified sources

| Source | Verified content | Rows / scope | Licence |
|---|---|---:|---|
| Lek Pharmaceuticals | `Laboratory.csv` 55 columns; `Process.csv` 35 columns; 28 MB time series | **1,005 batches**, 4 strengths, 9 batch sizes, 2018-11 to 2021-04 | Article CC BY 4.0; Figshare record has no explicit dataset licence |
| Zenodo excipient characterisation | 13 density–pressure tables; 12 Ryshkewitch–Duckworth parameter sets; effective true densities; raw pure compaction curves | **13 formulations**; 12 RD sets | CC BY 4.0 |
| FDT formulations | 1,982 × 79 formulation table; API list with 126 entries | **1,982 formulations**, **124 matched APIs** | CC0 1.0 |
| Riga MCC/CaHPO₄ | 5 formulations × 5 replicates; 29 variables | **25 tablets** | CC BY 4.0 |
| Nat. Commun. 2026 source data | 546 validation points; ~30,000 simulation rows | **546 + 30k** | Source Data CC BY 4.0; full repository CC BY-NC |

The Riga record was described in the project brief as six formulations, but the published files
contain **five** data files (`1004`, `1005`, `1006`, `1008`, `1009`) plus a PDF readme (`1007`).
The audit records the verified count: **5 formulations × 5 replicates = 25 tablets**.

---

## 3. Data budget

| Category | Size |
|---|---:|
| Zenodo raw pure compaction (`Compaction (single) - pure.zip`) | 1.30 GB |
| Zenodo processed + true density | 0.11 GB |
| Zenodo particle characterisation | 0.03 GB |
| Lek production + time series | 0.03 GB |
| FDT formulations | 0.0004 GB |
| Riga validation | 0.0001 GB |
| Nat. Commun. benchmark | 0.004 GB |
| **Total downloaded** | **~1.47 GB** |
| Hard cap | 1.9 GB |

Excluded: full 16.9 GB Zenodo archive, raw binary/ternary blends (1.9/1.6 GB), raw tablet crushing
(1.27 GB), X-ray tomography (~3.6 GB), optical microscopy (~4.5 GB), double compaction (882 MB) and
variable ejection speed (1.37 GB). The preprocessed density–pressure tables and published RD
constants provide the calibration signal at a fraction of the volume.

---

## 4. Data quality findings

### 4.1 FDT

- **No API name in the main table.** API identity was recovered by exact matching on nine molecular
  descriptors against the companion API list. 30 rows required nearest-neighbour matching after
  rounding; these are flagged in `api_name_imputed`.
- **Hardness units are heterogeneous.** Values range 0.81–21.67 and are mostly reported in kg/cm²
  or unspecified units; tablet diameter is not always available. The project therefore keeps
  `hardness_unit = reported_unspecified` and avoids absolute Newton claims for FDT.
- **Powder properties contain zero-coded missing values.** Bulk density, tapped density, thickness
  and angle of repose zeros were converted to NaN. Tapped density has one extreme value (840); it
  is set to NaN above 5 g/cm³.
- **Excipient masses are not a complete mass balance.** API + listed excipients leave an
  `other_fraction`; this is retained as a feature, not silently imputed.
- **Cross-study methods dominate.** Different punches, speeds, hardness testers and disintegration
  methods are pooled in the source. Group CV by API is necessary but not sufficient to remove
  study-level confounding.

### 4.2 Lek

- 1,005 rows, 55 laboratory + 35 process columns; all CQA columns are present.
- Missingness is low (<2% for most columns), concentrated in API impurities for one API code.
- The dataset contains only **released batches**; all quality results are within specification.
- The process table already contains extracted time-series features; the raw 10-second trajectories
  are retained for provenance but are not required for the V1 model.
- Product codes and strengths are anonymised; the model is a **single-product-family** process model,
  not a general production model.

### 4.3 Zenodo

- 13 density–pressure formulations: pure MCC, DCPD, PGS, five binaries and four ternaries.
- Each CSV contains density (g/cm³), maximum compaction pressure (MPa) and punch deformation (mm).
- Effective true densities are provided for 12 formulations; the 6 mm DCPD geometry reuses the DCPD
  density.
- Heckel fits are good in-sample (R² 0.89–0.998), but leave-one-formulation-out mixture-rule
  prediction is only moderate (K R² 0.21, A R² 0.45).
- Ryshkewitch–Duckworth constants are published directly; the DCPD–PGS 50-50 diametrical σ₀ is an
  outlier (87.3 MPa), which makes a global linear mixture rule unstable.

### 4.4 Riga

- 5 formulations × 5 replicates; force, dwell, solid fraction, tensile strength and energies.
- The compression simulator uses CaHPO₄, mapped to the chemically similar DCPD anchor.
- The absolute tensile scale is much higher than the Zenodo MCC/DCPD system at similar pressure;
  this is the central external-transfer finding.

---

## 5. Leakage and splitting decisions

| Dataset | Split | Leakage control |
|---|---|---|
| FDT | GroupKFold by API (5 folds) | No API in both train and test |
| Lek | Forward-in-time 70/30 by month and batch | No future batch in training |
| Zenodo | Leave-one-formulation-out | Mixture rule refitted without the held-out formulation |
| Riga | External test only | No Riga tensile/hardness data in calibration |
| Nat. Commun. | Benchmark only | Never used for training |

Post-compression tablet measurements, coating results, yields and release results are excluded from
the Lek feature set. Product/batch identifiers and dates are excluded.

---

## 6. GO / NO-GO

| Criterion | Threshold | Result |
|---|---|---|
| Lek batches with usable CQA | ≥ 900 | **1,005** ✅ |
| Lek process variables | ≥ 20 | **35** ✅ |
| Zenodo pure/ blend formulations | ≥ 10 | **13** ✅ |
| Zenodo RD parameter sets | ≥ 8 | **12** ✅ |
| FDT formulations with targets | ≥ 1,500 | **1,982** ✅ |
| FDT APIs for group split | ≥ 20 | **124** ✅ |
| Riga formulations × replicates | ≥ 5 × 5 | **5 × 5** ✅ |
| Data budget | ≤ 1.9 GB | **1.47 GB** ✅ |
| Licences documented | Yes | ✅ |

**Decision: GO.**

The project proceeds with a three-tier design:

1. mechanistic calibration and external validation;
2. formulation-only models with group CV;
3. production process models with temporal validation.

The virtual tablet is an application scenario, not a fourth evidence tier.

---

## 7. Fallbacks (not triggered)

- If Lek failed: drop the production tier and keep FDT + simulator.
- If Zenodo failed: use Riga + literature parameter priors; label the simulator as
  literature-calibrated.
- If FDT failed: keep the simulator and production model; drop formulation-only claims.
- If Riga failed: use Zenodo LOFO only; no external transfer claim.

None of these fallbacks was required.
