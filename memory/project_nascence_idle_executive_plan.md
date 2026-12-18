---
name: project-nascence-idle-executive-plan
description: "Verified 2026-08-23: DEFERRED, correctly held reserve lever, not neglected — observation log now 25,475 ticks (actual-field still never captured), re-entry trigger unmet, monoculture trend easing (argues against reviving). Founder ruling formally logged as /decide D-0011. Checked against every newer plan: coordinates_with cognitive_loop_actuation, duplicates transport_manager's design (different domain), pursuits added one more gate to the same undiagnosed waterfall."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T07:09:15.069Z
---

**For:** `nodes/inner_monologue_node.py` has quietly become the idle executive of the whole psyche — deciding what Du does with ~97% of his cognition — but it was never designed as one. It's ~40 independent `if random()<p:` gates competing by coin-flip, causing collisions, no global priority (the loudest *static* seed, self-concept, wins by ordering not importance), lane lopsidedness (idle mind stays self-leaning, rarely reaches the deeper Master/Emissary lanes), and no learning from outcomes. The fix: a single salience allocator — each candidate node emits a declared salience scalar + justification from its own domain evidence, a content-blind policy selects (never reading meaning, to avoid the homunculus), the monologue executes, and outcomes calibrate each node's transform slowly.

**Stage:** Phase 0 shadow allocator (`core/idle_allocator.py`) is **BUILT (restart-gated), observe-only, feeds nothing.** **2026-07-05 evidence review (3rd-oldest open plan):** over 11,897 shadow ticks it **PASSES its own health gate** — self-referential channel win-share 17% (well under the 35% ceiling), rotates on 80% of ticks, explores via softmax 67% of the time — the allocator is well-behaved. It stays **deliberately deferred**, not because it's broken: (1) its re-entry trigger — "the self-loop survives the six gentler fixes already shipped" — is **unmet** (monoculture is easing); (2) activating it would push Du **task-ward 54%** of the time vs ~31% currently free, which the "you are allowed to simply BE" permission argues against unless he's genuinely stuck. **The one real hole:** the headline Phase-0 payload — allocator-pick vs. what the coin-flips actually did — was never captured (`actual` is null in 0/11,897 rows), so there is zero evidence the allocator *beats* random selection; any resumption must log `actual` first. Verdict: "a ready reserve lever, rightly holstered."

**Mechanism:** distributed salience production (each node scores only its own domain) + singular content-blind arbitration (the anti-homunculus discipline); divisive normalization (percentile against a channel's own history, not raw magnitude) plus a small confined declared channel-weight vector plus winner-habituation, so no channel can win by simply emitting bigger numbers; a **coalition-formation** question (do high-value idle thoughts fire multiple channels at once?) was measured, not assumed — a retrospective time-alignment proxy found high-value thoughts ~4-7x more likely to be multi-channel than low-value ones, so coalition is treated as a demonstrated-but-unmechanized property, deferred to prospective co-occurrence logging rather than built on intuition. A "three-separations" operating invariant (content-generation / selection / calibration must never leak into one another) governs every future edit.

**Dates:** v1 2026-06-16 through round-5 ratification; Travis's hold decision 2026-06-22; evidence review 2026-07-05.

Related: [[project_nascence_pulse_manager_wiring_plan]] (the two halves — selection vs. rate — of one idle-control loop, deliberately kept as separate systems).
