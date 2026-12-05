# Model card — Lek tablet tensile strength v1

## Intended use
Process understanding and early-warning screening on the Lek product family.

## Not intended for
Batch release, other products, other sites, regulatory submissions.

## Data
1,005 released batches, 2018–2021. Features: incoming material properties + compression-process
signals. Excluded: post-compression tablet, coating, yield and release columns.

## Validation
Forward-in-time 70/30 split: 703 train / 302 test batches.

| Model | MAE (MPa) | R² | Spearman |
|---|---:|---:|---:|
| Mean baseline | 0.301 | −0.63 | — |
| Ridge | 0.185 | 0.16 | 0.36 |
| Random Forest | 0.102 | 0.75 | 0.70 |
| XGBoost | **0.101** | **0.76** | **0.74** |

Bootstrap 95% CI for XGBoost MAE: 0.094–0.109 MPa; R² 0.71–0.80.

## Explainability
SHAP attribution is dominated by process signals (`startup_tbl_fill_mean`, compression force/fill
variability) and incoming material moisture/PSD. Attribution is not causal.

## Key limitation
One product family; anonymised product codes; released batches only.

## Research-use statement
Research use only. Not a GMP-validated system.
