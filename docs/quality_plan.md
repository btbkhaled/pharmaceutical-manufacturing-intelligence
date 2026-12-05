# Quality plan (research-grade)

This is a **research quality plan** aligned with GMP vocabulary. It is not a GMP quality system, not
a validation master plan and not a regulatory submission.

## 1. Quality target product profile (QTPP)

| Element | Target |
|---|---|
| Dosage form | Immediate-release tablet |
| Route | Oral |
| Strength | 300 mg tablet, 25% paracetamol |
| Tablet geometry | 9 mm round, flat-faced |
| Hardness | 50–100 N |
| Friability | ≤ 1.0% |
| Disintegration | ≤ 900 s |
| Dissolution | Q30 ≥ 80% |
| Uniformity | Weight RSD ≤ 2.0%; AV ≤ 15 |
| Stability | Not assessed |

## 2. Critical quality attributes (CQA)

Hardness/tensile strength, friability, disintegration, dissolution, mass uniformity, acceptance
value. Capping/lamination is tracked as a risk index, not a CQA.

## 3. Critical process parameters (CPP)

Main compression force, pre-compression force, turret speed/dwell time, fill depth, lubrication
level. Environmental RH/temperature are recorded as context but not modelled in V1.

## 4. Critical material attributes (CMA)

API fraction and solubility, MCC/lactose/DCPD/PGS fractions, CCS/MgSt/silica fractions, PSD,
moisture, bulk/tapped density, flow indices, compressibility.

## 5. Data integrity

| Principle | Implementation |
|---|---|
| Attributable | Dataset IDs, DOIs, source cards |
| Legible | Data dictionary and units |
| Contemporaneous | Access dates and manifests |
| Original | Raw files retained locally, checksums |
| Accurate | Validation rules, unit audit, missingness report |
| Complete | All retained negative results |
| Consistent | Snake_case schema, source types |
| Enduring | Git history, tagged release |
| Available | Public derived artifacts and docs |

## 6. Model lifecycle

1. **Development:** fixed splits, baselines, no test tuning.
2. **Evaluation:** bootstrap CIs, external validation, applicability domain.
3. **Documentation:** model card, data card, limitations.
4. **Release:** version tag, changelog, reproducible environment.
5. **Monitoring:** performance and drift are expected outside the public datasets.
6. **Change control:** any equation/feature change requires a new model card and rerun.

## 7. Acceptance

See `docs/acceptance.md`. The checklist is updated only with evidence.

## 8. Research-use statement

> Research use only. Not a GMP-validated system. Not for regulatory submissions, batch release or
> clinical decisions.
