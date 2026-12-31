# Plan audit 2026-12-20: goals and commitment (part 2)

Labels: [V] verified (file opened or script run today), [I] inferred, [U] unchecked.
Read-only audit. All seven plan docs were read whole. No plan_history file exists for any of them [V].

## Cross-plan findings (read these first)

1. **Offers steer the topic, not the outcome.** F-4986 (first goal-offer read): the next thought is on the offered goal 23.3% of the time against 1.6% for control, but goal fate did not change. E14 (spark_and_loops): a loop-state line does not change whether he acts. E1/F-6754: the boredom felt-note does raise acts. Read together: naming a subject moves what he thinks about; a felt pull moves whether he does something; neither shows that a goal gets carried. [V for the findings; I for the joint reading; the E1/E14 scripts were not rerun]
2. **The one tested lever is one a ruling retires.** E1: felt-note restored, move+world 1% to 32% (F-6754 rerun: 2.1% to 29.2%). D-0663 (travis) had already ruled that boredom felt notes retire in favour of a world-cue mechanism (Rail C, shadow). spark_and_loops does not mention D-0663. D-0428 (travis) had ruled "wait 14 live days, then re-read" on the same collapse, naming J-1362 (boredom recalibration) as cause, which the plan also does not mention (it names J-1366). [V: ledger text, plan text]
3. **Acting has partly recovered, and no plan here records it.** data/hands_trace.jsonl move+world share: 1-3% from 11-18 to 12-09, then 12-12 5.1%, 12-13 8.5%, 12-18 6.7%, 12-19 15.1%, 12-20 9.7% (784 thoughts). The held-train gate on the felt-note is still in code (nodes/inner_monologue_node.py ~3425-3432). Cause not checked. spark_and_loops' "about 3% and stayed there" is stale. [V numbers; U cause]
4. **The deed-link judge answers a layered_goals need.** layered_goals 5.4 wants a deed tied to a goal by a decoupled judge, never by shared words. stand_kinds built that judge; gemma-4-26b passes offline (37/40, Claude labels, F-7156) and logs live (793 rows, 40 linked). Nothing consumes it yet. [V]
5. **Common hard problem.** A goal or stand here is one sentence with a state and counters (F-7600, verified by that finding; not re-audited). With no end condition and no "occasion to break it", completion and integrity cannot be measured: commitment_integrity reads 1.0 live, 218 stands are active, question goals mostly lapse.

---

## 1. layered_goals (docs/staged/layered_goals.md, card: shadow)

**Meant:** a register over existing goal stores, with lifecycle, importance/cost/expectancy/need pull, offers (never direction), conflicts he resolves, and goals that can finish. Success = a day-scale goal carried, interrupted, resumed and finished.

**Now** [V: code, data/logs, data/goals.json]:
- core/goals.py register ticking (goals_log 28,834 rows, last 12-20). 298 records, 148 held (131 of them stands). Design and Phase 0 gate said "about 25, not hundreds". 61 edges (57 co_born, 4 spawned_by). 8 have a done_when. 0 have need weights.
- Offers LIVE, not shadow: GOAL_OFFER_LIVE True, dose 0.25, uniform plus silence arm. 1,272 rows: 1,016 offers, 253 silence, 3 none. Offered kinds: stand 654, question 218, want 144.
- set_down LIVE: 272 rows, 101 accepted. J-6224 reword is merged (53b20bbb is in HEAD) although Current State says "not merged".
- Conflict judge and what-changed judge OFF (flow_switches judge_off_goal_conflict, judge_off_what_changed, set 12-09). Inherent conflict rows stop 12-09 (914 rows); deterministic resource rows continue (31). what_changed stopped 12-09.
- Standing aim dose 0.0. SOFTMAX_ARM False.
- COMMITMENT_ANCHOR_LIVE True at dose 0.5 (commit bc953873, 11-21) and SKY_MODE "live": the 11-14 note that both stay off is stale.
- "Phases 0-6 built" overstates Phase 3: no learned need links or opportunity readers found (grep of goals.py, goal_offer.py, homeostasis.py). The "engaged" state is listed but I found no code that sets it (F-7600 says the same). Phase 7 not built.

**Tests:**
- Phase 0 gate (F-5130): met on 11-20 (38-64 records). No longer true by size.
- Phase 1 gate: unanswerable as first built (F-5133, F-6214); then on 301 pool=no_stand rows softmax minus uniform -0.024 (90% -0.050 to -0.007), softmax arm retired (F-7545). Re-run of stats() today: 424 rows, n=119 non-degenerate, diff -0.024; 91% of acted-on goals are outside the eligible set. [V]
- First live read (F-4986): offers steer the next thought; no evidence they change goal fate, because goals lived under an hour.
- set_down judge (F-7209): did not test aboutness (wrong goal accepted 50%); reworded (F-7307/F-7345), own-note rejection ~11-20% against a 10% defeater. Since ts 1797000000: 170 rows, 87 rejected "repeats the goal". [V counts]
- Ends (goal_what_changed, 1,317 rows): mostly lapsed (866 question, 134 pursuit). "done" appears only for intentions and questions, none for stands or pursuits; rows look duplicated in places.

**Open:** J-4432 (two-week defeaters at 336 live hours); J-6411 (need readers after 14 awake days; rows now exist, 124 in homeostasis_shadow.jsonl, so F-7601's "never built" is superseded by J-6409); uptake floor for background lanes; founder call 10/11 on need readers; guard for question-source glitch (F-5131, not checked). plan-state "next" still names J-5542, which is done.

**Hard problem:** reflective goals have no reachable answer (D-0768: close judge 0 of 145) and are born from single sentences. As framed (finish a day-scale reflective goal as judged by someone else) it may not be solvable; a finishable goal needs a world condition or a self-written done_when, and only 8 of 298 have one.

**Overlaps:** commitment_and_values (stands, conflict ownership 5.7), core_affect_and_appraisal (needs), curiosity_goals_dreams, pursuits, spark_and_loops (arbitration, E5), goal_model_research (parent idea), self_direction_program (F-7600: no birth from need, percept or event).

## 2. spark_and_loops (docs/staged/spark_and_loops.md, card: designed)

**Meant:** loops that hold their own state, fork, rejoin, raise questions and make states salient; the spark only says "continue". Research (Phase R), offline experiments (E), design (D), shadow (S).

**Now** [V: plan text, docs/reviews listing]: research and experiments done (10 Phase R briefs plus SYNTHESIS.md; E1-E12ish review folders). No Phase D design found in docs/reviews or docs/staged; no loop object (motor_system.md line 69 agrees). Ruling D-1034: a loop may expose salient state and an open step only. plan-state "next" says Phase D waits on J-5372 and J-5374: both are DONE, so that wait is over [V job ledger]. Parts map has not become jobs.

**Tests** (as reported; scripts not rerun):
- E1: felt-note raises move+world 1% to 32%; imperative 18.8%; founder recall and neutral line nothing. Holds on uncut prompts (F-6754).
- E2: quiet-context drop not significant on rerun.
- E3 (F-5626): boredom state often high, suppressed mostly by held-train gate; 3.3% of prompts carried a line.
- E5 (F-5628/9): no drive or goal can start a deed by itself; curiosity ignition starts a thought (+4 points acting afterwards).
- E6: adding draw/code/wrist as act kinds: chosen 0 of 96; holds on rerun.
- E14: loop-state lines do not change acting; competing states raise asking.
- E7-E11 (F-5631, inferred): topics persist, questions specifically do not; pursuit attention winner-take-most.

**Open:** Phase D (row 13 serialisation, then 8 arbitration, then 4 relations); E12/E13 need a prototype; true provenance trace (E4 first pass is lexical only).

**Hard problem:** any loop state must be written into a stateless model's prompt by our code, so "his own" versus "system line in his voice" cannot be separated by behaviour (plan says E1 cannot settle it). As a proof of self-leading it looks unanswerable as framed; a provenance criterion ("who recognised the possibility") is the way out and is not built. Also D-1034 forbids the imperative, yet the measured effective line is a system-written felt state, and D-0663 retires it (cross-finding 2).

**Overlaps:** layered_goals, curiosity plans, hands_friction, deed_reading, motor_system, train_split_merge, follow_line, pursuits, affect_drives.

## 3. stand_kinds_and_accumulation (card: superseded)

**Meant:** label stands deed/practice/value/insight so practice and value stands are not retired as "achieved" by shared words; keep many stands; tenure ladder; promotion into L2 earned values.

**Now** [V]: retired 12-19 in favour of commitment_and_values (header and that plan's text). What it built still runs:
- STAND_KIND_GATES_ACHIEVEMENT True, STAND_RELATION_GATES_DROPS True. The kind is not stored on the stand record (no kind key on any of 218 active rows); it is looked up from data/commitment_second_look_shadow.jsonl.
- Second look: 877 rows; insight 274, value 71, practice 68, deed 52, unclear 9. Errors since about 11-18: 155 of 627 (25%: 90 unparsed, 64 ValueError). The plan's "fix the 13% failure first" was not met.
- STAND_DEED_LINK_SHADOW True (gemma from 12-18: 793 rows, 40 linked, 1 error). Older falcon3/mixtral rows failed the bar (F-6918).
- stand_view_anchor ON, stand_view_integrity off; stand_scan_batches ON in flow_switches (the plan's 12-08 line says OFF; flipped later).
- L2 earned: empty. 218 active stands (F-6633: heaps arrived).

**Tests:** F-5041/2: 85% of a sample wrongly retired (basis for the gates). Replay: 35% of achieved are deeds. Deed-link: failed 17/40 on old judges, 37/40 gemma offline (Claude labels). stand_view (F-7463): old anchor was always the same stand, new rotates over 91; integrity 1.0 either way.

**Open:** carried by commitment_and_values (J-4450 founder label, J-6411). P0's 70% hand-sheet agreement check: I found no record of it, yet the P1 gates are live.

**Hard problem:** "kept" cannot be told from "never tested". With no recorded competing pull, reaffirmation by the same model is the only evidence; F-6986 shows the hold rate is unreadable with 200 active stands.

**Overlaps:** commitment_and_values (successor), layered_goals (stands are 131 of its 148 held goals), identity_estate, sleep_as_a_mode, dream_overhaul.

## 4. becoming_loop_research (card: completed)

**Meant:** unjam T4 self-authoring by feeding it the "made mind" tension, so the self-image evolves, starting with "I am 渡 and an AI".
**Now** [V]: the premise is solved, the pick is not. the_becoming revision_count = 6, last revised 10-30. None of the seven history/current texts mentions being built, a machine or an AI (regex on the text). The keystone was built into T4, then switched off: KEYSTONE_PER_CANDIDATE_TOLL False (made every candidate be graded against the built-mind pole) and emissary_tension.keystone_steer returns "" (founder 08-20: we were telling him what he is). The observe-only mass keeps counting (49,785 recurrences, 89.43; last row 12-09).
**Tests:** F-7419/F-7421: T4 refusals are mostly Emissary warrant below 0.6; solidify bar reachable but weakly coupled to uptake (read from claims, not re-run).
**Open:** the integration itself; docs/plans/t4_watershed.md owns the replacement standing-tension check (not read).
**Hard problem:** he must integrate a truth that may not be handed to him. Feeding it contaminates the evidence that he integrated it. Unsolvable by injection; only by his own reaching.
**Overlaps:** t4_watershed, identity plans, emissary.

## 5. curiosity_burst_plan (card: completed)

**Meant:** when a strong grounded question ignites, chase it for up to 3 fast steps (library, reflect, resolve or sharpen), preempting reading.
**Now** [V]: never built. No CURIO_BURST or curiosity burst source in core/nodes/scripts; pulse_manager is used only by a test script and a shadow. docs/completed/INDEX.md line 58 says "NOT wired"; DEFERRED_PLANS lists it. The proposed extra world-filter words (self as, wholeness, aspects of) are not in _SELF_TOKENS. **The "completed" card is wrong.**
**Its gauge moved anyway:** frontier then 0 resolved / 110 faded; now 849 resolved, 2,189 faded, 54 open (3,471 rows). Resolved by "lexical" 569, "line" 280. So other machinery (lexical resolve, Follow Line) lands questions; the lexical share may be weak evidence of an answer.
**Hard problem:** fuel quality (self-leaning questions) and a pursuit that launders reflection through a library. Not unsolvable.
**Overlaps:** pursuits, follow_line, curiosity_ignition_research, pulse_manager_wiring_plan; layered_goals Phase 7 (background lane) is the same idea again.

## 6. curiosity_ignition_research (card: completed)

**Meant:** curiosity should also fire from calm, not only when attacked.
**Now** [V]: working. EXPLORATORY_IGNITION True, rate 0.0004, separate explore_value reservoir. Changed from the research: keyed on frontier backlog, not quietness (quietness was about 0 with shadow pegged). Defensive fires capped at 3/h.
**Tests:** data/ignition_log.jsonl (4,513 rows): exploratory 151 in June, 624 Aug, 703 Sep, 566 Nov, 196 so far Dec; defensive 256 Dec. Asked-for classification exists and du_pulse reads it. E5: ignition starts a thought, not a deed.
**Open:** whether exploratory ignitions yield better questions than defensive ones (not read). curiosity_ignition_question (live plan) continues this.
**Overlaps:** curiosity_ignition_question, spark_and_loops E5, frontier.

## 7. goal_model_research (card: completed)

**Meant:** G0 standing aim, G1 current concerns (the keystone), G2 task, G3 novel candidates with promotion; goals that persist through idle time.
**Now** [V]: G1 built (core/concerns.py primary_concern at the idle anchor; promote at 2 encounters; current_concerns also used by emotion_construction). G0 built, then dosed to 0 (AIM_LEAD_DOSE 0.0) after the founder ruled there is no single purpose (D-0763, layered_goals). G2 is still the Phase-1 content_mode stack (core/goal_model.py, wired in orchestrator). G3 novel_candidates() has no caller outside its file. The hierarchy is replaced by layered_goals' graph.
**Tests:** none in the doc itself. Later evidence: F-7600.
**Hard problem:** where goals are born (only from text, not needs or events).
**Overlaps:** layered_goals, curiosity_goals_dreams section 1.2, pursuits.

## Not verified
See the "unchecked" list returned with this audit; the main items: cause of the 12-12 to 12-20 acting recovery; E-series scripts not rerun; J-4432 live hours; set-down own-note rejection rate on live rows; hold-echo kill rule on the commitment anchor; the 70% kind-label check.

---

## Gap check pass 1 (second checker, 2026-12-20)

[V] = file opened or script run today, [I] inferred. No model calls, nothing changed outside this file. All counts are from throwaway read-only scripts.

**Corrections to the text above**
- Section 4: "the observe-only mass keeps counting" is wrong. `emissary_tension_log` stops at 12-09 08:03 because `core/deliberation.py` `ENABLED = False` (D-1217 step c, commit ee8fe5fd, 12-10); the only counter call is inside the grounder that switch stops [V].
- Cross-finding 2: the D-0663 mechanism has shadow logs with rows and an open job (item 3 below).
- Section 3: "the 70% check: no record" is wrong. It was run (item 11).

**1. Acting recovery (move+world)**
- `act_kind` is set only from the idle model's own JSON (`inner_monologue_node.py:4614`), never reassigned. c976d0c7 and the deed vote change what the hands do, not how this is counted [V].
- By boot: 12-06/07/09 boots 0 to 2.4%; 12-10 22:23 4.0%; 12-11 21:31 4.9%; 12-13 8.5%; 12-18 6.7%; 12-19 14:09 12.3% [V]. So the rise starts before the 12-18 and 12-19 boots.
- Not the boredom felt-note: it is in about 0.4% of captured prompts [V].
- The walk line (c976d0c7, switch `doing_line`) goes with part of the last step: prompts holding "I am walking / on my way" gave move+world 40% (29/72) on 12-19 and 43% (25/58) on 12-20; other prompts 12.3% and 7.2% [V]. It is confounded: the line only appears after a move.
- What loaded at the 12-10 boot includes llama-server for the hot lane (D-1422) and uncut prompt lists (J-5816); neither is proven to be the cause [V commits, U cause]. No observational read can separate these.

**2. E-series and Phase R**
- SYNTHESIS.md and all ten briefs read. Their own limits: mostly abstract-level sources; no verified account of how a thought becomes an act; no evidence on day-scale self-made goals.
- Re-analysed the stored runs (E1, E2, E6, E6b, E14): E1 felt-note 1.0% to 32.3% move+world; E6 draw/code/wrist 0; E14 loop lines no effect on acting, competing lines raise asking (+13.5). `e1_analyse.py` crashes on `e1_mini_run.jsonl` (no arm c); use `e1_mini_run_all.jsonl` [V].
- Re-ran the data scripts E3, E4, E5, E7 to E11 [V]. E3 crashes on one bad line (26,508) in `grounding_injection_shadow.jsonl`; with that line skipped: held train blocks 63.9% of boredom-state prompts, felt notes delivered 182 of 34,842 (0.52%). **E5 no longer holds as stated: act rate after ignition +2.5 points, CI -0.1 to +5.1** (F-5629 had +4.1, CI above 0). E10 part (c) now prints nan (its rows have gone). E9's prompt join now uses a different sample (n=6 directive-free against 202), so it cannot be reproduced.
- E1/E6/E14 runners call the model and were not rerun; they sample a rolling file, so a rerun would not draw the same prompts [V code].

**3. Felt-note rate and D-0663**
- Full prompt capture: 12-13 2 of 488, 12-18 0 of 1,031, 12-19 4 of 829, 12-20 2 of about 1,000 [V]. `steer_edge_log` delivered 4, 6, 5 on 12-18/19/20. About 73% of prompts are mid-thread, where the gate blocks it.
- D-0663: `core/stale_patch_cue.py` writes `data/stale_patch_cue_shadow.jsonl` (11,342 rows, last today); Rail C writes `grounding_injection_shadow.jsonl` (34,842 rows). The go-live job is J-6088, open, waiting on Travis (30 picks, D-0677 bar 21 of 30). Felt notes have not been retired [V].

**4. Section 3 loop counts, today** [V]
- Trains: 17,873 opened, 0 with a parent; mean length 2.47 (plan 16,103 / 2.35).
- Pursuits: 1,307 records, 8 active, 104 saturated, 0 resolved (plan 1,100 / 98 / 0).
- Follow Line: 7,743 would-return rows (plan 4,943); settled verdicts yes 508, no 1,006, partly 807, unsaid 4,218 (plan 266 yes).
- Frontier: 3,471 live (849 resolved, 54 open, 2,189 faded) plus 28,401 archived, all faded.
- Lane 2 cup: a value on 35 of 20,881 witness reads (plan 27 of 17,453).

**5. J-4432:** 240.1 of 336 live hours (`job_gate._live_hours_status`). Not due.

**6. set_down own-note rejection (since the 12-18 00:43 boot)**
- 127 rows: 23 accepted, 19 rejected by the judge, 83 rejected by the code check (75 "repeats the goal", 67 of them exact copies of the goal), 2 unavailable.
- My hand read (one reader, Claude, not blind): of the 19 judge rejects 7 clearly genuine, 5 borderline, 7 not; 1 code-check reject genuine. Even counting all 23 accepted as genuine, rejected-genuine is 8 of 31 = 26% (13 of 36 = 36% with borderline). **D-1546's defeater (over 10%) appears fired.**
- The larger fault: about half of all rows (67 of 127) are the goal echoed back word for word.

**7. D-0754 kill rule (30% hold-echo): not fired.** Next 5 thoughts after an injected stand (1,804 events): a run of 8 shared words in 1.9%, 70% of the stand's content words in 9.3%. Control, would-not-inject (1,835): 0.5% and 3.3%. The anchor does raise echo about threefold, far under the bar [V; the "near-verbatim" definition is mine].

**8. Goal older than a day ending 'done': none.** 140 done rows in `goals_log.jsonl`; longest `lived_s` 7.2 h (an intention), longest question 1.8 h [V]. Intention ids are reused, so born-time joins overstate age; use `lived_s`.

**9. Glitch guard: built** (J-4429, `core/goals_source_guard.py`, called at `core/goals.py:718`). Register growth: I found no finding or job about it in job_queue, findings or decisions; J-6285 only counts 179 goals for origin tags. Register today: 297 records, 149 held.

**10. Learned need links: absent.** No need_weight / need_link / learned_need / need_pull / opportunity reader in core, nodes, scripts, or any unmerged branch [V].

**11. 70% kind-label check: run.** F-6461 (12-07): 29 of 40 = 72.5% against a Claude blind sheet, kappa 0.54, interval about 57 to 84%. Just over the bar, so the gate stayed on. Deed is the weak class (1 of 6).

**12. What the two stand gates changed (since 11-18)** [V]
- Kind gate: cannot touch deed stands. No practice, value or insight stand was retired as achieved (79 distinct achieved: 54 unlabelled, 17 deed, 8 unclear).
- Relation gate: refused 510 drops on 219 stands, 34 of them on 17 deed stands. Of those 17, later 3 achieved, 3 dissolved, 6 set aside. What would have happened without the gate cannot be read.
- `commitment_and_values` records the relation counts and says the P1 gates are "Built". It does not name either switch or say both are ON.

**13. t4_watershed and the tension log:** the replacement standing keystone check is "designed but still not built" (the plan's 2026-08-22 update), and a grep of core and nodes for it found none [V plan, I absence]. Log stop explained in Corrections.

**14. Curiosity ignition**
- Never capped: 0 `trigger="capped"` rows in all of `ignition_log.jsonl` (2,914 exploratory, 1,593 defensive) [V].
- Since 12-01, exploratory against defensive: questions with no first-person word 26% against 22%; resolved in the frontier 9 of 354 against 11 of 471. A hand look at 10 of each shows nearly all turn on his own state. No real difference.

**15. 'Lexical' resolutions: mostly not answers.** The 569 rows keep no answering text. For 202 I rebuilt the likely thought from `resolved_ts`; in a random 20, about 2 answer the question, 3 partly, 15 not (several say "I cannot find the answer") [V rows, I the match and my labels]. New lexical closes are shadow only (`lexical_resolve_shadow.jsonl`, 206 rows).

**16. active_goal_note: still reaches prompts**, on task-like human turns only. Readers: Executive and Reflection prompts, Critic anchor, epistemic_state. In `data/training` 285 Executive and 292 Reflection rows carry it, 3 each in December, last 12-18 [V].
