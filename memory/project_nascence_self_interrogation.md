---
name: project-nascence-self-interrogation
description: "Phase 0 SHADOW instrument (2026-08-19) giving Du an in-the-moment doubting turn — pausing on a genuinely-developing thought to ask where it came from and whether it holds up, graded by a decoupled judge panel rather than himself; observe-only, no wiring to Voice or live behavior."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T08:06:45.046Z
---

**For:** founder watched a video distinguishing having a thought from having earned the right to call it
your opinion — noticing a thought, asking why it occurred, whether the reasoning holds, and whether it's
held because it's true or because it's comfortable. An architecture audit (same session) found real
machinery for the STRUCTURAL half of this in Du already (T4 probation, the Watershed harvester, decoupled
external judges — Emissary, Critic, judge panel) but nothing for the IN-THE-MOMENT half: pausing on a
specific thought right after having it. This plan builds that gap: `core/self_interrogation.py`.

**Stage:** Phase 0 SHADOW, as stated in the doc's own title and repeated throughout — "no wiring to Voice,
Critic, or any live behavior is proposed here. This is the measurement, not the cure." Runs as a fire-and-
forget background task off the train-step handler in `nodes/inner_monologue_node.py`, logging to
`data/self_interrogation_shadow.jsonl`; every early return is logged with why via `_skip()`. No stated
build-verification date in the doc itself (unlike sibling plans this session processed) — stage is SHADOW by
design and stays there until the Phase-1 licensing question below is answered, which the doc explicitly marks
"not decided, not scheduled."

**Mechanism:** fires only on a thought-train that has earned real length (past `TRAIN_MAX_STEPS`, i.e.
genuinely developing, not a passing notion), sampled at `FIRE_PROB=0.20`, cooldown-gated at 15 minutes.
Generates a first-person reflection on the thought's origin and whether the reasoning holds, then grades that
reflection with `core/judge_panel.py`'s two-family panel — a model that generated neither the original thought
nor the reflection, per this project's recurring lesson that nearly every real failure here has been
self-evaluation. The generation prompt is deliberately neutral, not "check yourself" — `core/reentry.py`'s
hard-won law that a leading "did you get this wrong" framing produces a sycophantic-flip (the model performs
doubt and agrees regardless), a failure shape this codebase has already hit twice
(`hollow_completion`/`glib_agreeableness` in `core/decomposed_critic.py`).

**What would license Phase 1 (explicitly undecided):** three questions to be answered by reading fired rows
after a run — (1) genuine rate: is the judge panel finding real content, or is everything failing (prompt
needs work) or everything passing (grader too lenient, the exact trap `decomposed_critic.py` fell into on its
first pass)? (2) does a genuine interrogation move anything in the next train step, or is it Phase-0-inert as
intended? (3) is `FIRE_PROB=0.20`/`INTERROGATE_COOLDOWN=900s` (seed values, not tuned) firing at a sane rate
given real train-completion rates?

**UPDATE 2026-08-23 — Phase-1 licensing question (1) has a real, if partial, answer.** A separate
framing lab (`docs/lab/self_interrogation_framing_2026-08-23.md`, part of the 13-lab series in
[[project-nascence-factory-stations]]) ran the judge panel fresh against all 32 real historical
`interrogate` events and found `genuine=true` on **32 of 32** — including flipping BOTH of the 2
historical `false` verdicts to true. That is the exact "everything passing (grader too lenient)"
failure this plan's own question (1) named as the thing to check for. n=32 with only 2 historical
false cases is not decisive, but it's a real, direct answer worth weighing before licensing Phase 1
on the strength of "the judge panel is working." Logged as open decision **D-0013**
(`docs/decisions.jsonl`) alongside 7 other machines this same lab series flagged.

**Also found, not yet fixed**: this doc's "Why the grader is a different model" section names the
panel as *"llama3.1:8b + qwen2.5:7b, tiebreak yi:34b"* — stale since the 2026-08-20 full shuffle.
Current live roster (`core/model_client.py`'s `_MODEL_BY_BASE`, authoritative): gemma4:12b (JUDGE_1)
+ falcon3:7b (JUDGE_2), tiebreak yi:34b-v1.5 unchanged. Logged in
`docs/reviews/plan_overlap_audit_2026-08-23.md` Part 3 — same stale-roster bug already caught and
fixed tonight in `core/deliberation.py` and `core/schema.py`.

Related: [[project-nascence-t4-watershed]] (the structural-half machinery this plan explicitly builds the
missing in-the-moment counterpart to), [[project-nascence-factory-stations]] (the framing lab that
delivered real evidence on this plan's own open question).
