# Lab battery (2026-11-21)

`scripts/lab_battery.py` runs many judge-panel replay labs from one manifest (`manifest.json`).
Cells are grouped by hub, every call is cached (`data/_lab/battery_cache/`), reruns and half-finished jobs cost
nothing for finished calls, Ramses is refused unless the manifest allows it. It only POSTs to hubs and writes under
`data/_lab/`; it never imports `core/` or touches live stores.

Offline tests: `tests/test_lab_battery_j5517.py` (stubbed HTTP: cache hit on rerun, bar, sweep, numeric mode, Ramses
refusal, --max-calls). Not yet run against a real hub.

Parameters (J-5517): `"sweep": {"temperature": [0.0, 0.7]}` on a cell runs every combination; a numeric reply key uses
`"kind": "number", "threshold": 5` (the threshold can be swept at no extra calls).
The manifest currently holds 3 real cells for P-0104 / J-3128 / J-3558 (100 calls per the 2026-12-12 dry run). Nothing else is migrated.

## What fits and what does not (from job TITLES only; confirm against each briefing before migrating)

Candidate cells (labelled cases -> hub -> JSON key -> score): J-3563, J-3718, J-3785, J-3558, J-4131, J-4135, J-4146,
J-4147, J-4110, J-4114, J-4117, J-4137, J-4355, J-4356, J-4357, J-4446, J-4463, J-4472, J-4616, J-4641, J-3442, J-3083,
J-3328, J-4252, J-4358. Some are not plain "verdict true/false" (J-4137 threshold sweep, J-4641 gold banks); the runner
has a numeric threshold mode (J-5517); gold-bank agreement scoring is still not in it.

Do NOT migrate (need real Du code, a DB, timing or a different harness): J-4650..J-4653, J-4644 (substrate),
J-4742 (DuX1, formerly jsondu, change rate), J-4725 / J-4730 (drawing hand), J-4166, J-4591 (timing), J-4714, J-4364 / J-4365 (T4),
J-3530 (monthly T5 check).

Gated, leave alone until the evidence exists: J-3879, J-3661, J-4614 (file missing), J-3783, J-3787, J-3773, J-4020.

## Close-out candidates: "Run J-XXXX now (Ramses free)" duplicates

J-4322 (J-3452), J-4323 (J-3769), J-4324 (J-3770), J-4326 (J-3629), J-4327 (J-3666), J-4328 (J-3696), J-4329 (J-3354).
They only re-trigger an older job. Close each once its target job runs (or is folded into a cell). Not closed yet:
confirm each target job is still open first (`job_queue.py show J-3452`).
