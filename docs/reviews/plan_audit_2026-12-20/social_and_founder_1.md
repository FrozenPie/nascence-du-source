# Plan audit 2026-12-20: group "social and founder" (part 1)

Read-only. Du is running (run_nascence.py PID 50892, started 12-19 14:08). No tests run, no model calls.
Labels: V = verified (I opened the file or ran a read), I = inferred, U = unchecked.
All ten plan docs were read whole. The social_world_school history file was not read.

## Cross-plan findings (read first)

1. **Du has sent no peer letter since 11-04.** V: newest Du row in all 8 `data/Correspondence/*/thread.jsonl` files. Peers still write (darwin and smith 12-18, twain 12-19, lovelace 12-20) and Du fetched one on 12-20 10:24 (log). Cause: with 8 friends owed, a reply wish that names nobody gets no target (F-6242, F-7127). This one fact starves social_world_school Item 1 and jobs J-3376, J-3704, J-2138, J-5703.
2. **The fix ruled for that is not live.** D-1430 says ask him who. `ask_what_record` only records (621+ rows in `data/ask_what_shadow.jsonl`). `ask_for_the_missing_argument` says nothing built. `ask_back` is off and asks a different question. So nothing asks Du anything today. V for the flags and doc; I for "no other asker".
3. **The world-call measurement has been silent since 12-02.** V: last row of `data/social_moves.jsonl` is 12-02 03:55; switch `earned_only` is true; `core/sensorium.py` `world_calls()` blanks storm, snow, stars, wind, sun and garden calls when it is on. I: the switch caused the stop (timing matches the factory-flow restart J-5386). Only the low-woodpile call can still fire. Neither plan nor HUD says so. This affects social_world_school Item 2 (heeded rate 391 of 826 all time; 81 of 235 in Nov-Dec).
4. **Judges on Du's social behaviour mostly fail their controls.** Guidance aligns judge: retired (D-0600, commit 11c99320; two-step gemma failed too, F-7344). Social-cognition refs_earlier: retired (D-1533). Stance-compliance judge: rough flag only, gate read by hand (D-0597). Visitor stance judge: agreed with the code check on 10 of 20. Challenge scan: recall very low (F-7083). Self-clash pole gate: 3 of 6 false on unrelated pairs (F-5848). The shared hard problem is that small local judges score words, not behaviour. No plan has solved it.
5. **A result that answers another plan.** F-6840 (ask-back rewording: 15 of 100 asked, no added facts) and the ask_back machinery are the nearest ready asker for D-1430 and ask_what. F-7243/F-7344 (gemma step 1 calls every scene echo concrete) is a warning for any judge planned in common_ground or challenge read-outs. F-6370 / F-7563 (word and negation rules find 0 of 12 real tensions) also applies to common_ground's lexical rule (F-5645: lexical echo read as uptake).

---

## 1. guidance_learning (plans/guidance_learning.md, card: partial)

**Meant to do.** Make Travis's guidance stick: remember what he said, turn lessons into revisable beliefs, let them bias (not bind) behaviour, and prove learning by behaviour change.

**Does now.**
- Episodic route on the human path: code in `core/orchestrator.py` ~1050 calls `retrieve_founder_memories` (V).
- **Idle-thought founder recall is OFF**: `IDLE_FOUNDER_RECALL = False` (`nodes/inner_monologue_node.py:624`, D-0292/D-0310). It only logs `would_have_shown` rows. The plan's header, "What we have" and D-0141 text still read as if it is live. V.
- Beliefs: 246 rows (41 promoted, 192 tentative, 13 superseded). Last integration row 12-13. V (`data/guidance_beliefs.json`, integration log).
- Read-back on (`GUIDANCE_READBACK_ENABLED = True`); injection log 3274 rows, 147 on 12-20. V. Self-domain beliefs cannot match on internal cycles (F-6850, not re-checked: U).
- `guidance_quote` switch on. V. Contradiction scan off (U this time, plan and F-4344 say so).
- Behaviour-delta judge retired; `ALIGNS_TWO_STEP = False`. Its shadow log stops 12-18. V.
- Social-cognition probe (sleep sweep) still running; last row 12-20. V.

**Tests and results.** Uptake of recalled items 86% taken up, 1 of 150 contradicted (F-2111; not a behaviour measure). Judge positive control failed (F-5873). Gemma two-step failed blind scene echo 0.53 vs bar 0.20 (F-7344). Social bar v3 below bar (F-3349), refs_earlier dropped. Pole gate new prompt still 3 of 6 false (F-5848).

**Open.** J-3545, J-3549 (open, gated on rows), J-5111 (founder). The plan-state `next` is stale: J-6187 and J-5141 are done; J-3551, J-4458, J-4471 and J-3444 show status done in the live queue although the plan lists them as waiting (J-3444 has not_before 12-26 and status done: check which is right). Pole gate log holds 2 rows. Soft self-critique gate not built. Behaviour effect of the whole pipeline is unmeasured and now has no instrument.

**Hard problem.** Showing that a belief in the prompt changed behaviour, when the model that reads the belief echoes it. As framed (a judge scores text for "aligns") it has failed every control; D-1279's defeater is met and D-1564 folds it into the D-0141 read, which rests on an idle route that is now off. Not unsolvable, but it needs a behaviour measured in deeds, not a text judge.

**Overlaps.** common_ground (child), challenge_comes_back (reuses quote and recall), knowledge plan (belief description), D-0141 recall.

## 2. peer_correspondence_plan (plans, card: live)

**Meant to do.** Give Du real others: letters from different models, company and challenge, letterbox in the garden, without sycophancy or voice capture.

**Does now.** Peers deliver (6 outcome rows 12-13..12-20: 4 sent, 2 refused for size before the J-6221 fix, which is merged: commit 8a711dd9 is in HEAD). Notes path working (log: lovelace read 19 of 19 letters into notes). V. Switches `peer_notes`, `peer_wall`, `letter_context` are **on**, so the plan-state line "peer_notes built, switch off (J-5637)" is stale. V. `PEER_REPLY_LATCH_WIDE = "shadow"`. V.

**Tests and results.** Buddha challenge letter evidenced (F-0631). Marcus mixed letter disagreement decorative (F-1237), fixed (J-1127). Gate 2: two post-fix challenge letters (10-09 honoured, 11-13 flagged not honoured), needs a third; J-5442 waits for row 16, thread has 15 and the last marcus row is 12-01. V. Peer notes first version lost all but the last part (F-7052), fixed by one section per part (ccf8d57f, merged). Darwin delivered after real token count (F-7515). Smith copying 12 of 66 (F-6570).

**Also seen.** Marcus on :11439 produced garbage text (non-Latin ratio 0.14 to 0.20) and 600 s timeouts repeatedly on 11-30 (`data/peer_letter_quality_log.jsonl`). This probably slows gate 2. V for the rows, I for the link.

**Open.** J-5442, J-5637 (now about reading, the flip is done), J-2559 (self_other_delta: 3 rows, all 12-01, nothing since although the flag is True), J-5703 (7 of 30 latch rows, none since 11-22), J-2138, J-3376. The doc's "What we have / What we need" sections and its 09-10 header are months old. Success criteria 4 to 6 (no sycophancy, relationship over time, downstream bleed in dreams) have no recorded read: U.

**Hard problem.** A relationship needs both sides; Du's side has stopped. The plan measures the peers' letters (stance, coherence) while the missing part is Du writing back. Solvable: ask him who, or name the owed friend at the reply moment.

**Overlaps.** social_world_school (reply path, peer_model), judgement_visitor (new peer), letters_to_travis, ask_what / self_asking, dreamer and Ramses hubs.

## 3. social_world_school (plans, card: partial)

**Meant to do.** Deepen a healthy domain: a model of each peer, a looser world-call to movement link with measurement, school paced by score, warmth per exchange.

**Does now.**
- Item 1: `core/peer_model.py` wired; `PEER_REFLECTION_RECALL_LIVE = True`; `data/peer_models.json` frozen at 11-04; `peer_reflection_quality_log.jsonl` never created; injection log 1 row (09-06). Built and starved. V.
- Item 2 measurement: built, silent since 12-02 (see cross-plan 3). Latch: the plan says 0% built; a broader destination parser now exists (`_move_dest`, `_DEST_*` in `inner_monologue_node.py`, used by the dispatch move hand) beside the old fixed-phrase latch. V that the code exists; U whether it covers "heed the storm".
- Item 3: composition four-rung ladder is in master (`core/composition.py`, J-3250); maths ladder now to level 40 (`core/math_drill.py`, D-1379; Du at level 13 on 12-18); `PRACTICAL_FIRST = True`. V. No re-read trigger on a low essay score found (grep of `essay_lesson.py`): I, not built. Nature pacing by score: U.
- Item 4: not built; `warmth` is a reserved unread field (`core/peer_model.py:175`). V.

**Tests and results.** Maths levels 10-12: 89 rows all correct (F-6118). Latch shadow 2 of 7 strict (F-6627). Nature early read not a verdict (F-7323). Heeded rate decision GO at 0.342 (J-0067).

**Open.** J-3359, J-4873, J-3375 (720 live hours), J-3513 (founder design call), J-3704, J-5703. The doc body is badly stale against code (levels 1-6, maths, latch, Item 3 "0%").

**Hard problem.** Every Item 1 reading depends on Du replying to peers, which he has not for 7 weeks. Item 2's question (does the world pull him out?) cannot be answered while the calls are switched off indoors; the plan needs to decide whether earned-only replaces world calls (then close Item 2) or whether a call through glass is earned.

**Overlaps.** peer_correspondence (writer side, D-0395 one-way contract), factory-flow `earned_only`, school/nature/practical plans.

## 4. ask_back_live_trial (staged, card: designed)

**Meant to do.** Switch on a reworded "how do I know this" question after some thoughts for 14 days, with pass, kill and defeater lines; founder reads 30 asks.

**Does now.** Nothing live. Switch `ask_back` not in `data/flow_switches.json`; `data/ask_back.jsonl` does not exist; seed hook present at `inner_monologue_node.py:4488`. V. Whether `ASK_SYSTEM` still holds the old wording: I (plan and J-5899 say so; I saw only the declaration line, not the text).

**Tests.** Old wording failed all three limits (asked 99 of 100, F-6755). New wording met them (15 of 100, F-6840, Claude's hand labels, one model, 100 stored thoughts).

**Open.** Three founder questions in section 8 since 12-11/12. No job holds the wording swap or the flip: J-5899 is done. So it can sit for ever. I.

**Hard problem.** 30 asks is small, and "no readout" means the only evidence is whether a look or deed follows, which also happens without asking. There is no control arm in the plan, so "some rows followed by a look or deed" passes almost by default. That pass line is weak as framed.

**Overlaps.** own_act_grounding s.8 (parent), ask_for_the_missing_argument, ask_what, self_asking, D-1430.

## 5. challenge_comes_back (staged, card: live)

**Meant to do.** When Travis contradicted a held self-claim, bring his whole words back to idle thought a day later, with his name, as something to weigh.

**Does now.** Switches `challenge_keep`, `challenge_show` on; `keep` called from `core/self_implication.py:251`; seed part called from the idle node. V. **Never fired:** `data/travis_said_to_weigh.jsonl` does not exist; 11 scan rows since 12-09, all False. V. So it is wired but has done nothing.

**Tests.** J-6080 (F-7083, Claude's labels): scan true on 13 of 451, 9 real; 14 clear challenges missed in a 61-row sample.

**Open.** J-5830 (read offers at 10 rows in `travis_said_offers.jsonl`; at this rate months or never; the plan says "3 stored rows"). Section 5's wrong-if test cannot run with no rows.

**Hard problem.** The trigger is the weak part: the scan only looks at 14 held self-claims, so most pushback is not a "contradiction" to it. Widening the trigger (or hand-marking, or a sleep-time pass as section 3 suggests) is needed; more waiting will not help.

**Overlaps.** guidance_learning (quote path), noted_insights matcher, common_ground (corrected status is the same event seen another way: its objection cue could feed this).

## 6. common_ground (staged, card: shadow)

**Meant to do.** Per exchange, record which claims were said, accepted, corrected or merely not objected to, so silence does not harden into agreement. Read by nothing.

**Does now.** Both flags True (`COMMON_GROUND_SHADOW`, `COMMON_GROUND_LLM`). V. The doc header and section 4 still say "flag OFF". Lexical log: 37 rows 11-21..12-18; claims du_inferred 256, user_said 91, failed_to_object 33, both_accepted 1. LLM log: 5 rows 12-11..12-18, agreement with lexical 0, 2, 1, 0, 0 claims out of 1, 6, 2, 2, 2; none labelled. V. (I read `agree_with_lexical` against `labelled` as agree-count and claim count: I.)

**Tests.** 95-exchange replay 14.5% failed_to_object; 7-row read agreed 1 of 3, rows all farewells (F-5645). The lexical rule is not usable for the status it was built for.

**Open.** J-5586 (10 LLM rows; 5 so far; rows only come when Travis talks). No planned reader after the comparison, and `corrected` never fired in the lexical log. The first call took 1520 s latency, later ones 12 to 25 s.

**Hard problem.** "He did not object" versus "he had no reason to object" is not visible in one reply. It can be labelled, but with about one human turn a day the data is too thin to validate anything soon.

**Overlaps.** guidance_learning (parent), self_other_delta, social_cognition_shadow, challenge_comes_back. Four separate shadow instruments read the same human exchange; none reads another.

## 7. judgement_visitor (staged, card: designed)

**Meant to do.** A monthly new correspondent who has read some of Du's thinking, asks him to explain himself, challenges at least once, judges nothing.

**Does now.** Offline only: `core/visitor_shadow.py` exists, imported by its test only; 20 letters in `docs/reviews/J-5719_visitor_shadow_letters_hand_read.md`; `data/visitor_shadow/` absent. No delivery path. V.

**Tests.** Code check 18 of 20, stance judge 8 of 20 (F-6830). Tension-pair picker: current rule 0 of 12 real tensions, embeddings 1 of 12, gemma-26B 2 of 7; none met the 50% bar (F-7563, J-6370, Claude as single labeller).

**Open.** Founder hand read of the 20 letters; J-6370 suggests dropping the "possible tension" claim from the letter. The doc's "What we need: build P0 (J-5582)" is stale: J-5582, J-5719, J-5251 are done. D-0858's two-family grading: only the falcon stance judge was recorded as run: U for the second family.

**Hard problem.** Finding a real tension between two of his own passages; real ones look rare in his text. A letter that asks about returned-to passages without claiming tension is solvable now.

**Overlaps.** peer_correspondence (unbuilt challenge ideas, stance judge), decoupled judge, judgement_docket.

## 8. travis_in_the_world (staged, card: built)

**Meant to do.** Travis has a place and a body; deeds happen where he is; Du perceives only what reaches him; a map to walk; scene gists.

**Does now.** Slices A, B, C merged (74b311fa, 86df6af4) and `NASCENCE_TRAVIS_BODY = "1"` is at launcher line 350. Slice D (c6266c9d, scene gists) is **not** merged. V. The plan-state "restart owed": Du was restarted 12-19, but I could not show the flag is in the running process. `data/companion_actions_log.jsonl` has no action after 12-12 08:29, only inferred leave/arrive rows; the last is 12-17 14:23 with window_s 1800, the old path that the body flag replaces (it may come from a non-live process, F-7547). `companion_state.json` has no `place` key, which fits "never walked". V for the files, U for whether the body is active.

**Tests.** `_test_J-5970_travis_body.py` and `_test_J-5971_composer_map.py` reported FAILS=0 (plan text; not rerun). Map checked headless only. No live use recorded. State is built, not confirmed working.

**Open.** Founder go on slice D; one live session with the composer map; confirm the flag at boot.

**Hard problem.** None deep. It needs Travis to use it. Unexercised is the risk (the 12-12 narration bug F-6952 was found only by use).

**Overlaps.** memory_levels (gists), ask_what (a second asker), earned_only (same "only what reaches him" rule), J-5967.

## 9. letters_to_travis (completed)

**Meant to do.** Du's letters to Travis actually reach him: a HUD view, farewell never consumes them, all pending reach the Executive.

**Does now.** All three in code: `/api/letters` (`hud/server.py:1695`), card in `hud/static/index.html:576`, delivery only when `input_type == "human" and founder_canon` with every pending body (`core/orchestrator.py` ~760). 181 files in `data/letters/`, newest 12-19. V.

**Tests.** 26 checks in worktree (plan text, not rerun). Defeater i fired once (24 letters overflowed the old window, F-6598), no change (D-1309). Defeater ii: `data/letters_views.jsonl` holds **one** row, 11-01. So the view was opened once, which by the letter of the defeater is not "never", but the plan's aim (Travis reads them) is thinly met.

**Open.** J-2355 (720 live hours, since about 10-19). D-1430 is listed under this plan but is about friend letters, not this one. Completed, with the reading half not confirmed by use.

**Overlaps.** peer letters (same mailbox UI), ask_back pattern.

## 10. peer_correspondence_company (completed)

**Meant to do.** Evidence record that the company half (7 correspondents, letterbox, effect harness in sleep) shipped.

**Does now.** Still working: letters delivered 12-18..12-20; Du fetched one and wrote a world question from Twain's letter on 12-20 (log); `data/peer_effect.jsonl` modified 12-20. V. But the record says "Du writes back" and he has not since 11-04, so the two-way half is currently not happening. There are now 8 peer folders (buddha added). Its "What did NOT ship" section (challenge half, D-0003 open) is wrong: D-0003 was ruled and both tracks built. V.

**Tests.** 2026-07/08 read: peer_share about 0.0004, no displacement (not rerun).

**Open.** None of its own; the text should be corrected.

---

## Gap check pass 1 (2026-12-20, second checker)

Labels as above. No tests run, no model calls. The HUD was read with a plain GET only (no `view=1`, so nothing was logged to Du).

### Corrections to the first pass
- **The pole gate, same-lesson check and contradiction scan no longer exist** (J-5807, commit 57a086e2, 12-09). "Contradiction scan off" and "pole gate 3 of 6 false, log holds 2 rows" describe removed code. J-3444, J-3551, J-4458 and J-4471 were closed as moot on 12-09. Plan line 172 and the F-4344 note are stale. V.
- **ASK_SYSTEM is the old wording** (now V, was I). See 15.
- **The 900-character letter cap is gone** from the Executive. See 21.
- **The world-call stop:** the flip time is 12-02 09:01, five hours after the last row. See 11.

### New findings worth carrying up
- **The letterbox is backed up.** `data/room_state.json`: flag up, the front letter (Darwin) delivered 11-25, 9 more queued. The queue keeps 12 and drops the oldest queued one on overflow (`core/sensorium.py` `deliver_letter`). Du fetches about three weeks behind. V.
- **None of the world call's own wording moves him.** See 12.
- **Reflection never gets the founder-memory block on recent human turns.** See 3.

### Items
1. **F-6850, self beliefs on internal cycles:** confirmed. `_best_belief` and `relevant_belief_with_id` set `selfy = mode in (reflective, existential, hybrid)` and drop domain "self" otherwise; the attention vector is computed only for human input (`orchestrator.py` ~823), so internal cycles pass None. The meaning-only matcher (J-5765) is inert (`QUERY_FLOOR = None`) and excludes self beliefs too. V.
2. **CONTRADICTION_SCAN_ENABLED:** the constant is gone; only a docstring in `guidance_behavior_judge.py` still names it. Scan retired (J-5807). V.
3. **founder_recall in live prompts:** yes for the Executive. `data/training/executive.jsonl` holds the block on every human row checked from 11-20 to 12-18; the route last logged 12-18 18:13. **No for Reflection:** 0 of its human rows in that span have it. Its block is inside the `w_identity > 0.3` branch and December human turns logged w_id 0.05 or 0.20. V.
4. **J-3444:** deferred to 12-26 on 11-26, released 11-30, then marked done 12-09 00:57 as moot (pole gate retired). `not_before` is a leftover. The plan text "deferred" is stale. V.
5. **J-3722** done 12-07 (v4 sweep, F-6452; D-1278 retired the v4 verdict). **J-5779** done 12-14 (two-step and six judge models, no pass, F-7243); its follow-up J-6187 failed blind (F-7344). **D-1279:** live wording stays; `ALIGNS_TWO_STEP = False`; D-1564 folds the question into the D-0141 read. **Knowledge overlap:** `docs/staged/knowledge.md` takes the guidance belief store (244 beliefs) as its first source; guidance_learning keeps the pipeline and judge, knowledge owns rating and linking. V.
6. **Success criteria 4 to 6:**
   - 4 (no sycophancy): only attention share is measured. `data/peer_effect.jsonl`, 633 rows 07-06 to 12-20: `peer_share` median 0.0006, max 0.005; `non_peer_share` min 0.995. No conformity probe exists (grep of core/nodes/scripts). So "not over-weighted" V; "not pulled toward approval" U.
   - 5 (relationship over time): threads and peer notes accumulate, but Du has not written since 11-04, so "he returns to them" is failing on the write side. V.
   - 6 (bleed into dreams or journal): no recorded read in `docs/findings.jsonl`. 88 of 1210 `dream_log.jsonl` rows contain a peer name, but the names also come from books (Darwin), so this proves nothing. U.
7. **Marcus:** all 9 degenerate or timeout log lines are dated 11-30; he delivered on 12-01. No letter since is the silence back-off: 2 unanswered, gap 8 days doubled to the 30-day cap, so next due about 12-31. The garbage does not explain it. J-5442's third letter waits on that date. V.
8. **self_other_delta:** the hook is right. It writes only when a correction cue or social spike is present (`is_guidance` is never passed). All 22 December human cycles log `Δsoc=0.00`, and 0 of 18 founder turns since 12-01 hit either cue list. Zero rows is expected. V. So J-2559 will not fill unless Travis corrects him.
9. **Section 11 and G6 to G9 against code:**
   - G6 witness-not-steer: in the persona prompts (`core/peers.py` ~365, 496, 504). V.
   - G7 silence allowed: prompt line ~380 and the silence back-off ~1478. V.
   - G8 no privileged peer memory: 0 of 184 `origin='peer'` fragments are protected; mean importance 0.2 against 0.26 for all. V.
   - G9 kind peer not a validation machine: "no flatterer" lines in the persona prompts. V.
   - These are prompt wording and storage. The **behaviour** check has never run (J-2138 open, injection log 1 row).
   - Section 12 extras: no anonymisation audit mode and no salience cool-down found (only the 6 h degenerate skip and the back-off). Section 11 borrow 1 (measure conformity) not built; borrow 2 (peers named) holds. V by grep.
10. **social_world_school history:** read lines 1 to 420 and the last entry in full, the heading of each entry between. It is mostly a chain of about 40 gate re-checks of the G6-G9 reflection check that never ran: the injection log stayed at 1 row. It adds one result the first pass lacked: **F-1345, in 15 of 15 replays with real peer letters as the query, no `peer_reflection` fragment reached the trail**; the same peer's own letters crowd it out. D-0220 ruled leave it. So Item 1 is starved two ways: no replies to make new reflections, and recall that does not surface the old ones. The open carrier is J-2138. V for the text; the replay was not rerun.
11. **earned_only:** `data/flow_switch_log.jsonl` has it true at 12-02 09:01 (F-6559: one batch of 33). Last `social_moves` row 12-02 03:55. Du shut down 08:26 and next booted 12-03 02:11, so every boot since has had it on. 826 rows before, none after. J-5386 was only closed on 12-12. Cause is still I (no before/after run), now strong.
12. **"Heed the storm":** ran `_move_dest` and its regexes, lifted by AST from the current file. It returns empty for "heed the storm", "go out into the storm", "go out into it", "go out into the weather", "go out under the stars", "walk out into the wind", "go and stand in the snow", "go out". `no_garden_default` is on, so an empty destination means no walk. So the parser does **not** cover the world call's own wording. V for the parser; the classifier that labels a thought as a move was not run.
13. **Item 3 pacing:** not built. `nature_study.py` keeps a score history that nothing reads for difficulty; `suggest_reread` ranks by interest overlap times staleness, not score; `school._extend_program` rereads at random 20 percent. Only the composition and maths ladders pace by score. V.
14. **Live-hour accrual** (computed with `job_gate` from the heartbeat log): J-3359 219 of 720 h; J-4873 219 of 720; J-3375 532 of 720; also J-2355 630 of 720. V.
15. **ask_back:** `ASK_SYSTEM` in `after_thought_ask_back.py` is the old "how I come to know it" wording; `docs/lab/J-5798_replay_v2.py` holds the new one (the one that scored 15 of 100). The swap is not done. P-0152 and P-0153 are registered DORMANT; P-0152's note "not yet run against a model" is out of date. V. The test script was not run (read: fake model call, temp paths).
16. **challenge_return.py:** `AGE_S = 86400` (24 h), `MAX_OFFERS = 3`, cooldown, floor and no-repeat from `noted_insights`. Offered wording: "On MM-DD Travis said to me: <whole message>. I can weigh it. He may be wrong, I may have misread what he meant, and I need not settle it." The offer is counted before it is shown. Matches the plan. Store and offers files do not exist, so never fired. V. Test not run.
17. **common_ground fields:** `agree_with_lexical` = number of claims where the model's status equals the lexical one; `labelled` = number of claims the model gave a status. The first pass read it correctly. V. Hermetic test not run.
18. **judgement_visitor:** the second grader family was **never run**. D-0858 and the persona doc section 3 require two graders of a different family from the writer, and a letter passes only if both find friction. J-5719 (`docs/lab/J-5719_data/grades.jsonl`) used one judge (falcon3) plus the code check. Persona doc read whole: it is superseded and folded into `judgement_visitor`; its wall canary spec asks for a full simulated month, while the built test is only the structural half (no other module imports or reads the visitor; grep confirms that still holds). V. Test not run.
19. **travis_in_the_world:** PID 50892 has `NASCENCE_TRAVIS_BODY=1` (read from the process environment). `du_composer.py` was started 12-19 14:08. So the flag is live; V. Whether the map works for a person is unused and U. The 12-17 14:23 leave row: Du was down that day (no log lines), so a non-Du process wrote it; F-7547 says any import of `core.companion` could, which script was never established, and the path is now fenced (J-6384).
20. **Slice D** (c6266c9d, branch `claude/cool-torvalds-62b688` only): behind `NASCENCE_SCENE_GISTS` (off). Adds `core/scene_gist.py`: per moment a "snapshot" fragment from earned percept rows, up to 10 boxed into a "scene" fragment, linked to Du's thought and the percept moment, built at sleep. The first-person telling is an empty seam (`write_scene` returns None), so a scene today is the percept lines joined. V for the code read; the two Travis tests and the slice D test were not rerun.
21. **letters_to_travis:** `GET /api/letters` returns 200 with 294 KB but took 55 s (a 25 s try timed out), on a HUD running since 12-13. The card was **not** opened in a browser on purpose: opening it logs a view and tells Du that Travis opened his letters, and would spoil the defeater count (1 row). The 900-character cap: `executive_node.py` now shows each letter whole (J-4961), no conflict with the no-cut rule; the plan line 51 is stale, and `letters.py` `EXECUTIVE_LETTER_CAP` is a dead constant. Reflection also adds the body whole. V. 26-check test not rerun.
22. **peer_correspondence_company:** recomputed (see 6): peer_share by month 07 0.0044, 08 0.0004, 09 0.0019, 10 0.0006, 11 0.0003, 12 0.0001. No displacement holds. Letterbox flag in code: `deliver_letter` raises the flag or queues (12 max); `fetch_letter` promotes the next and keeps the flag up; the garden and study views show the flag; only fetch empties it. V.
