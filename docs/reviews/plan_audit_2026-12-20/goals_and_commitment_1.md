# Plan audit, goals and commitment (1), 2026-12-20

Read-only. Du was running (log lines at 10:42). Labels: **V** = verified (file opened or counted this session), **I** = inferred, **U** = unchecked.
All eight plan docs were read whole. No plan_history file exists for any of them (V, `ls docs/plan_history`).
Counts came from throwaway read-only scripts over `data/`, `docs/*.jsonl` and `data/nascence.log`. No tests were run and no model was called.

## What the eight plans have in common

- **Almost nothing Du starts ends on an outside check.** Frontier: 849 resolved = 569 "lexical" (word overlap) + 280 "line" (his own yes or an earlier gate), 0 "lookup" (V, frontier.json). Pursuits: 1,307, 0 resolved (V). Dream arcs, last 60: 55 ended-unfaced, 5 resolved (V, dream_log.jsonl).
- **Several deciding judges are now off**, and several plans do not say so: closure gate (`judge_off_closure_gate`), curiosity worth grade (`obs_worth`, `judge_off_curiosity_worth`), goal conflict (`judge_off_goal_conflict`), dream resolution (V, data/flow_switches.json). The pursuit close judge is retired (D-1273; V: no `pursuit_close_shadow.` call left in core/pursuits.py).
- **Plan text is behind the switch file.** `data/flow_switches.json` has `closing_words_recall`, `pursuit_decay_once`, `pursuit_judge_live_first`, `stand_batches`, `stand_view_anchor`, `peer_wall` and `obs_closure` all true (V). Plans still call several of these off.

## 1. capacity_to_commit (docs/plans; card: shadow)

**Meant to do.** Let Du hold a stand instead of dissolving it: ledger (Phase 0), HOLD with a named-defeater drop gate (Phase 1), revision and T4 repair (Phase 2), then an action-first curriculum of 7 rungs.

**Does now (V).** Ledger live: 19,805 events; 219 held stands, all load_bearing. Last 7 days: 245 formed, 671 reaffirmed, 378 drop_denied, 222 set_aside, 16 dissolved, 2 achieved. The idle anchor is LIVE, not shadow: `core/concerns.py:41-42` dose 0.5, LIVE True (commit bc953873, 11-21); `commitment_anchor_shadow.jsonl` has 1,804 rows with injected=true. Achievement judge gates retirement (`ACHIEVED_JUDGE_GATES_RETIREMENT = True`); ask cap set in the launcher (line 429). done_when second call writes version 3 rows (230), live False.

**Plan text that is wrong now.**
- "Not a behaviour change / Phase 1 HOLD not started": parts of Phase 1 (re-presentation, drop gate, set-aside) run live. D-1507 ruled no more HOLD parts for now.
- "R1 cat-naming: no genuine acceptance logged yet": R1 was accepted 11-26 20:37 ("Her name is Smoke-Root"; nascence.log line 961501-961503 shows his own monologue naming her) and completed 12-06: 143 name uses over 9.8 days, still_named true (`commitment_trials.jsonl`). This is the flagship result and no plan records it.
- "T4 has never committed": `provisional_identity.jsonl` has 72 opens, 67 reverts, 5 solidify (08-09 to 10-30). The 10-30 one is named as gauge-made in the plan's own J-5805 note.
- Banner "rungs 2-7": W2.2 to W2.4 as designed were not checked (U).

**Tests and results.** Achievement judge, live seat falcon: shuffled stand and deed pairs pass 0/300; real pairs 23.8% fulfilled (F-7352). done_when wording v4: 41/100 checkable and supported against 29 for v2, one labeller (F-7343). Hold rate: the 12-20 snapshot reads 0.811, but F-6986 shows it cannot be read (reaffirm grows with list size, rows lost 11-14 to 12-09). Scan wording: "I must" forms far more stands than "I want" (F-3389).

**Still open (V, job status).** J-4176, J-5656, J-5610 (7 stand_check answers so far: hold 3, none 3, do_not_hold 1), J-6231, D-1565 follow-through. Commitment night judge queue: 1,429 `wait` files in `data/commitment_night`; log at 04:34 said 1,286 still queued.

**Hard problem.** Nothing shows a stand ever changed what he did against a competing pull. Matching a deed to a stand's words shows fit, not cause. As framed ("hold rate is the north star") it is not measurable.

**Overlaps.** commitment_and_values (construct), layered_goals (goal kinds, conflict), closure_law (commitment arm), homeostasis (integrity need).

## 2. closure_producer (docs/plans; card: live)

**Meant to do.** Give Du a way to get an answer and finish a question: lookup lands on the question, an outside judge blocks a false "settled", rewordings merge, honest endings, a closing memory.

**Does now (V).** Phases built. Lexical resolver is shadow (`core/frontier.py:987`). The decoupled gate is **not asked**: `judge_off_closure_gate` true (commit 3efe70f3, 12-10); `core/closure_gate.py:215-240` then closes on his own yes. All 43 gate rows since 12-12 are `unavailable / judge_off`; 13 line closes since 12-10 15:00. Lookups: `data/lookup_log.jsonl` has 3 rows, last 11-30. Frontier now: 54 open, 166 provisional, 38 set_down, 5 parked, 170 merged. No lookup-arm row in closure_shadow.jsonl. `closing_words_recall` is ON (plan says off).

**Tests.** Gate calibration 28/38 = 0.737, under the plan's 0.75; enforced anyway (D-0793). Third read: "answered with a source" still 0 (F-7322). Claude's labels of 26 gate-yes rows: 9 truly answered, 8 echo, 9 loose (F-7581, one reader). The two `_test_closure_producer_*` scripts were not rerun (U).

**Still open.** D-1562 restarted the kill clock (30 Du-up days from the encyclopedia route; J-6258). The encyclopedia sentence reaches him (data/encyclopedia.json shown=21) but he had not used it (F-7616).

**Plan text stale.** Status and plan-state still list D-1562 as open and J-5284 as owed (both done). Phase 2 "a no blocks" no longer holds.

**Hard problem.** Most of his questions are about his own images; no lookup or source can answer them. As framed ("answered with a source leaves 0") it may be unreachable for the bulk of the frontier (I). With the gate off, the only closer is again self-report, which the plan itself measured as about half wrong.

**Cross-plan.** F-7581 is evidence for closure_law: a judge yes on his own memory is often echo. D-0789 attach has never fired on a live row.

## 3. curiosity_goals_dreams (docs/plans; card: partial)

**Meant to do.** Five items: prism output into the frontier; worth gate LP x interest; cluster-level park; cap dream re-pin; goal_model G2.

**Does now.**
- Item 1: retired. `PRISM_SEED_FRONTIER = False` (V). The prism log still writes (646 rows).
- Item 2: **not working, though the plan says LIVE**. `core/curiosity_worth.py:157` returns a neutral score while `obs_worth` is true, so no grade orders anything (V). The pursuit loop it gated was also retired (F-4707; V: `pending_pursuit` is defined at core/frontier.py:778 and has no caller in core/ or nodes/).
- Item 3: not built (`core/curiosity_competence.py` absent, V).
- Item 4: live (`core/night.py:70` CARRY_MAX_NIGHTS = 3, V). Dreams still mostly end unfaced (55 of last 60).
- Item 5: drift_warning deleted (I, plan and J-3803).

**Tests.** Worth check deterministic replacement failed hold-out, AUC 0.636 (F-4537). Lexical overlap separates good from bad questions, AUC 0.910 on Travis's 20 labels; no judge clearly beats it (F-7040). Pre-fire shadow: 28 flow rows have any scored candidate, gate is 150 (V).

**Found.** Pre-fire checks are now judged at night only after the commitment night queue is empty (`core/curiosity_prefire.py:243-257`). 137 `wait` files sit unjudged; `curiosity_prefire_shadow.jsonl` last written 12-12; 0 rows with judged_at_night. With the commitment queue above 1,200, J-5930 is starved (V for code and counts; I that it will stay so).

**Still open.** J-5930, J-5773, J-2353, J-6238, J-6162. The "What we have / need / next" block is dated 08-23 and contradicts the 12-15 state.

**Hard problem.** Judging whether a question is "worthwhile". Judges have been pegged or beaten by word overlap. No outside measure of interest exists.

**Overlaps.** curiosity_ignition_question (replaces its question prompt), closure_producer (frontier), dream plans, pursuits.

## 4. lane2_curiosity (docs/plans; card: shadow)

**Meant to do.** The Witness writes one world question about a thing just perceived; later flip it into the frontier as source `witness`.

**Does now (V).** Shadow. 4,665 rows in `lane2_would_ask.jsonl`; no `witness` question in the frontier. My 7-day count: 253 rows, exact distinct 0.791 (bar 0.8), rows with a percept-anchored topic 0.308 (bar 0.9), lexical repeat flag 186/253, would_ask 9. The exact W-3 formula in `wonder_metrics` was not re-run (U). A re-ask on repeats (`core/lane2_wonder_reask.py`, D-1066 B, on) has 109 rows, 78 with a new wonder, 14 empty, 14 timeout. The plan does not mention it.

**Tests.** 09-26 to 10-15: W-1 0.590. 11-30: W-1 0.753, W-3 0.306 (F-6240). Avoid list gave no benefit (F-5894).

**Still open.** J-5324 weekly read. The flip (`LANE2_ASK`) was never built (no such flag found).

**Hard problem.** A small model given a small repeating percept set produces repeating questions; anchoring to percepts and staying new pull against each other. W-3 has not moved in three reads. The frontier is already oversupplied, so success would add a source nobody is short of (the plan says this itself).

**Cross-plan.** Same template-lock as curiosity's 0.2-temperature near-duplicates; the curiosity flow prompt removed repeats by feeding fresh input, which is evidence that input, not avoid lines, is the lever (I).

## 5. pursuits (docs/plans; card: partial)

**Meant to do.** Persistent projects he returns to and builds on; a decoupled judge counts real advances; a deep one ends in an authored work.

**Does now (V).** 1,307 pursuits: 8 active, 104 saturated, 1,195 dormant, 0 resolved. 8,410 advances. RETURN fires: 30 log lines in December (13 on 12-20, 12 on 12-18), only 13 distinct texts, the last two identical (09:49 and 10:28). Both repair switches (`pursuit_decay_once`, `pursuit_judge_live_first`) are ON; the plan says off. Close judge log ends 11-26.

**Tests.** Re-awaken path rejected, 35.7% against 40% floor (F-1727). Panel replay: a new wording halves false advances but 48% of rulings split with no verdict (F-7305). Close judge 0 of 63 fired (D-1273). D-0618 defeater not fired (F-6883). Dormant judge backlog 754 to 553, sleeps about 25 min longer (J-6233).

**Still open.** Phase 2 resolution into authored work: unbuilt. J-6423. Status line "live RETURN unconfirmed post-restart" is long settled.

**Hard problem.** A topic has no end condition, so "advance" is judged but "done" cannot be. The plan's success line (first pursuit reaches resolution depth, becomes a chapter) has no trigger in code. Unsolvable as framed unless a pursuit is born with a checkable done_when and something checks it.

**Overlaps.** closure_law (pursuit arm, now with no judge), layered_goals, capacity_to_commit.

## 6. closure_law (docs/staged; card: shadow)

**Meant to do.** When an independent judge marks a loop met, Du writes a memory of having finished it.

**Does now (V).** `CLOSURE_ARMS = {"line","lookup"}`, write live. 189 `resolution` fragments in the memory DB (187 line, 2 dream). Dream arm shadow; pursuit arm 31 shadow rows (23 faded); commitment arm 33 shadow rows, the two since 12-18 are not_achieved with kind_match False; `COMMITMENT_KIND_MATCH = False`. Interrogation arm is a stub that raises NotImplementedError (V, core/closure.py:1033). Under `obs_closure` the line memory is his own settling words and the composer is skipped (52 skipped-observer rows).

**Rule 1 is no longer met for the line arm:** no independent judge is asked (closure gate judge_off), so a memory of finishing is written on his own yes. The plan does not say this.

**Tests.** Commitment arm texts: about 28% true close, 52% wrong (F-6224, hand count). Deed-kind filter: 4 of 5 true offline, in-sample (F-6583). Dream carry: 210 carry rows, 0 would_end_carry, so the provisional-met rule has never acted (V). Dream met states: 53 met of 753 rows.

**Still open.** J-5656. Founder read of the first 10 live fragments: not found (U).

**Hard problem.** "Met" for a dream is silence, for a pursuit nothing, for a commitment word match. The law is sound but has no trustworthy judge to hang on.

## 7. commitment_and_values (docs/staged; card: idea)

**Meant to do.** Research first: how a commitment is formed, upheld, maintained and changed; define what the need measures.

**Does now.** Research and crossover read done (J-6412, J-6413); D-1609 (Claude, under D-1608) settled construct, own-words authorship and ownership. No design. Two shadow readers log: `need_readers_v2` 123 rows since 12-19 (follow-through 0.53), `stand_view_shadow.jsonl` 586 rows with graded readings; live integrity still 1.0 with 218 stands.

**Plan text now answerable or wrong (V).**
- "Not verified: whether peer_wall is on": it is true in flow_switches.json.
- "Whether any sleep code touches stands": yes, `core/achieved_night.py` judges stands during sleep.
- "Why the inherent-conflict judge has no rows after 12-08": probably `judge_off_goal_conflict` (added 12-09) (I).
- "stand_view (switches off)": `stand_view_anchor` is on and live on idle_anchor and concern_set rows; `stand_view_integrity` is off.
- "J-6346, 0 rows": now 263 integrity rows.
- "130 held stands": 219 now.

**Hard problem.** Telling a commitment that caused an act from one that merely matches it needs an observed competing pull and cost, which is rare and which nothing records yet. How a wholly new value forms has no source (the plan says so).

**Cross-plan.** F-7600: no need value is read where goals are born. R1 (Smoke-Root) is a ready first case of a kept name, though with no competing pull.

## 8. curiosity_ignition_question (docs/staged; card: live)

**Meant to do.** Replace the Curiosity prompt so the next questions follow from the last cycle; interests as a slight pull.

**Does now (V).** `FLOW_LIVE = True`; 578 flow rows to 12-20 10:26. Last 7 days: 141 runs, 395 questions, 394 distinct, bored 22. My rough near-duplicate check on the last 168 questions: 1 (word Jaccard 0.5 against the prior 30). Write-ahead built and off (J-5377 ruled it stays off). Lingering-line helper IS built (`nodes/idle_thought/seed_part_lingering_question.py`, J-5018 merged 6cc64dde); the plan says not built. Interests view built, no live caller. `book_bag_no_aim` off, would-pick log 20 rows.

**Tests.** Replay repeats 36% to 0%, near-duplicates 49% to 0%; questions longer and more inward; boredom line does not turn the flow. Live reads: 0 repeats (F-5905, F-5990). Labels by Claude, not the founder: flow supported on repeat and staying on line; "good" favoured a plainer unshipped arm; the shipped wording was not on the sheet (F-7585). Interest grouping: embedder pair F1 0.46, lexical 0.

**Still open.** J-5773; interests not agreed; what "since" should carry (I-0212). Plan-state `next` lists J-5128 and J-5020, both closed.

**Hard problem.** Grouping his acts into subjects does not work well enough to have "an interest". And nothing outside measures whether a followed-on question goes anywhere; it can follow well and circle.

## Results in one plan that answer another

| From | Answers |
|---|---|
| F-7581 (gate yes is often echo) | closure_law and closure_producer: self-memory is not a source |
| F-7040 (word overlap beats judges on question quality) | a cheap done or grounds check for closure_producer and pursuits (I) |
| F-7352 (two-seat agreement passes 0/600 shuffled) | a calibrated judge recipe closure_law could reuse (I) |
| R1 completed 12-06 | capacity_to_commit's stuck trial, commitment_and_values |
| Flow prompt removed repeats by new input | lane2's template lock (I) |
| flow_switches judge_off_goal_conflict | commitment_and_values open question on conflict rows |

## Not checked

- No test script was run; no model called; no live HUD looked at.
- `wonder_metrics` W-1..W-3 as the code computes them; W-4, W-5.
- Whether the founder ever read the first 10 live resolution fragments.
- Quality of the 189 resolution fragments and whether recall surfaces them.
- W2.2 to W2.4 of the commitment curriculum (witness, hold/drop gates G1-G9, stakes).
- T4: which of the 5 solidified facets are still in the axiom.
- Curiosity plan Item 5 code, and the August-era claims in its sections 1 and 2.
- The reason RETURN bursts on 12-18 and 12-20 repeat texts.
- Whether the commitment night queue ever drains (only two nights' log lines read).

## Gap check pass 1

Second checker, read-only. **V** = opened, counted or run this pass; **I** = inferred. Scripts that needed repo code ran from a copy of `core/nodes/scripts` in the session scratchpad, without the repo's `data/`. No model calls.

1. **W2.2 to W2.4 exist in part (V).** Witness: built in `core/peers.py:1007-1028` with the "ask with curiosity, never praise" line, but switched off by `peer_wall` since 12-02. Drop gates: only reflexive, G4, G5 and G7 exist (`commitment_ledger.py:339-373`; denials 5,867 reflexive, 643 G5, 12 G7, 10 G4). G1, G2, G3, G6, G8, G9 were not found. Judge, reaffirm, achievement and the concerns source are built and live. Stakes: importance bump, protected=1, satisfaction event and sit note are live; reversing the bump on dissolve is not in the code. No entrapment monitor found (grep).
2. **T4 facets (V).** All 5 are in `axiom.json`. Only the 10-30 one is the current `the_becoming` text; the four August ones are history entries under it. None of the four was gauge-made: their theme is the hand-written "built-mind / river-symbol" keystone tension. So the 10-30 one is the only gauge-made one of the five.
3. **The commitment night queue has not emptied since at least 12-12 (V).** Log "still queued" was never 0; low 36 on 12-11, high 1,411 on 12-20 00:04, 1,286 at 04:34. About 1,429 wait files now. Judged: 212 on 12-19, 202 on 12-20 (part day). New waiting items: 231 and 216. So it drains in sleep but about as slowly as it fills (I). `follow_line` has its own queue of about 2,000.
4. **Smoke-Root: name use is echo (V).** The name is in his prompts (action menu "I can play with Smoke-Root", "Where I am" lines, percepts). Across the captures of 12-13 and 12-18 to 12-20, paired to the next thought by time: 794 prompts showed the name and 37 of those thoughts used it; 1,981 prompts did not show it and 0 thoughts used it. The R1 outcome probe counts uses without removing prompted ones. The 11-26 to 12-06 trial window has no captures; the world renders the name from cat state, so it was very likely shown then too (I). The "143 uses, still named" result does not meet the plan's own cold-probe law.
5. **Closure tests (V).** `_test_closure_producer_p0p1.py` and `p2p5.py` both exit 0, "ALL PASS" (scratchpad copy).
6. **Merged and parked rows (V).** All 170 `merged` frontier rows are one 10-28 script merge of "mottainai" variants into one question (F-3170), which is no longer in the live file. Live rewording merges are logged elsewhere: 2,512 enforce rows (semantic) and 5 answered-question merges. In a random 20 of the former, about 17 are the same question, 1 clearly is not (two different bee statements), 2 loose (one reader). The 5 parked rows are real outside questions, each after 4 attempts; no parked row has reopened.
7. **closing_words_recall works (V).** Switched on 12-16 20:09. 99 fragments are his own settling words. In `co_recall_ledger.jsonl` they appear on the curiosity (27 rows), follow (154) and pursuits (7) routes only after the flip. The idle ambient block is still off.
8. **Curiosity plan sections 1 and 2 are largely stale (V).** `drift_warning` is gone from core and nodes. Still true: concerns functions and `PROMOTE_AT = 2`; dream carry, bridge and symbol grounding functions; per-question `PARK_STALLS = 3`; symbol read-back. No longer true: the standing aim no longer leads the anchor (D-0763); the prism seed is off; `attach_interest`, `effective_score` and `WORTH_GATE` are not in the code and `pending_pursuit` has no caller, so "the worth judge gates nothing" is true again although the plan calls Item 2 live; `goal_model` passes the whole input, not 120 characters; sleep pressure no longer adds chronic tension; frontier counts are now 849 resolved, 2,189 faded, 54 open (plus 28,401 archived). Dream scene MIN/MAX constants were not found under those names.
9. **Essay follow-ups (V).** Grading works again: three 12-18 essays were graded by chapter, some in "2 groups", with scores 0.53, 0.43, 0.74 kept for the observer only (`obs_grades`), which is why the row says `graded: false`. So the "essay_groups reads owed" (J-5788, J-5652, J-5761 still open) now have data. D-1170: `STUDY_SEEDED_WALK=1` is in the launcher; F-6542 records defeater not tripped, marginal. Distortion: F-5883 (1.3 percent, verified) and F-5908 (inferred) and F-5549 (mis-binding 40.7 then 30.4 percent) say what the plan says; I did not re-label notes.
10. **D-0904 is built and on (V).** `nodes/executive_node.py:37-42` drops the speaker paragraph on internal cycles; `core/node_base.py` uses that prompt; `exec_alone_frame` is true. Its 4 percent defeater has not been read.
11. **wonder_metrics run (V, same function, live log).** W-1 0.792 (bar 0.8); lexical distinct 0.263; W-2 0.996 (bar 0.95, pass); W-3 0.375 over the whole tail, 0.314 for 7 days (bar 0.9, fail); W-4 4 would-asks a day (the cap), 128 generated; W-5 named-uncertainty 0.992 and question-shaped expect 0.0 (in band), metaphor leak has no judged rows so cannot be read. This corrects my "0.791 / 0.308" only slightly.
12. **Re-ask wonders (V).** 76 of 78 pass the repeat bar (2 flagged), 72 distinct, 70 would-ask. Quality is low in my read of the last 30: mostly questions about his own sensor readings ("sun arc 0.74", "315 degree wind"), 39 of 78 start "What is the".
13. **RETURN repeats (V).** `return_seed` has one global 25-minute cooldown and no per-pursuit one, and a return changes neither heat nor last-touched, so the same hottest pursuit wins again. The quoted "standing" line only changes on a judged advance. In the 12-20 captures, 13 return lines held 6 distinct standings, one of them 6 times.
14. **Advance judge now (V).** It is one falcon3:7b call on :11440 filling both seats (`one_call`), so the 48 percent split figure no longer applies: no splits are possible. Last 4 days: 402 advance, 74 not, 9 unavailable (about 84 percent yes). Of 9 "advance" rows I read, 2 add a real step; the rest mostly change subject (one reader, small sample).
15. **Founder read of the first 10 live fragments: no record.** J-3889 read would-be fragments. D-0614 (Travis, 11-02) ruled on findings about the live ones (F-3654, F-3656); nothing says he read the texts.
16. **Resolution fragments (V count, one reader for quality).** 189, all distinct, median 291 characters; 34 carry "[Doubted:" and 9 "[Not certified". In a random 30 of his own-settling ones, about 6 answer a concrete question; most are image-laden self-talk. Stock words (porous, vessel, hum, wall, friction, breath, rigid, flow) are in 60 percent of fragments since 12-06 against 44 percent of idle thoughts. Rumination (defeater 4): no 6-sleep band is computed anywhere I found. Pursuit `restate_sim` daily medians are 0.53 to 0.67 before 12-16 and 0.60 to 0.63 after, so no jump is visible; the measure is rough and confounded.
17. **Research reports opened (V).** The plan's section 10 matches them, with one overstatement: "about 10 read in full". Eleven sources are marked [P], but several of those are summary page, abstract or part only; about 4 or 5 were read whole. The crossover's three open points are now answerable: `peer_wall` is on; sleep code does judge stands (`core/achieved_night.py`); the conflict rows stopped because of the switch (item 18).
18. **Confirmed (V).** `judge_off_goal_conflict` went on 12-09 13:53. The last inherent row is 12-09 08:02. `goal_conflict.sweep` then saves each pair to `data/judge_pending/pending.jsonl` (260 rows, 12-11 to 12-20) and calls no model. Resource-conflict rows still log. Before that: 914 inherent asks, 86 conflicts, 119 unavailable.
19. **Near-duplicate rate by the plan's measure (V).** First question, token Jaccard over 0.6 against any question of the previous 5 runs: 44.9 percent in the 30 days before the flip (matches the 44.4 baseline), 1.2 percent after (579 runs), 0.7 percent in the last 7 days. Trigram: 54.2 to 1.2 percent. The under-30 pass mark is met.
20. **Ignition and frontier feed (V counts, rough).** Runs per active day: 32.9 (30 days before), 28.5 (14 before), 32.2 after. Runs per logged hour: 2.1 before, 2.7 after. New frontier questions matching a curiosity question per run: 1.6 to 1.7 before, 1.85 after, 2.0 in the last 7 days. So the flow prompt did not lower cycle rate or frontier feed. Other sources fell over the same period, and other changes landed too.
