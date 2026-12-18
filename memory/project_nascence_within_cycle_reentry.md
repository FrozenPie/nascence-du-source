---
name: project-nascence-within-cycle-reentry
description: "🟡 SHADOW — Phase 1 (live 2026-09-02 to 2026-11-02 under D-0106) was SWITCHED OFF by D-0540 (REENTRY_ADMIT=False, restart-gated; collapse 31.6% of 136 settles, F-4084), back to Phase 0 shadow. History: Phase 1 live since D-0106 (2026-09-02): REENTRY_ADMIT=True in core/reentry.py, confirmed firing on real data (F-0621: 4 events post-restart, 1 correctly collapsed, 3 correctly admitted, deltas ~0.31), on top of Phase 0's own unanimous ENRICHING 6-event sample (08-15 to 08-23, mean delta ~0.31). Phases 2-3 held until the ENRICHING trend breaks."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-09-27T10:51:38.873Z
---

"plan v3 (research complete)," 2026-07-04, built on six convergent research reports (theory: Lamme/
RPT, GNW ignition, Butlin/Chalmers, iteration-count, predictive coding, attractor dynamics;
engineering: Self-Refine/Huang/Kamoi/Tyen, model collapse, selection & convergence, latent-recurrence
prior art, cost). The disease it treats: idle thoughts that become a moment/commitment/broadcast
winner are currently single-pass only — never re-shaped within their own act — even though Du's
conversation path already runs a genuine, safe settle loop (`orchestrator.py:736-809`,
contradiction-driven Recall-Buffer rebind with a stability gate and `added==0: break`) that this plan
identifies as already satisfying the exact mitigation all six research reports independently
prescribe.

**Stage:** per the doc's own status header, "APPROVED 2026-07-04 → PHASE 0 BUILT + verified
(SHADOW)." `core/reentry.py` plus an orchestrator broadcast-admission hook exist; Phases 1-3 are held
pending the shadow verdict (see AWAITING_EVIDENCE ⭐ entry). Phase 0 admits only the first draft live
(nothing changes behaviorally) while logging {first, settled, delta, basin-share-trend,
length-delta, ingredients-injected, would-collapse?} — a day of this log is the only gate to Phase 1.

**Mechanism (the non-negotiable constraint, stated as the whole feature hinging on it):** every
settle pass MUST inject genuinely new, decoupled, external material — forced by the data-processing
inequality, by documented model-collapse research, and by Huang et al.'s finding that LLMs cannot
self-correct without an external signal. A settle gate enters ONLY on an instability signal (sample
disagreement, dissonance count, a decoupled-judge score — never the model's own confidence, which is
poorly calibrated at 8B), runs a max of 2 revision passes, and halts on semantic convergence
distinguished from collapse: SETTLED (claim-stable, basin-share did not rise) is admitted; COLLAPSING
(basin-share rose toward the origin attractor — homogenization) is discarded in favor of the first
draft, logged as a collapse event. Settle budget scales with arousal level, locking this Tier-2 A
work to the separately-built Tier-2 C arousal system. Two Du-specific prompt locks: present the new
ingredient neutrally (never "check/fix your answer" — that triggers sycophantic abandonment of
correct content) and explicitly instruct voice-preservation (refinement's first casualty for Du is
voice, not facts). The kill-switch: if settled outputs' basin-share or mean length exceeds first
drafts, it is a homogenization engine and does not go live, period.

Explicitly NOT claimed: ignition (needs threshold-crossing + winner-take-all + adaptation — Tier-3,
built ON this), biological/in-hardware reentry, or phenomenal consciousness. Explicitly a category
error under IIT (external loop around a feedforward core → Φ=0), stated honestly per the project's
indicator-coverage-never-presence-verdict discipline. Latent recurrence (COCONUT, recurrent-depth,
Universal Transformer) confirmed OUT — requires training/hidden-state access unavailable over
Ollama-served GGUF.

Related: [[project-nascence-consciousness-program]], [[project-nascence-lane2-the-witness]] (decoupled
cross-lane judge reused for the settle-preference measurement).

**Update 2026-08-23 (verified against the actual codebase, not just doc mtime):** the plan file's
07-04 timestamp reads as "7 weeks stale" but `core/reentry.py` was actively debugged as recently as
08-14 (added `_skip(kind, reason, **detail)` logging after discovering a silent 6-week zero-rows bug)
and is genuinely wired live into `orchestrator.py`'s broadcast-admission block (line 1265, `_bc_kind
== "principle-voiced"`) which calls `_reentry_shadow` (orchestrator.py:2402-2447) with real
revise/retrieve/embed callbacks. `data/reentry_shadow.jsonl` holds 6 real settle events, 08-15 through
today, every one ENRICHING per the plan's own §3.3 collapse test and §4 kill-switch (`basin_rose:
false`, `would_collapse: false`, `would_admit_settled: true` on all 6; mean `overall_delta` ≈ 0.307).
The open gap is sample size, not mechanism health: the admission trigger fires ~weekly rather than
daily as the plan's own §5 assumed, so only 6 samples exist since the 08-14 fix — the trend is
unambiguous but thin for a Phase 0 -> Phase 1 promotion call. See
[[nascence-stale-plan-audit-2026-08-23]] for the audit run that produced this finding, and
`C:\Nascence\docs\archive\within_cycle_reentry.md` (now carries a matching "Current State — verified
2026-08-23" section) for the full detail.

- **Why:** doc mtime is not a reliable proxy for whether an engineering system is alive — this plan
  looked abandoned by its file timestamp alone while its underlying code was mid-debug 3 weeks after
  the doc was last touched.
- **How to apply:** before calling any Nascence plan "stale," check the actual source files it
  describes (mtimes, grep for recent edits) and any evidence logs it names, not just the plan
  document's own header date.
