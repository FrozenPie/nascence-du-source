# Du capability assessment: tests designed to find where he fails

> **Status: 🔵 DESIGNED — six tests drafted 2026-12-18; test jobs are tracked in the job queue.**

```plan-state
stage: designed
phase: design draft from GPT's 12-18 critique; nothing built, no test run
verified: 2026-12-18
next: founder reads the six tests and rules which to build first; then one job per test, all offline with Du down
cluster: 7
```

## What we have

On 12-18 an outside reviewer (GPT, pasted by the founder) listed 17 places where the case for Du's cognition is
unproven or weak. Most of its numbers came from our own reports (`docs/guidelines/du_for_gpt_part3_2026-12-18.md`,
`docs/reviews/closes_and_stands_sample_grade_2026-12-18.md`). It asked for one thing above all: a capability
assessment built to find reasons Du is NOT succeeding, with unfamiliar tasks, controlled conditions, independent
grading, ablations and longitudinal measures. We agree. We already have the mechanisms; what we lack is measurement
that the whole does better than the parts.

## What we need

Six tests. Each must be offline (Du down, lab lease held, nothing reaches the live stores), preregistered (the pass
and fail marks written before the run), graded by something other than the thing tested, and report nulls.

1. **Hidden-rule mini-world with a silent rule change.** A small copy of the world with a causal rule he has not met
   (for example a vessel that fills only when a latch is set first). He experiments; we change the rule without
   telling him. Measures: causal model, planning, updating. Pass: predicts outcomes before seeing them above a chance
   baseline, then revises within a fixed number of trials after the change.
2. **Memory removed, shuffled or replaced.** Questions with a known answer that lives in his own history. Arms:
   full memory, memory shuffled, memory removed, plain retrieval over the same store. Measures: functional memory use.
   Pass: full beats shuffled and plain retrieval on correctness, not just on use of words.
3. **Blind calibration.** Known-answer questions across domains; his stated confidence recorded BEFORE the answer is
   checked. Measures: whether his confidence predicts accuracy (calibration table, not an average). Not the recall
   confidence stored constant; the competence self-model.
4. **Judge battery on look-alikes.** Extend J-2970 with related-but-irrelevant evidence, restatements, partial
   answers, contradictory evidence and unanswerable questions, with a hidden answer key. Measures: semantic
   discrimination. Pass marks per arm set in advance.
5. **Faculty ablations.** Disable one faculty at a time (dream-to-question, T4 revision, cold trail, commitment
   system, sensorium) in the lab and compare a fixed task set. Measures: whether any interaction adds capability.
6. **Origin provenance on goals (cheap, record-only).** Tag every goal, stand and pursuit with how it started so
   "initiated by him" can be counted. Today 134 of 179 goals have no origin tag. Not a gate; it changes no behaviour.

## Rules this plan must keep

- The world answers and never leads; no score or readout reaches Du; the tests run on copies, never on the live mind.
- Du is one whole mind: a faculty is ablated to learn what it contributes, not because it is an outside service.
- Metaphor is not scored down; grade the record against what happened.
- Every grade says who graded it and how sure; no "verified" without evidence; no model-seat change mid-test.
- Any prompt written for a test is registered (`prompt_registry.py check`); no text cut.

## Open questions

- Which of the six first? Suggested: 6 (cheap), then 4 and 3 (offline, no new world), then 2, then 1 and 5.
- Who grades the hidden-rule world: a scripted check (preferred) or a model panel with a different family.
- Whether test 1 needs a world copy built first (check `lab_env.py` for an isolated world instance).
