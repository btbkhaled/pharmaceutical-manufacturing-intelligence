# Model card — FDT disintegration v1

## Intended use
Formulation screening and prioritisation of fast-disintegrating tablet prototypes.

## Not intended for
Compendial testing, batch release, absolute specification setting, clinical claims.

## Data
1,982 literature-curated formulations, 124 matched APIs. Features: API descriptors, dose, tablet
weight, powder properties, excipient fractions. Targets: reported disintegration time (s).

## Validation
5-fold GroupKFold by API.

| Model | MAE (s) | R² | Spearman |
|---|---:|---:|---:|
| Mean baseline | 28.2 | −0.00 | −0.07 |
| Ridge | 38.5 | −1.62 | 0.25 |
| Random Forest | **24.8** | **0.18** | **0.42** |
| XGBoost | 25.6 | 0.20 | 0.38 |

Bootstrap 95% CI for RF MAE: 23.5–26.4 s; R² 0.08–0.27.

## Key limitation
Cross-study methods and heterogeneous reporting dominate. The signal is modest and useful only for
screening.

## Research-use statement
Research use only. Not a GMP-validated system.
