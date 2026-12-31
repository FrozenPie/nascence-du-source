# Stage 3: External Validity & Real-World Viability Protocol

> **Status: ⚫ ARCHIVED (2026-08-29, D-0076, J-0352) — moved out of active Nascence plans. Protocol spec
> only, no gate ever run here; the live UDMS external-validity work continues under `C:\UDMS\docs\`
> (see e.g. `udms_structural_inference_and_residual_epistemology_roadmap.md`) rather than this doc
> specifically. UDMS program split to `C:\UDMS` 2026-08-27 (F-0373).**

## 1. Core Stage 3 Scientific Mandate
**Central Question:** Does UDMS retain useful diagnostic value when the data-generating process is no longer the one we designed it around?

The true measure of success is **NOT** "works everywhere universally," but rather that the system:
* Can determine when its dynamical representation is valid.
* Can calibrate to a new operating regime.
* Can provide early warning when valid, and reliably abstain when invalid.

## 2. The 8 Formal Pass/Fail Gates

To advance beyond Stage 3, the UDMS system must successfully clear all 8 formal gates:

1. **Gate 1: Independent Replication**
   * Core effect reproduced by a third party without developer tuning.
2. **Gate 2: Cross-Domain Generalization**
   * Positive advantage demonstrated in $\ge$ 3 genuinely different domain families.
3. **Gate 3: Calibration Transfer Test**
   * A/B experiment comparing Frozen Calibration vs. Domain-Specific Calibration, demonstrating whether generic machinery transfers when calibrated locally.
4. **Gate 4: Healthy-Task False-Positive Test**
   * Rigorous evaluation on healthy tasks that exhibit monotonic context growth, doc ingestion, retry bursts, and exploratory debugging, ensuring no catastrophic false escalations.
5. **Gate 5: Shadow Prediction Test**
   * Demonstration of prospective predictive value on passive, uninfluenced runs.
6. **Gate 6: Counterfactual Economics**
   * Quantifying hypothetical savings versus potential harm on tasks that eventually succeed (see Section 4).
7. **Gate 7: Safety Gate**
   * Zero autonomous destructive intervention; the system remains purely passive and advisory.
8. **Gate 8: External Reproducibility**
   * Full analysis is independently reproducible by an external operator.

## 3. Calibration Transfer Experiment Specification

This test evaluates if the underlying manifold mathematics generalize when exposed to out-of-distribution (OOD) domains, contrasting a rigid model against an adaptable one.

* **Condition A (Frozen Calibration):** UDMS trained on Domain A is deployed unchanged onto Domain B.
* **Condition B (Domain-Calibrated):** The same UDMS mathematical machinery is calibrated purely on 200 nominal (healthy) Domain B traces, requiring no failure examples.

**Key Metrics:**
* $\Delta$ CPST (Critical Point Shift Time) between conditions.
* False Positive Rate reduction.
* Specific evaluation of whether the observed +521% Data Pipeline failure metric is eliminated via successful calibration or appropriate abstention.

## 4. Counterfactual Harm-vs-Benefit Accounting Formula

To evaluate the economic and practical viability of the system, we apply the following formal accounting of value:

$$
\text{Net Counterfactual Value} = \text{Avoided True Failures} + \text{Avoided Wasted Compute} - \text{Harm from Premature Interventions on Healthy Tasks} - \text{UDMS Sidecar Cost}
$$

A positive Net Counterfactual Value is strictly required for overall viability.

## 5. Transition Criteria to Stage 4

Advancement to Stage 4 (Real-World Customer Shadow Pilot) requires:
1. Unambiguous PASS results on all 8 Formal Pass/Fail Gates.
2. A strictly positive Net Counterfactual Value in at least 3 distinct new domains.
3. Successful demonstration of the Calibration Transfer Test (Condition B significantly outperforming Condition A, maintaining low false positive rates).
4. Codebase stabilization, external reproducibility verified, and the safety gate strictly maintained.
