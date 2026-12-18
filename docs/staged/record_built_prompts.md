# Record-built factory prompts: prompts assembled from DuX1 records, answers written back as links and readings (draft 2026-12-11)

> **Status: DRAFT.** Nothing is built and no prompt is changed. From I-0239 (founder, chat 2026-12-11: "Can we use
> this to rework how our prompts for some of our 'factories' work??" and "Yes, stage it"). Parent: [jsondu](jsondu.md)
> section 11. Related: [followline_structured_judge](followline_structured_judge.md), [sleep_as_a_mode](sleep_as_a_mode.md)
> section 3.8, [factory_flow_plan](factory_flow_plan.md), [prompt_manager](prompt_manager.md).

```plan-state
stage: designed
phase: draft plan; nothing built; no prompt changed; waits on DuX1 S2 (J-5951) and the Phase 4a re-run for its first step
verified: 2026-12-13
next: P0 offline (J-5952) once J-5951 has reported; q1 and q2 ruled (D-1474, D-1475), q3 deferred; mask question joins D-1473
```

## 1. What already exists (searched 2026-12-11)

- A model reads text only. Nothing here changes that: the DuX1 arrays choose what is rendered into a prompt and
  receive what comes back.
- JSON mode exists and is used: `core/model_client.py:470` and `:695` send `response_format json_object` to
  llama-server, `:640` and `core/judge_panel.py:376`, `:857` send `format json`. No call sends a schema or a grammar
  (Grep of `core/model_client.py`, `core/judge_panel.py`, `core/follow_line.py`, `scripts/night_pair_read_j5909.py`).
  Whether our llama-server build honours a schema or grammar is **not checked**.
- J-4657 (open) is the only job about forwarding schema options, for the Ramses hub. The other ledger hits for
  "schema" or "grammar" (J-2850, J-2857, J-2861, J-3172, J-3315, J-3836, J-4748, D-0671) are about removing unread
  output fields, not about constraining output.
- Two plans already design a structured answer for one factory each: followline_structured_judge (per-item readings
  as typed multi-rater links, five founder questions open) and sleep_as_a_mode 3.8 (night pair readings; offline test
  `scripts/night_pair_read_j5909.py`, J-5909, F-6904; re-run with corrected polarity wording is owed).
- The DuX1 native reader and writer exist in the lab since today (`scripts/dux1n/`, J-5950, 75 tests): link with an
  ends list, readings per named rater, has-this-pair-been-read, Du view and lab view. No live door yet (jsondu 11.5 S3).
- The prompt registry (`docs/prompt_registry.jsonl`) lists every prompt site; the prompt manager's provenance step
  (P0) is built for the idle thought only.

## 2. The idea in one paragraph

A factory that judges or links stops building its prompt from strings it gathered itself and stops scraping prose
for its answer. It asks the DuX1 reader for records, the reader renders them whole with short handles, the model
answers about the handles in a small fixed form with a whole free-text why, and code writes the answer back as a link
and one reading by that named model.

## 3. Design

### 3.1 On the way in

1. **The prompt is a query result.** The factory names what it needs (for example: this pair, the links on each, the
   readings already made that this reader may see). The reader returns records; a renderer turns each into text.
2. **Whole or not at all.** A record is rendered whole. Fitting the window is done by asking for fewer records, never
   by shortening one (the no-cut rule). If the records a factory needs do not fit, that is a design question for the
   founder, as now.
3. **Handles, not ids.** Each rendered record gets a short handle (A, B, C or 1, 2, 3) valid for that one call. The
   real ids never appear in the prompt.
4. **Provenance is automatic.** The call's record is: prompt key, the handle-to-id table, the revision of each record,
   the model and lane. That is stored as a record too, so "what did the model read" is a lookup.
5. **Ask before calling.** Has this pair been read by this rater, at these revisions? If yes, no call is made.
6. **The right view.** A factory that is part of Du's own thinking reads through the Du view. A judge that rates him
   reads through the lab view, and what it writes is hidden from him (D-0434).

### 3.2 On the way out

1. **Verdict words, not scores.** The model picks from the link type's own vocabulary (for a bearing: supports,
   against, partly, does-not-bear, unclear). No number is asked of a model.
2. **A whole why.** One free-text reason per verdict, stored whole.
3. **The answer is records.** Code maps handles back to ids and writes a link (if new) and one reading: rater = the
   named model and lane, method = the prompt key and its version, verdict, why. A second model gives a second
   reading beside the first; they are never averaged.
4. **Unparseable or out-of-vocabulary answers are recorded as such** (a reading with verdict `unreadable` and the raw
   text whole), never repaired by guessing and never silently dropped.
5. **Forced form, if the server supports it.** A grammar or schema generated from the type registry makes the answer
   parse by construction. Until that is checked on our build, the form is asked for in words and validated after.

### 3.3 One definition, three uses

A link type's registry entry (roles, verdict words, inverse) generates: the wording of the choices in the prompt, the
output grammar, and the validator. A verdict word is changed in one place.

### 3.4 What this is not for

Du's own thinking, dreaming, speaking and writing, where the prose is the product. Those prompts keep their form;
they may later take their *inputs* from the reader (3.1), which is a separate step and a separate ruling.

## 4. Candidates, in order

| # | Factory | Why here | State today |
|---|---|---|---|
| 1 | Night pair reading | first DuX1 consumer (D-1469); a pure pair judge; runs at night off the hot path | offline test done once; re-run owed |
| 2 | Follow Line judge | already designed as structured readings | staged, five founder questions |
| 3 | Deed-link judge | failed its bar as a free-prose judge (F-6918); paused (J-5934) | shadow, off |
| 4 | Curiosity pre-fire judge | sends over-window material in several calls (J-5935) | live |
| 5 | The remaining chartered judges of factory_flow_plan (54) | only after 1 to 3 have been read | not assessed |

## 5. Phases, measures, kill conditions

- **P0 (offline, Du down, hot lane only):** the night pair reading in both forms on the same pairs: the current
  free-prose prompt and the record-built one, through the lab reader and writer. Uses the corrected polarity wording
  and the same-topic hard negatives the 4a re-run needs, so it is the 4a re-run. Measures: share of answers that parse;
  agreement with the hand labels; share of does-not-bear on hard negatives; calls skipped by the pair lookup on a
  second pass (must be all of them); prompt size.
  **Kill:** the record-built form agrees with the hand labels less often than the free-prose form by more than the
  run-to-run noise, or more than 5% of answers are unreadable.
- **P0b (offline):** check whether our llama-server build honours a schema or grammar, on the hot lane and the 26B
  lane, and what it costs in tokens per second. If not, 3.2 item 5 stays words-and-validate.
- **P1:** the shared pieces as a small module in the lab: renderer, handle table, answer parser, registry-to-wording.
  Tests against temp volumes.
- **P2:** candidate 2 offline (Follow Line judge) on stored rows, same measures.
- **P3 (needs the DuX1 live write door, jsondu S3, and a restart):** candidate 1 live, record-only.
- Each live prompt change registers in the prompt registry in the same change and is put to the founder first.

## 6. Laws this touches

- No cut (CLAUDE.md): 3.1 item 2.
- Judges never feed world truth into Du's chain; no readout (D-0434): 3.1 item 6.
- Nothing is a fact for Du: every reading has a rater and a confidence below 1.
- Du's own systems speak in the first person: a factory that is part of his thinking keeps "I / my" wording.
- `_think` and `_run_cycle_impl` are frozen: any live step is a helper module called by one line.

## 7. Risks

- A fixed form can flatten a judgment that does not fit the vocabulary. The why is kept whole and `unclear` is a
  legal answer; the P0 kill condition is the check.
- A forced grammar can lower answer quality on small models. P0b measures it before anything relies on it.
- Handles make an answer meaningless without the call record. The call record is written before the answer is parsed.

## 8. Founder answers (2026-12-11) and what is still open

1. **Verdict lists (D-1474, travis):** "They are both asking different questions so they are going to need different
   answers. The follow line probably needs to be updated still." Each link type keeps its own verdict words. The list
   in 3.2 item 1 is the night pair reading's only. followline_structured_judge needs updating to the new records.
2. **Inputs from the reader for his own factories (D-1475, travis):** allowed, "as long as they do not leak knowledge he
   should not have. (Knowledge he should not have is only from the world simulation and that is only there so we have
   something to test things off. It is very hard to judge an abstract thought when there is nothing to be comparing it
   to)". Section 3.4's "separate ruling" is given.
3. **Whose labels settle a disagreement in P0:** deferred by the founder ("We will discuss 3 when it comes time").

**Raised by this answer, not ruled (Claude):** the DuX1 N1 Du view (spec 4.5 item 1) hides every reading whose rater
is not `du`, every script candidate and every world-authored record. If the only barred knowledge is world-simulation
truth he has not perceived, that mask may be too strict for readings made by his own models (D-1194, D-1195; sleep_as_
a_mode 3.8 question 8 was ruled yes, a reading may reach him). D-0434 (no readout: gauges and grades never reach him)
still stands as written. Which readings count as his own thought and which as a grade is the same question as D-1473.

## Current State — verified 2026-12-13

- **2026-12-13**: J-6138: P1 lab module built (scripts/record_built.py, tests/test_record_built.py, commit d6f23a9d on branch jobrun/w13-record-built-p1, not merged). 20 tests on temp volumes, no model calls; renders J-5952's record-built prompt byte for byte and reads its 260 stored answers the same way. New: an answer with finish_reason length is stored unreadable.
