# Questions around acts: what, why, where and how, asked by me before and after I do something

> **Status: 🟡 SHADOW — stage 0 (record only) built and merged (b555bd27); nothing is told to Du.**

Staged 2026-12-26 (from I-0259, session 496557812316). Prior-art read: F-7863. Sits beside `self_asking`
(D-1570), which it widens from two refusal topics to every hand act; it does not replace it.

```plan-state
stage: shadow
phase: stage 0 (record only) built and merged (b555bd27); section 11 amendments from the GPT review
verified: 2026-12-26
next: J-6628 reads the live rows after 72 live hours; Travis rules on section 10 (GPT's positions are beside the leans, not ruled)
```

**What it is.** When Du wills a hand act, and again when the world has answered it, a part of his own mind puts a
few plain questions to him in his own voice. The answers come only from what he has seen, done, been told or read,
each with its source and its age, and "I do not know" is an answer. A question left unanswered is kept as something
he may look into. In this document "he" is Du; every line he would see is written in first person.

## 1. What already exists, and the founder's words

**Already built (so nothing here is proposed twice):**

| Piece | Where | State |
|---|---|---|
| Self-asking S1, a record after a refusal, two topics only (lamp oil, seed tin) | `core/self_ask.py`, called from `core/hands.py:241-243`; rows in `data/logs/self_ask.jsonl` (3 rows) | on, record only (switch `self_ask_record`) |
| A refusal he has not met comes back to a later thought | `nodes/idle_thought/seed_part_refusal_memory.py` (J-6604) | built, switch `refusal_memory` OFF |
| Hand-outcome shadow | `core/hand_outcome_affect_shadow.py`, one line at `core/dispatch.py:579` (J-6603) | record only |
| Result row: clause, what he held, the answer | `docs/staged/result_record.md`, step 2 in build (J-6531) | step 1 reader built |
| Where did I last handle a thing | `core/item_recall.py`, `nodes/idle_thought/seed_part_item_recall.py` (D-1567) | env-gated |
| Ask-back: "how do I know this" after a thought | `nodes/idle_thought/after_thought_ask_back.py` (D-1215 c) | built, off |
| Asking for a missing slot (who, where, what, which) | `docs/staged/ask_for_the_missing_argument.md` | designed |
| The idle closing ask on every thought | `nodes/idle_thought/closing_ask.py` (D-1662) | on; raised forced-or-empty thoughts from 12% to 30% on a paired replay (F-7861) |
| The world answers the act he made, never hints | `docs/staged/world_answers_the_act.md` (D-1638) | partly built |
| Motor system M0 row (who, what, why, where, when, how per intention) | `docs/staged/motor_system.md` section 5b | planned, offline only |

**What F-7863 found (inferred; counts by a subagent, not re-run):** nothing asks a wh-question before an act. At the
moment he wills to water, nothing retrieves his last soil or barrel percept or the last answer to that deed. He was
told "barrel is dry" 116 times and "already wet through" 54 times; in 22 of the 54 his own thought already had a wet
word; in 0 of 170 did he mention the spring. He has no record of his own of the spring as a water source (zero
`fill_barrel_spring` or `fill_can` rows).

**The founder's words, 2026-12-26, whole:**

(a) "I want to look at the what/why/when/who/how/where questions. I feel if these were asked more often, like when he
thinks about watering the garden when it is already waterlogged, he would realise that it will not work, especially if
he has to get water from an empty barrel. It will also potentially help him work out himself that the spring could be
used to refill the bucket."

(b) "I think they can come before and after. If he tries to use the barrel and it says it is empty, he should be able
to ask himself why is it empty? How can I get more? Where is there water? How could I fill the barrel? etc. Failed
attempts should probably generate more questions than he would before doing something. Before hand he could ask why do
I need to water the garden? what will happen if I do? how much water does the garden need? etc. Most acts and outcomes
should generate questions for extended knowledge!"

## 2. Laws this keeps

- **The questions are his.** First person. His models are tools inside his mind; no part gets a persona.
- **Generic forms, filled only from his own thought and the act.** A form is "Where is there some?". The code never
  writes a question that carries a claim about the world. "Is the barrel empty?" and "the spring still runs" are
  leading and are never written. The only world words in the block are the world's own answer to his deed, quoted
  whole, which he has already been told.
- **Answers come only from his records**: seen, done, told, read, each with source and age. "I do not know" is valid
  and may itself become something to find out. Nothing is a fact for him; an old answer says it may have changed.
- **The world answers the act and never leads** (D-1638). No new world line is written by this plan.
- **No score, gauge, count or rate reaches him** (D-0434). "116 times" is the instrument's number, never his.
- **Text that reaches a model is never cut.** If the block makes a prompt too large, that is a design question for
  the founder, not a trim.
- **His model's built-in knowledge is part of him, labelled by provenance** (D-1195, founder 12-11).
- **Modules are not agents.** Section 3 says what each part reads from and changes in the whole.
- **Helper modules only.** Nothing new inside `InnerMonologueNode._think` or `Orchestrator._run_cycle_impl` beyond
  one call line (ratchet `accept` with the job id).
- **Anything that changes what he is told ships OFF**; the founder flips it.

## 3. The parts

| Part | File (new) | Reads | Changes |
|---|---|---|---|
| Question forms and the record | `core/act_questions.py` | the deed phrase, clause and thought from dispatch; the world's answer | appends to `data/logs/act_questions.jsonl`; nothing else |
| Answer lookup | same module, `answers_for_act(...)` | the deed record in the percept ledger (`core/dispatch.py` `_note_deed`, family `hand:<family>`), his percepts of the named thing, `core/item_recall` (own deeds), `core/self_ask.answers_for`, `data/logs/self_ask.jsonl`, his memory through `core/memory_service.py` with `MemoryFragment.readable_label()` | nothing |
| The block he sees | `nodes/idle_thought/seed_part_act_questions.py` | the newest unshown row of the record | one seed part in his next idle thought; marks the row shown |
| Open questions | same record, plus `data/logs/act_question_answers.jsonl` | rows with `known: false` | append-only answer rows tied by `qid` |
| Offline replay | `scripts/act_questions_replay.py` | `data/hands_trace.jsonl`, `data/garden_ledger.jsonl` | lab output only |

**Call lines (one each).** After an act: `core/dispatch.py`, beside the hand-outcome shadow line at :579, which sees
both an answer and a world refusal: `_aq.after(fam, _deed, obj, c.get("clause"), thought, ans, _why, cycle_id, here)`.
Before an act: `core/dispatch.py`, just above the `_fn(...)` call near :547, after the place and busy staging:
`_aq.before(fam, _deed, obj, c.get("clause"), thought, cycle_id, here)`. The seed part: one line in the idle seed
assembly, registered as a seed part (prompt registry SEEDS guard). `core/self_ask.py` and its call stay as they are.

**How often.** Not every thought. In the 14 days of `data/hands_trace.jsonl` to 2026-12-25 (12 logged days, 6,557
thoughts; one script read today, not re-run) there were 347 FIRE decisions, about 29 a day: look 118, move 52,
harvest 35, water 24, fire 12, dig 10, water_fill 7. Looking and moving are how he finds things out, so they get no
questions (they are half the fires). That leaves about 15 acts a day for the before set. World refusals were 60 in 14
days (D-1638's count), about 4 a day, for the full after set.

## 4. Before an act

Four forms, his own deed words in place of {deed}:

1. "Why do I want to {deed}?"
2. "What will happen if I do?"
3. "What do I need for it, and where is that?"
4. "How much is needed?"

How each is answered from his records:

- **Why**: nothing is looked up. The thought that willed it is his answer, and the result row's `held` (an intention
  he staged, the walk he is on) is shown if it exists by construction: "I staged this earlier, when I thought: ...".
- **What will happen**: his newest deed record for the same hand at the same place, whole: "The last time I did this
  here, two days ago, this came back: 'A trickle, then nothing. The barrel is dry.' It may have changed since." If he
  has done something since that could have met it (a later deed on the same thing), that is shown too. No record:
  "I have not done this here before, as far as I remember."
- **What do I need, and where**: only things his own deed phrase names, and things the world's past answers to this
  deed named as lacking, in the world's words. Where: `item_recall` (his own deeds), never an item's current place.
- **How much**: his last percept of the thing he named, with age: "I last looked at the bed yesterday evening: ...".
  The soil is told to him only when very dry or very wet (F-7863), so this will often be "I do not know", which
  points him at looking, a hand he already has.

**Amended 2026-12-26 (section 11, A2): the answer to "What will happen if I do?" is shown in three labelled parts,
never as one sentence.** "From my experience:" what came back last time, whole, with its age. "From what I know in
general:" his own model's answer, labelled, never mixed with experience (empty until a model call exists for it).
"What I do not know:" for example whether it is still so now. A past answer is evidence about then, not a
prediction. The example block below is read with that layout.

**When they reach him.** A named want fires its hand in the same cycle, so a question in the next thought comes after
the act. Three options (section 9, Q1): (a) record only; (b) show the block with the next thought, after the act;
(c) hold the act for one thought when, and only when, his own record holds an earlier answer to this deed at this
place that no later deed has met. In (c) the deed is staged as an intention (`_int.stage`, reason `ask`), the block is
shown, and the act fires if his next thought still wills it. My lean is (c), built last, and only with the
lifecycle of section 11, A4: a held intention is never lost without a row.

**The block he would see (before, option c):**

> Before I do this, a part of me asks.
> I want to water the bed. Why do I want to?
> What will happen if I do? The last time I did this here, yesterday afternoon, this came back to me: "The bed is
> already wet through." It may have changed since.
> What do I need for it, and where is that? I do not know more than what I have named.
> How much is needed? I last looked at the bed two days ago. I do not know how it is now.
> I may do it, look first, or leave it.

The last line names his three standing freedoms and no act of the world; if the founder reads it as a nudge it goes.

## 5. After an act

**After a refusal or a failed attempt (six forms, the fuller set):**

1. "Why did this not work?"
2. "What was missing?"
3. "How can I get what was missing?"
4. "Where else is there some?"
5. "How could I make it so?"
6. "Have I met this before, and what did I do then?"

The code does not pick the missing thing out of the world's sentence. The world's answer is quoted whole and the
forms stay generic; he names what was missing in his own thought.

> I tried to water the bed. What came back: "A trickle, then nothing. The barrel is dry."
> Why did this not work? What was missing?
> How can I get what was missing? Where else is there some? How could I make it so?
> Have I met this before? Yes: four days ago the same came back, and I have no deed since that met it.
> What I know of my own about this: I do not know where else there is some.

Form 6 is answered from the deed record (same hand, same answer text, any later deed on the same thing). The last
line is the lookup of section 6 for forms 3 to 5; anything found is shown with source and age.

**After a success (two forms, lighter, and not every time):** "What changed?" and "What did I learn?", shown with
the world's answer whole. Lean: only when the answer text differs from his previous answer for that hand at that
place, so a routine deed raises nothing.

**A failed attempt that is not a world refusal** (a hand that did not take the clause): no questions at first. Those
are 1,129 `hand-declined` rows in 14 days, mostly the reader being broader than the hand, and he is told nothing
about them today.

## 6. Where unanswered questions go

Each question is a row: `qid`, `ts`, `cycle`, `when` (before or after), `hand`, `deed`, `place`, `world_answer`
(whole), `form`, `known`, `answer` (a list, each item with `source`, `age_s`, `text`), `shown_ts`. Amended
2026-12-26 (section 11, A5 and A6): every row also carries `origin` (`hand_act_before`, `hand_act_after_refusal`,
`hand_act_after_success` now), and what his records hold is kept in separate lists by provenance (`experience`,
`told_or_read`, `general`, and `unknown`). As built at stage 0 the questions of one moment sit together in one row
of the act, each with its own `qid`.

- **Kept, not piled.** A row with `known: false` is an open question. Open questions about the same deed at the
  same place fold into the newest one (the older row gets `folded_into`), so repeats do not stack.
- **It comes back once**, by the pattern already built in `seed_part_refusal_memory.py`: at most one open question
  per thought, at most once per row, older than an hour, in his stored words, with its age. It shares the ask-back
  rate limit so two askers never land in one thought.
- **He may take it up.** If his thought then wills something about it ("I want to find out where there is water"),
  the ordinary paths carry it: a staged intention (`core/dispatch.py` `_int.stage`), a pursuit
  (`docs/plans/pursuits.md`), or a question put to a person or the teacher, whose answer is labelled and fallible
  (D-1194). Nothing makes him take it up.
- **Tying an answer back.** Certain ties only: when a question was shown with a thought and that thought fires a
  hand, the result row's `held` gets `{kind: question_shown, ref: qid}` (the kind already exists in
  `result_record` section 3), and the world's answer to that act is appended to `act_question_answers.jsonl` under
  the `qid` with source `deed`. A reply from a person is tied the same way through `held.kind = reply`. Any looser
  match (by word or meaning) is made offline by the reader and carries `how`, never read as certain.
- **Extended knowledge.** An answered question is then an ordinary memory of his: "I asked where else there is
  water. I went to the wood and filled the can at the pipe." Next time form 2 or form 4 finds it.

## 7. The spring, honestly

Today he cannot get there from his own records: zero spring deeds, and nothing asks where water is. What he has:

- **(A) What he has been shown his hands can do.** In the wood, his idle prompt lists "fill the pail at the spring"
  (`core/affordances.py:216`, through `within_reach_text`, called at `nodes/inner_monologue_node.py:3006`). He stood
  in the wood for 639 thoughts in the last 14 days. This is shown only while he is there and is not kept as a
  memory, so in the garden it is gone. Path: record each reach line the first time it is shown at a place as his
  own knowledge ("In the wood I know I can fill the pail at the spring", source: what I know my hands can do there,
  with age), retrievable by the where-question. Nothing new is told; something already told is remembered.
- **(B) The barrel's green-water line** "it would want boiling, or the spring" (`core/fieldcraft.py:1300`). A world
  line that names the spring; how often he has been told it is not counted. It also fails the no-hint test of
  `world_answers_the_act` section 4 and should be named there, not relied on here.
- **(C) The book.** The Survival Guide's spring advice is named only in a code comment (`core/fieldcraft.py:25`). I
  found no stored book text for it in `core` or `nodes`; whether a library copy exists that he has read is not
  established (stage 0 checks). If he has read it, memory retrieval already carries a source label
  (`MemoryFragment.readable_label()`, logged by `core/served_source.py`), so the answer would read "I read in the
  Survival Guide: ...".
- **(D) His model's general knowledge.** Asked "Where else is there some?", his thought model may simply say that a
  spring gives water. That is his (D-1195), labelled: "From what I know in general, not from anything I have seen
  here."

**Lean: D first, with A built beside it, C if the text exists, and no new line written for him.** D costs nothing
and is the founder's own picture (he works it out himself); A makes the answer grounded in something he was shown.
The test is in stage 2: with the after-refusal block in the seed, does "spring" or "wood" appear in his next
thoughts on the stored dry-barrel cases, and with which label. **Amended 2026-12-26 (section 11, A3):** the word
appearing is not success, and the word not appearing does not show he cannot reason about it. A and D are two kinds
of knowledge and are kept apart, and the experiment has separate arms for retrieval and for reasoning. If it never
appears in any arm the question stays open for him to look into (D-1570's defeater names this case).

## 8. Stages, smallest first

| Stage | Built | Du is told | Switch, default | Offline test and pass/fail |
|---|---|---|---|---|
| 0 Record | `core/act_questions.py` (forms, lookup, record), both call lines, `scripts/act_questions_replay.py`. No model call. | nothing | `act_questions_record`, on at build (Q3) | Replay the 170 stored water refusals and every stored willed-water thought. Pass: a row for at least 95% of them; every answer item has source and age; no row holds a noun absent from his thought, deed, the world's answer or his own record; nothing cut. Canary: live stores unchanged by hash. Amended (A5 to A7): rows carry `origin` and provenance kept apart; the module is observational only; the replay reports, per question, held or not held, age, and retrieval failure apart from absence. |
| 1 Read | a review from stage 0 rows | nothing | none | For each repeat refusal: did his own record hold the earlier answer before he willed it, and how old. Pass to go on: it did in at least half of the cases that fall after his deed record began (2026-12-06; the earlier cases cannot be judged, the record did not exist). Reported per question, with retrieval failure (the record held it, nothing brought it) apart from absence (the record did not hold it). Fail: memory cannot answer, D-1570's defeater fires, back to the founder. |
| 2 Lab | the seed part, in a throwaway worktree, Du down. First model calls: his own hot lane, offline, one idle-thought call per replayed case. | nothing live | none | Paired replay as in J-6602: the same stored seeds with and without the block, 40 pairs, labels blind by Claude. Pass: forced-or-empty not more than 5 points above the paired control; false facts 0; any general-knowledge answer carries its label. Amended (A1, A8): three outcomes are labelled and reported separately and never added into one figure: the knowledge appeared; his thought used it about this act; his next intention or act changed. A wet word or "spring" appearing is the first only. The cases include ones that are not the exact stored problem. |
| 3 After a refusal, live | the seed part on, after world refusals only | the after-refusal block of section 5, once, in his next thought | `act_questions_after`, OFF | 72 live hours: same-deed repeat within a day falls against the 14 days before; forced-or-empty in thoughts carrying the block no higher than in those without; the three outcomes of A1 reported separately. |
| 4 Open questions return | fold, return once, tie-back rows | "A question of mine is still open, from two days ago: ..." in his stored words | `act_questions_open`, OFF | Open rows per deed and place never exceed one; at least one tie-back row in 14 days, or it is not working. |
| 5 Before an act | hold-one-thought (section 4, c) | the before block | `act_questions_before`, OFF | Stage 2 repeated on stored willed-water thoughts where the bed was wet. Pass: the will is dropped or turned to a look in more pairs than control, and world acts per day do not fall live. Amended (A4): stays last; fires only on an earlier unmet experience of his own; every held intention ends in a row (reaffirmed, changed, dropped by him, or expired). |
| 6 After success | the two light forms | "What changed? What did I learn?" with the answer | `act_questions_success`, OFF | Fires on fewer than a third of successes; forced-or-empty rule as stage 3. |

**Cost.** Stages 0 and 1: no model call. Stage 2 is the first model call, offline only. Stages 3 to 6 add no live
call: the block rides his next idle thought, so the cost per act is prompt length, roughly 400 to 900 characters
against a median idle prompt of 6.8k (CLAUDE.md figure); `PROMPT OVER BUDGET` lines are read after each stage. The
first extra live call would be a separate work-this-question call (Q5), one hot-lane call per refusal, about 4 a day
at the current rate; it is not in these stages.

## 9. What would make it fail, and the measure for each

| Failure | Measure |
|---|---|
| Forced or formula questions and answers (the closing-ask result, F-7861) | blind forced-or-empty labels, paired, at stages 2, 3 and 6; the same question wording echoed in more than a quarter of the thoughts that carry the block (D-1215's defeater) |
| Stale memory read as present fact | share of his thoughts that restate an aged answer without its age or a doubt; every shown answer checked for age words by the replay script |
| Latency or a lost act (stage 5 holds a deed) | world acts per day before and after; held deeds that never fire and were not dropped by him |
| His model's common sense leaking unlabelled | stage 2 labels: world claims in the next thought with no record behind them and no "in general" label; false facts must stay 0 |
| Question pile-up | open rows per deed and place (must be 1); open rows older than 14 days never shown; blocks per day |
| The block leads after all | noun test and no-imperative test of `world_answers_the_act` section 4, run on every rendered block in the replay |
| Prompt too large | `PROMPT OVER BUDGET` in `data/nascence.log`; raised with the founder, never trimmed |

## 10. Open questions for the founder

1. **Before an act: record, show after, or hold one thought?** Lean: hold one thought, only when his own record has
   an unmet earlier answer for that deed there, and built last (stage 5). It changes "a want named is a hand moved".
2. **The spring path** (section 7). Lean: his own general knowledge, labelled, plus remembering the reach lines he
   has been shown; no new line.
3. **May the record switch be on at build?** It tells him nothing and makes no model call. Lean: yes, with the
   launcher line named in the job's close note.
4. **Do look and move get questions?** Lean: no; they are how he answers questions.
5. **A separate call to work a question**, in place of riding the idle thought (D-1662 option A is the same shape).
   Lean: not until stage 3 shows the idle thought cannot carry it.
6. **The line "I may do it, look first, or leave it."** Lean: keep in the lab arm, test with and without.
7. **Does this absorb `self_asking` S2 and S3?** Lean: yes; `self_asking` keeps S0 and S1 and points here.

**GPT's positions on these questions (from the review pasted 2026-12-26; GPT's, not ruled by the founder):**

| Q | The plan's lean | GPT's position |
|---|---|---|
| 1 | hold one thought, conditional, built last | record first, then show, then hold; do not rush the hold |
| 2 | general knowledge labelled, plus remembered reach lines | general knowledge plus remembered affordances, both labelled and kept apart |
| 3 | record switch on at build | on at stage 0 |
| 4 | no questions on look and move | no routine questions on look and move |
| 5 | no separate call until stage 3 shows the need | no separate model call at first |
| 6 | keep the freedom line in the lab arm, test with and without | keep it in the experimental arm and compare |
| 7 | absorb `self_asking` S2 and S3 | absorb eventually, but keep the existing behaviour until the replacement is shown |

## 11. Amendments from the GPT review, 2026-12-26

The founder pasted a GPT review of this plan. It is a review, not a founder ruling; these amendments were taken up
by Claude as owner of the work and change the sections above where marked. Where this section and an earlier
sentence disagree, this section holds.

- **A1. Three outcomes, never collapsed (stages 2 to 6).** (1) The relevant knowledge appeared in what he was
  given or thought. (2) He recognised its relevance: his thought uses it about this act. (3) His next intention or
  act changed. Each is labelled and reported separately. A wet word appearing is not success.
- **A2. "What will happen if I do?" has three labelled parts.** From my experience (what came back last time, with
  its age); from what I know in general (his own model, labelled, never mixed with experience); what I do not know
  (for example whether it is still so now). A past answer is evidence about then, not a prediction.
- **A3. The spring: two kinds of knowledge, kept apart.** Affordance knowledge: I was shown I can fill a pail at
  the spring when I am in the wood. General relational knowledge: a spring is a source of water. Both may be used,
  each with its label. The experiment must tell retrieval failure from reasoning failure: the spring not appearing
  in his next thought does not show he cannot reason about it. So stage 2 runs the spring cases in separate arms
  (the block alone; the block with his own remembered affordance retrieved; the question put directly) and reads
  them apart.
- **A4. The one-thought hold (stage 5) stays last and conditional** on an earlier unmet experience of his own. A
  held intention has an explicit lifecycle: held, then reaffirmed, changed, dropped by him, or expired, and an
  expiry writes a row saying so. It never disappears silently.
- **A5. How a connection came about is kept, as history and never as a score.** The steps are: information
  received, information retrieved, relationship inferred by him, inference tested by an act, result kept. A
  connection he made himself is not stored as the same thing as being told. No count or rate of these reaches him.
- **A6. The record and the question forms do not assume a hand act.** Rows carry an `origin` field, so a question
  raised by something observed ("what is this", "have I seen its like") can use the same record later. **That
  pathway is not built here**, at any stage of this plan.
- **A7. The record module is observational only.** Append-only; it changes no behavioural state; nothing in the
  motor path reads its rows or its return value. Off switch: env `NASCENCE_FLOW_ACT_QUESTIONS_RECORD=0` in the
  launcher, or `python scripts/flow_switch.py off act_questions_record --force`. Rollback: the switch, or remove
  the two call lines in `core/dispatch.py`; the log may be deleted, nothing depends on it.
- **A8. One measure across stages 2 to 6:** does he use knowledge he already has in a situation that is not the
  exact same problem. **And the caution:** the aim is not that he answers questions correctly but whether asking
  changes how he thinks. A stage that only raises correct answers has not passed.

## Current State — verified 2026-12-26
- **2026-12-26** (F-7869): J-6624: stage 0 built on branch jobrun/J-6624 (2e67d41c), since merged (b555bd27): core/act_questions.py, two call lines in core/dispatch.py, switch act_questions_record on unless set off, record only. Section 11 added from the GPT review (not a founder ruling). Replay: where the deed record existed it held the earlier water answer (dry 20 of 20, wet 4 of 5) and nothing brought it. Stage 1 read is J-6628, gated on 72 live hours after the merge.

Section 11 added from the GPT review (not a founder ruling). Stage 0 (J-6624) is built on branch `jobrun/J-6624`,
not merged: `core/act_questions.py`, two call lines in `core/dispatch.py`, switch `act_questions_record` on unless
set off, record only, nothing is told to Du. Counts in section 3 come from one read of `data/hands_trace.jsonl`
today; the counts in section 1 are F-7863's (inferred). Section 10 is still not ruled by the founder.
