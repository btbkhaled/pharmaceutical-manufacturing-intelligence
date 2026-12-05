# Model card — direct-compression simulator v1

## Intended use
Research and teaching; relative comparison of formulation/process scenarios; hypothesis generation.

## Not intended for
Batch release, regulatory submissions, clinical decisions, absolute specification setting for a new
material/equipment system without re-calibration.

## Inputs
Formulation fractions (API, MCC, lactose, DCPD, PGS, CCS, MgSt, silica), tablet weight, punch
diameter, compression force, pre-compression force, speed, dwell time.

## Outputs
Porosity, relative density, tensile strength, hardness, thickness, friability, disintegration,
Q30, weight RSD, acceptance value, capping index.

## Calibration
- 13 Zenodo MCC/DCPD/PGS density–pressure formulations.
- 12 published Ryshkewitch–Duckworth parameter sets.
- 5 Riga MCC/CaHPO4 formulations for process/elastic-recovery checks.
- FDT 1,982 formulations for friability/disintegration elasticities only.

## Performance
| Evaluation | Result |
|---|---|
| Zenodo LOFO relative density | R² 0.80, MAE 0.050, Spearman 0.95 |
| Zenodo LOFO tensile | R² 0.53, MAE 0.77 MPa, Spearman 0.78 |
| Riga external tensile | MAE 5.9 MPa, R² −2.09, Spearman 0.87 |
| Riga external hardness | MAE 295 N, R² −1.15, Spearman 0.92 |

## Key limitation
Absolute scale does not transfer to the Riga system. The simulator ranks but does not calibrate a
new equipment/material combination.

## Research-use statement
Research use only. Not a GMP-validated system.
