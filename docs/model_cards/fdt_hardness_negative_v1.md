# Model card — FDT hardness and friability (negative result)

## Intended use
Documentation of a failed benchmark. This is a negative result, not a deployable model.

## Data and validation
1,982 formulations, GroupKFold by API. Features exclude all tablet outcomes.

## Results
| Target | Best model | MAE | Baseline MAE | R² |
|---|---|---:|---:|---:|
| Hardness | Mean baseline | 0.762 | 0.762 | −0.004 |
| Friability | Mean baseline | 0.260 | 0.260 | −0.004 |

Random Forest and XGBoost did **not** beat the mean baseline for either target.

## Interpretation
Literature-only formulation descriptors and powder properties are insufficient to predict reported
hardness/friability across unseen APIs. Heterogeneous units, methods and study effects dominate.

## Consequence
No absolute FDT hardness/friability claim is made. The result motivates process-aware and
mechanistic approaches, and is retained in the report.

## Research-use statement
Research use only. Not a GMP-validated system.
