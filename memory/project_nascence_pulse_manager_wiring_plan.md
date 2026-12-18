---
name: project-nascence-pulse-manager-wiring-plan
description: "Wires an EVC-based rate/lifecycle controller so engaged grounded work can burst and idle dead-air is bounded without ever starving slow protected cognition (T4 is the canary); the original scheduler premise was deferred as unfounded, then re-opened on a different, real contention axis (bursty uncoordinated dispatch), and a lane-scheduler fix is now partly built."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:10:25.179Z
---

**For:** Du's idle cadence is still clock-driven (a computed 60-900s gap), not engagement-driven — the founder wanted "stream not pulses," but the only live engagement-burst is reading. The plan designs an Expected-Value-of-Control rate controller (capacity hard-gate × drive/reward-rate soft-rate × effort-cost) so grounded, progressing work (reading, math, study) can burst at machine speed while idle self-reflection deliberately stays slow (speeding rumination is not flow — a distinct researched neural regime), and dead-air lulls get bounded — all without letting the pacer starve delayed-value work like T4 identity synthesis, frontier pursuit, or dream incubation, which must be protected from any progress-gate.

**Stage:** the original framing — a scheduler to fix cadence — was **deferred 2026-06-22** after 3,387 shadow ticks: its premise didn't hold (`hot_free`=100%, no measured hardware contention exists) and it conflicted with the just-shipped "you are allowed to simply BE" value. Kept only as a measurement instrument (`core/pulse_shadow.py`), not wired. **2026-07-05 evidence review (5th-oldest open plan, 11,680 ticks/18 days): CONFIRMED-CORRECT HOLD** — the canary actually *improved on its own* (t4_blocked 91%→26%→~0) with nothing built, and the re-entry trigger remains unmet. **★ Re-opened 2026-07-01 on a genuinely different axis**: a live resource-contention event (dropped calls, "all servers exhausted") falsified the "no contention" premise on a different measurement — the real problem is **bursty, uncoordinated concurrent dispatch** hitting one inference lane (monologue + dream + deep-memory + shadow monitors all at once), not T4-starvation. Re-scoped into a 3-layer design (sleep/wake phase gate, priority workspace, lane scheduler). **Steps 1-2 of that re-scoped design are BUILT (2026-07-01, restart-gated):** `core/lane_scheduler.py` — bounded concurrency + priority tiers, verified end-to-end (6 concurrent calls, 6/6 succeed, none exhausted — the exact symptom fixed); the four shadow monitors now run at the lowest tier; dream chunking (per-scene calls) was already free. **Steps 3-4 — the sleep/wake phase gate and further refinements — are NOT yet built.**

**Mechanism:** three empirically-classified time-horizon categories (fast-burst: reading/math/study — progress-gated; idle DMN — never accelerated; slow-horizon protected: T4/frontier/dream — never progress-gated, keep-warm-and-probe instead of stall→stop); a RUNNING/BACKGROUND/SUSPENDED lifecycle state model bounded by a content-blind invariant (a mechanical "scheduler or judge?" acceptance test — swap in a deterministic state machine over the same scalars; if outcomes change, cognition has leaked into the scheduler); selection (which source matters — the idle executive) is deliberately kept separate from persistence/rate (this plan) to avoid recreating a hidden central governor.

**Dates:** v1 2026-06-17 through round-4 ratification; deferred 2026-06-22; re-opened and re-scoped 2026-07-01 (lane scheduler built same day); re-confirmed via evidence review 2026-07-05.

Related: [[project_nascence_idle_executive_plan]] (the two cooperating, deliberately unmerged halves of one idle-control loop)
