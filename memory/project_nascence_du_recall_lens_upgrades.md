---
name: nascence-du-recall-lens-upgrades
description: "Three recall techniques PROVEN on Du's real telemetry by the UDMS research program but never wired into Du, parked in docs/staged/du_recall_lens_upgrades.md (founder-parked 2026-08-27, 'we will come back to them' — stays parked under J-0291, F-0374). Spectral diffusion +2.69pp forward prediction on 68,985 real transitions; deterministic fact anchoring +4.82pp; counterfactual-ensemble re-ranking +9.10pp top-1 (at −3.65pp top-3 recall). Do not build until founder un-parks via /decide AND the M2 shadow read (J-0280) lands."
metadata:
  node_type: memory
  type: project
  originSessionId: 9bbae2ae-e05b-41b6-858c-ea49c801d6a9
  modified: 2026-08-27T19:13:59.801Z
---

**Plan doc:** `C:\Nascence\docs\staged\du_recall_lens_upgrades.md` (🔵 STAGED, parked).
Split off from the UDMS program (`C:\UDMS`) after the 2026-08-27 12-agent verification pass
separated real results from narrative — see [[project-udms-side-project]],
`C:\UDMS\docs\plans\udms_lens_atlas.md` (§1 proven lenses, §5 cite-numbers-not-prose
warning list) and `udms_orphan_scripts_master_catalog.md`.

**The three proven lenses (real computed numbers, leak-free chronological splits, scripts
still runnable — `C:\UDMS\scripts\test_{d,h,p,q,n}_*.py` read Du's live data via
`NASCENCE_DATA_DIR = C:\Nascence\data`):**
1. **Spectral diffusion** over concept co-occurrence: +2.69pp (30.41% → 33.09%) on 68,985
   held-out transitions; factorial ablation isolates the gain to diffusion itself (+2.81pp),
   not hub suppression. Aggregate win, not uniform — 4/10 seeds show zero delta, 'shore' is
   16.8pp WORSE.
2. **Deterministic fact anchoring** (time-of-day as seed node): +4.82pp (49.72% → 54.54%)
   on 6,623 events. Du has more unused cheap anchors: weather, place, tide, season.
3. **Counterfactual-ensemble re-ranking**: +9.10pp top-1 precision (60.41% → 69.52%) at a
   real −3.65pp top-3 recall cost the script's own prose omitted — a precision/recall dial.

Supporting diagnostic: Du's predicted next-concept is world-driven, not mood-driven
(weather inversion flips it 89.3% of the time; affect/tension perturbation only 3.6% —
the script's printed "96-99%" is hardcoded, these are the real rates).

**Composition sketch (NOT a build commitment):** anchor → diffuse → re-rank, wiring point
`core/associative_recall.py`. Constraints: must compose with (not race) the M2 edge-aware
shadow trail in the same file (J-0263/D-0022); treat heat-kernel diffusion and
memory_knowledge.md Improvement 2's PPR as competing implementations of ONE slot (D-0005
"compose, don't duplicate"); observe-first shadow log before any flip.

**Activation gate:** founder un-park via `/decide` + M2 shadow read (J-0280) landed.
Backfilling this plan's index fields (J-0298, done 2026-08-28) did not change its parked
status.
