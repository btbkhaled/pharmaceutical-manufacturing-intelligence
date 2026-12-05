# Limitations

**Research use only. This platform is not a GMP-validated system.**

---

## 1. Evidence limitations

| Limitation | Consequence |
|---|---|
| Riga absolute transfer fails (tensile MAE 5.9 MPa) | The simulator is not a general cross-equipment predictor. Re-calibration is required for a new material/equipment system. |
| Riga rank transfer is good (ρ 0.87–0.92) | The simulator can support relative comparison, not absolute specification setting. |
| FDT hardness/friability models do not beat the mean baseline | Literature-only formulation descriptors are not enough for absolute CQA prediction across unseen APIs. |
| FDT hardness units are heterogeneous | No absolute Newton claims are made from FDT. |
| Lek is one product family | The process model is not a general production model. |
| Lek contains only released batches | No real OOS event is available to validate OOS probabilities. |
| Dissolution is a one-point target | The virtual dissolution profile is illustrative, not validated. |
| Zenodo mixture rules are weak for some parameters | Tensile predictions carry wide uncertainty; the simulator is reduced-order. |
| No DEM/FEM | Capping, lamination, segregation and die-fill dynamics are not mechanistically resolved. |
| No PAT/real-time control | The platform is offline and retrospective. |
| No experimental validation of the virtual tablet | Every virtual recommendation is a hypothesis. |

## 2. Statistical limitations

- The FDT group CV has 124 API groups but highly unbalanced group sizes.
- The Lek temporal split is one forward holdout, not a rolling-origin evaluation.
- Bootstrap intervals describe sampling variability of the observed test set, not model
  misspecification or dataset shift.
- Multiple targets are modelled separately; residual correlations are not exploited.
- Hyperparameters were fixed a priori to avoid test-set tuning; this may underfit relative to a
  fully tuned benchmark.
- SHAP values are attribution on correlated features, not causal effects.

## 3. Data governance limitations

- The Lek Figshare record has no explicit dataset licence; only derived aggregates are published.
- The Nat. Commun. full repository is CC BY-NC and is not redistributed.
- Raw Zenodo and Riga files are not in the public repository.
- The public app contains downsampled aggregates, not batch-level records.

## 4. Regulatory limitations

- No GMP validation, no IQ/OQ/PQ, no computer-system validation, no 21 CFR Part 11 compliance.
- No regulatory submission, no design space, no control strategy, no batch release.
- ICH Q8/Q9/Q10 vocabulary is used to structure the work, not to claim compliance.
- The MCS label is an educational heuristic, not a formal MCS classification.

## 5. What would change the conclusion?

- A prospective challenge study with deliberately low/high force and lubricant levels.
- An external tablet dataset with harmonised hardness units and compression force.
- A second production product family.
- Experimental validation of the top Pareto candidates.
- A full dissolution profile dataset.

Until then, the platform remains a research and teaching tool.
