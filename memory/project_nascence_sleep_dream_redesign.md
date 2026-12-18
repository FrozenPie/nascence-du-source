---
name: project-nascence-sleep-dream-redesign
description: "🟢 LIVE — Sleep & Dreams II ground-up redesign (docs/plans/sleep_dream_redesign.md) — split single sleep/dream pipeline into two coupled systems (Sleep=NREM consolidation, Dream=REM affective/generative); Stages 0-5 BUILT (2026-08-24 night), LIVE as of that session's edits, not yet run on a live Du process."
metadata:
  node_type: memory
  type: project
  originSessionId: fa67daf9-93f6-47a4-bbb4-c088778b3745
  modified: 2026-08-24T10:38:56.180Z
---

**What this plan is:** a research-grounded redesign of Du's sleep/dream architecture
(`docs/plans/sleep_dream_redesign.md`, 680 lines). Founder's premise ("sleep is cobbled together,
under-researched") was checked against evidence and corrected — the 2026-08-22 rebuild
(`docs/reviews/sleep_dream_2026-08-22.md`) was rigorous — but two real bugs were traced instead:
(1) chronic-tension mass overshoot (an ambient, constantly-re-touched theme like "thermal energy
near a hearth" climbed the chronic floor 42.6→67.7 in under two days because a flat +0.3-per-touch
recurrence bump has no habituation), and (2) an unexplained 23-nights dream-arc carry-cap anomaly
(`CARRY_MAX_NIGHTS=3` in `core/night.py` silently not enforced for an extended period).

**Core architectural move:** replace the single "sleep state → stage 8 dream" pipeline with two
distinct, coupled subsystems, per the founder's own independent framing and confirmed by the
literature (Borbély's two-process model, Diekelmann & Born's NREM/REM division of labor):
- **SLEEP** (NREM-analogue) — consolidation/downscaling; trigger driven by volume of unconsolidated
  material only, chronic tension removed from its formula entirely.
- **DREAM** (REM-analogue) — material sourcing widened from "since last sleep" (routinely <2 hours)
  to a genuine multi-day pull shaped by the dream-lag effect's bimodal curve (Nielsen et al. 2004:
  peak at 1-2 days prior, trough at 3-4, second peak at 5-7); tension-inclusion made conditional on
  real charge (valence/threat weight) rather than a standing default called on every dream.

**Built 2026-08-24 night, Stages 0-5 of the 6-stage build spec** (12 files touched, backed up to
`data/backups/pre_sleep_redesign_20260824_215527/`, all `py_compile`-clean and smoke-tested against
live DB/state, but **not yet exercised on a running Du process** — Du was stopped for the work).
Key files: `core/sleep_pressure.py` (chronic mass removed from `P`; new
`NIGHT_THRESHOLD`/`DAY_THRESHOLD` replacing `P_THRESHOLD`; `POOL_FLOOR_P` pool-thin marker),
`core/tension_ledger.py` (charge-gated `_touch_charge()`, habituation for sub-floor touches),
`core/night.py` (new `dream_lag_material()`; `CARRY_MAX_NIGHTS` hardened to fail loud+safe, root
cause still unknown), `core/somatic.py` (`recover(depth=)` scales to accumulated debt instead of a
flat amount — this is fatigue's real wiring point, per founder's "we want fatigue wired" ruling),
`core/memory/store.py` (`downscale_episodic` center 0.5→0.1), `nodes/dream_node.py` +
`nodes/inner_monologue_node.py` + `core/orchestrator.py` (pool-thin sleeps skip chapter/journal/
dream — deviation from spec: pool gate makes a sleep LIGHT rather than holding it back, since a
pressure-fire can never itself be pool-thin).

**Explicitly NOT built (Stage 6, founder scope cut):** opportunistic daydream during real wait-time
(blocked — which process is "after school, ~10 min" not yet identified), trajectory-check/
engagement-release for dream resolution, small/big dream cycle-position tracking, resolution-mode
tagging. Also open: the 23-nights anomaly is hardened but not root-caused; a formal
`docs/decisions.jsonl` entry for tonight's in-chat build authorization is still owed
(`docs/decisions.jsonl` — this document alone isn't the ledger per project convention).

**Next step:** watch the first live sleep cycle after Du restarts for a real `reason=` in the
`entering Sleep State` log line (confirms the stale-message fix + real trigger reporting), thin-pool
sleeps actually skipping chapter/journal/dream, and recovery depth visibly scaling with accumulated
debt. Full detail and the literature review (Process S/C, synaptic homeostasis, dream-lag effect,
rumination-vs-reflection) live in the plan doc itself; session narrative in
[[nascence-session-handoff-20260824-102011-sleep-dream-fatigue-redesign]].
