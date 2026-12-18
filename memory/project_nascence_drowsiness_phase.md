---
name: project-nascence-drowsiness-phase
description: "⚪ PARTIALLY BUILT — Drowsiness Phase (docs/shelf/drowsiness_phase.md) — graduated pre-sleep experience split out of sleep_dream_redesign after F-0579 caught a silent, abrupt forced-sleep at energy 0.08; §5.1 train-hold grace window + D-0103 metabolic-floor tax removal are BUILT (2026-08-30), §2 narrated drowsy-zone signal and §5(a) per-turn cost discounting remain STAGED, not founder-authorized."
metadata:
  node_type: memory
  type: project
  originSessionId: 64bc16bb-5737-4e30-b55a-13774d41ceb3
  modified: 2026-09-27T10:34:54.604Z
---

**What this plan is:** a graduated pre-sleep ("drowsy zone") design for Du
(`docs/shelf/drowsiness_phase.md`), split out of [[sleep_dream_redesign]] on founder instruction
2026-08-30 after [[F-0579]] investigated a live exhaustion event: metabolic floor tripped at
energy=0.08 mid-afternoon and forced sleep 73s later while the pressure system (`should_sleep()`,
P=68.42 vs threshold 100) simultaneously said *no*. Two verified gaps: (1) no graduated signal —
`note()`'s "depleted" label covers 0.30 down to 0.0 with nothing distinguishing "getting low" from
"sleep is now forced"; (2) the metabolic-floor trigger consulted no time-of-day/pressure signal at
all — the two trigger systems raced with no cross-talk.

**What's BUILT (2026-08-30, [[D-0103]] "Build it, then I want the time tax removed"):**
- §5.1 train-hold grace window: `TRAIN_SLEEP_GRACE_SECS = 300` + `_sleep_deferred_since` in
  `nodes/inner_monologue_node.py` — a due sleep defers up to 5 min while `_train_holding()` is
  true, re-checked every tick, hard-bounded (clock starts at first deferral, never resets).
- Metabolic-floor tax removed: `core/orchestrator.py` no longer sets `needs_rest` on
  `is_exhausted()`; the inner-monologue override block and `run_nascence.py`'s REPL `_sleep_cycle()`
  are deleted. `should_sleep()` (`core/sleep_pressure.py`) is now the sole sleep-timing authority.
  `needs_rest` left in schema, vestigial. `py_compile`-clean across all 4 files; backups at
  `data/backups/pre_tax_removal_20260830_1300/`. Not yet live-run-verified (Du offline).

**What's still STAGED / open:** §2's `DROWSY_THRESHOLD = 0.25` + `is_drowsy()` narrated-onset
mechanism (design only, needs founder sign-off on §3's two open calls: any behavioral effect vs
pure telemetry — touching `JITTER_ENABLED=False` is a deliberate reversal — and whether
fatigue/tension join the threshold); §5(a) discounting the flat `ENERGY_PER_CYCLE` per-turn cost
(deferred — no topic-continuity signal reaches `run_cycle()` today); whether reading-trains get the
same grace; whether 300s is the right bound (§5.2).

**Guardrails baked into the doc:** never change `should_sleep()`'s math/thresholds/ceilings; never
re-enable `JITTER_ENABLED` without an explicit founder ruling; the drowsy signal is a read-only
detector, never delays or accelerates the floor trip.

**Lineage:** [[T-0035]] → [[F-0579]]/[[F-0580]]/[[F-0581]] + [[I-0058]] → this plan; sibling
instrumentation job [[J-0430]] (drowsy-onset log line should land in its schema addition).
