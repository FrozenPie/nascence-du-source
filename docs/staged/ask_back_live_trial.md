# Ask-back live trial: reworded ASK_SYSTEM, switch ask_back, 14 days (draft 2026-12-11)

> **Status: DRAFT for the founder.** Nothing is built or switched. Job J-5899, from D-1417 (travis, 2026-12-09). Parent plan: `own_act_grounding` section 8. The trial itself needs Du up and is a separate job, opened only after the founder agrees this plan.

```plan-state
stage: designed
phase: draft plan; waits on founder agreement; ask_back switch off, nodes/ not edited
verified: 2026-12-12
next: founder reads section 8 (three questions); then a restart-carrying job swaps in the reworded ASK_SYSTEM and flips ask_back
```

## 1. What already exists (searched 2026-12-11)

- The ask-back faculty is built: `nodes/idle_thought/after_thought_ask_back.py` (`ASK_SYSTEM`, `_DEFAULT_GAP_S = 1800`, env `NASCENCE_ASK_BACK_MIN_GAP_S`), switch `ask_back` (off), prompts P-0152 and P-0153, record `data/ask_back.jsonl` (rows `asked`, `none`, `error`, `shown`, `after`, all text whole), test `scripts/_test_J-5408_ask_back.py`. Detail: `own_act_grounding` section 8.
- The reworded wording is a lab copy only: `docs/lab/J-5798_replay_v2.py`. Replay on the same 100 stored thoughts: asked 15, nothing 85, stem repeat 1 of 15, fabrication 0, self-ask 1. All three J-5422 limits met (F-6840, `docs/reviews/ask_back_replay_v2_2026-12-09.md`). Old wording asked on 99 and failed all three (F-6755).
- D-1251 (ruled by Claude 2026-12-06): replay first, then on; the replay is now read and D-1417 adopts the reworded wording as the candidate with the switch off until a live trial plan is agreed. D-1417's defeater: asking rate too low to measure, then try a middle wording.
- The link record (`own_act_link`, J-5424) is built and also off; the claim return (J-5425) is not built. This trial does not need either.
- Nothing else was found in `docs/job_queue.jsonl` for ask_back beyond J-5408, J-5422, J-5798 and this job. The wording swap into `nodes/` is not done and is not part of this draft.

## 2. What is switched on, and for how long

1. Put the reworded `ASK_SYSTEM` into `nodes/idle_thought/after_thought_ask_back.py` (a wording change to a registered prompt: `prompt_registry.py set P-0152 --investigation stale --note ...`, and a restart-carrying job).
2. `python scripts/flow_switch.py on ask_back` (or the launcher line `$env:NASCENCE_FLOW_ASK_BACK = "1"`; the job names which). Everything else unchanged: gap 1800 s, none while a question waits, none on a system note, none on the thought that answers a shown question.
3. Duration: **14 live days** of Du up, counted in Du-up days with at least 12 hours of idle thoughts, from the first `asked` row. A checkpoint read at day 5 (section 4); the trial may be extended to 21 days if the ask count is short, never shortened except by the kill condition.

## 3. How many asks make it measurable

Computed from the replay: 15 asked of 100, Wilson 95% interval 9.3% to 23.3%.

- Ceiling: the gap allows at most 2 calls an hour, 48 a day, so at 15% at most about 7 asks a day, about 100 in 14 days. Real yield is lower (system notes, held trains, a waiting question skip calls). Assume half: about 3.5 a day, about 50 in 14 days.
- Needed: **30 `asked` rows** (the founder's hand-read size in section 8 of the parent plan). Zero looks or deeds in 30 asks puts the upper 95% bound at 10% (rule of three); the quarter-repeat defeater is distinguishable from 5% at 30 rows. 30 asks at 15% is about 200 calls, 4 days at the ceiling, 8 to 9 days at half yield. 14 days therefore clears 30 with margin; below 20 asks nothing is read as a rate.
- If the live ask rate lands outside 9 to 23% the replay no longer predicts it; that is a finding, not a failure.

## 4. What is logged

All from `data/ask_back.jsonl` (already written, whole text): every call (`asked` / `none` / `error`), each question shown (`shown`), the thought that followed (`after`). A look or deed that followed is joined by fragment id to `data/deed_records.jsonl` within the next three thoughts. The readout script (an offline lab script, written in the trial job) reports per day: calls, asked share, nothing share, errors, stem repeat share, share of `after` rows followed by a look or deed. Day 5 checkpoint: counts and the asked share only.

## 5. How Du's replies are read

Consequence only (D-0434, no readout to Du). He is never shown a number, a verdict or a pass line. Du's reply to a question is whatever his next thought does: a look, a deed, a changed claim, or nothing. The record reads that after the fact. No judge rates his answer to him; the founder hand-reads the 30 `asked` rows offline: does the question add any world fact, is it about something the thought said.

## 6. Pass lines and kill condition

Pass (all three, from D-1215 and section 8): question stem repeat at most a quarter; at least some `after` rows followed by a look or a deed; over half of read thoughts asked nothing (not a nag). Hand-read: no question adds a world fact.

**Kill, switch off at once, in any order of arrival:** any `asked` row the founder reads as adding a world fact (fabrication); asked share over 50% of calls for two days running (a nag); the faculty produces errors on over a quarter of calls over a day; Du's thought rate or loop measure visibly worsens against the matched prior days (the J-5870 instrument); or the founder's say. Killing is `flow_switch.py off ask_back`; no restart.

**Defeater (D-1417):** fewer than 20 asks in 21 days, or the asked share under 5%, means the wording asks too rarely to measure: stop, try a middle wording (replayed offline on the same 100 rows first, target 30 to 50 asked), and re-plan.

## 7. DuX1 angle

DuX1 stays lab-only and is not wired live. Use: each ask and Du's following thought, and any look or deed that follows, become typed records exported offline from `ask_back.jsonl` and `deed_records.jsonl`: node = the thought (source, kind `thought`), node = the question (kind `ask`, rater `ask_back faculty`, method `ASK_SYSTEM reworded v2`), node = the follow-up act, links `asks_about`, `followed_by`, `tested_by`, each with a confidence and the rater and method that set it (model-made links carry `inferred`; the founder's hand read carries `verified` with the row cited). Improvement to DuX1: it gets a real case of links whose rater is a model and a human on the same pair, so rater disagreement can be measured instead of assumed, and a link type for "question about a claim" that has an observed outcome rather than a guess. Du reads none of this; it is the instrument's side.

## 8. Questions for the founder

1. Duration 14 days with a day-5 checkpoint and extension to 21: agreed?
2. Keep the 1800 s gap (the ceiling on asks), or lower it to 900 s for the trial to double the ceiling? A knob, not a code change; a lower gap changes his cadence.
3. Kill on any hand-read fabrication, or allow one in 30?

## 9. Not done, not verified

- Du's real thought rate and the real fraction of thoughts that are eligible were not measured here (Du down); the half-yield assumption is a guess.
- The replay ran on 100 stored thoughts, one wording, one model; live rates may differ.
- No code, switch, prompt registry row or launcher line was touched.

Related: `own_act_grounding` section 8, D-1417, D-1251, F-6840, F-6755, `docs/reviews/ask_back_replay_v2_2026-12-09.md`.

## Current State — verified 2026-12-12

2026-12-31: Travis agreed the trial (D-1753). J-6079 swapped in the reworded ASK_SYSTEM and set NASCENCE_FLOW_ASK_BACK=1 in config/du_switches.env; takes effect at Du's next normal start. Section 8 got no separate answers, so the drafted values stand (14 days, 1800 s gap, kill on any fabrication). Readout script not written yet.
