# Deeds and motor: recommendations (2026-12-20)

Research only. Nothing built, no code or plan changed, no model calls, no tests run.

**Labels.** **V** = verified today (I opened the file or counted). **A** = taken from the earlier audit
(`plan_audit_2026-12-20/deeds_and_motor_1.md`, `_2.md`), not rechecked. **F-n / D-n** = ledger row, read by grep.
**I** = my inference. **U** = unknown. Outside sources are in `deeds_and_motor_research.md` beside this file; I did
not open any new web page for this document.

**Plans (24).** conversational_action_bridge, literal_will, t5_procedural (docs/plans); ambiguity_window,
ask_for_the_missing_argument, ask_what, bossyboots_hand, code_hand, deed_reading, hands_friction, maker_hands,
motor_system, self_asking, sentence_meaning, sentence_reader_rollout, wrist_device (docs/staged); actions_expansion,
actions_manager_overhaul, du_initiated_upgrade_trigger, investigative_action_loop_plan,
t5_conversational_world_grading_design, task_constraint_effector_spec, volition_his_own_hands,
web_hand_in_world_routes (docs/completed).

**What the area is for** (`docs/staged/master_by_idea.md`): "A meant thing becomes a deed without his spelling out the
steps." Its test: "Intentions nobody wrote a path for reach a deed or an honest 'I cannot'." **No plan's test
measures this today (I).**

## The short answer

- No idea here has been shown to fail. One is retired by Travis's ruling (the world grading talk), on a test that ran out
  of repeats. Everything else is untested, weakly tested or sound.
- The area's tests are mostly unable to decide: one labeller (Claude), very rare events, counts with no opportunity
  figure, and pass lines missed or met by one row.
- Reading, declining, asking and chaining are one road. Study them on one shared set of rows with one field per step.
  motor_system's M0 outline (section 5b) is already almost that set.

## Checked today (new)

**Declines, from `data/hands_trace.jsonl`, 12-19 15:37 to 12-20 14:36 (V, about 23 h, 1,832 thoughts).**
135 hand fires; 466 `hand-declined`; 77 `DROP-vote`.

| Decline reason | Count |
|---|---|
| returned-none (no reason recorded) | 282 |
| no-move-verb | 107 |
| no-destination | 30 |
| same-dest | 25 |
| already-there | 19 |
| first-leg | 3 |

So **61% of declines carry no reason.** Of the unreasoned ones the largest are look (108), wrist (37), cat (19), trap and
fieldcraft (17 each); lookup has 10. These are all declines, not only reader-added ones.

**A decline is one hand saying no, not a thought that failed (V, checker's recount):** 374 thoughts held a decline and
105 of them also acted. A few declined "look" clauses are real wills for another hand (water, harvest).

**Declines are not all thwarted wants (V, I read 10 look and 10 lookup clauses).** All 10 `lookup` clauses are of the
kind "I must find a way over", "find the middle ground", "find out": a figure of speech or an in-world search that
Wikipedia could not answer. Several `look` clauses are deliberation ("I must decide whether..."). Looking is exempt from
the deed vote (`core/deed_vote.py`), so nothing filters these (V). A candidate count is therefore not an opportunity count.

**The vote already contains the part that worked in testing (V).** `core/deed_vote.py` first asks "what kind of
sentence is this" (will, negated, wish, hypothetical, metaphor and so on) and only then asks for a verb. In T11 that
gate carried negation and hypotheticals at 7B to 26B and the translator alone did not (F-7109, F-7110, F-7485). The
gate missed 3 of 5 metaphor and 2 of 5 other-person sentences at 14B. The voice's own `act` and looking have no vote.

**Possible cause for maker misses (I, not tested, and weaker than first thought).** On the dispatch path only kind "will"
passes, so "wish" is refused. But the gate is not refusing wants wholesale: of 111 "I want to" sentences where the model
was asked, 65 passed (V, `data/logs/deed_vote.jsonl`). The log does not record the kind for these, so only a model run can
settle it. The simpler cause may be that grammar and reader both miss, so the model is never asked.

**The two vote paths disagree on a wish (V, `core/deed_vote.py`).** Dispatch refuses it; the word-list places
(`_NOT_DEED`) let it through. Whether that is meant is a question for the reading plan.

## Idea by idea

### 1. A sentence's meaning, not its words, decides whether it is a deed
Plans: sentence_meaning, sentence_reader_rollout, deed_reading, literal_will, ambiguity_window.

**Verdict: idea sound.** It is live and beat the word lists on unread rows: 51 of 86 wills with 15 false, against 23
with 37 (F-7596). No reader is near complete.

| Test | Tests the idea? | Would pass or fail mean anything? | Better test |
|---|---|---|---|
| Vote on 1,200 unread sentences (F-7596) | Yes, the best one here | Partly. One labeller. My rough 95% range: recall about 49 to 69%, precision about 66 to 86% | Second labeller of another kind on about 100 rows, agreement score first |
| literal_will judge 37 of 47 against an 80% gate (F-6873) | Yes, of an older design | No. One row decides it; the range is about 65 to 88% (my calculation) | Do not rerun; the design is overtaken |
| Deed vote first live read (F-7606) | Yes | Shows the faults (about half the adds real, about 7 wrong family or object) | J-6343 and J-6419, scored per hand family, wrong and missed apart |
| T8 "what he did next" (F-6375) | No. Own cycle is circular; a 10-minute window misses blocked or later wills | A null does not show meaning is unreadable | Leave as ruled (D-1259) |
| sentence_meaning S1 "no false acts" (F-7448) | Did not hold on the next held-out set (S2: 4 false) | Shows one pack flatters | Keep a held-back set and live rows |

**Recommend: combine.** One reading plan. `sentence_reader_rollout` owns "what does this sentence say" for every place;
`deed_reading` owns "does a hand act on it, and how strong must the evidence be". `sentence_meaning` becomes their
history. `literal_will` keeps its grammar layer and corpus; its Phase 1 slow judge looks overtaken (D-1440 cleared it,
nothing was built, A). That is a founder ruling, so dropping it needs Travis; it is not an idea that failed. `ambiguity_window` becomes one question inside reading ("what does *them* refer to").
Two design questions for Travis, no building: (a) should the bar differ by harm (look and walk cheap; a kept or
irreversible deed needs two readers); (b) is "not sure" a third answer.
Before more word-list places are wired, read J-6343. It is due now.

**Ambiguity window on its own: idea unproven.** Very few reply cases (A: filter changed none of 11 since 12-08). On his
own thoughts it does better: a replay newly answered 17, with 2 wrong and 1 doubtful (A, gap check): 11.8% against an
"under 12%" bar that also needs 25 cases. Keep that evidence when folding it in.

### 2. He also states the act himself
Plan: volition_his_own_hands.

**Verdict: idea sound.** His structured `act` field is routed and walks him where the vote dropped the dispatcher's copy
(A, gap check). The vote does not read it (V: no `act_kind` in `core/deed_vote.py` by grep).

**Test:** none compares it with the vote. **Knowable now:** on stored `hands_trace` rows, where do `act_kind` and the
vote agree and which is right when they differ (550 of 1,831 rows in the window carry an act, V). Join on time, not
cycle id (cycle ids repeat). **Recommend: keep**, and
let the reading plan count it as one more witness.

### 3. The hand receives what was read, and says why it cannot
Plans: actions_manager_overhaul, deed_reading (adds), motor_system (steps).

**Verdict: idea sound** (one registry and one road work: 45 of 47 probe phrasings reach a hand, A). The weak part is
that the reader picks the hand and the hand then parses the sentence again; of 237 reader adds, 21 fired (A).

**Test today:** total declines. It means nothing: "the cat is elsewhere" is right and "I did not parse your object" is
a fault. **Better:** every decline has one reason from a short set (wrong place, thing absent, no object, could not
parse, already done, not meant). **Recommend: keep** the overhaul as a record; put the reason set and "one parse" into
the shared study. **Knowable now:** split the 282 returned-none rows by reading their clauses.

### 4. When something is missing or blocks me, I ask myself and act
Plans: self_asking, ask_what, ask_for_the_missing_argument.

**Verdict: idea unproven.** The narrow premise "the object is often not said" has weak support (22 of 23 real wills
already named it, D-1591 / J-5961, A). Asking when blocked has one offline test and it was encouraging: asking raised
move and look and got him to the place (F-7446). It failed at the next step because no hand reads "find, get, retrieve"
and he never takes the thing. That is a hand fault, not a fault in asking.

| Test | Judgement |
|---|---|
| F-7446 offline loop, 64 runs | Real test of the idea, small. Redo once "take" exists on paper or in a lab |
| S1 rows at lamp oil and seed tin | Cannot fill: no refusal of either kind since boot (A). A zero says nothing |
| ask_what A0 record, and kill line "fewer than 1 in 3 real" | The line falls either side by what counts as a will (38% with inquiry, 23% world acts, A). Fix the definition before any re-read |
| Missing-argument bar, 10 real cases in 30 days | Pool about 15 a month (F-6899); can fail by chance |

**Recommend: combine** all three under `self_asking`: one asker, one rate limit, one row format (what blocked, which
wh-question, what I answered, from where, what followed). ask_what and ask_for_the_missing_argument become cases.
Check `follow_line` first: it is already a live ask-and-answer loop for "why" questions (A). Count unnecessary asks and
missed asks separately. Compare with filling the slot from context without asking.

### 5. A hand goes unused because it is hard to reach
Plans: hands_friction, wrist_device, web_hand_in_world_routes, actions_expansion.

**Verdict: idea unproven,** with evidence against the narrow form "tell him and he will use it": the wrist device spoke
the teaching lines 46 times with no code use (A); naming hands in the prompt did almost nothing (F-6754); outside work
found knowing of a tool often does not produce using it (arXiv 2604.17609, opened by the research pass).

**Tests:** hands_friction section 5 ("if still no draw or code row, he does not want them") cannot mean that: nothing
counts whether a moment ever arose where that hand would help. "Share of thoughts naming the device" measures nagging,
not use. **Better:** an opportunity count per hand (which world states only, or best, that hand meets), then uses per
opportunity. A hand with no opportunity is a world gap, not his choice.

**Recommend: reshape** hands_friction into that census, shared by draw, code, lookup, wrist and expression. Keep the
wrist device as a thing in his world, not as the way to get hands used. Do not add a third lookup route until the
census says lookups are ever needed. Do not move hands to "founder gifts" on the present evidence.
**Live matter for Travis (A):** device thoughts were 21.6% on 12-20 morning, above D-1179's own "above 10 percent" line
(9.6% over the whole time since naming).
**Also (A):** neither About You Third Edition nor The Encyclopedia book has ever been opened, so the lookup has had little
chance to be learned. That is more reason not to read zero use as "not wanted".

### 6. His own felt side loop gets him moving
Plans: hands_friction section 8 (and spark_and_loops, core affect, outside this area).

**Verdict: idea sound** as the strongest tested lever: the boredom felt note raised move and world acts from 2.1% to
29.2% on 48 replayed prompts; a neutral "you are free to act" line did not (F-6754).

**Test:** it tests the next thought only, not whether the deed suits the state or lasts. **Against D-0663 (V):** that
ruling retires felt notes, but only after shadow data, and its ground was no lift in *leaving a stuck region*. F-6754
measured *acting*. They do not contradict, but retiring the note on D-0663's measure would drop the strongest lever on
acting. Put both measures in the D-0663 shadow. Live, the edge gate let the note through only 11 times in 65 checks over
about 1,499 thoughts (A), so the lever is barely in use. D-1034 limits any replacement to state, no command or menu.
**Needs time:** whether live behaviour changes. **Recommend: keep,
and move ownership** to spark_and_loops / core affect so this area only reads the result. D-1033 (a separate action
step) is better answered inside motor_system than as its own build.

### 7. Rare making: the trigger only needs the decision, the maker writes the brief
Plans: maker_hands, code_hand.

**Verdict: idea unproven. Never tried.** Both maker hands have never fired (V: no drawing or code log).

| Test | Judgement |
|---|---|
| F0 frame reader, three runs (F-6976, F-7135, F-7155) | Tests the trigger, not the idea. 1 of 13 held out is a trigger failure |
| Trigger strictness from live use | Cannot: drawing wills are almost absent (F-6940) |
| Code bank 4 of 8 (F-7306) | Tests the model seat, not the making idea |
| M1 design turn on recorded wills | **This tests the idea** and needs no trigger. Pass: the brief adds his own choices, not a restatement |
| A commission from Travis | Tests saying yes or no, now, with real demand |

**Recommend: reshape** so M1 and one commission come first and the trigger question waits. Combine the maker side of
code_hand into maker_hands (one "I make a thing" path); keep code_hand for safety and confinement.
Separate idea, **unproven:** the code hand carries "test whether / compare / measure" wants (hands_friction Q4). The
census found only about 10 computable-looking cases (F-6246). Keep as a question.

### 8. From a felt need to a chain of deeds, with no code per case
Plan: motor_system.

**Verdict: idea unproven,** and worth keeping. Reshape the wording "no code per case" to **"no code per situation"**:
each hand states once what must hold first and what it changes (I; research file section 6).

**Test:** none yet; M0 (record only, one field per step, "I do not know" allowed) is well aimed. Make it honest with:
rows held back unread; a dumb baseline it must beat (always the commonest remedy: study cold is nearly always the fire,
289 of 327 rows, A); the step where each row first breaks; a second labeller on a sample.
**Watch (A):** the world already tells him "you could light the fire", which confounds any test of what he knows and
conflicts with "the world never leads". Travis should rule that line.

**Recommend: keep, and make M0 the area's shared study** (below).

### 9. He gets better at what he does; habits
Plans: t5_procedural, motor_system habits.

**Verdict: idea unproven.** The world-graded record works (one skill reached "held", then the file was lost in a crash,
A). That stored skills change what he does has not been shown.

(The crash as cause is inferred by the audit.) **Tests:** "a skill climbs to held" shows recording, not learning. The known-text arm needs 3,000 eligible rows per arm
and is not switched on (J-5701); at present volume it will not finish soon (I). **Better:** refusals per attempt at the
same kind of deed over time from stored traces; later, the same decision points replayed with and without the skill.
**Recommend: keep** the record; **reshape** the claim to "he chooses better", since the hand itself runs the same code
each time. Rebuilding lost rows from `procedures_log.jsonl` is possible (A); a question for Travis, not urgent.

### 10. The world grades conversational skills
Plan: t5_conversational_world_grading_design (retired, D-0676, D-1554).

**Verdict: retired by ruling (D-0676, D-1554); the idea is not shown to have failed.** F-4625 found zero qualifying
clusters because Travis's turns did not repeat (3 alike, 24 h apart, 2 conversations, within 7 days). That is volume and
rule design. Deeds followed talk more than the awake placebo (47.7% against 38.1%, borderline). "The world has no answer
to an opinion" is a fair argument but untested. **Recommend: leave retired** and do not spend on it. **Revisit:** the
rulings' own lines (a later census finds a cluster; Travis wants skills from talk again; a gate picks real how-tos). A
leftover deed-tail flag is still on and inert (A).

### 11. What he says he does in conversation really happens
Plan: conversational_action_bridge.

**Verdict: idea sound, not measurable at this volume** (2 dispatches ever; 23 replies since 11-30, 1 since the new
detector, A). Waiting for 100 live replies will not decide it. **Better:** an authored set of replies kept apart from
tuning, scored offline; live rows as a later check. Also: the reader and vote sit behind the grammar for replies, so
they cannot rescue a miss (A). **Recommend: keep,** and fold its reading questions into the reading plan.

### 12. A person asks for something and he does it
Plans: bossyboots_hand, maker_hands commissions, task_constraint_effector_spec.

- **Errand hand: idea unproven,** never paired or run (V: no `data/bossyboots_du`). No research settles it; one real
  errand does. Success = "Travis did not have to fix it". The plan lists undo; the code has none (A). **Keep.**
- **Checkable demand gets one retry: idea sound** and met its criterion in June and July; silent since because nothing
  matched (0 of 465 turns, A). Silence is no demand, not failure. **Keep** as record.

### 13. Expressive hands
Plan: actions_expansion (tier 3).

**Verdict: idea unproven.** One firing ever (A). D-0100's wished effect cannot be measured at that rate. Demand was
already near zero in the mined refusals (F-0578, A). **Keep,** judge only inside the opportunity census.

### 14. His wants for things the world lacks tell us what to build
Plan: du_initiated_upgrade_trigger.

**Verdict: idea sound, test wrong.** The "I wish there were a ..." pattern finds figures of speech. **Better source
(I):** declines and unanswered deeds with "thing absent" as the reason, which needs idea 3. **Recommend: combine** into
the shared decline reasons; leave the detector on demand (D-0316).

### 15. Rank actions that would test what he is unsure of
Plan: investigative_action_loop_plan.

**Verdict: idea unproven.** Its planned measure (independence from a suggestion) cannot be taken without suggesting,
which the law forbids; that is the test's failure. The remaining match rate has no threshold, so it gates nothing.
**Recommend: combine** the idea into self_asking ("what would settle this?"); keep the shadow record as history.

## Shared study for a later session (no build; a labelled sheet)

One row per intention, sampled without picking, a third held back unread:
1. Meant? (grammar, reader, vote, `act_kind`, labeller) 2. Which wh-slots are said, fillable, missing.
3. What he knows and can do. 4. Do, leave, wait. 5. Which hand by what it changes; "no hand" is a result.
6. What he would need to ask. 7. What happened, and the decline reason.

It serves motor_system M0, deed_reading, self_asking, maker_hands, hands_friction and the upgrade trigger at once, and is
the only proposed test of the area's stated expectation.

**Rules for any test here (I):** count opportunities before uses; state the sample needed first, and if the pool cannot
fill it the result is "cannot decide"; hold rows back; name the labeller (one labeller = provisional); compare with a
dumb baseline; no refusal counts without its reason.

## Knowable now (reading only)

1. Why the 282 returned-none declines happened.
2. `act_kind` against the vote on stored rows.
3. J-6343 hand-check (due) and J-6419.
4. Opportunity census for draw, code, lookup, wrist, expression.
5. Commonest-remedy baseline for cold and water from stored calls.
6. Which hands can do something that cannot be undone (sets where a higher bar is worth it).

(Whether the "wish" kind eats "I want to" wills is not knowable by reading: the log lacks the kind. It needs a model run.)

## Needs time, a lab window or Travis

| What | What would settle it |
|---|---|
| Agreement ceiling on "was it meant" | A second labeller on 100 rows |
| Maker design turn (M1) and vote on the 13 maker sentences | Model calls, Du down or lab lane |
| Self-ask with a working "take" | Lab replay of F-7446 |
| Maker trigger strictness | Not observable at this rate; rule it by harm instead (Travis) |
| Boredom lever live, habits, bridge | Weeks of live rows; bridge better tested offline |
| Errand hand | Travis pairs it and asks one errand |
| Bar by harm; "not sure" answer; fire-lighting line; wrist nag; D-1440 (replace or keep) | Travis |

## Gaps an outside expert would name

Sources and marks are in the research file, "Added by the checker". All are questions for design, not builds.
- Write the expected result before a deed and compare after. Nothing here gives him that (I).
- Set the bar by what a wrong act costs against what asking costs, and keep undo cheap (errand hand has none).
- Score readers as error against how often they answer, with "not sure" allowed.
- The investigative loop's idea (choose the act that would settle a doubt) should survive the fold into self_asking.

## Checked

Second pass, same day. No models, tests or writes outside these two files.
- **Verified by me:** decline counts from `data/hands_trace.jsonl` (282 of 466; 77 vote drops; 135 fires; 1,831 rows);
  lookup clauses; `core/deed_vote.py` (looks exempt, no `act_kind`, kinds, both paths); the fire line at
  `core/sensorium.py:3209`; no drawing, code or errand data on disk; no self_ask log; findings F-7596, F-6873, F-6754,
  F-6940, F-7446, F-4625, F-7109, F-7110, F-7485, F-7155, F-7606, F-7616; rulings D-0663, D-1034, D-1179, D-1440, D-1535,
  D-1578, D-1584, D-1591, D-0676, D-1554, D-1562.
- **Changed:** the "idea failed" verdict on world-grading; the wish hypothesis and its "knowable now" item; D-0663
  comparison done; "live text" claim for F-7448; drawing-will rate; added the wish mismatch, per-thought decline count,
  ambiguity replay, unopened books, edge-gate figure.
- **Still unchecked:** rows marked A not listed above (including the gap-check counts); whether my two confidence ranges
  match a stated method (they agree with a standard 95% interval on a re-calculation by hand); the split of the 282
  unreasoned declines; `act_kind` against the vote; J-6343 and J-6419; anything needing models, a lab window, live time or
  Travis.

## Links to other areas

- Needs: felt state and want/can/should (affect and needs; goals and commitment), knowledge with source and sureness
  (knowledge and grounding), lab lane and judge seats (models, prompts and judges), a second labeller (instruments).
- Gives: the meant/not-meant reader (memory, goals, thought stream), decline reasons (world content: what is missing),
  deed outcomes as the one signal that tells him he was wrong (identity, school).
