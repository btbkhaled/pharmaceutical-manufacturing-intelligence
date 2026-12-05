# Experimental validation roadmap

The in-silico results are hypotheses. This roadmap describes the smallest credible experimental
programme that would test them. It has **not** been executed.

## 1. Objective

Test whether the robust Pareto candidates from the simulator meet the virtual-tablet CQAs on a real
compaction simulator, and whether the observed ranking agrees with the model.

## 2. Design

| Element | Plan |
|---|---|
| Formulations | 3 candidates from the robust Pareto set + 1 control (default) |
| Compression forces | 3 levels: 8, 14, 20 kN |
| Replicates | 3 tablets per condition = 36 tablets |
| Uniformity | +10 tablets per formulation = 40 extra |
| Total | ~76 tablets |
| API | Paracetamol 25% w/w (or a safe model API agreed with the lab) |
| Equipment | Instrumented compaction simulator; 9 mm round flat punches |
| Measurements | weight, thickness, diameter, hardness, friability, disintegration, dissolution (Q30) |
| Environmental | record temperature/RH; keep blend and dies equilibrated |

## 3. Pre-registered analysis

- Primary endpoint: hardness at 14 kN for the best robust candidate vs control.
- Secondary: friability, disintegration, Q30, weight RSD, acceptance value.
- Model agreement: MAE and Spearman correlation between predicted and observed CQAs.
- All outcomes reported, including failures.
- A mixed model with formulation and force as fixed effects and run as a random effect.
- No optional stopping; no removal of inconvenient formulations.

## 4. Acceptance criteria

| CQA | Criterion |
|---|---|
| Hardness | 50–100 N |
| Friability | ≤ 1.0% |
| Disintegration | ≤ 900 s |
| Q30 | ≥ 80% |
| Weight RSD | ≤ 2.0% |
| Acceptance value | ≤ 15 |

## 5. What would count as model success?

- Spearman ρ ≥ 0.7 between predicted and observed hardness across the 12 formulation × force cells.
- Absolute hardness MAE ≤ 15 N on the experimental system.
- Correct sign for the force, MCC and MgSt effects.
- No safety or processability failure.

## 6. What would count as model failure?

- Wrong ranking of formulations.
- Absolute hardness error > 25 N.
- A formulation that cannot be compressed at the planned force.
- A CQA failure not anticipated by the risk page.

A failure would be reported and used to revise the model, not hidden.

## 7. Estimated resources

- ~76 tablets, one compaction-simulator session, one analyst-week.
- API/excipient consumption: < 100 g.
- No clinical, regulatory or GMP claim.
