---
name: nascence-stage-3-external-validity-protocol
description: "UDMS Stage-3 external-validity gate spec: 8 formal pass/fail gates (independent replication, cross-domain generalization, calibration transfer, healthy-task false positives, shadow prediction, counterfactual economics, safety, reproducibility) required before any Stage-4 customer shadow pilot. DESIGNED, no gate run."
metadata:
  node_type: memory
  type: project
  originSessionId: 9bbae2ae-e05b-41b6-858c-ea49c801d6a9
  modified: 2026-08-27T06:47:49.514Z
---

Plan doc: `C:\Nascence\docs\plans\stage_3_external_validity_protocol.md` (🔵 DESIGNED).

**Core question.** Does UDMS retain diagnostic value when the data-generating process is no
longer the one it was designed around? Success is NOT "works everywhere" — it's knowing when
its dynamical representation is valid, calibrating to new regimes, and reliably abstaining
when invalid.

**The 8 gates** (all must pass to leave Stage 3): independent replication, cross-domain
generalization (≥3 genuinely different domain families), calibration transfer (frozen vs
domain-calibrated A/B on 200 nominal traces — must resolve the observed +521% Data Pipeline
false-positive metric), healthy-task false-positive test, shadow prediction on passive runs,
counterfactual economics (Net Counterfactual Value must be strictly positive), safety (zero
autonomous destructive intervention), external reproducibility.

**Status reality (2026-08-27).** Spec only — no gate has been run. UDMS program split to
`C:\UDMS` (F-0373). Stage-4 = real-world customer shadow pilot, gated on all 8 passing plus
positive net value in ≥3 new domains. Siblings:
[[project-nascence-freshstart-adversarial-experimental-roadmap]],
[[project-nascence-multidimensional-dynamical-field-plan]], [[project-udms-side-project]].
