# Marketing kit — Pharmaceutical Manufacturing Intelligence

<p align="center">
  <img alt="Research use only" src="https://img.shields.io/badge/research_use_only-not_GMP-b45309?style=flat-square" />
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=nextdotjs" />
  <img alt="Vercel" src="https://img.shields.io/badge/Vercel-deployed-000000?style=flat-square&logo=vercel" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
</p>

### A calibrated direct-compression digital twin for tablet quality — real production batches, public experiments, honest uncertainty.

**Live dashboard:** <https://pharmaceutical-manufacturing-intell.vercel.app>  
**Repository:** `pharmaceutical-manufacturing-intelligence`

---

## Social card

![Social card](assets/social-card.png)

## Screenshot gallery

| Overview | Data provenance |
|:---:|:---:|
| ![Overview](dashboard/01-overview.png) | ![Data provenance](dashboard/02-data.png) |

| Formulation studio | Compression lab |
|:---:|:---:|
| ![Formulation studio](dashboard/03-formulation.png) | ![Compression lab](dashboard/04-compression.png) |

| Quality models | Explainability |
|:---:|:---:|
| ![Quality models](dashboard/05-models.png) | ![Explainability](dashboard/06-explainability.png) |

| Optimization | OOS & risk |
|:---:|:---:|
| ![Optimization](dashboard/07-optimization.png) | ![OOS risk](dashboard/08-risk.png) |

| Methods & limits |
|:---:|
| ![Methods](dashboard/09-methods.png) |

### Responsive

| Mobile overview | Mobile formulation studio |
|:---:|:---:|
| ![Mobile overview](dashboard/mobile-overview.png) | ![Mobile formulation](dashboard/mobile-formulation.png) |

---

## One-line pitch

A direct-compression digital twin that predicts tablet quality, finds robust formulation/process trade-offs, and says out loud where the evidence stops.

## 90-second demo script

**0–10 s.** “Direct compression is simple in principle and hard in practice: force, speed, lubricant and formulation all move hardness, friability, disintegration and dissolution.”

**10–25 s.** “This project links 1,005 real production batches, 1,982 literature formulations and 18 experimental excipient systems in one inspectable chain.”

**25–45 s.** “The mechanistic simulator uses Heckel densification, Ryshkewitch–Duckworth strength and Fell–Newton hardness. It captures density trends on unseen formulations with R² 0.80, and ranks an independent Riga system with Spearman 0.87.”

**45–60 s.** “But the absolute Riga transfer fails. We show that. The production tensile model is strong — R² 0.76 — while literature-only hardness and friability do not beat the mean baseline.”

**60–75 s.** “The optimisation page finds a Pareto front and robust candidates. The OOS page shows where low force, high force and high lubricant break the process.”

**75–90 s.** “It is research use only, not GMP-validated. The next step is a small experimental DoE, not a bigger model.”

## LinkedIn post

> Can we predict tablet quality before compression?
>
> I built a direct-compression digital twin around three evidence tiers:
>
> • 1,005 real production batches (Lek, 2018–2021)  
> • 1,982 literature formulations (124 APIs)  
> • 18 experimental excipient systems (13 Zenodo + 5 Riga)
>
> What worked: production tensile strength on a forward-in-time holdout (R² 0.76), mechanistic density trends (R² 0.80), and rank transfer to an independent MCC/CaHPO₄ system (Spearman 0.87).
>
> What did not: absolute mechanistic transfer (MAE 5.9 MPa), and literature-only hardness/friability models that do not beat the mean baseline.
>
> The negative results are in the product. They define the applicability domain and the next experiment.
>
> Stack: Python, scikit-learn, XGBoost, SHAP, Optuna NSGA-II, Next.js.
>
> Research use only. Not a GMP-validated system. #pharmaceutical #manufacturing #QbD #digitaltwin #datascience

## X thread

1/ Can tablet quality be predicted before compression? I built a direct-compression digital twin with 1,005 real batches, 1,982 formulations and 18 experimental systems. 🧵
2/ The mechanistic core: Heckel densification, Ryshkewitch–Duckworth strength, Fell–Newton hardness. It captures density trends on unseen formulations (R² 0.80).
3/ External test: ranking transfers to an independent Riga MCC/CaHPO₄ system (Spearman 0.87), but absolute tensile scale fails (MAE 5.9 MPa). That is a real limit, not a bug.
4/ Production reality: process signals predict tensile strength on a future period (R² 0.76). Literature-only hardness/friability? No model beats the mean baseline across 124 APIs.
5/ Optimisation uses 4,000 NSGA-II trials and a Pareto front. OOS scenarios rank low force, high force and high MgSt as the main risks.
6/ Research use only. Not GMP-validated. The next step is a small experimental DoE, not a bigger model. Repo + dashboard in the comments.

## Portfolio blurb

**Pharmaceutical Manufacturing Intelligence** — A calibrated direct-compression digital twin that predicts tablet CQAs from formulation and process parameters, quantifies uncertainty and optimises trade-offs. Built with Python, XGBoost, SHAP, Optuna and Next.js on 1,005 production batches, 1,982 formulations and 18 experimental systems. The project deliberately reports where mechanistic and literature-only models fail — including a negative external transfer — and proposes an experimental validation roadmap instead of overclaiming.

## Hashtags

`#PharmaceuticalManufacturing` `#DirectCompression` `#QualityByDesign` `#DigitalTwin` `#Tableting` `#MachineLearning` `#Nextjs` `#XGBoost` `#Optuna`
