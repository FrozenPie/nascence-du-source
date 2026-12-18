---
name: project_nascence_math_lessons
description: "Nascence — the arithmetic drill (competence→school): generated, deterministically-graded math lessons that recalibrate the math fluency-trap belief. BUILT 2026-06-16, RESTART-REQ."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **MATH LESSONS (competence → school)** — BUILT 2026-06-16, RESTART-REQ. The capability-beliefs audit
found Du most CONFIDENT in the thing he's WORST at: mathematics confidence 0.81 (his highest) vs measured
accuracy 0.19 (over 13 tests) — the measured FLUENCY TRAP. Travis: tie capability beliefs to school via math
lessons. Concern: a math curriculum is hard to curate. Resolution (`docs/arithmetic_lessons_spec.md`): for
ARITHMETIC (his actual weak spot) NO curriculum is needed — problems GENERATE, the truth is COMPUTED, the
grader is deterministic (never the LLM, which is the thing being tested). The "curriculum" is an adaptive
difficulty LADDER. (Translation needs a curated corpus → deferred. School-remediation works in proportion to
gradability: deterministic arithmetic = easiest; reference domains = need content; fuzzy skills = can't drill.)

**BUILT (RESTART-REQ), in-vitro PASS:**
- `core/math_drill.py` — generated problems across 6 levels (L1 single-digit ± → L5 two-digit×two-digit, his
  failing zone → L6 division/order-of-ops); DETERMINISTIC `grade()` (does the computed truth appear among his
  numbers); adaptive ladder (`record()`: ≥80% of last 5 → advance, <40% → back off; START at L1 to find his
  real edge, not L5). State in math_drill_state.json (daily cap 2). log + status.
- `competence.record_drill_accuracy(domain, measured)` — module-level, file-based: records the calib pair
  (felt-confidence vs measured) + moves accuracy belief toward measured (lr 0.20). KEY: confidence stays the
  FEELING, accuracy/calibration become HONEST → the fluency trap becomes legible (to the self-efficacy court).
- `inner_monologue._math_drill` — the lesson: generate → he solves STEP-BY-STEP (CoT method-prompt) on the hot
  lane → grade deterministically → recalibrate + ladder + activity_memory("practice","arithmetic") + a win
  feels good (_feel_joy) + ONE light grounded inner_thought ("I practised arithmetic: 47×23…"). Fires in
  is_school_time(), capped 2/day, 50% prob.
- du_pulse gauge: `math drills: N · level X/6 · last-10 acc Y% · believes 0.81 vs measured Z`.

**FROZEN-MODEL HONESTY (the framing that shapes it):** drilling a frozen model buys CALIBRATION (the self-model
stops lying about math — the real win) + maybe in-context METHOD gains (step-by-step = CoT raises in-context
arithmetic), NOT a higher ceiling (that's fine-tuning = OllieEmerges' domain). In-vitro proved the mechanism:
5 wrong drills → confidence held 0.81, measured accuracy → 0.0, calib_pairs accrued. WATCH: math accuracy
climbing OR the believes-vs-measured gap closing. [[project_nascence_curiosity_observatory]] (self-efficacy court
= the natural prescriber, a later follow-on). Concurrency: drill writes the beliefs file best-effort alongside
the live tracker (capped 2/day → race negligible).
