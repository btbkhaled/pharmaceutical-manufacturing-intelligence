# Regulatory crosswalk

**This is not a regulatory submission, a GMP validation package or a design-space justification.**
The crosswalk shows how the project uses established quality concepts to structure its own work.

| Reference | Concept | How it is used here | What is not claimed |
|---|---|---|---|
| **ICH Q8(R2)** | Quality by Design, CQA, CPP, design space | QTPP, CQA list, process factors, exploratory operating window | No formal design space, no regulatory flexibility claim |
| **ICH Q9(R1)** | Quality risk management | Severity-weighted OOS scenarios, FMEA-style risk register | No formal risk assessment for a real product |
| **ICH Q10** | Pharmaceutical quality system | Model lifecycle, versioning, change control, documentation | No PQS implementation |
| **ICH Q6A** | Specifications | Illustrative CQA limits for the virtual tablet | Not a registered specification |
| **USP <905>** | Uniformity of dosage units | Acceptance-value illustration from a 10-tablet Monte Carlo sample | Not a compendial test result |
| **USP <711>** | Dissolution | Q30 illustration and a Weibull-style virtual profile | Not a validated dissolution method |
| **USP <1216>** | Tablet friability | Friability target and empirical model | Not a compendial apparatus study |
| **USP <701> / Ph. Eur. 2.9.3** | Disintegration | Disintegration target and empirical model | Not a compendial test result |
| **Ph. Eur. 2.9.1** | Friability | Reference method context | Not a compendial test result |
| **ALCOA+** | Data integrity | Provenance, checksums, versioning, seeds, immutable raw files | Not a validated electronic records system |
| **MCS** | Manufacturing Classification System | Educational screen of direct-compression feasibility | Not a formal MCS classification |

## Intended use statement

The platform is intended for:

- research and teaching in pharmaceutical technology;
- hypothesis generation about formulation/process trade-offs;
- demonstration of reproducible data science and mechanistic modelling;
- communication of uncertainty and negative results.

It is **not** intended for:

- batch release or regulatory disposition;
- clinical or therapeutic decision-making;
- commercial product development without independent experimental validation;
- substitution for a validated control strategy.

## Model lifecycle

1. **Version:** code, data manifest, calibration and model artifacts are versioned.
2. **Change control:** any change to equations, features or calibration requires a new model card.
3. **Monitoring:** the dashboard reports performance and applicability domain; drift is expected
   outside the public datasets.
4. **Retraining:** a new product family or equipment requires new experimental calibration.
5. **Retirement:** a model is retired when its applicability domain no longer covers the intended
   use.

## Research-use statement

> Research use only. This platform is not a GMP-validated system and must not be used for regulatory
> submissions, batch release or clinical decisions.
