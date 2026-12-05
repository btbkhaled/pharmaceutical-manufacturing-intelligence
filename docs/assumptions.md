# Physical assumptions and model justification

Every equation in the simulator is a deliberate simplification. This document states what is
assumed, why, and where the assumption is likely to fail.

---

## 1. Heckel densification

\[
\ln\left(\frac{1}{1-D}\right) = K P + A
\]

- \(D\) is relative density; \(P\) is compaction pressure (MPa).
- \(K\) is related to the yield pressure; \(A\) captures initial packing.
- **Assumption:** densification follows a first-order process in pressure.
- **Valid:** plastic/brittle excipients over a moderate pressure range (MCC, DCPD, PGS).
- **Fails:** very elastic materials, strong work-hardening, low-pressure die filling, and
  out-of-die relaxation not captured by the in-die fit.
- **Calibration:** 13 Zenodo density–pressure formulations. The pure-material fits are good
  in-sample (R² 0.89–0.998); the mixture rule is only moderate out-of-formulation (K R² 0.21,
  A R² 0.45). This is reported, not hidden.

## 2. Ryshkewitch–Duckworth tensile strength

\[
\sigma_t = \sigma_0 \exp(-k_b \varepsilon)
\]

- \(\varepsilon\) is porosity; \(\sigma_0\) is the extrapolated zero-porosity strength; \(k_b\) is a
  bonding parameter.
- **Assumption:** strength is controlled by the load-bearing solid fraction.
- **Valid:** brittle compacts over a porosity range; widely used for pharmaceutical blends.
- **Fails:** viscoelastic recovery, capping/lamination, strong API–excipient interactions, and
  tableting at very high speed.
- **Calibration:** published diametrical constants for 12 Zenodo formulations. The global mixture
  rule has a negative leave-one-out R² for \(\sigma_0\) (outlier DCPD–PGS 50-50), so the simulator
  uses a robust Huber fit and reports the uncertainty.

## 3. Fell–Newton diametral hardness

\[
\sigma_t = \frac{2F}{\pi D t} \quad\Rightarrow\quad F = \frac{\sigma_t \pi D t}{2}
\]

- \(F\) is diametral crushing force (N), \(D\) diameter (mm), \(t\) thickness (mm).
- **Assumption:** round, flat-faced tablet; failure by diametral tension.
- **Fails:** bevelled/oblong tablets, laminated compacts, and non-uniform density distributions.
- The virtual tablet is round and flat-faced by design, so the equation is appropriate for the
  scenario — not for arbitrary tablet shapes.

## 4. Elastic recovery

\[
ER = a + b f_{MCC} + c F
\]

- **Assumption:** recovery increases with MCC content and force over the Riga window.
- **Calibration:** Riga, 25 tablets.
- **Fails:** outside the Riga composition/force range; recovery is also time- and speed-dependent.

## 5. Friability and disintegration

Empirical log-log relationships calibrated on FDT:

\[
\log(\text{friability}) = a + b \log(\text{hardness})
\]
\[
\log(DT) = c + d \log(\text{hardness})
\]

- **Assumption:** harder tablets are less friable and disintegrate more slowly.
- **Fails:** the FDT data are cross-study; units and methods are heterogeneous. These are shape
  multipliers, not mechanistic laws.
- The model clips outputs to plausible ranges and the dashboard labels them as empirical.

## 6. Dissolution

\[
Q(t) = Q_\infty \left[1 - \exp\left(-k t^n\right)\right]
\]

- **Assumption:** a single Weibull-like curve captures the immediate-release profile.
- **Calibration:** Lek has only a one-point release target; the virtual profile is **illustrative**.
- **Fails:** real dissolution can be biphasic, solubility-limited, or affected by API polymorph and
  surface area. No claim of a validated dissolution model is made.

## 7. Uniformity

\[
AV = |M - \bar{X}| + k s
\]

- **Assumption:** a 10-tablet Monte Carlo sample with a normal mass distribution is a reasonable
  illustration of USP <905>-style risk.
- **Fails:** real fill-mass distributions can be skewed; content uniformity also depends on blend
  uniformity, not only mass.

## 8. Capping/lamination

\[
\text{risk} = \max\left(0,\frac{ER-12}{8}\right) + \max\left(0,\frac{\varepsilon-0.22}{0.10}\right)
\]

- **Assumption:** high elastic recovery and high porosity increase capping risk.
- **Fails:** capping is a complex fracture phenomenon; this is a heuristic index, not a validated
  failure criterion.

## 9. First-order mixing

Material properties are mixed by mass fraction:

\[
\theta_{blend} = \sum_i w_i \theta_i
\]

- **Assumption:** no strong interaction beyond the calibrated MCC/DCPD/PGS subspace.
- **Fails:** API–excipient interactions, percolation thresholds, and lubricant over-blending.
- API and lactose parameters are **literature anchors**, not fitted values. The virtual tablet is
  therefore an extrapolation and is labelled as such.

---

## 10. What would falsify the model?

- A formulation with a measured tensile strength far outside the predicted 90% interval.
- A force–hardness curve with the wrong sign or a plateau not captured by Heckel.
- A formulation where MCC increases friability or MgSt increases strength.
- An external dataset where the rank correlation is near zero.
- A Riga-like transfer where the absolute error is small but the ranking is wrong (the opposite of
  what we observed).

The first external test (Riga) already falsified the **absolute-scale** claim. The project reports
that failure rather than tuning it away.
