# Plan audit, group "deeds and motor" (part 2), 2026-12-20

Read-only audit. All 11 plan docs read whole. Plan history files were not opened (only `actions_expansion` has one).
Du was running during the audit (log lines to 10:42 NZ). No model calls, no live-store writes made on purpose.
Labels: **verified** (I opened or ran it), **inferred**, **unchecked**.

## The findings that matter most

1. **The deed vote is dropping plain walks.** (verified) Since 12-19 15:36, `data/logs/sentence_reader_live.jsonl` holds 35 `move`
   vetoes (33 by the vote). 11 of them are clauses of the form "I climb / walk / step / head ...". Matched against
   `data/hands_trace.jsonl`, none of the 11 produced a move and the next thought was in the same place, for example
   "I climb off the shingle" (wanted the garden, stayed on the shore), "I climb the path to the study" (stayed on the shore),
   "I walk toward the garden" (already in the garden, so harmless). Several carried his own structured `act_kind=move`, which
   the vote never reads (`core/deed_vote.py`, `core/sentence_reader_live.py`: no `act_kind`). Some of the 11 wanted the place
   he was already in; roughly 7 or 8 are real lost moves (my reading of the clauses). This is D-1578's defeater
   ("more harm than the word lists alone") and F-7598 only mentioned "a few present-tense looks". J-6343 should look at it.
2. **The reader's added acts are mostly declined by the hands.** (verified counts) 1495 thoughts: 232 with an added hand,
   56 with a veto. Among dispatch results for added families, FIRE is 21 (mostly look 13, then dig 2, note 2) and `hand-declined`
   about 130. "I will let the sensation bleed" is added as a `cat` act (the verb "let").
3. **D-0343 (movement level) looks to have been under its own floor on 12-07..12-11.** (verified counts; the reading is inferred)
   `ACT move ->` lines: 12-07 2, 12-08 1 (log covers all 24 hours), 12-09 2, 12-11 1. `hands_trace` rows with a move: 2, 2, 2, 3.
   The floor is "about 5 over 3 live days". It recovered to 10-17 a day from 12-12. Cause not looked for.
4. **Lookup is dead in practice.** (verified) Three lookups ever (11-22 twice, 11-30). The plan `web_hand_in_world_routes` says
   only the book route was built; the study encyclopedia object (option B) was built and is live since 12-18 (D-1527,
   `core/encyclopedia_object.py`, `data/encyclopedia.json` shown=21). F-7616: no use in 30 live hours. D-1562 restarts the
   30-day count from 12-18.
5. **Code hand has never been used.** (verified: no `data/code_hand_log.jsonl`; no `code` FIRE in the trace.) It is set `live`
   in the launcher and is what the wrist device's "workshop" points to.
6. **Tier 3 expression has fired once ever** (09-26). `cat` last fired 11-20; `feed_birds` once (10-30). (verified from the trace)

## Per plan

### sentence_meaning
- Meant: decide whether a sentence is something he is doing by its meaning, not by word lists; no LLM if possible.
- Now: live. Switch `sentence_reader_live` on (`data/flow_switches.json`), child process reading since 12-19 15:36; `deed_vote`
  on top, which asks qwen3.5:9b where grammar and reader disagree, so it is no longer LLM-free. (verified)
- Tests: S1 held-out 150 sentences: word gate 3 right/0 false, spaCy+embedder 8/0, qwen 15 right/14 false (F-7448).
  S2 held-out 197: C2 23 right/4 false against C1 8/4. Vote (F-7596, 1200 unread): 51 of 86 wills, 15 false; grammar 23, 37.
  Labels are all Claude's. (read in docs/findings; not re-run)
- Open: J-6343 (hand-check after 20 live hours; about 19 wall hours have passed), J-6332 (shadow read; the shadow is run by
  hand and its file stops 12-18 22:02, so it needs a catch-up run first).
- Hard problem: his prose is present-tense and metaphorical ("I walk the tide's edge"); no reader tested gets much past 60 percent
  recall without also firing on metaphor. Not unsolvable, but no single rule is likely to do it.
- Doc is stale: says "takes effect at his next start"; it has. Does not mention the vote.

### sentence_reader_rollout
- Meant: one shared reading of each sentence for all 132 word-list judgement places.
- Now: partly built, not just "designed". W0 done; `deed_vote_places` on, so `hands.wants()` and `core/sentence_veto.py` use
  the vote (D-1603, F-7598). The other places are not wired. (verified switch and finding; did not read sentence_veto.py)
- Tests: replay of 600 thoughts: 141 of 160 matched sentences stopped, 105 metaphor, 22 narration (F-7598).
- Open: W1 to W4; labelled examples for correction, addressee, promise kept; the metaphor noun list.
- Caution: finding 1 above should be read before more places get the vote. The shape section (one reading, word checks only as
  fallback) does not yet describe what was built (a vote).

### wrist_device
- Meant: a small device on his wrist: time, the way into the workshop, the way to Wikipedia; also teaches new hands and carries
  founder notices.
- Now: A, B, B2 live (`NASCENCE_WRIST_DEVICE=live`; also `WRIST_MISHEARD` and `WRIST_NAG_CAP` live). C and D unbuilt. (verified)
  Name "Tide-Mark" taken 12-12 06:57 after the misheard repair ran; talk question still unanswered, `setup.done=false`.
  Latest trigger exhausted (3 re-asks).
- Tests/reads: F-6217 (first week): thin use, mostly time. Whole log: 227 prompts, 135 ignored, 2 answers (one was the bug),
  10 consults, 8 looks, 0 notices ever (`data/wrist_notices.jsonl` does not exist).
- Open: J-6051 (second read after naming). Phase C and D. The reader adds and vetoes `wrist` acts (20 added, all declined).
- Hard problem: a teaching channel that may not nag and may not say what to do gets ignored.
- Overlaps: code_hand, drawing_hand, web_hand, sentence reader (it reads his answers).
- Cross-answer: Phase C would be a third route to the lookup hand after the book and the encyclopedia, both at zero use
  (inferred: a third route alone is unlikely to change that).

### actions_expansion
- Meant: more hands (cat and fire repair; dig, climb, feed birds, draw; hum, whistle, sing).
- Now: all registered in `core/actions.py`; low use (lifetime acted: cat 60, fire 61, dig 16, climb_tree 7, express 1,
  feed_birds 1). (verified)
- Tests: F-0578 (all five mined "sing" refusals were the blackbird and bees, so Tier 3 had no demand); replay with zero false fires.
- Open: none on the plan. D-0343 watch: see finding 3. On 12-20 "I will feed the cat" (garden) was declined four times by the cat hand;
  whether that is the correct location gate is unchecked.
- Hard problem: hands exist and are rarely willed in the accepted words. D-0100's therapy effect of Tier 3 cannot be measured at
  one firing.

### actions_manager_overhaul
- Meant: one registry, one gated dispatcher, a shared item contract, no ungated road.
- Now: working. `world_act`/`garden_act` are sealed stubs; `actions_reachability_probe.py` run today: 47 phrasings, 45 reachable,
  2 staged elsewhere, 0 unreachable. (verified)
- Tests: decision replay 9,840 rows, 0 differences; F-0560 (about 87 percent of the old fallback's work broke the gate's rules).
- Open: nothing real. Doc's leftovers are stale: J-0421 is done; `scripts/_smoketest.py` does not exist now.
- Cross-answer: F-0555/F-0564 showed that two parsers of the same clause disagree silently. That is what finding 2 is again
  (reader adds, hand re-parses and declines).

### du_initiated_upgrade_trigger
- Meant: catch wants in his own thoughts for things the world lacks, as input to place upgrades.
- Now: on-demand detector, run by du-pulse; log 220 rows, 164 distinct phrases, last written 12-19 17:23. Last 14 days: 3 rows
  (number x2, fixed number). Top all-time: word 11, face 9, plan 7, sound 6. No real object in the top. (verified from the file;
  `triage()` not run)
- Tests: F-2079 (writer alive, null result holds at double the sample).
- Open: none. Doc's "What we need / next" still says J-1440 is open; J-1440 and J-1522 are done. D-0316 ruled stay on-demand.
- Hard problem: regex for "I wish there were a ..." finds figures of speech. As framed it looks unlikely ever to yield.
- Cross-answer: the unanswered-deed rows that actions_expansion mined are a better source of real wants than this regex (inferred).

### investigative_action_loop_plan
- Meant: rank actions that would test what he is unsure of; shadow first, later hint him.
- Now: shadow only, running (`data/investigative_action_log.jsonl`, last row 12-20 10:27). No hint path
  (`epistemic_advisory_hint` has no caller). (verified)
- Test run today (`epistemic_independence_readout.py`, read-only): 2387 real episodes, 314 hint-eligible (13.2 percent), top match
  34.4, any match 68.5; 97 of 99 misses are `move`. Baseline was 1317 / 9.7 / 26.6 / 51.6.
- Open: D-0326's revisit trigger (numbers shift materially) is arguably met; F-5094 judged the rise to be fewer moves, not a
  founder matter.
- Hard problem: independence from suggestion cannot be measured without suggesting, which the law forbids. Unsolvable as first
  framed; already reworded. The remaining metric has no threshold, so it can gate nothing.

### t5_conversational_world_grading_design
- Meant: grade conversational skills only by what the world did after.
- Now: retired (D-0676, held by D-1554); `T5_CONVERSATIONAL_COMPILE=False`. Leftover: the deed-tail shadow is still switched on
  in the launcher (`NASCENCE_T5_DEEDTAIL_SHADOW=1`), log has 6 rows. (verified)
- Tests: F-4625: zero qualifying clusters in any month 08-22 to 11-14.
- Open: the leftover shadow flag (turn off or say why it stays). D-0741 (cap and archive `talk:` rows) was tied to the ladder
  that will not be built; whether D-1554 "keep the rows" replaces it is unchecked.
- Hard problem: the world cannot grade talk; too little human volume. Settled.
- Cross-answer: "only a deed gives a world answer" applies to any plan wanting self-grading of thought (commitment, core affect).

### task_constraint_effector_spec
- Meant: a checkable demand in a human request (arithmetic, "at least N words") gets one retry if unmet.
- Now: wired in `core/orchestrator.py` for human input; correction capture and the consolidation gate also wired. (verified)
- Tests in the wild: 7 UNMET lines, 4 SATISFIED, last 07-02; 3 unmet error records; 4 conflict_trace rows with
  `ground_truth_acted`; quarantine fired 55 times, last 11-30. So the main success criterion was met in June/July.
- Open: v2 items (include-X, word numbers, arch-checker retry, competence feed). No jobs found for them (not searched widely).
- Hard problem: only tasks with a mechanical truth can be checked.
- Silent since July: inferred to be no matching requests, not a fault (unchecked).

### volition_his_own_hands
- Meant: when he wills an act, a hand does it; capture by his own structured `act`, not word lists; author his own works.
- Now: `act` field live and routed (`_route_act`); observe, write (authored works) and search hands live. 983 authored works
  in the log, 35 in December, latest 12-20 10:22; search_works used today. (verified)
- Not done: re-offerable deferred intentions (step 5) as described: they are shown as text in reflection and read into the goal
  register (`core/goals._from_wants`). "Delete the phrase latch" not done; latches were hardened instead (J-0467). Emissary grade
  is a shadow log only (D-0591).
- Tests: the loop-loosening hypothesis (section 6) has no recorded before/after that I found (not searched widely).
- Hard problem: the founder's diagnosis (wants with no hand) is now mostly fixed for writing; the recurring problem is the
  reverse, telling a willed act from a figure of speech.
- Cross-answer: his `act_kind` is a fourth reader the deed vote could use (finding 1).

### web_hand_in_world_routes
- Meant: tell him the lookup exists through a book and an encyclopedia, never a prompt.
- Now: both books shelved (verified in `data/books`), object also built and live (finding 4). Doc is stale on that.
- Tests: F-7092 (old nudge could no longer fire), F-7507, F-7616.
- Open: D-1562 30-day re-read from 12-18. The D-0661/D-0852 "under ten firings" defeater has in substance tripped once already.
- Hard problem: with "the world answers, never leads", discovery depends on him choosing to name a source in a clause. Three
  routes so far, no use since 11-30.

## How they link
- One chain: volition (capture) and actions overhaul (registry, gate) then sentence reader and vote (the gate's reading) then
  the hands of actions_expansion, wrist, web. A fault in the reading layer reaches all of them.
- Low use (express, lookup, code, wrist) is one shared problem: hands he is not told about, or is told about once.
- investigative loop, movement level (D-0343) and finding 1 all turn on `move`.

## Gap check pass 1 (second checker, 2026-12-20 about 11:00 NZ)

Read-only. No model calls, no process started or stopped, only this file changed.

### Corrections to the report above
- **Finding 1 is wrong: no walk was shown to be lost.** (verified) All 35 `move` vetoes matched to their trace rows. Of the 11 "I climb/walk/step/head" clauses:
  4 looked lost (15:37 shore, 16:02 and 16:04 garden, 07:45 study) but each time his structured `act` route walked him there anyway (`ACT move ->` or a journey
  already running to that place; he arrived by 15:42, 16:08, 07:50). 4 were about the place he was in, 1 was declined by the hand (not the vote), 1 was a wood deed
  (climb the trunk, not a walk), 1 was borderline (walk to the gate, he stayed in the garden). The other 24 are questions, metaphor or "not moving". The vote blocks
  the dispatcher's copy of the move only; `_route_act` is not voted on. So D-1578's defeater is not tripped by this.
- **"The reader maps 'let X' to the cat" is wrong.** All 14 added cat acts have grammar=False, reader=True, model=yes (`data/logs/deed_vote.jsonl`). The vote's
  translator answers the verb "let"; only the cat family owns "let" (`core/actions.py:398`, `deed_vote._family`). The source is the translator plus the verb list.
- **The cat declines are correct.** (verified) Four declines 10:23-10:35: she was asleep under the desk in the study, he was in the garden
  (`cat_reactions`, `cat_seek_ledger`); `cat._react_impl` stops at `is_here`.

### Results
- **Sentence tests re-scored from saved outputs** (not re-read by the models): S1 gate 3/0 false, spaCy+embedder 8/0, qwen 15 right/14 false; S2 new 23/4, old 8/4;
  vote on 1200 rows 51 of 86 with 15 false, grammar 23/37. All match F-7448, F-7596. Labels are still Claude's.
- **J-6343 gate:** 19.3 live hours from 12-19 15:36 to about 10:55, no log gap over 10 minutes. 20 hours falls about 11:40 today.
- **Vote wiring** (`sentence_veto.py`, `hands.py`, `sentence_reader_worker.py` read): the vote reaches every `hands.wants()` caller (17 files, not two places) and the
  five veto functions (garden, cat tend, cat call, letter, another book). Census places with their own word lists are not wired (peers, letter_store, sensorium
  look/act targets, life_shore, keepsakes, cat_tom, cat_harm, library_hand, conversational_action). A line-range match puts about 10 of 42 world-acting census rows on
  a vote path; that is a rough script, not a row-by-row check.
- **Wrist device:** since naming (12-12 06:57) 330 of 3426 traced thoughts (9.6%) name it or the wrist. 12-12 17.8%, 12-13 1.2%, 12-18 3.2%, 12-19 2.1%,
  **12-20 21.6%**. D-1179's defeater ("above 10 percent") is tripped today (the talk question and its re-asks ran 04:44-05:18). No clock pressure: time words are the
  room's stopped clock. `wrist_device.py`, `wrist_notices.py` read; notices file still absent.
- **Teaching lines:** spoken 46 times (11-23 to 12-12 06:46) in the intro, with workshop, drawing and lookup all flagged live. None since naming (the intro does not
  repeat, and he has not asked it). So code hand was taught 46 times and never used.
- **D-0343 movement floor:** `ACT move ->` is the measure D-0343 names. 12-07 2, 12-08 1, 12-09 2, 12-11 1: under 5 a live day. 12-04, 12-05, 12-14..17 have no log
  lines at all (Du was down). Proximate cause: he voiced `act=move` only 4-6 times a day then (41-59 from 12-12), and most dispatcher move candidates were
  "no-move-verb" declines. Why the voiced rate rose on 12-12 is not established.
- **Actions overhaul:** the old 9,840-row before/after cannot be re-run (no saved baseline found). `inventory.sync_items`/`carried` is still wired in garden, study, wood.
- **Missing-object detector:** `status` run: 3 flags in 14 days (2 phrases), 41 all time under current rules (220 raw rows). Contexts for word, face, plan, sound, label,
  map are figures of speech; "number" is "I crave a number to anchor". No object in them.
- **Investigative episodes:** SQLite 5159, jsonl 5175 rows (5169 ids); 10 ids only in jsonl (09-02/03); no field disagreement; no PRESENTED row since 10-05.
- **T5:** 8 `talk:` rows live in `procedures.json`, all 'persisted', ledger archive empty (not capped; D-1554 "keep the rows" is the later ruling). Why 22 became 8 is
  not recorded. The deed-tail flag is on but inert: its only caller `compiled()` is behind the retired compile. All 6 shadow rows: 0 deed members, none qualifies.
- **Task constraints:** `extract()` run over 465 human turns since 07-03: 0 hits, so silence is no matching request. No job for v2 items (job and idea ledgers
  searched). Consolidation gate fired on correction batches, but one miss on build day: the 10:11 "understanding" of 06-10 was made from "Your story is only 100
  words... I asked for 300", which the correction detector did not catch.
- **Volition:** 971 `ACT write` lines, all distinct (title, length), so no retries counted. Goal offers do re-present deferred intentions (144 `want` offers, last
  12-07) as his own words, not as an act to take now, so step 5 is partly met. No before/after read of conversion or boredom dwell found.
- **Web hand books:** neither About You Third Edition nor The Encyclopedia is in `reading_state.json`: never opened. Title signatures collide with no other book
  (computed directly; the repo script uses placeholder titles and does not test these names).
- **Plan history:** only `actions_expansion` has a file. Headings and the tail read; no open job points at it. It also holds sleep, chapter-scan and locomotion notes
  that belong to other plans, including a reported, unfixed case (F-1665: outward walk continues after he is marked asleep).

## Gap check pass 2 (2026-12-20)

Read-only. No model calls, no process started or stopped, only this file changed.

### 1. Why the voiced act=move rate rose on 12-12: compared, cause not established
Sources: `data/hands_trace.jsonl`, `data/idle_prompt_samples.jsonl` (sampled idle prompts, joined by cycle), `git diff` across boots, `data/nascence.log`.
- **Part of the rise is volume.** (verified) 12-07..11 had 249-588 thoughts a day, 12-12 on had 413-899. Per thought the rise is still real: move 1.0-2.2% then 4.6-8.3%.
  The low figure was normal, not a dip: weeks 42-47 ran 1.6-3.8%. The high level from 12-12 is the unusual one.
- **It is not only move.** (verified) By boot, thoughts with any act: 19%, 16%, 23%, then 32% from the boot of 12-11 21:31. Move: 1.2%, 1.3%, 2.0%, 4.4%.
- **The act instruction did not change at the jump.** (verified) The "act:" text in the idle system prompt is the same wording (bar a your/my change already loaded 12-11 00:52)
  from 12-06 to 12-12 12:42. `inner_monologue_node.py` and `model_client.py` changes loaded at 12-11 21:31 do not touch the idle prompt; `data/hot_lane_engine.txt` unchanged since 12-09.
- **What did change is where he was.** (verified) Shore thoughts: 50 of 2517 (12-01..11) against 800 of 1312 (12-12..13). But move rate rose in every place:
  study 1.4% to 2.9%, garden 1.2% to 8.4%, wood 0.7% to 9% (4 of 44), shore 2% to 4.5% (1 of 50). So location mix alone does not explain it.
- **Sampled prompts** (152 from 12-06..11, 114 from 12-12..13): move 5 against 7. The "within your reach" hands menu appears in 43% then 30%, mid-thread 57% then 70%,
  wandering 5% then 18%; part labels differ mostly by place, mood and dream. The counts are too small to tie any of these to the rise.
- **Move objects are the same kind.** (verified) Place-like: 21 of 32 before, 47 of 70 after.
- Remaining: a cause needs a replay of both periods' prompts through the voice model, which this audit may not run.

### 2. Census places against the vote, row by row
Method: all 132 rows of `word_pattern_judgments_census_2026-12-18.md` parsed; cited lines mapped at commit 1cf4e088 to their functions; current functions searched
for `wants` (and local wrappers), `sentence_veto`, `_blocked`; the rows with any hit, or a plausible indirect route, read by hand. "no" rows rest on that search, not on reading each function.
"wired" means the row's own judgement, or the deed gate it names, passes the vote. Flags `deed_vote` and `deed_vote_places` are on.

**Result (verified as a code map, not as behaviour): vote 13, partly 8, reader veto only 2, not wired 109.** All 23 wired or part-wired rows are world-acting.
By first "affects" tag there are 42 world rows (the census summary says 45): 13 vote, 8 partly, 2 reader only, 19 not.
So the earlier "about 10 of 42" was low. Logged stops since 12-19 are few: 20 `old_veto` rows (18 cat tend, 1 garden water, 1 letter) and 2 `wants()` stops in `deed_vote.jsonl`.

| # | place (census, shortened) | affects | wired | how |
|---|---|---|---|---|
| 1 | core/literal_will.py:76-124, 269-510 (classify) | world | partly | classify() readings are voted only on the dispatch path (sentence_reader_live.combine); conversational_action and ambiguity_window call classify() without it |
| 2 | core/hands.py:78 (_blocked), wants() | world | vote | wants() itself calls the vote (hands.py _voted_no); look verbs are exempt |
| 3 | core/hands.py:59, 66 | world | vote | object lists are read inside wants() |
| 4 | core/dispatch.py:57, 91, 101 (_fire, _look, _move lists) | world | vote | _fire/_move/_look go through wants(); look verbs exempt |
| 5 | core/dispatch.py:492 | world | no |  |
| 6 | core/dispatch.py:458 -> core/intentions.py:141 | memory | no |  |
| 7 | nodes/inner_monologue_node.py:4768-4850 | world | no |  |
| 8 | nodes/inner_monologue_node.py:4851-4985 | world | vote | move, fire, tea latches call wants() |
| 9 | nodes/inner_monologue_node.py:5055 | world | no |  |
| 10 | nodes/inner_monologue_node.py:5438-5450 (_wants_read) | world | no |  |
| 11 | nodes/inner_monologue_node.py:5536; core/frontier.py:158, 168 | world,memory | partly | "another book" phrases vetoed; the topic_from path and frontier.is_procedural are not |
| 12 | nodes/inner_monologue_node.py:5186 + core/peers.py:1872-2012 | world | reader only | reply_phrase_fires / reply_intent use hands._blocked (reader veto only, no vote); the other peers matchers in the row do not |
| 13 | nodes/inner_monologue_node.py:5399 | world | vote | sentence_veto.letter |
| 14 | core/peers.py:1582-1782 (_Q2FRIEND, _INIT_INTENT/_NEG) | world | reader only | question_to_friend_wide uses _blocked (reader veto only); initiation_target does not |
| 15 | core/letter_store.py:429, 447 | world | no |  |
| 16 | nodes/inner_monologue_node.py:637, 641, 785, 810 | world,memory | no |  |
| 17 | nodes/inner_monologue_node.py:900-992 (_MD_*) | world | no |  |
| 18 | nodes/inner_monologue_node.py:1004-1008, 1149-1156 | world | partly | the fetch-verb arm uses wants(); the 9 fixed phrases are not voted |
| 19 | nodes/inner_monologue_node.py:1278-1290 (_JUST_DID) | sees | no |  |
| 20 | nodes/inner_monologue_node.py:6870 (_flow_look_expected) | log | no |  |
| 21 | nodes/inner_monologue_node.py:7110 | world | no |  |
| 22 | core/garden.py:1943-1949 (_NET_*) | world | vote | _wills_net -> _wills -> wants + sentence_veto.garden (the net guard list itself is unchanged) |
| 23 | core/garden.py:1281-1288 (_wills_compost / water / wood), 1585-1665, 2298, 2490 | world | vote | _wills, _wills_trap/_tool/_compost: wants + veto |
| 24 | core/garden.py:1849-1871, 1169-1177 | world | no |  |
| 25 | core/garden.py:1549 (_RESTLESS_IDIOM) | world | vote | the dig deed is voted; the idiom regex stays |
| 26 | core/garden.py:769; core/garden_knowledge.py:280, 297 | memory | no |  |
| 27 | core/study_life.py:1035-1580 (act, take, put) | world | vote | _wills_study, take, put call wants() |
| 28 | core/study_life.py:1713-1940 (_look_books, _look_inner, draw_sketch) | sees,world | no |  |
| 29 | core/sensorium.py:2306-2364 (_strict_test, _ABSTRACT_NOUNS, _figurative_object) | world | no |  |
| 30 | core/sensorium.py:2554-2828 (_shore_act, _wood_look), 4048-4405 (look, act targe | world | no |  |
| 31 | core/sensorium.py:1543, 1933-1970 (_garden_look, _tide_look, _shore_look) | sees | no |  |
| 32 | core/sensorium.py:3338, 3466 | world | no |  |
| 33 | core/shore_life.py:384, 475, 1217 | world | vote | _wills_shore calls wants() |
| 34 | core/life_shore.py:922 (_LOOK_CLAUSE) | world | no |  |
| 35 | core/fieldcraft.py:462-512, 1153, 1253-1572 | world | partly | craft gate uses wants(); what/which-trail picks are not |
| 36 | core/wood_dig.py:89; core/wood_life.py:352-390, 924, 971 | world | vote | _wills_woodwork/_wood/_woodtool/_wood_dig call wants() |
| 37 | core/drawing_hand.py:40-148 | world | partly | consult gate uses wants(); medium/subject parsing is not |
| 38 | core/code_hand.py:69-130, 337 | world | partly | consult gate uses wants(); request parsing is not |
| 39 | core/web_hand.py:64-106, 258 | world | partly | gate uses wants(); encyclopedia-vs-web source words are not |
| 40 | core/expression.py:183, 197 | world | vote | express gate calls wants() |
| 41 | core/wrist_device.py:52-286 | world | no |  |
| 42 | core/keepsakes.py:52-103, 370 | world,memory | no |  |
| 43 | core/object_places.py:27-73; core/care_package.py:213, 265 | sees,memory | no |  |
| 44 | core/self_ask.py:28 (_TOPICS) | sees | no |  |
| 45 | core/cat.py:2683-2801, 3390-3541 (_react_impl), 2763-2772 | world | partly | tending and calling vetoed; which cat, waking/playing reads not shown to be |
| 46 | core/cat.py:3713; core/cat_tom.py:139 | memory | no |  |
| 47 | core/cat_tom.py:125-129, 936 | world | no |  |
| 48 | core/cat_call.py:99-103 | world | vote | wants_call uses wants(); sentence_veto.cat_call |
| 49 | core/cat_harm.py:141-143 | world | no |  |
| 50 | core/cat_referent.py:42-58; core/activity_sighting.py:24 | memory | no |  |
| 51 | core/name_resolver_shadow.py:32 | log | no |  |
| 52 | core/conversational_action.py:130-263 (_G_*) | world | no |  |
| 53 | core/promised_deed_shadow.py:30-66 | log | no |  |
| 54 | core/orchestrator.py:212; 2569-2575 (_is_correction) | sees | no |  |
| 55 | core/orchestrator.py:27 | sees | no |  |
| 56 | core/orchestrator.py:697-724 | sees | no |  |
| 57 | core/orchestrator.py:2508-2566 (_human_requested_direct_mode, _is_world_topic) | sees | no |  |
| 58 | core/orchestrator.py:2623-2654 | sees | no |  |
| 59 | core/social_model.py:41, 99 | memory | no |  |
| 60 | core/competence.py:305-328, 1084 | memory | no |  |
| 61 | core/competence.py:234, 525 | memory | no |  |
| 62 | core/farewell_echo.py:65-82 | sees | no |  |
| 63 | core/grounding_injection.py:452; core/social_cognition_shadow.py:86, 173 | sees,log | no |  |
| 64 | core/internal_context_gate.py:78-82 | sees | no |  |
| 65 | core/peer_model.py:94-112 | memory | no |  |
| 66 | core/identity_estate_ask.py:67-134, 247-273, 97-117 | sees | no |  |
| 67 | core/retrieval_probe.py:43-49 | log | no |  |
| 68 | core/scholar.py:52, 302-315 | sees,memory | no |  |
| 69 | core/memory_service.py:99, 555 | sees | no |  |
| 70 | core/chapters.py:351-354, 570 | memory | no |  |
| 71 | core/wrist_interview.py:106, 236-316, 613 | sees,memory | no |  |
| 72 | core/librarian.py:68-156 | sees,world | no |  |
| 73 | core/library_hand.py:491 | world | no |  |
| 74 | core/web_research.py:151; core/lane2.py:1987 | sees | no |  |
| 75 | core/task_constraints.py:32-47 | sees | no |  |
| 76 | core/answer_kind.py:23-32 | log | no |  |
| 77 | core/commitment_ledger.py:490-510 (_achieved_by) | memory | no |  |
| 78 | core/commitment_ledger.py:345-364 | memory | no |  |
| 79 | core/closure.py:929-961, 133-142, 629 | memory | no |  |
| 80 | core/deed_kind.py:15-33 | memory | no |  |
| 81 | core/frontier.py:1440 (resolve_if_addressed) | memory | no |  |
| 82 | core/frontier.py:51, 57 | memory | no |  |
| 83 | core/follow_line.py:160-179 | memory | no |  |
| 84 | core/curiosity_queue.py:38-62 | sees,memory | no |  |
| 85 | core/curiosity_worth_d.py:39-40 | log | no |  |
| 86 | core/procedures.py:49-73, 200-225 | memory | no |  |
| 87 | core/item_recall.py:34 | memory | no |  |
| 88 | core/stand_not_done.py:32 | memory | no |  |
| 89 | core/contradiction_gate.py:34, 40 | memory | no |  |
| 90 | core/moment.py:37, 85 | memory | no |  |
| 91 | core/memory_levels.py:186, 492-493 | memory | no |  |
| 92 | core/becoming_nodes.py:72-75; nodes/subconscious_node.py:1990 | memory | no |  |
| 93 | nodes/subconscious_node.py:565, 574, 2195 | memory | no |  |
| 94 | core/concerns.py:70 | sees | no |  |
| 95 | core/climate_engine.py:361-366 | memory | no |  |
| 96 | core/guidance_learning.py:628-631, 874 | memory | no |  |
| 97 | core/affect_labeling.py:55-83 | memory | no |  |
| 98 | core/thermal_relationship.py:39-42 | memory | no |  |
| 99 | core/missing_object_flags.py:56-88 | log,memory | no |  |
| 100 | core/object_hypothesis.py:38-283 | memory | no |  |
| 101 | core/recall_world_check.py:35-38 | log | no |  |
| 102 | core/world_ledger_rollup_gate.py:14-16; core/world_state_gate.py:9 | memory | no |  |
| 103 | core/provisional_identity.py:395 | memory | no |  |
| 104 | core/light_event_gate.py:16-36 | memory | no |  |
| 105 | core/pursuits.py:68; core/self_efficacy.py:102; core/stream_drive.py:64-67; core | memory,sees | no |  |
| 106 | core/guidance_behavior_control.py, core/self_other_delta.py:77-93 | memory | no |  |
| 107 | core/lane2.py:1681-1875 (_metaphor_flags, _figurative_flags) | log,S (3424 branch) | no |  |
| 108 | core/lane2.py:1911-2158, 1994 (_invention_check), 2343-2700 | log,memory | no |  |
| 109 | core/lane2.py:1279-1308, 4040-4096 | log,memory | no |  |
| 110 | core/lane2_notice_check.py:59-466 | log | no |  |
| 111 | core/lane2_notice_unsupported.py:68-102 | log | no |  |
| 112 | core/narrative_quality.py:83-96 | log | no |  |
| 113 | core/left_lane.py:156-226, 665 | sees | no |  |
| 114 | core/model_client.py:1156-1160 | sees | no |  |
| 115 | core/prompt_budget.py:81-85 | sees | no |  |
| 116 | core/stale_patch_cue.py:105 | log | no |  |
| 117 | core/urgency_shadow.py:66; core/tag_capture_shadow.py:70-79; core/plant_cause_sh | log | no |  |
| 118 | core/speech_function_gauge.py:148-172 | log | no |  |
| 119 | core/interests_view.py:41-42; core/monoculture.py:102; core/peer_metrics.py:32-3 | log | no |  |
| 120 | core/epistemic_affordance_advisor.py:160-331 | sees | no |  |
| 121 | core/source_sight.py:22-81 | sees | no |  |
| 122 | core/book_residue.py:62-64; core/symbolic_reading.py:37 | sees,memory | no |  |
| 123 | core/ambiguity_window.py:116-462 | sees,world | no |  |
| 124 | core/object_graph.py:584-586 | memory | no |  |
| 125 | core/memory/key_shadow.py:72; nodes/memory_router_node.py:22 | memory | no |  |
| 126 | nodes/dream_episode/seed_part_tensions.py:16, 31, 143 | sees | no |  |
| 127 | nodes/dream_node.py:227, 250 | memory,log | no |  |
| 128 | core/world_substrate.py:363; core/object_graph.py:120-124 | sees,memory | no |  |
| 129 | core/essay_lesson.py:1140 | memory | no |  |
| 130 | core/self_implication.py:84-85 | sees | no |  |
| 131 | nodes/idle_thought/after_thought_ask_what_record.py:49-91 | sees | no |  |
| 132 | nodes/idle_thought/first_person.py:18; after_thought_own_act_link.py:73 | sees | no |  |
