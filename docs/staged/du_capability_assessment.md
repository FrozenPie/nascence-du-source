# Du capability assessment: tests designed to find where he fails

> **Status: 🔵 DESIGNED — six tests drafted 2026-12-18; test jobs are tracked in the job queue.**

```plan-state
stage: designed
phase: Test 2 harness built (J-6318), arm R made history-free (J-6736); test 2 and the retrieval read both ruled to run (D-1738)
verified: 2026-12-31
next: D-1738: run test 2 as written with arm A as the whole retrieval path; separately J-6769 reads why recall finds less than plain search. Offline with Du down.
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

## Current State — verified 2026-12-31
- **2026-12-31** (F-8125): J-6799 (F-8125): the F-8112 recall variant is built and merged (b32cc626), flag NASCENCE_RECALL_SIM_SLOTS default OFF, line commented in config/du_switches.env. Not scored on stage 0 items with the built code; the follow-up lab job confirms on new items and holds the flip. Test 2 arm A is unchanged while the flag is off.

- **2026-12-31** (F-8112): J-6769 (F-8112): recall loses to plain search on stage 0 through slot use: 9 similarity slots out of about 27.5, 5 newest rows that held gold 0 of 120, and recency weighting that costs 8. Proposed, not built: a flag-gated recall variant for human turns that (a) ranks the similarity slots without the recency multiplier and (b) adds episodic similarity slots beside the newest-5 (kept, since stage 0 has no conversation and cannot measure their continuity value). Offline on the same items: today 48, (a) 56, (a)+(b) with 5 more slots 60, plain search 59. Post hoc; needs a fresh item set before any switch. Data: docs/lab/J-6769_data/.
- **2026-12-31** (F-8111): J-6317 done: refused retries re-read from 12-21 (F-8111). Wet 5, lamp 3, barrel, mow and weed 0; too few to judge any class, so D-1575 stays as ruled (no new trace). Refusal lines still reach the next seed (8 of 8) and are gone within 2 minutes.

- **2026-12-29** (F-8081): J-6736: test 2 arm R made history-free (affective_prior emptied; history/stand/practice/love identity lines removed) and all seven arms dry-run on 2 items; on branch jobrun/J-6736 until merged. Full run still waits for stage 0 (D-1585); about 87 s a case.
- **2026-12-29** (F-8080): J-6585: stage 0 over the whole retrieval path: recall 48/120, plain search 59/120 (p=0.108), so still no better than search. D-1738: test 2 runs as written after J-6736 with arm A = full path, pass marks unchanged; ranking diagnosis queued separately.

- **2026-12-24**: J-6318 (part, 2026-12-24): test 2 grader built and dry-run on the draft key with made-up answers: scripts/lab_J-6318_grade.py, branch jobrun/J-6318 commit 920b55c3, not merged. Code hit = every gold detail; misses and 10% of hits go blind to a second grader; pass marks as D-1585. No model or embedder run. Left: second reader and top-up of the key (96 of 120, not frozen), arm hooks, per-item state restore, stage 0.
