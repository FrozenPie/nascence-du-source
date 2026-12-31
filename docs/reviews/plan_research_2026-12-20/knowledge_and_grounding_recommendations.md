# Knowledge and grounding: recommendations (2026-12-20)

Research and recommendations only. Nothing was built, run or changed. Read with
`knowledge_and_grounding_research.md` (same folder, cited here as R P1 to R P7) and
`../plan_audit_2026-12-20/knowledge_and_grounding_1.md` and `_2.md` (cited as A1, A2).

**Labels.** V = I opened the file or data today. A = verified by the audit, not re-checked by me.
I = inferred. U = unknown.

**Plans:** emissary_lane2, error_pathway (and charter), executive_world_grounding, web_hand,
knowledge, object_epistemic_loop, object_permanence, own_act_grounding, thought_grounding,
epistemic_state_spec, contradiction_rearchitecture_plan.

## 1. The short picture

The area's test (master_by_idea): "A wrong belief weakens after a consequence and is not asserted
again." It cannot be shown today (I). It needs five links, and no single plan owns the chain:

| Link | State | Who holds pieces of it |
|---|---|---|
| 1. A claim is made and noticed | thin: few thoughts state a testable claim (A) | own_act, object loop, knowledge |
| 2. Something tests it | almost never: nothing records whether the act could have said no | own_act, object loop, web_hand |
| 3. It can come out "no" | no live case: "did not hold" is never written (V, code); 0 procedure failures (V) | error_pathway, procedures |
| 4. The standing changes | lab only (knowledge); four word sets | knowledge, epistemic_state |
| 5. The change reaches his next thought, and he asserts it less | never tested | knowledge K5 (D-1476) |

**No idea in this area has been shown to fail.** What failed are matchers, gates that count the wrong
thing, triggers that never match, and waiting for events that do not come.

One new reading (V, today): `data/procedures.json` holds 32 procedures with 91 successes, **0
failures**, 0 docks, and 58 refusals tagged not-skill (36 `unknown`, 11 `already`, 11 `precond`). So no
failure has lowered a procedure either (7 carry a disuse "rusted" stamp). I read the 36 `unknown`
answers: barrel dry 18, bed waterlogged 10, lamp dry 3, nothing to saw or split 3, note asking for a
thing the carrier does not bring 2. None is a skill failure; the 2 note ones may be a wrong belief.

**A natural test of the area already exists (V).** After a "barrel is dry" answer, the next `water`
attempt was refused again 17 times, 11 of them within an hour. For `dig` on a waterlogged bed: 9,
7 within an hour (11-26 to 12-20). This is "stops a habitual act when it no longer serves" failing on
live data (I: who chose each retry, and whether he could know it had not rained, are U).

## 2. Recommended shape

Do not merge the plan documents wholesale. Give them one shared thing.

**Shared plan: "one claim, one history". Home: `docs/staged/knowledge.md`.** It would be for:
- one record per claim, with separate fields for **source**, **test events** (each: what was done,
  could it have said no, result, when) and **conviction**;
- one set of standing words, rendered from those fields (audit report cluster: "knowledge owns one set");
- the rule that a test counts only if it could have failed;
- the one area test in section 1, and the census in 4.1.

| Plan | Recommendation | Its part under the shared record |
|---|---|---|
| knowledge | **Keep**, make it the home | record, standing words, rules |
| own_act_grounding | **Reshape**, same record | the supplier of test events from deeds, people, lookups; "standing" becomes a test-history field. Its ask-back section can move to `self_asking` (audit cross-overlap) |
| object_epistemic_loop | **Keep**, supplier | one claim source (object claims) |
| error_pathway | **Keep** | supplier of "did not hold" events (human correction, fabrication check, constraint failure, retraction) |
| epistemic_state_spec | **Combine** into knowledge | the grade becomes a reading per claim from its own links, not from what recall returned. The live ledger stays (recall_wager and reply_discharge read it) |
| error_pathway_charter | keep as record | the law that errors go to doing, not being |
| emissary_lane2 | **Keep, reshape** | per-property earned knowledge is a claim record; object graph is its index |
| object_permanence + executive_world_grounding | **Combine the question** (two docs may stay) | "what I believe is so against what I see now" |
| web_hand, thought_grounding | **Keep** | ways he can find out; they emit test events, they are not knowledge stores |
| contradiction_rearchitecture_plan | keep as record | move its open question (a real, frequent, non-self-judged error signal) to the shared plan; T4 itself belongs to identity |

Retire: **no idea.** The deliberation grounder is stopped by ruling D-1217 (Travis, 12-10). The
recorded basis is not a principle: its output was used by nobody, the looping effect was not shown
(F-6861, F-6862) and its grade was blind. It has a revisit condition. Whether grounding makes his
claims truer was never tested, so this is "parked", not "idea failed". (Keeping judges' world truth
out of his chain is a separate standing rule.)

Two other retirements touch the area: D-1393 (ruled by Claude) retired epistemic Stage B, which never
injected, so "hedge an overclaim" was never tested; D-1466 paused the live second take, not an idea.

The audit's `retire_and_merge.md` proposes differently in two places: fold `web_hand` into a motor
plan, and fold `provenance_labels`, `epistemics_phase_c` and `memory_correctness_check` into
`knowledge`. D-1503 already makes `knowledge` the successor for parts of `memory_knowledge`. Decide
these together with this table.

## 3. Idea by idea

Verdicts: SOUND, SOUND/TEST WRONG, UNPROVEN, FAILED. "Change my mind" says what would make it FAILED.

### I1. A claim of his is grounded by what he does or what happens to him (own_act, D-1216)
- **Verdict: SOUND / TEST WRONG.**
- Tests: 16/30 then 15/30 against 24 (F-7046, A). "I met it later" 15/20, "I asked" 0/10 (A).
  Standing is set by which hand acted, not by whether anything was tested (V, `_standing`).
- Would a pass mean anything? Only that two sentences are about the same thing. Not that the claim was tested.
- Better test: (a) label each link twice: same thing? could the answer have gone against the claim?
  (b) run the same matcher on shuffled claim-answer pairs; (c) two blind labellings for agreement.
  Report the two link kinds separately.
- Better design: the claim's id and what he expects travel with the deed (R P1). No matching afterwards.
- Change my mind: on acts bound at source, he still does not revise or act differently after a "no".

### I2. His unchecked claim returns beside the thing when he meets it (D-1219, not built)
- **Verdict: UNPROVEN.** Depends on I1 precision; a wrong match puts an unrelated line in front of him.
- Test first, without building: in a lab window, same prompt with the old claim present, absent, and
  replaced by an unrelated claim of his. The third arm catches "any extra line changes him".

### I3. Ask-back: "how do I know this?" (D-1215)
- **Verdict: UNPROVEN.**
- Tests: old wording failed all limits (F-6755); new wording passed replay but says nothing 85 of 100 (F-6840).
- Replay tests wording and safety only. It cannot show he then looks or acts. A short live trial with
  the D-1215 lines written first is the test. His answer is a self-report, not a check.
- Change my mind: questions are asked and no look or deed follows more often than after matched thoughts.

### I4. Claims as records with source, evidence links, confidence and conviction, moved by events (knowledge)
- **Verdict: SOUND** as a design; its effect is UNPROVEN.
- Tests: K1 mirrors 14,339 claims; 26% have no evidence; most ties are copies or lineage (A). K3 first
  read 31/47 without copies (F-7579), re-read after fixes 47 of 59, 79.7% (F-7592, V). K2 puts 62% on
  the lowest rung (A). All labels are Claude's, and Claude wrote the fixes.
- What the tests mean: the links and starting levels can be built. They do not test "how sure" (no
  outcomes) or correction. "No rung over 80%" shows spread, not rightness.
- Better tests: count **independent** support per claim (copies, lineage, recall count count as zero);
  second blind labelling of the K3 pack; replay made evidence for and against through the rules and check
  the level moves the right way, including circular support not raising it. Calibration waits for outcomes.
- Change my mind: independent evidence stays near zero after sources in own_act and object loop feed it,
  so levels only restate the source class.

### I5. A standing label beside a recalled memory changes what he says (D-1476, K5)
- **Verdict: UNPROVEN and the largest untested assumption.** The whole chain ends here.
- Research: corrections often leave the first claim influential (R P3). Certainty and source wording in a
  prompt does change model answers, unpredictably (R P3). Nothing was found on labels on recalled
  memories (U). So the test needs two or three wordings, not one.
- Test **before K4/K5 effort grows**, in a lab window: same real prompts, label absent / true / swapped;
  plus an arm with the memory removed. Count whether the next text asserts the claim (blind labelled),
  and check the label words do not become a stock phrase.
- Change my mind (to FAILED for "label only"): a clearly "I doubt this" label leaves assertion no
  different from no label, over enough paired samples (about 100 pairs or more, I). The fall-back is not
  to drop knowledge but to reword in his own voice ("I thought A; I went and saw B") or revisit ranking.

### I6. Grade each utterance by the evidence behind it (epistemic_state)
- The psychology file's test is "recall by situation, with source, after days"; no plan here measures it.
- **Verdict: SOUND / TEST WRONG.** SUSPECT 3,537 of 3,926, GUESS 0, NO BASIS 0 (A): the measure is
  constant because memory is nearly always retrieved.
- Its section 9 validation cannot run. J-6018 is orphaned (A: D-1393 retired Stage B).
- Better: grade the claim from its own links (I4). Change my mind: per-claim grades are also constant.

### I7. An error is corrected, not integrated: detect, record, retract, keep out of identity (error_pathway, charter)
- **Verdict: SOUND, never properly exercised.** 1 retraction ever, withdrawn; last human correction
  07-07; 0 of 261 real inputs matched the detector (A). "External correction rarely comes in a form the
  detector reads" (A) means both supply and detector are untested against each other.
- Known fault to remember (A): withdrawing a retraction leaves the memory still marked RETRACTED.
- J-2581 (needs 5 retracted rows) and J-5692 (reply discharge, no negative outcome in 15 rows) cannot
  settle anything by waiting (A/I).
- Test: constructed cases in a lab copy. Written and spoken corrections in several natural forms
  (detector recall), then: does the retracted claim stop being asserted, including its gists and wisdoms?
- Change my mind: with a correctly retracted item and its derivatives, he keeps asserting it at the same rate.

### I8. A failed act lowers confidence in the claim, and the source a little (D-1480; procedures D-0804)
- **Verdict: UNPROVEN.** No live case (V: 0 failures).
- Done (section 1): the 36 `unknown` refusals are world states or wants, so the classifier is not
  hiding skill failures. The open question is different: does a world "no" change what he tries next?
  The barrel and waterlogged-bed repeats say not soon. Read those runs first.
- Places where reality does say no today: maths drill, composition, deed outcomes, teacher marks
  (audit report, walls). Prove the chain there first, then carry it to beliefs (I).

### I9. What he sees now overrides what he recalls (executive_world_grounding, D-0068)
- **Verdict: SOUND / TEST WRONG.**
- J-4243 had 4 usable conflicts from one repeated prompt: 2 perceive, 1 recall, 1 mixed. The 4 rows
  since hold 0 conflicts (A). J-4307 gates on total rows, so it will open and find nothing (I).
- Better: lab replay of made conflicts, counterbalanced (swap the values, swap the order), with and
  without the rule sentence. This gives an answer in one window.
- Change my mind: recall still wins often with the rule present. Then the instruction failed, not the
  separation; try removing or ageing the stale recall line.

### I10. He forms claims about things, sees them again, and can test them physically (object loop)
- **Verdict: UNPROVEN.** 2 of 11 real (F-7082); widened places 6 of 36 (F-7291); 0 candidates in 974
  thoughts naming a looked-at thing since 12-18 (A). Read-back never reached him.
- The live reads (J-4451/2 need 20 new inferences) measure how often he theorises, not whether read-back
  or testing helps (I). The Phase 4 evaluator is **not built** (A), though the text reads otherwise.
- Better: take the real inferences, and in a lab window show each back on re-look (present / absent);
  does he test, revise, or just repeat it? D-1558 (keep log-only, read the shadow rows) stands.
- Change my mind: with real claims shown back, he never tries another sense and never revises.

### I11. He holds a belief about where an unseen thing is, which can be stale (object_permanence Phase 1-2)
- **Verdict: SOUND / TEST WRONG.** Ledger has clock rows only (A).
- The "80% of 26 items" line measures how often he looks, and some look paths never write (A:
  world-substrate "kept here on the shelf" path; `study_life.look` needs the item named).
- Better measures: (a) write completeness: share of his actual looks and handlings that left a row;
  (b) behaviour at a violation: he believed X, finds otherwise; does he notice, search, revise? Run (b)
  as a made case in a lab. J-4398 will fail on (a)/coverage for wiring reasons; do not read that as the idea.
- Change my mind: with a stale belief shown and contradicted, nothing he does differs from no belief.

### I12. Absent things pull at him; wants that fatigue and stick (object_permanence L2-L4)
- **Verdict: UNPROVEN**, undesigned and untested. It is affect and goals work (D-0853 folds it there).
  Judge it in those areas. It needs I11 data first.

### I13. An object graph of what he knows, partial by design, earned per property (emissary_lane2)
- **Verdict: SOUND.** Built, shadow only; lab L1, L2, L4 pass (A).
- The wording test for metaphor failed (F-7582, V: 3 of 24 blocked cues were metaphor, and it blocked
  21 of 51 literal ones). That kills "judge by cue wording", not the need: is this mention the object?
- Better: blind-labelled set of literal / figurative / other-thing mentions (the J-5566 sheet exists),
  and score one of his own models with an abstain answer, as an observer.
- Change my mind: two blind labellings cannot agree on which mentions are the object. Then the target is
  not defined well enough for any reader.
- Note: the doc calls the D-0153 leak gate live. It sits inside the grounder, which is off (A).

### I14. He predicts from his own narrow memory and works out why when wrong (World Ledger standing loop)
- **Verdict: UNPROVEN.** K3 (holdout no better than shuffled) tested forecasting of **mention rates**
  across a span with a 30-day outage (V, `docs/lab/lane2_lab_report.md`). It did not test expecting an
  event and meeting it. D-0080 keeps the loop parked; that is fine, but do not cite K3 as the idea failing.
- Better: pre-registered expectations about next encounters (where, what state), on one unbroken instrument
  span, against shuffled and "same as last time" baselines. Read-only, offline, needs a scratch copy
  because the lab script writes its report.
- Change my mind: on clean months, nothing beats "same as last time" or shuffled.

### I15. Links between what he senses and how he feels (lane2 L5, affect courier)
- **Verdict: UNPROVEN.** `fire_crackle x valence` was marked SUSPECT by the same report's time-control
  pass, but the D-0080 text still lists it as replicated (A, V). Hand to affect: re-test with time and
  instrument changes controlled.

### I16. He can look things up, and the source answers (web_hand)
- **Verdict: UNPROVEN.** 3 lookups ever; the encyclopedia reaches him 40+ times, unused (F-7616, V).
  The hand works; nobody has tested whether he uses it when he has a real factual gap.
- J-6243 (30 Du-up days) measures an unoffered tool. It can answer "does he find it unprompted", not
  "does looking up help". Read it with a denominator: factual questions he asked while it was in view.
- The repeat-question rate fell from 15% to 0.8% for other reasons (A). Do not credit or blame the hand.
- Change my mind: offered at his own factual gap in lab prompts, he does not choose it, or gets a page
  and his next text ignores it.

### I17. A book that bears on his question (thought_grounding route 1)
- **Verdict: SOUND.** Working: 88% of asks return books; page-to-choice match is far above chance (A2).
- The 0/25 against 20/25 lab was one-sided (the old reader could not fire on a bare question).
  Untested: does a read book change what he says about the question? Trace some by hand (read-only).

### I18. His own past as evidence for a question (route 2)
- **Verdict: SOUND / TEST WRONG.** 0.435 against 0.194 long trains, but against trains that did any act,
  0.435 against 0.274, p 0.064 (A2). Long is not true. The judge is off (D-1434), so "found" is automatic.
- The instrument has been broken since about 11-24: `_sign_p` overflows and returns "insufficient_data"
  (A2). J-2615 run as written gives a wrong answer. Fixing it is a later build.
- Better: random holdout of asks (answered or not by coin), analysed as asked; outcome is what he later
  claims or does. Needs a founder call.
- Change my mind: with a holdout, answered and unanswered asks do not differ in anything he says or does.

### I19. A friend who would disagree (route 3)
- **Verdict: UNPROVEN.** Offered in 111 of 367 sampled prompts, trigger matched 0 of 22,406 thoughts (A2).
  The phrase trigger failed. D-0535's defeater will trip about 01-05; that will say nothing about
  whether disagreement helps. Test: replace the trigger with his own explicit choice, or replay made
  cases where a friend's reply disputes a claim and see whether he holds, weakens or checks.

### I20. A real error signal that is not a model judging itself (contradiction rearchitecture)
- **Verdict: UNPROVEN.** The old thesis was retired by its own doc. L0 agreed with the legacy critic on
  22 of 23 human turns since 07-01 (A): too few to promote or kill. L1 feeds prediction error into the
  tension ledger, close to the charter's "errors must not become tensions" line (I): check that with the
  identity area. Research supports outside feedback over self-correction (R P4).

### Record only
Method books (route 4: on the shelf, some opened); pass 3 and the grounder (stopped by ruling).

## 4. Order of work for a future session

### 4.1 Knowable now (read-only, no model calls)
1. **Opportunity census, shared by the whole area.** From stored thoughts, frontier, percept ledger,
   deed records, hands trace, object inferences: how many thoughts state a testable claim (hand-labelled
   sample), how many later meet a relevant percept or deed, how many of those could have said no, how
   many did, how many reached a prompt. This tells "mechanism fails" from "nothing happens to it".
2. Read the repeat-after-refusal runs (dry barrel, waterlogged bed): who chose the retry, was the refusal
   in his prompt, had the world changed (I8). Cheapest live read of the area test.
3. Independent-support count per claim, from the K1 lab output (I4).
4. Second blind labelling of one set (own_act 30 rows or K3 pack) for an agreement figure; a shuffled
   control on own_act links (I1). A second Claude pass is not a second person; say so.
5. Re-assertion count for the few retracted or contradicted items (I7).
6. Trace about 20 book choices and lookups to later claims (I16, I17).

### 4.2 Needs a lab window (model calls, Du down or a free seat)
7. **Label effect: absent / true / swapped (I5).** Highest value of the lab items.
8. Made perceive-against-recall conflicts (I9) and made stale-object violations (I11). One harness.
9. Correction forms, then re-assertion after retraction (I7).
10. Small-model reader for "same object?" and "for / against / neither", per class, against two labellings
    (I1, I13).
11. Read-back of real object claims (I10); claim-return arms (I2).

### 4.3 Needs time
- web_hand J-6243 (30 Du-up days); object shadow rows (J-6239); confidence calibration (needs outcomes);
  any claim that he "stops asserting" in live life.

### 4.4 Needs the founder
- Whether a claim id and an expectation may be attached to a deed (is writing down what he expects a
  readout or a lead? My view: not if he never sees it; I).
- Whether a test may be offered at the moment of his own surprise or gap (world answers, never leads).
- Random holdout of recall asks.
- Adopting the shared claim record before knowledge K4 goes to the live write door.

## 5. Jobs and gates that will mislead if run as written
No ledger was changed. A later session should decide each. All jobs listed were still `open` on 12-20 (V).

| Item | Problem |
|---|---|
| J-2615 | overflow gives "insufficient_data"; also 2 rows short of its gate on 12-20 |
| J-4307 | row-count gate; will find no new conflicts |
| J-4398 | coverage metric fails on look frequency and unwritten paths |
| J-2581 | needs 5 retracted rows; 1 ever |
| J-6018 | orphaned by D-1393 |
| J-5558 | obsolete: its aim (stop the grounder) is done, and its gate rows can no longer be written |
| J-4451, J-4452 | 20 new inferences unlikely to arrive |
| D-0535 defeater | will trip on the trigger, not the idea |

Stale plan text to fix when docs are next edited (A): emissary (leak gate "LIVE", J-5566 "next"),
own_act (says `own_act_link` off; it is on), thought_grounding ("nothing open"), object loop (Phase 4
reads as built), object_permanence coverage wording.

## 6. Limits of this note
- The research pass ran out of search budget; parts of R are from training memory and marked [t] there.
  No new web searches were possible in the second pass either; known pages were opened directly.
- I did not re-run any lab, test or replay. Figures marked A are the audit's.
- Sample sizes suggested for lab tests are rough (I); set the pass line before each run.
- All quality labels in this area so far are Claude's. None are the founder's.

## 7. What an outside expert would say is still missing
- **A base rate and a control for every "did it change him" read.** Repeats and topic drift fall on their
  own (the repeat-question rate did). Compare with matched cases where nothing was corrected.
- **Trust in the teller.** D-1480 docks the source, but no plan says how trust starts, recovers, or is
  measured (I).
- **Saying "I do not know".** The area measures wrong assertion, not whether he holds back. A change that
  makes him assert nothing would pass "not asserted again" (I). Count both.
- **When the world changes back.** The barrel refills after rain. A lowered belief must be able to rise
  again, or one dry day teaches the wrong thing.

## Checked (second pass, 2026-12-20, sceptic)

**Verified (V):** procedures counts and the 36 `unknown` answers; water and dig repeats (from stored
evidence rows, which may be capped); `_standing` and the missing "did not hold"
(`after_thought_own_act_link.py`: "checked by me once" means his own asked-for percept or deed matched by
similarity); `own_act_link` on; `deliberation.ENABLED = False`; `_sign_p` still divides by `2 ** n` with a
float; D-0080, D-0535, D-1217, D-1476, D-1480, D-1527, D-1558; F-7046, F-7582, F-7592, F-7616; the K3
and fire_crackle SUSPECT lines in the lab report; the listed job states.

**Changed:** D-1217 basis; the 36 refusals (was unchecked); added the barrel and bed repeats, the other
retirements and merge proposals, the psychology test, section 7.

**Challenged and kept:** no idea here has an "idea failed" verdict, and no retire is proposed. The K3 kill
(D-0080) is a ruled kill of that forecasting scope; I14 says why it should not be read as more.

**Still unchecked:** audit counts marked A that are not listed above (lookups, retraction, object
inferences, ledger rows, R2 figures, repeat rate); whether any F- figure reproduces; who chose each
retry; anything needing a model call or time (items 7 to 11, J-6243, shadow rows).
