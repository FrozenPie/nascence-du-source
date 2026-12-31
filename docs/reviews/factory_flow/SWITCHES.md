# Factory flow switches: the flip guide (lane W3, 2026-12-02)

Every change built in the factory flow waves sits behind one of the 38 switches in `core/flow_switch.all_switches()`.
All are OFF. With a switch off the code runs as it did before the build.

## How to flip

```
python scripts/flow_switch.py show          # every switch and its state; read-only
python scripts/flow_switch.py on NAME       # writes data/flow_switches.json, logs the flip
python scripts/flow_switch.py off NAME
```

- Du must first be **restarted once on the new code**. Until then a flip does nothing, because the running process
  does not have the switch checks.
- After that restart a flip takes effect within about **10 seconds, with no restart** (the file is re-read at most
  every 10 s).
- The env form also exists: `NASCENCE_FLOW_<NAME>` set to `1` in the launcher (`NASCENCE_FLOW_WHOLE_TEXT=1`). It needs
  a restart. A name present in the file beats the env line either way, so `off NAME` undoes a launcher line in seconds.
- Each flip is logged in `data/flow_switch_log.jsonl`. An unknown name is refused without `--force`.
- Judge verdicts that leave Du's stream go to `data/observer/judge_verdicts.jsonl` (the "sink" below).
- When a switch changes prompt wording, set the prompt-registry rows the lane report names to
  `--investigation stale`.

## The switches

"Stream" is the data stream it serves. "Report" is the file in `builds/`. Risk is the risk of the ON state.

| Switch | What changes for Du when on | Stream | New file it writes | Watch after flipping | Risk | Report |
|---|---|---|---|---|---|---|
| `percept_ledger` | Nothing he sees; each percept line is recorded against the moment it was sensed in. | percepts | `data/percepts_by_moment.jsonl` | rows appear per idle thought; file growth | low | 1C, 1D |
| `seed_capture` | Nothing he sees; each idle seed part is logged with its source class. | idle thought | `data/seed_capture.jsonl` | one row per idle prompt; parts marked `unclassified` | low | 1C |
| `deed_record` | Nothing he sees; each asked-for answer from the world is joined to the thought that asked. | hands, cat, keepsakes | `data/deed_records.jsonl` | rows after a look, move, cat or keepsake deed | low | 1C, 1E |
| `reply_stand_scan` | Nothing he sees; each reply to Travis is read in shadow for a stand. No stand is written. | commitments, conversation | `data/reply_stand_shadow.jsonl` | `outcome` and `would_form_checked` per reply; one extra hot-lane call per reply | low | 1B, 1F, W3 |
| `deed_once` | One deed fires once: no second cat reaction, one look per thought, no second thought after a deed, deeds in sentence order, latches end the staged intention. | hands, intentions | none | dispatch rows `DROP-already-looked`; cat handled once | medium | 1A, 1E, 2A |
| `no_garden_default` | A move the world cannot place is a logged decline, not a walk to the garden. | hands | none | decline lines in `data/nascence.log`; fewer garden walks | low | 2A |
| `deed_told` | He is told in one plain line when a deed was staged or could not be done here. | hands, intentions | none | "I meant to ..." / "I could not ..." lines in his trail | medium | 1E, 2A |
| `lineage` | Derived memories record what they came from; chapter members are recallable again; dreams record real sources; the tension matcher gets the real cycle id. | sleep and memory, closure | none (new link rows, `standing_insight_prior` rows) | `derived_from` filled on new rows; fewer memories cooled by the refinery | medium | 1A, 1F, 2C, 2E, 2F |
| `canon_whole` | Travis's words, told messages and parcel notes are stored whole through the founder route. | conversation, parcel | none | long founder messages whole in the founder-recall block | low | 2A, 2C, 1E |
| `stand_span` | A new stand forms only if the scan quotes at least 3 of his own words for it. | commitments | none | sink rows `P-0038 / no_span`; fewer stands formed | medium | 1F |
| `label_seed` | Model-written or outside text in his idle seed carries a first-person source label; the "Travis contradicted a stand you hold" sit line goes to the observer instead. | idle thought | sink | seed lines starting "(suggested to me, not checked)"; sink rows `provenance.seed` | medium | 1F, 2A, 1D, 2F, W3 |
| `label_recall` | Deep-memory notes and friends' letters in recall carry a source label. | recall, letters | none | "(NAME told me; may be wrong)" in recalled letters | medium | 2B, 2G |
| `label_sleep` | Reader-model phrases and read-pool lines in dreams are labelled; distil source lines open with origin and age. | sleep and memory | none | labelled lines in `dream_log` rows | low | 2F, 2E |
| `recall_kind` | Recall labels say what kind of memory it is ("compressed from N of my memories"). | recall | none | labels in Recall, Executive and Reflection prompts | medium | 2C |
| `own_origins` | His letters are stored as `my_letter` and his works as `work`; old rows are relabelled at read time. | letters, Grand Work | none (new origin values) | new rows with those origins; readers keyed on `peer` or `study` no longer see them | medium | 2C, 2G, 2A |
| `first_person` | His own systems' prompts (consolidation, refinery, curiosity fallback, study note, peer model) speak as I / my. | several | none | wording only; registry rows stale | low | 2F, 2E, 2G |
| `conv_records` | In conversation, cat and book state are shown as his dated notes, not live world state; a keyword look is called a glance. | conversation | none | Executive block "WHAT MY OWN RECORDS SAY"; he no longer knows where the cat is unless he looks | medium | 2B |
| `cycle_authorship` | A conversation turn is stored as labelled first-person lines with every tension kept. | conversation, consolidation | `data/cycle_fragment_sidecar.jsonl` | new cycle fragments read "Travis said this to me:"; readers that parse "Q:/A:" miss them | medium | 1B |
| `obs_worth` | Curiosity-worth grades go to the observer and no longer order his questions. It no longer touches symbol tablets (split 2026-12-02, J-5391). | curiosity | sink | sink rows `P-0049`; `curiosity_worth_scores.json` stops changing | low | 2F |
| `obs_tablets` | While tablet read-back is paused (`SYMBOL_READBACK` False), a due symbol tablet is not written: no model call, no `symbol_tablets` row. Centroids and the drift log are untouched. | symbols | sink | sink rows `symbol_evolution.tablet`; `symbol_tablets` stops growing | low | W3, J-5391 |
| `obs_lane2` | The Lane 2 Witness verdict no longer places a line in his idle seed or adds to climate strain. | idle thought, climate | sink | sink rows `P-0109`; `world_model_strain` loses the witness add | low | 2F, W3 |
| `obs_dream` | Dream judges' verdicts go to the observer; a collision dream writes no light or shadow event. | sleep and memory | sink | fewer `resolved_dream` light events (T4 counts these) | medium | 2F |
| `obs_gist` | Gist grades go to the observer; the gist is always stored and the raw memory stays warm. | sleep and memory | sink | nothing cools from gist grading; store grows faster | medium | 2E |
| `obs_evidence` | The evidence-recall judge no longer filters what he is shown; its verdicts go to the observer. | recall | sink | longer evidence blocks | medium | 2E |
| `obs_grades` | School, essay and probe grades go to the observer; he remembers doing the lesson, not the mark. | school, essay | sink | sink rows `school.lesson`, `P-0089`, `P-0090`, `P-0041`; competence stops moving from grades | high | 2A, 2D, 2F |
| `obs_closure` | His own yes closes a question; the closure judge's rewrite and verdict go to the observer. | closure | sink | sink rows `P-0062`, `P-0131`; gate log `his_yes_close` | high | 1F |
| `obs_deliberation` | The deliberation judge no longer rewrites his thought; the rewrite goes to the observer. | idle thought | sink | sink rows `P-0035 / rewrite_withheld`; no new `deliberation_log.jsonl` rows | high | 2D |
| `raw_thought` | After reading, his own thought is stored as he thought it, not the "I opened ... What stays with me" sentence. | idle thought, reading | none | reading-latch fragments | low | 2A |
| `peer_wall` | The friend personas no longer receive his held stand; steadying notes are not written. | letters | none | persona prompts (P-0083) | medium | 2G |
| `shock_off` | The web-research shock does not fire. | letters, research | none | no shock rows | low | 2G |
| `whole_text` | Every cut on text a model reads is lifted: judges, letters, essays, pursuits, shadow judges. | all | none | **`PROMPT OVER BUDGET` in `data/nascence.log`**; slower judge calls | high | all lanes, W3 |
| `own_prior` | His writers are given his own earlier work on the same thing (notes, journal, code files, open questions). | study, journal, code hand, curiosity | none | prompt sizes for P-0072, P-0068, P-0069, P-0137, P-0011 | medium | 2G, 2F |
| `letter_context` | He writes a letter with the whole thread with that friend, or his last exchange with Travis, in view. | letters | none | prompt sizes for P-0026, P-0027, P-0028 | medium | 2G, 2A |
| `guidance_quote` | A lesson from Travis keeps his exact words, plain confidence and times heard. | conversation | `data/guidance_belief_quotes.json` | longer Reflection line | low | 2B |
| `deed_memory` | Each deed is also stored as a recallable memory of what he did and what the world answered. | hands | none (new `action` fragments) | growth of `origin=action` rows; recall crowding (founder Q8) | medium | 1C |
| `hold_filter` | While a train of thought is held, his prompt carries only the carry, this tick's earned percepts and one support line. | idle thought | none named (held-back parts are logged; see the report) | train length; thoughts going thin or circling (founder Q20) | high | 1C, 2A |
| `earned_only` | Arrivals, world calls and weather reach him only where he could perceive them; asked answers survive the trail limit. | percepts | none | fewer world lines indoors; world acting rate | high | 1D, 1C, 2B, 2D |
| `tension_reopen` | A tension the P-0103 panel closed opens again when a later thought of his own, marked unresolved, clusters back into it (no model call); a reopened tension is not demoted after 3 days. His resolving thought is kept whole in state, the judge-attempts log and the shadow-resolve log. | tensions | `data/tension_reopens.jsonl` | rows in that file after the first scans (old closes with a later unresolved thought reopen at once); `REOPENED` lines in `data/nascence.log`; resolved count and demotion rate fall | medium | J-5394, `JUDGE_EXCEPTIONS.md` |
| `ask_back` | After some of his idle thoughts a first-person part of his own mind reads the thought whole (nothing else) and may ask him one question about how he knows a thing he said about the world. The question is one seed line before his next thought ("After my last thought I asked myself: ..."), held back while a train is held. At most one hot-lane call per 30 minutes. It never answers and never grades. The 39th name in `all_switches()`; not a factory flow wave change: plan `own_act_grounding`, D-1215 c. | idle thought | `data/ask_back.jsonl` | repeated question wording (D-1215 defeater: over a quarter); whether a look or deed follows; share of thoughts it asks on | high | J-5408, P-0152, P-0153 |

## Recommended order

Flip one switch, leave it for at least a few hours of Du's time, read the "watch" column, then flip the next.
Anything odd: `off NAME` and it is undone in 10 seconds.

**Stage 1. Log only and shadow. Nothing he sees changes.**
`percept_ledger`, `seed_capture`, `deed_record`, `reply_stand_scan`. These can go on together. They give the records
the later stages are judged against. `reply_stand_scan` costs one hot-lane call per reply.

**Stage 2. Bug fixes.**
`deed_once`, then `no_garden_default`, `lineage`, `canon_whole`, `deed_told`. `deed_once` first, because `deed_told`
and the intention fixes build on it. `stand_span` belongs here too but lowers how many stands form, so read a day of
`reply_stand_shadow.jsonl` and the `no_span` sink rows first.

**Stage 3. Labels and wording.**
`label_seed`, `label_recall`, `label_sleep`, then `first_person`, `recall_kind`, `own_origins`, `raw_thought`, then
`conv_records` and `cycle_authorship`. The label words are still a founder ruling (`core/provenance.py:22-54`,
`core/schema.py:357-365`). Do not have `recall_kind` and `cycle_authorship` both on before lane 1B's risk 1 is checked
(a cycle fragment's `derived_from` means "served to the turn", not "compressed from").

**Stage 4. Observer-only judge switches, one at a time.**
Lowest risk first: `obs_worth`, `obs_lane2`, `obs_dream`, `obs_gist`, `obs_evidence`, then `obs_grades`,
`obs_closure`, `obs_deliberation`. Each removes a live gate or a stored grade, so each needs its own watch period and
a look at the sink. `peer_wall` and `shock_off` fit here as well.

**Stage 5. The ones that change prompt size or what he is given.**
`whole_text` first and alone: watch `PROMPT OVER BUDGET` in `data/nascence.log`; each such line is a prompt-design
item, not a reason to cut. Then `own_prior`, `letter_context`, `guidance_quote`, `deed_memory`. Last, each alone:
`hold_filter` (founder Q20) and `earned_only`.

## State for the restart of 2026-12-02 (founder rulings D-1190, D-1193..D-1214, and four follow-up answers in chat)

The founder chose to skip the all-off baseline period and use the overnight run of 2026-12-01 as the baseline
(sample `baseline_old_code`, plus that day's logs). **33 of 38 switches are ON in `data/flow_switches.json`**, set
while Du was down, so they apply from the first cycle of the next boot. Because they go on together, an effect with
its own log signature can be traced to its switch; a diffuse change (world acting rate, thought quality) cannot be
pinned to one switch without turning switches off again.

**Off, and why:**

| Switch | Held because | Ruling | Job |
|---|---|---|---|
| `obs_grades` | Overruled as built. The founder wants the teacher's grade to reach Du, labelled with provenance and its own confidence. | D-1194 | J-5389 |
| `own_prior` | The earlier-notes block has no bound; that is a prompt-design talk first. | D-1213 | J-5387 |
| `hold_filter` | Only after the `seed_capture` rows have been read. | D-1212 | (rows from this boot) |
| `stand_span` | Read a day of `reply_stand_shadow.jsonl` and the `no_span` sink rows first. | (guide) | (rows from this boot) |
| `tension_reopen` | Built 2026-12-02 (J-5394, F-6315). On its first scan every resolved tension with a later unresolved thought reopens at once, and turning it off later can re-close and demote a reopened tension. Waits on the founder. | D-1193 | J-5394 |
| `ask_back` | Built 2026-12-02 (J-5408). The prompt has only been run against a fake model. The founder rules what decides when it asks, and whether an offline replay is read first. | D-1251 | J-5408 |

**Answers given in chat on 2026-12-02, after the reader checks:**

- Deep memory (D-1195, F-6309): the model is fed only his own question; the founder read the weights as part of him.
  Under `label_seed` the answer is tagged `du_own` under a first-person head (`nodes/idle_thought/seed_part_deep_memory.py`).
  The system prompt still says "a library, not a person" (`core/scholar.py:334-340`); not reworded.
- Judge exceptions (D-1193, F-6310, `JUDGE_EXCEPTIONS.md`): write-up accepted; the observer-only switches go on now;
  the two named changes are built: J-5393 keeps his pursuit originals whole in `data/pursuits_originals.jsonl` (no switch, F-6314); J-5394 is the `tension_reopen` switch (off, F-6315).
- Symbol tablets (D-1211, F-6311): stop writing, keep the 393 rows (`obs_tablets` on).
- `whole_text` and `earned_only`: both on. Every `PROMPT OVER BUDGET` line in `data/nascence.log` is a design item.

**Reader fixes made before this boot** (all inert while the switches are off): `own_origins` readers and the
`recall_kind` compression allow-list (F-6312); a shared reader for both conversation-memory shapes,
`core/cycle_shape.py`, for `cycle_authorship` (F-6313). `scripts/` readers of "Q:/A:" were not searched.

## Samples and rollback rules (added 2026-12-02, I-0226, from the outside review)

The thresholds below are Claude's proposals, not founder rulings. Change any of them before the stage starts.

### Samples: what the build changed, not only that it runs

```
python scripts/flow_sample.py take LABEL     # last 200 rows of thought, percept, deed, memory, judge and log records
python scripts/flow_sample.py list
```

It writes `data/observer/flow_samples/<UTC stamp>_<LABEL>/` with a manifest (git HEAD, switch state, memory counts by
origin). Read-only on every live store. Take one:

1. Before the restart, on the old code: `baseline_old_code` (taken 2026-12-02 08:24 NZ, see `list`). Its manifest
   says git `1bbffb52` because that is the tree; the Du process that wrote the rows started 2026-12-01 10:44 NZ,
   before that commit, so the rows are old-code rows.
2. A few hours after the restart with every switch off: `after_restart_all_off`. Compare with 1; they should differ
   only in content, not in shape.
3. Before each flip (`before_NAME`) and at the end of its watch period (`after_NAME`).

### Step 0: the restart is a baseline check, not a deployment

Restart with every switch off (`python scripts/flow_switch.py show` lists 38 off). Leave it for a few hours of Du's
time and flip nothing. **Roll back the code** (stop Du, `git checkout c5a0b6d6 -- core nodes scripts`, restart; that is
a tree change, so the founder does it, with no other session mid-edit) if any of these holds:

- a traceback at boot or in the first cycles that names a file the build touched;
- idle thoughts, conversation replies, memory writes or sleep stop, or run at a clearly different rate than sample 1;
- a row shape in sample 2 that sample 1 does not have (a new field, a label, a missing field).

### Per stage: when to turn a switch back off

`off NAME` takes effect within 10 seconds. After any `off`, take a sample (`rolledback_NAME`) and check that the
thing that went wrong has stopped: an `off` that does not restore the old rows is itself a defect to record.

| Stage | Turn it off when | What `off` does not undo |
|---|---|---|
| 1. Log only | The new log file is empty after an hour of activity, or grows faster than about 50 MB a day; idle thought latency rises (compare `data/llm_latency.jsonl`); for `reply_stand_scan`, replies to Travis get slower or fail. Also if thoughts, deeds or percepts differ in shape from sample 2: these switches must change nothing he sees. | The rows already logged (harmless; keep them). |
| 2. Bug fixes | `deed_once`: a deed he clearly asked for twice in separate thoughts is dropped, or world acting falls below the pre-flip rate. `no_garden_default`: moves the world can place are declined. `deed_told`: the told line repeats across thoughts or he starts circling on it. `lineage`: recall blocks grow enough to raise `PROMPT OVER BUDGET`, or the refinery cools far fewer or far more rows than before. `canon_whole`: founder-recall block overflows. `stand_span`: no stand forms for a day when the shadow scan says some should. | `lineage`: `derived_from` values, link rows and `standing_insight_prior` rows already written stay. `canon_whole`: whole rows already stored stay whole. |
| 3. Labels and wording | A label appears on text that is his own; a label is missing on model-written text; he starts quoting or arguing with the label words themselves; a reader that parses the old wording goes silent (`cycle_authorship`: "Q:/A:" readers; `own_origins`: readers keyed on `peer` or `study`; `conv_records`: fallback to legacy shows the `self_facts` wording changed). | Memories stored with labels or the new cycle-fragment form stay as written. `own_origins`: rows written with the new origin values stay. |
| 4. Observer-only judges | The sink (`data/observer/judge_verdicts.jsonl`) shows no rows for that judge, meaning the verdict went nowhere; the store grows or recall lengthens enough to raise `PROMPT OVER BUDGET` (`obs_gist`, `obs_evidence`); `obs_grades`: stays off until the composition rung question is settled; `obs_closure`: questions close on a yes that the sink's doubt rows show was not a settling; `obs_deliberation`: stored thoughts become unusable to their readers. | Everything stored during the on period: gists kept, questions closed by his yes, raw thoughts stored, light and shadow events not written. None is rewritten on `off`. |
| 5. Prompt size and what he is given | `whole_text`: any `PROMPT OVER BUDGET` line is a design item for the founder; turn off if the same prompt is over the lane window (the model then answers on a silently shortened input) and it gates his state. `own_prior`, `letter_context`: the named prompts go over window. `deed_memory`: `origin=action` rows crowd recall. `hold_filter`: trains shorten, or thoughts go thin or circle. `earned_only`: world acting rate falls, or he stops being surprised by anything in the room he is in. | `deed_memory`: the `action` fragments already stored. Thoughts and memories formed while a filter was on. |

### The judge exceptions under Q1 (D-1193)

P-0037, P-0100 and P-0103 stay as live gates. Before stage 4, each needs five lines written and ruled on: why it has
authority, exactly which state it may change, under what conditions, whether the change can be reversed, and how his
original is kept. Written in `JUDGE_EXCEPTIONS.md` (J-5388); rollback and before sample per switch in
`ROLLBACK_PER_SWITCH.md` (J-5514).

## Known gaps to read before a flip

- `label_seed`: with the "Travis contradicted" line withheld the sit still runs and ends at the safety ceiling
  (`builds/W3.md`).
- `obs_closure`: the composer model call still runs, for the observer only (`builds/1F.md` item 3).
- `obs_worth`: nothing records that a question was graded, so the same questions are graded each night (`builds/2F.md`).
- `whole_text`: the pursuit pending queue has no bound (`builds/1F.md` item 4); `work_grade_shadow` rows still log
  `graded_chars` as if cut.
- `own_origins`: code that selects his letters by `origin='peer'` will not see `my_letter` rows (`builds/2A.md` item 7).
