# Risk register

FMEA-style register for the **research prototype**, not a GMP risk assessment. Severity (S),
occurrence (O) and detection (D) are 1–5; RPN = S × O × D.

| ID | Risk | Effect | S | O | D | RPN | Mitigation |
|---|---|---|---:|---:|---:|---:|---|
| R1 | Riga absolute transfer fails | Simulator cannot set absolute specifications | 5 | 5 | 1 | 25 | Report as negative result; use ranking only; re-calibrate per system |
| R2 | FDT hardness units heterogeneous | Wrong absolute hardness model | 5 | 5 | 2 | 50 | No absolute claims; rank metrics; explicit unit flag |
| R3 | FDT cross-study confounding | Model learns study artefacts | 4 | 4 | 3 | 48 | Group CV by API; negative result retained |
| R4 | Lek one product family | Poor generalisation | 4 | 4 | 2 | 32 | Temporal split; applicability domain; no broad claim |
| R5 | No real OOS events | OOS probabilities unvalidated | 4 | 5 | 2 | 40 | Label exploratory; validation roadmap |
| R6 | Dissolution one-point target | Virtual profile misleading | 3 | 4 | 2 | 24 | Label illustrative; no Q30 claim for real product |
| R7 | Capping heuristic | False confidence in failure risk | 4 | 3 | 3 | 36 | Call it an index; experimental confirmation required |
| R8 | Mixture-rule extrapolation | Virtual tablet outside calibration | 4 | 4 | 2 | 32 | Applicability-domain warning; API/lactose anchors |
| R9 | Data licence ambiguity (Lek) | Redistribution problem | 4 | 2 | 1 | 8 | Derived aggregates only; no raw CSV |
| R10 | Data budget creep | Repo bloat | 2 | 2 | 1 | 4 | CI `du -sh`; hard cap 1.9 GB |
| R11 | Vercel deployment drift | Stale build or wrong URL | 2 | 2 | 1 | 4 | Deploy from `dashboard/`; set `NEXT_PUBLIC_APP_URL`; verify OG metadata |
| R12 | Overclaiming GMP | Reputational/regulatory risk | 5 | 2 | 1 | 10 | Persistent disclaimer; vocabulary control |

## Highest-priority controls

1. **R2 / R1:** never present an absolute FDT hardness or Riga tensile prediction as validated.
2. **R5:** no batch-release language around OOS probabilities.
3. **R9:** no raw Lek data in the public repository.
4. **R12:** every page carries the research-use-only banner.
