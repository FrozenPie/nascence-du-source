# Result record: one shared row for what an act was for and what came back

> **Status: ⚪ PARTIAL — step 1 built 2026-12-25 (read-only reader `scripts/result_record_read.py`, J-6490, not committed); no switch, no live change. Steps 2 and 3 wait for Travis (J-6531).**

Staged 2026-12-25 (J-6481, from T-0271). Design only; nothing is built. Groundwork item 1 of
`docs/reviews/gpt_report_vs_plans_2026-12-25.md` (serves plan-map rows A1, A4, B7, C1, C4, D1, D2).

```plan-state
stage: partial
phase: Step 1 reader built (J-6490) and step 2 built and merged, switch result_row on (J-6531, D-1670); first 12 live hours read (J-6626)
verified: 2026-12-29
next: J-6750 reads held intention items on result rows; J-6627 founder flip of deed_memory_staged after its read.
```

**What it is.** One row per act Du makes: what was held behind it (a need, goal, stand or question), what he did, what
answered, whether the answer could have been no, and what changed afterwards. It is a record for instruments and for
his own later memory of what happened. It is never a score, a count or a rating shown to him (D-0434).

## 1. What already exists (searched 2026-12-25: code read, logs counted, not run)

Ledger search: no job, decision or finding proposes a shared result row before this one (`result_record` appears only
in J-6481; "result record" in 8 older jobs means lab output). The parts below are built and on.

| Piece | Where | State | What it holds |
|---|---|---|---|
| Deed record | writer `nodes/idle_thought/after_thought_bind.py:256-267`; noted at `core/dispatch.py:380-390` (called `:561`) | switch `deed_record` **on** in `data/flow_switches.json` (D-1200, Travis) | `data/deed_records.jsonl`, 1,795 rows since 12-06: ts, bound_ts, mid, fid, cycle_id, thought (whole), hand, deed phrase, answer (whole), place, engine, asked_basis, source_class. Fill: deed phrase 95%, all others 100% |
| Deed memory | same file `:268-277`, wording in `deed_memory_text` `:176` | switch `deed_memory` **on** | The same deed as an `origin="action"` fragment, first person, derived from the thought |
| Hand grading | `core/procedures.py:429` `observe_hand`, called `core/dispatch.py:564`, `core/fieldcraft.py:1312`, `core/study_life.py:854` | live | `data/procedures_log.jsonl` (1,246 rows): key, outcome ok / refused, rung, where. No thought, no deed phrase, no answer |
| Refusal kind | `core/procedures.py:319` `refusal_kind`, shadow writer `:328` | shadow log on (F-3333) | `data/procedures_refusal_kind_shadow.jsonl` (110 rows): already / precond / skill / unknown, answer cut to 100 characters |
| Dispatch trace | `core/hands.py:248` `decided`, `:222` `fired` | live | `data/hands_trace.jsonl`: per thought, each candidate hand and FIRE / hand-declined / STAGE-place / STAGE-busy / DROP-no-hand, with reason and clause |
| Own-act link | `nodes/idle_thought/after_thought_own_act_link.py:217` | switch `own_act_link` **on** | `data/own_act_links.jsonl` (802 rows): my question or earlier words joined to an answer, then an "after" row with my next thought, whole |
| Stand and deed | `core/stand_deed_link.py:46` | `STAND_DEED_LINK_SHADOW = True` (D-1536) | `data/logs/deed_link_shadow.jsonl` (2,473 rows): a judge's linked / not_linked / unclear per stand and candidate deed |
| Deeds promised in a reply | `core/conversational_action.py` (plan conversational_action_bridge, J-6152 open) | live since 09-27 | `data/conversational_action_log.jsonl` (146 rows): reply, deed candidates, dispatched |
| Error records | `core/error_pathway.py:141` | live, firewalled | `data/error_records.jsonl` (18 rows): fabricated component, human correction. About what he said, not what he did |
| Self-ask | switch `self_ask_record` on | record only | `data/logs/self_ask.jsonl` (3 rows) |
| Tune tries | plan composition_learning_loop section 4 | built 12-25, loads at next restart | `data/compositions_log.jsonl` rows gain `tries` (tune, faults, model, sampler) and `brief` |
| Motor M0 rows | plan motor_system section 5b | **not built** | Planned offline rows per intention from `hands_trace` and `deed_vote` |

So the middle of the row exists and is on: what he did, the hand, his words for it, what answered, where and when, tied
to the thought. What is absent is both ends: what was held before, and what changed after.

## 2. What the logs say is missing (14 days to 2026-12-25, counted)

1. **An act with no answer leaves no deed row.** The deed is noted only when the hand returns an answer
   (`core/dispatch.py:559-561`). In 14 days the trace shows 343 FIRE against 1,126 hand-declined, 85 STAGE-busy,
   68 STAGE-place and 20 DROP-no-hand. Most hand-declined rows are the judge being broader than the hand (a question
   sentence offered to `move` and `look`), so they are not acts. But a deed held for place or busy, a deed with no
   hand, and a deed the world refused without an answer line are real attempts and are in the trace only. J-6476 found
   8 of 68 refusals with no deed record.
2. **The hand chosen is recorded; how it was chosen is not.** The row has `hand` but not the sentence the dispatcher
   acted on, nor which reader picked the hand (word lists, sentence reader, vote, find-verb). F-7709's wrong-hand cases
   ("write in my field-journal" sent to the carrier-note hand) cannot be counted without this.
3. **The answer has no class on the row.** ok / refused lives in `procedures_log.jsonl` and the kind in a shadow file
   with a cut answer; both join to the deed only by hand and nearest time (J-6476 used a 300 s window).
4. **Nothing says whether the answer could have been no.** 1,225 of 1,500 deed rows are look or move, which almost
   never refuse. 8 of the 22 world hands used never refused once. An answer of yes from a hand that cannot say no is
   not evidence that he was right (plan map D1: practical success is a dice roll or a formality).
5. **Nothing was held.** No field names the need, goal, stand, intention or question behind the act. The links that
   exist are made afterwards and separately: own-act links by nearest meaning, stand links by a judge.
6. **Nothing after.** His next thought is kept only for the linked rows in `own_act_links.jsonl` (401 "after" rows).
   The next try of the same hand is found only by an offline join.
7. **Acts outside the hands** (a tune, a letter, a journal entry, a reply that promised a deed) each have their own log
   and their own shape.

## 3. The row

One JSON object. Existing keys keep their names and meaning. New keys are optional, so every row already on disk stays
valid and every present reader keeps working (the only code readers of the file are the writer itself and
`scripts/flow_sample.py`; `after_thought_ask_back` joins offline on fid).

| Field | Meaning | Filled by | Today |
|---|---|---|---|
| `rid` | row id, unique | bind helper | new |
| `row_v` | 2 for rows written by the new code | bind helper | new |
| `ts`, `bound_ts`, `mid`, `fid`, `cycle_id` | when, which moment, which thought | bind helper | on |
| `thought` | the thought, whole | bind helper | on |
| `clause` | the sentence of the thought that was read as the deed, whole | `core/dispatch.py` passes it in the ledger note's `extra` | new (dispatch has it as `c["clause"]`) |
| `deed` | his words for the deed | dispatch `_deed_phrase` | on (95%) |
| `hand` | the hand that took it | dispatch | on |
| `hand_by` | which reader chose the hand: words, reader, vote, find_verb, staged | dispatch (`_read`, `c["find_verb"]`, the vote) | new |
| `other_hands` | the other candidate hands of this sentence and what was decided for each | `core/hands.py` `_decided["rows"]` of this cycle | new, already in memory at dispatch |
| `decision` | FIRE, STAGE-place, STAGE-busy, DROP-no-hand, world-declined | dispatch | new on the row (in the trace today) |
| `answer` | what came back, whole; empty when nothing answered | dispatch | on for FIRE only |
| `answer_class` | ok, refused_already, refused_precond, refused_skill, refused_unknown, held, no_hand, none | `procedures.is_refusal` and `refusal_kind` (pure functions, `core/procedures.py:267, 319`) | new on the row |
| `hand_world` | does this hand change the world (`hand.world`) | dispatch | new |
| `place`, `engine`, `asked_basis`, `source_class` | as now | as now | on |
| `held` | a list, each item `{kind, ref, text, how}`; see below | dispatch and bind helper, only what is known by construction | new |
| `could_be_no` | not stored. Worked out by the reader from the hand's own history | reader script | new, offline |
| `after` | not stored on the row. Worked out by the reader: his next thought, the next row of the same hand, whether the deed words or the hand changed | reader script | new, offline |

**`held`, and what "known by construction" means.** At the moment of the act the code knows a few things for certain,
without any matching by word or meaning. Only these are written at the time:

- `intention`: this deed resolves an intention I staged earlier (`_int.resolve(fam, obj)` at `core/dispatch.py:575`);
  ref is the staged row, text is the thought I staged it with.
- `walk`: I am on a walk I set out on, with the words I set out with (switch `doing_line`).
- `question_shown`: a question of my own was shown to me with this thought (`ask_back`, `self_ask`).
- `reply`: the deed came from a reply to a person (conversational action bridge), ref is the reply's cycle.

Everything else (a stand, a pursuit, a layered goal, a need) is joined by the reader afterwards from the stores that
already make those links (`deed_link_shadow.jsonl`, `own_act_links.jsonl`), each item carrying `how` so a judged or
nearest-meaning link is never read as a certain one. An empty `held` means "nothing was recorded as held". It does not
mean nothing was held.

**Acts that are not hands.** A tune, a letter, a journal entry and a promised deed keep their own logs. The reader maps
each into the same row shape (held = the brief or the reply; did = the text; answered = the grader's faults or the
person's reply; could be no = yes for a tune, since code marks it). No second live store.

## 4. Who reads it

**Instruments first (offline scripts; nothing reaches Du):**

- A1: after an answer, does anything he holds change? `held` against `after`.
- A4: after a refusal, does the next try of the same hand differ, and does the world tell the difference? This is the
  J-6476 read without the 300 s join.
- B7: which held thing was acted on, of those open at the time.
- C1, C4: answers by source class; two rows whose answers disagree about the same thing.
- D1: his claims of ability against rows where the answer could have been no. D2: after a refused_skill row, does he
  try the same hand the same way.
- F-7709's three kinds of repeat become three counts: same `answer` text across retries (the world cannot tell),
  `hand` differing from what `clause` names (wrong hand), refused_precond repeating with no other act open (no way
  through).

**Du's own systems, later, as memory (each is a separate ruling; none is part of the first build):**

- The deed memory already does this for the middle of the row: "I did this: ... What came back to me: ...". With
  `held` it could also say "I had staged this earlier, when I thought: ...". First person, whole, no count.
- D-1575 option (b), if its defeater fires: "the last time I tried this, here, this came back", with its age.
- `claims_from_deeds` (D-1574) could take only rows whose answer could have been no.

What never reaches him from this row: `answer_class`, `could_be_no`, any tally of refusals, any rate, `hand_by`,
`other_hands`. Those are the instrument's words, not his.

## 5. Laws this must keep

- Text is whole: `thought`, `clause`, `deed`, `answer` are never cut (the 100 and 160 character cuts in
  `procedures.py:445` and `hands.py:227` stay where they are; this row does not copy them).
- Record only. No prompt reads the new fields. No model call is added.
- New behaviour lives in helpers: the bind helper already owns the write; dispatch gains passed values, not a new block
  in `_think` or `_run_cycle_impl`.
- Appends go through `profile.guard_path` as now. Tests use temp paths (`_DEED_F` is monkeypatched).
- Additive only: the off path and every existing key stay byte-identical.

## 6. The smallest first build (three steps, each stands alone)

1. **Reader first, no live change.** `scripts/result_record_read.py`: builds the shared rows from what is on disk now
   (`deed_records`, `procedures_log`, `procedures_refusal_kind_shadow`, `hands_trace`, `own_act_links`,
   `deed_link_shadow`, `compositions_log`, `conversational_action_log`), writes to `docs/lab/`, prints counts. It
   works out `answer_class`, `could_be_no`, `held` (joined, with `how`) and `after`. It can run while Du is up: reads
   only, no model.
2. **Write the certain fields at the time.** Behind a new switch `result_row` (default off): `core/dispatch.py`
   `_note_deed` passes `clause`, `hand_by`, `hand_world`, `decision`, `other_hands` and the resolved intention in the
   ledger note's existing `extra` dict; the bind helper copies them onto the row with `rid`, `row_v`, `answer_class`
   and `held`. Loads at the next restart. The flip is Travis's: `python scripts/flow_switch.py on result_row`.
3. **Rows for acts with no answer.** Under the same switch, dispatch also notes STAGE-place, STAGE-busy, DROP-no-hand
   and world-declined deeds, with an empty answer. `deed_memory` already skips an empty answer
   (`after_thought_bind.py:272`), so no memory is made of them.

Step 1 decides whether steps 2 and 3 are needed at all: if the joins are clean enough, the row can stay a view.

## 7. Pass and fail for the build

Step 1 passes when, on the 14 days to 12-24, it reproduces J-6476's counts from its own rows (131 world acts, 68
refused, 49 next tries of the same hand, 47 refused again) and a second run on the same files gives identical output.
It fails if more than 10% of deed rows cannot be given an `answer_class` or more than 10% of refusals find no row.

Step 2 passes when a temp-path test shows: switch off, the row is byte-identical to today's; switch on, a fired deed
row carries `clause` equal to the sentence dispatched and `answer_class` equal to `refusal_kind` of the answer; and,
after a restart with the switch on, 95% of new rows have `clause` and `hand_by`. It fails if any existing reader breaks
or any new field appears in a prompt (checked by Grep for the field names in prompt builders, and by
`prompt_registry.py check` staying green).

Step 3 passes when the count of new no-answer rows over a day matches the trace's STAGE and DROP-no-hand count within
5%, and no `origin="action"` fragment is created for them.

The row as a whole is worth keeping when the reader can state, for a named hand, how often a different act followed a
refusal. It is not worth keeping if every question in section 4 can only be answered by a judge reading the thoughts.

## 8. Open questions (judgement; my lean is given, Travis may overrule)

1. **Extend `deed_records.jsonl` or start a new store?** Lean: extend, and keep the cross-log row a reader's view
   (D-1634, ruled by Claude). A new store would be a second writer for the same event.
2. **Should held, no-hand and world-declined deeds be rows?** Lean: yes, with an empty answer. Not the plain
   hand-declined rows, which are mostly the judge offering a sentence to a hand that does not want it.
3. **`could_be_no` from history or declared per hand?** Lean: from history first (did this hand ever refuse), because
   declaring it needs each hand read. Weakness: a hand that can refuse but has not yet reads as "cannot".
4. **Is a judged link allowed in `held`?** Lean: yes in the reader's view, marked `how: judged`; never written at the
   time, and never counted with the certain ones.
5. **Does the refusal classifier need a re-read first?** `refusal_kind` is a word table; F-3333 notes a wet-soil answer
   graded ok. Lean: use it as it is and report the `refused_unknown` share; fix the table only if that share is large.
6. **When may Du read any of this as memory?** Not decided here. Each use in section 4 is its own ruling.

## Current State — verified 2026-12-29
- **2026-12-29** (F-8076): J-6751 built on branch jobrun/J-6751 (record only, no new switch, under result_row which is on): acts on the ACT, latch and cat paths now carry family, hand_by (voice_act or latch), decision and held; an intention ended by resolve_from_latch is held on the row. Temp-path tests pass; not yet seen live.

- **2026-12-28** (F-8038): J-6626 live read (12-28, read only): 24/24 rows with a family have clause and hand_by; held items: 1 walk, 0 intention, so the staging-thought check waits (J-6750); ACT/latch-path acts get no family or held (J-6751); no new field reaches a prompt; 0 fired acts without a deed record. D-1670 defeater not triggered. J-6627 flip has no intention rows to read yet.
- **2026-12-25** (F-7758) [SUPERSEDES the earlier note 'Nothing built' - where they disagree, this bullet wins]: J-6514: index fields filled (Status line, ROADMAP link, memory file). State corrected: step 1 of section 6 is built (scripts/result_record_read.py, J-6490, F-7757, F-7758; 131 world acts, 68 refused, 47 refused again); the reader is not committed. Steps 2 and 3 wait for Travis (J-6531).

Designed. Nothing built, no switch added, no prompt changed. Next: step 1 of section 6 (a read-only script).
