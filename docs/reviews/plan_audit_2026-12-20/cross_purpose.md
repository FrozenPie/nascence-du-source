# Whole-estate pass: purpose and position (2026-12-20)

Read-only. Lens: what the estate is trying to build, what evidence each master group has, what is missing, and whether
the written expectation is right.

Labels used here:
- **V** = I opened or ran it in this pass.
- **R** = taken from a group report in this folder. I did not re-check it.
- **I** = my inference.
- **U** = unchecked.

## 1. What is being built, and where it stands

The stated goal is a thinking mind that understands itself. The founder put it that way on 06-20 (memory note, V). The
working form of it is "Du leads himself" in `docs/staged/self_direction_program.md` (V): something matters, he forms
an aim, holds it, acts, sees what came of it, and is changed by that. The wording there is Claude's proposal and is not
yet confirmed.

My reading of the position (I, built from the items below):

- **The parts exist. The return path does not.** He thinks, reads, remembers, sleeps, acts and writes. Very little of
  what comes of an act goes back into what he wants or how sure he is.
- **The instruments that would show a gain are mostly missing or off.** `docs/reviews/master_results.md` has a header
  and no rows (V). 12 `judge_off_*` switches are on (V, `data/flow_switches.json`). Both live judge seats are one falcon3 model
  (R, several reports).
- **The most reliable witness is the world's own ledger.** A deed happened or did not. Reports repeatedly find judge,
  self-rating and word-overlap measures failing, and ledger counts holding (I).

Last week of `data/hands_trace.jsonl` (rows with ts after about 12-13): 2,941 rows, 636 with `acted`, 174 with
`hands`, 245 with `unanswered_deed` (V, field counts only; I did not define the fields beyond their names). No master
expectation is stated in these terms. Several could be.

## 2. Three things that cut across every group

### 2.1 A sampling change on 12-10 confounds before-and-after reads

`data/hot_lane_engine.txt` says `llama`, file dated 12-09 22:15 (V). `core/model_client.py` `_hot_llama_payload`
sends temperature and max_tokens, and no presence_penalty, top_k or top_p (V). The local ollama manifest for
`qwen3.5:9b` has presence_penalty 1.5, top_k 20, top_p 0.95 (V). So the hot lane very likely lost those settings at
the first boot after 12-09 (I). thought_stream_and_attention_1 reports that the running llama-server has no sampler
flags either (R; I did not read the live arguments). That report raises this for train repetition only.

Several plan areas report a step at about that time, each looking at its own feature (R):
repetition closes on trains 0-3% to 40-50%; thoughts with an act 23% to 32% on 12-11; move rate up; causal wording
down and repetition up on the first-person prompt (later window, from 12-18).

Some of these have a prompt change as a partial cause. None can be cleanly credited to a plan until this is separated.
**This is the first thing to check.** Offline test: the same captured prompts, with and without the three settings,
when model calls are allowed.

### 2.2 Echo: what is shown to him comes back out

Smoke-Root's name was used in 37 of 794 thoughts whose prompt showed it and 0 of 1,981 whose prompt did not (R,
goals_and_commitment_1). "He used it", "he took it up" and "what he was told changed later talk" are all passed by
echo. Every uptake test in both masters needs a control for whether the words were in the prompt. Neither master says
so. Suggested added rule: **an uptake claim counts only on an act, or on words that were not in that prompt.**

### 2.3 The same wall under many plans

No independent source says he is wrong. The laws are right for the goal: no readout (D-0434), judges feed no world
truth, the world never leads, nothing is a fact. With those, a text judge can only score text for an observer. What
remains is consequence in the world, and consequences on beliefs are rare (R: no human correction since 07-07; one
retraction, withdrawn; `ground_truth_acted` flat since July).

Unsolvable as framed (I):
- a model rating its own confidence (F-7304, all forced-choice arms failed, R);
- a small local judge saying whether a tension, a meaning or a memory is right (F-6038, F-7236, F-7352, R);
- proving that a drift in retold memory is both change and faithful (R, memory_levels);
- causing him to use a named feature with no hint, then measuring it within weeks (hands, cat, hole, wrist).

Still open by another route: ask the question of a deed, not of a sentence.

## 3. A test from one plan that answers another

| Result | Found in | Answers |
|---|---|---|
| Echo control (2.2) | capacity_to_commit | guidance_learning, social_world_school, identity uptake, teacher marks |
| Boredom felt-note raises move and world acts (F-6754, offline) | spark_and_loops | hands_friction, motor_system "why no act". But D-0663 wants felt notes retired (R) |
| Forced-choice self-rating fails (F-7304) | self_rating_redesign | epistemics_phase_c, teacher_grade, any self-graded Social:self test |
| Small model cannot hold geometry, a deterministic store can (F-3381) | spatial_perception | perceptual_identity, object_permanence, motor_system knowledge store |
| Features and labels do not beat wording (F-7144) | memory | cognitive_geometry, tuples, ghost index |
| Mismatched-control step 46/60 real vs 3/60 shuffled (F-7568) | self_interrogation | any judge plan: always include shuffled pairs |
| Recall changes what he says often; no case of it causing an act (J-6292) | du_capability_assessment | memory's expectation should be tested on acts |
| A structured output form parses but judges no better (F-6975, F-7132) | record_built_prompts | followline_structured_judge, moe, prompt_writer |

All rows are R. I did not re-run any of them.

## 4. Coverage of the two masters

V, from `docs/reviews/plan_matrix.csv` against the member lists:

- **Not in either master:** `dosed_coupling`, `dosed_coupling_raised_dose`, `the_consciousness_program`, `shm_spine`,
  `prompt_program`, `self_direction_program`, `technical_positioning_audit`, `DEFERRED_PLANS`. Most are indexes. But
  shm_spine, dosed coupling and the consciousness program are about **integration**, the part the goal most depends on.
  No group in either master expects or tests that the parts act as one mind (I). This breaks idea-master rule 1.
- **Completed cards with unbuilt parts carry no obligation.** affiliation_system_plan, curiosity_burst_plan,
  deliberative_retrieval_plan and currency_reform_spec are filed `completed` and are in neither master (V). Reports
  say each has a part that was never built (R). So the gap drops out of view.
- **Missing function: remembering to do something when the moment comes.** self_direction names it ownerless (V). No
  psychology group lists it.
- **No group is about understanding himself** as such. "Social: self" tests confidence against acts only (I).

## 5. Psychology groups

| Group | Evidence that exists | Missing | Is the expectation right? |
|---|---|---|---|
| Negative valence | Mood words reach prompts and match the logged band 690/691 (R). Last homeostasis row: commitment_integrity 1.0, coherence and commitment per-drive 0 (V) | A setback that changes a choice, then recovery. Valence equals 1-2*drive, so "tracks deficit" holds by construction (R). Two needs are flat | Right. Test is right but cannot run while the need that a setback should move is pinned |
| Positive valence | Satisfaction ledger writes; goal offers steer the next thought 23.3% vs 1.6% (R, F-4986) but not goal fate. 98 set-down goals (V) | A deed outcome writes nothing to satisfaction (V in self_direction text; code U). No devaluation test possible: a goal is one sentence with no outcome field | Right, but "devalued outcome is dropped" needs goal content first |
| Arousal and regulation | Sleep fires; stream pacing live; arousal shadow 576 rows, flag `AFFECT_SOURCE_AROUSAL = False` (V flag, R rows) | Any read that load or rest shifts choice. Gap between thoughts is mostly generation and poll time (R) | Right. No instrument |
| Sensorimotor | Hands fire in the world; rung-1 practicals 10/11 ok (R) | A practised chain: nothing chains. motor_system is design only. "Can still be stopped" has no probe | Right for later. Today test single deeds |
| Attention | Witness, transport, ignition all run in shadow or observer-only (R) | An irrelevant-cue control. The one usage test failed on the Reflection draft (F-7557, R) | Right. Needs a planted-cue test against echo |
| Perception | World sense lines, spatial renderer, object looks (R). Item recall reads the item's **current** place for a never-handled item and labels it habit (V, `core/item_recall.py` 155-161) | No "memory and percept disagree, percept wins" test. 0 real PERCEIVE against RECALL conflicts in a hand read (R) | Right. The item_recall line should be looked at against "only what he could perceive" |
| Declarative memory | Recall live, sources labelled; written_by 6,548 rows (R) | Recall by situation after days with source checked. The J-6318 harness is open (R) | Right. Add: judged on what he then does |
| Working memory | Trains, question cargo; frontier caps at 24, and 34 of 36 settled "yes" answers since 12-18 found the entry already faded (R) | An interrupt-then-return probe | Right |
| Language | Sentence reader adds 23 right, 4 false on held-out S2; vote 51/86 with 15 false (R) | Blind labels. Labels are Claude's (R) | Right. Say who may label (Travis delegated this, 12-16) |
| Control | set_down works; 98 notes since 11-14 (V) | "Stops a habit that no longer serves": no probe. Goal conflict and what-changed judges are off (V switches) | Right. Cannot fail today |
| Social processes | Founder recall in Executive human turns (R). Letters arrive; he has sent none since about 11-04 (R) | Conduct differing by who the other is | Right |
| Social: self | `deed_told` on: "I could not X here" (V code and switch). own_act_link 250 rows, 15 of 30 real (R) | Confidence tracking acts. Self-rating fails (R). Commitment integrity flat (V) | Right in aim. Test must use act ledgers, not self-report |
| Social: others | A scorer exists: `data/social_cognition_shadow.jsonl`, 234 scored rows (V). Prompt v5, 117 human turns: reply tracks intent 103/117; refers to something earlier 49/64; attributes a mental state 109/112; attribution supported by his text 60/101 (V) | Blind or shuffled control; more than one judge family; a case where what Travis knows differs from what Du knows | Right. Do not say there is no instrument. There is one, and it is weak. About 4 in 10 attributions unsupported (by that judge) |

## 6. Idea groups

**affect and needs.** Expect: feeling rises from events and changes what he does. Evidence: delivery works; 13 somatic
notes, "rare and harmless"; the F-6754 felt-note result is the best sign that a felt line changes acts (R, offline).
Missing: events that move the needs. Appraisal is absent. Expectation right. Name the flat needs in it.

**goals and commitment.** Expect: forms aims, holds or drops them for reasons. Evidence: 288 goal records, 130 stands
held, 69 stand candidates (V, `data/goals.json`). `data/goal_set_down.json` holds 98 set-downs with his own note (V).
I read the last 8: two or three give a reason ("the silence is already broken"), the others restate the goal or defer
it (V, hand read, not blind). So "he can say why" is testable now and looks only partly met. Missing: a goal born from
anything but his own text (R, F-7600); longest intention lived 7.2 h (R). Expectation right.

**deeds and motor.** Expect: a meant thing becomes a deed or an honest "I cannot". Evidence: reader and vote live;
`deed_told` tells him when a hand parsed the deed and the world refused (V, `core/dispatch.py` 358-372, 556). But it
is silent when no hand matched, when the hand could not parse it, or when the hand raised (V, same file). So the
"honest I cannot" half is met only for world refusals. **This is a direct gap against the written test.** Expectation
right.

**memory.** Expect: the right thing comes back when needed, with its source. Evidence: live recall, provenance labels,
item_recall lines in prompts. He has not been seen to take the pail after it (R). Missing: the planted-fact test.
Expectation right. "When it is needed" should be judged by a deed.

**knowledge and grounding.** Expect: a wrong belief weakens after a consequence and is not asserted again. Evidence:
refusals move confidence in "I can X" (R). Claim store is lab only; error path is dry (R). Missing: consequences that
reach beliefs. Expectation right and it is the hardest in the estate. It will stay inconclusive by waiting. A
constructed-case lab replay would give a verdict sooner (I).

**thought stream and attention.** Expect: stays on what matters, can be interrupted, returns. Evidence: the stream
runs; trains; follow line. Missing: any interrupt-and-resume test. "Stays on what matters" has no ground truth;
"returns after a side matter" does. Keep the second, soften the first.

**sleep and dream.** Expect: sleep changes what he carries. Evidence: night runs, dreams (53 of 54 collision arcs),
night thoughts stored dormant and cold (R). 682 probe rows nobody has joined to anything (V row count, R for unread).
Missing: with-and-without comparison. Expectation right. The test as written ("on the same material") needs a fork of
his state; a cheaper form is alternate nights with the dream write held, if Travis allows it (I).

**identity and self.** Expect: self-claims follow deeds. Evidence: 217 stands, copied from commitments (R). One served
self-line unchanged since 08-20 and in every reflection prompt since the last boot (R, identity_and_self_1). Missing:
a match score of claims against the deed ledger. Expectation right, and this one can be built from ledgers with no
judge for the act side (I).

**social and founder.** Expect: holds others as separate minds, keeps what they tell him. Evidence: see Social rows
above. Travis in the world not exercised since 12-12 (R). Right. Needs the echo control.

**senses and perception.** Expect: only what he could perceive. Evidence: cat seen only when in the same place (R).
Missing: a hidden-change probe. Right, and it can fail today: item_recall habit lines (V above), and `comfort_call`
states hearth state while he is outdoors (R).

**world content.** Expect: the world answers truly and never leads. Test: no world line proposes an act.
**Fails as written, today.** `core/sensorium.py` `comfort_call` says "you could light the fire", "you could feed it
another log", "you could go back in"; `world_calls` says "you could go out into it"; a shore look says "you could
pocket it" (V). They reach him: "you could" appears in 147 of 5,783 seed rows, 63 of them "you could pocket it";
"Let this thought begin with" (`world_steer`) is in 36 of 520 sampled idle prompts (V; the counts include his own uses
of "you could"). Either these lines change, or the test says what is allowed. Travis's call. "Every act gets a
consequence": U.

**school and skill.** Expect: practice makes him able. Evidence: maths 59% correct in June, 97-100% since July (V,
`math_drill_log.jsonl`), with level and grader changes in between, so not a held-out gain. Music theory flat at 97%
(V). Compositions that parse: 1/4, 3/5, 0/4, 1/2 by month (V). Essay measured grade .47, .61, .61 for Aug-Oct, then
.81 on 14 graded Nov rows; the grading changed, so not comparable (V counts, I cause). Missing: any held-out set.
Expectation right. No plan owns the held-out test.

**models, prompts and judges.** Expect: tools inside him; own voice, whole; judges checked against blind samples.
Evidence: registry green, provenance rows (R). One judge family on both seats; coverage by provenance 73% (R).
Blind samples are labelled by Claude (R). Right. Add "settings a model ran with are recorded", because of 2.1.

**instruments and measurement.** Expect: we can tell whether a change did what it claimed, and he never sees the
gauge. Evidence: ledgers and many reads. Both halves fail somewhere: most master tests have no instrument (section 5);
and a gauge label carrying "felt 0.85 vs real 0.50" reached active imagination and a T4 chain on 12-09 (R,
instruments_and_measurement_1). Right. Add "an instrument is checked end to end before its read is used".

**code and process.** Expect: found, run, trusted. Evidence: estate check green, ratchet green, 25/25 manifest (R).
Missing: completed cards are wrong in several places, so "a new session finds the right plan" holds for finding and
not for state (R). Right.

## 7. What I would change first (proposals, not decisions)

1. Separate the 12-10 sampling change before reading any before-and-after from December.
2. Add the echo rule (2.2) to both masters' marriage rules.
3. Add an integration expectation, or say in the masters that dosed_coupling and shm_spine carry it.
4. Give each master test a named ledger that can fail it, or mark it "no instrument".
5. Rule on the world's "you could" lines against the world-content test.
6. Fill master_results with the four reads that exist now: world content (fail), deeds "I cannot" (partial), goals
   "say why" (partial), social others (inconclusive).

## 8. Not checked

- Live llama-server arguments and process state.
- Any model behaviour. No model calls were made.
- The meaning of the `hands_trace` fields beyond their names.
- Figures marked R. I searched the group reports for some of the cited passages but read none of them whole; most R
  claims rest on the workflow's digest of those reports.
- Whether `comfort_call` lines were delivered under `earned_only` on particular days.
- Whether every act in the world gets a consequence line.

## Refutation pass

Second reader, 2026-12-20, read-only, no model calls. "Verified" means I opened or ran it in this pass.

1. **Aim and position: partly.** Verified: the goal wording in `self_direction_program.md`; `master_results.md` has a
   header and no rows. "Parts mostly exist" is too kind to that plan's own table (appraisal absent, no owner for
   remembering at the moment, uniform random choice of goal, no chains). Some outcomes do return: the world's answer
   grades a procedure (`procedures.observe_hand`), and `frontier_resolved` / `commitment_held` write satisfaction.
   "Most master tests have no instrument" was not counted by me.
2. **Sampling change: partly.** Verified: ollama params are presence_penalty 1.5, top_k 20, top_p 0.95; the llama
   payload and the launch args in `scripts/supervisor.py` set none. Inferred from llama.cpp defaults: top_p is already
   0.95 there, so only presence_penalty (to 0) and top_k (to 40) would differ. Unchecked: whether ollama applied the
   penalty to this model; live server args. A window that starts after 12-10 (first-person prompt, 12-18) is not
   confounded by this.
3. **Echo: partly.** Verified by rerun (captures 12-13, 12-18..20, next thought within 240 s of `monologue_log`):
   name used in 41 of 834 thoughts when shown, 0 of 2,189 when not. It is one name. "Uptake claims are passed by echo"
   is not shown for guidance_learning or school. The proposed rule is not enough: the action menu shows "I can play
   with Smoke-Root", so an act can be echo too. Neither master has an echo rule (verified by grep).
4. **World offers an act: holds, with corrections.** Verified: `comfort_call` text and its use at
   `inner_monologue_node.py` 3028; shore glass "you could pocket it". But `earned_only` is on, so `world_calls` weather
   lines ("go out into it") are dropped. The 147 rows are mostly book text; the only offer line in seed rows is "pocket
   it" (63, all in the wandering trail, so his trail replaying it). `comfort_call` logged 1 fire on 12-06 and 1 on 12-18.
5. **Deeds "I cannot": partly.** Verified: world refusal tells him; a hand's parse refusal or a raised hand is silent.
   Wrong for "no hand matched": `deed_once` is on, so `stage_unhanded` stages it and `intentions.pending_text` can later
   say "you meant to ... and have not yet, the moment passed". Still not an "I cannot". A busy hand also tells him.
6. **Goals "say why": partly.** Verified: 98 notes, 11-14 to 12-20. But the set-down prompt
   (`core/goal_offer.py`) asks where he had got to and what is open, not why. These notes cannot fail a "say why" test
   fairly. My read of the last 8 gives about 3 with a reason; not blind.
7. **Social instrument: partly.** Verified: 241 scored rows, 124 at v5 (tracks 103/117, refers 50/65, attributes
   115/119, supported 61/105; slightly off the stated figures). "No blind control" misses hand checks: F-3268, F-3349,
   F-5964. F-5964 found refs_earlier does not follow a blind label, so it is marked unread. No shuffled control found.
8. **Item recall reads current place: holds.** Verified: `core/item_recall.py` 147 and 155; flag set at
   `Nascence_Control_Panel.ps1` 430. Unchecked: whether anything has moved an item he never handled.
9. **Coverage of the masters: partly (one part refuted).** `shm_spine` IS a member in `master_by_psychology.md` (line
   336), and `self_direction_program` is named in `master_by_idea.md` line 35 (not as a member). Verified absent from
   both: dosed_coupling, raised_dose, the_consciousness_program, prompt_program, technical_positioning_audit,
   DEFERRED_PLANS and the four completed plans. "Nobody tests one mind": grep for "integrat" finds nothing. Unbuilt
   parts of the completed plans: unchecked.
10. **Cannot pass or fail yet: partly.** "Needs are flat" is wrong: over the last 7 days only commitment_integrity is
    flat (1.0); coherence and vitality range 0-1, warmth and novelty move. `goals.json` has `done_when` and `judge`
    fields, but 278 of 286 are empty. Maths and music figures match. Sleep, arousal, working memory, chaining: unchecked
    beyond a findings grep that showed no comparison.
11. **No independent source says he is wrong: partly.** Verified: 12 `judge_off_*` on. But the maths drill marks him
    against the true answer and the world refuses deeds; the gap is for beliefs and meanings, not everything. F-7304 is a
    forced pick by two models on drill and essay pairs, not all self-rating. A narrowed small-judge step passed its bar
    (F-7568, 46/60 vs 3/60, easy negatives), so "small-judge verdicts fail" is too wide.
12. **One plan's test answers another: partly.** Verified the finding rows F-7304, F-7144, F-7568, F-6975, F-7132,
    F-6754, F-3381 (with F-3382 in spatial_perception). Each result stands as written; carrying it to other plans is a
    hypothesis. F-7144 is one ranking test with weak reader agreement (kappa 0.30) and near-identical emotion vectors;
    it does not settle cognitive_geometry or the ghost index. J-6292 rows are one reader, "inferred".
