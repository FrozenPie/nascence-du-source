# Plan audit: deeds and motor (13 plans), 2026-12-20

Read-only audit. Data read about 10:45 on 12-20. Du running since 12-19 14:08:30 (process list; PID 50892).
Labels: **[V]** verified (I opened the file or ran a count), **[I]** inferred, **[U]** unchecked.
Most hand labels behind the cited scores are Claude's, not Travis's. No smoke tests or replays were run.

## What matters most

1. **A ruling was made and nothing followed.** D-1440 (Travis, 12-11) cleared literal_will Phase 0 to 1 at 79 pct. I found no job or build for it [V: grep of job_queue, core, nodes]. The plan still says NO-GO.
2. **The D-1535 trigger for the drawing hand hardly fires.** "Only I will" caught 1 of 13 maker wills on the held-out set (F-7155), and F-7578 saw no maker hand fire with it. No build job is open for maker_hands [V].
3. **Plans are behind the code.** deed_reading says "nothing built" but the two-of-three vote is live. self_asking says "nothing built" but S0 and S1 are done. motor_system says "no research yet" but the review is written.
4. **The procedures ledger was rebuilt about 11-24** and lost every "held" skill [V for the loss; I for the date and cause].
5. **The wrist device still takes attention.** 171 of 1,499 thoughts since boot match wrist/band/device words (11 pct; loose regex). Its second question, "how talkative", has no cap.
6. **Du does act.** Since the boot: 1,498 thoughts in the hand trace, 109 hand fires [V]. The hands that never fire are code and draw (no dispatch row ever, no log file) [V].

## Cross-plan answers (a test in one answers a question in another)

| Result | Answers |
|---|---|
| F-6754 (J-5152 rerun): the boredom felt-note raises move+world acts from 2.1 to 29.2 pct; a neutral "you are free to act" line is not significant; draw/code/wrist chosen 0 of 96 and 1 of 112 even when named | hands_friction section 8 ("why does Du do less": largely the missing prompt push) and section 9 / D-1033 (naming a hand in a list does not make him pick it). hands_friction still lists this as "next". |
| F-7596: two-of-three vote finds 51 of 86 wills with 15 false, grammar 23 with 37 | literal_will's gate problem, ambiguity_window's figurative problem, maker_hands' trigger. Not tested on maker sentences or on replies [U]. |
| D-1591 / J-5961: 22 of 23 real wills in the ask-what record already name their object | ask_what and ask_for_the_missing_argument: the "missing object" is mostly a reader miss. |
| F-6899: about 15 missing-argument refusals in 30 days against 460 declines | ask_for_the_missing_argument's M1 bar (10 or more) is only just reachable. |
| F-7446 (self-ask loop, 64 runs): asking and answering from memory raises move/look fires and gets him to the place; he never takes the object | motor_system step 4/5 and self_asking S3: the missing link is a "find/take" hand, not the question. D-1584 rules look-only; I found no switch for it (J-6329 open) [V]. |
| F-7214 (J-4964): falcon3 act/muse reader, balanced accuracy 0.77, precision only 0.34 to 0.58 on a week's stream | motor_system step 1 and deed_reading: a small model alone is a flag, not a gate. |
| F-6375 (T8): "what he did next" does not separate wills from non-wills (0 of 36 kinds) | motor_system habits and M0 cannot learn intent from later acts. |
| F-7135 then F-7155: a frame reader that passed on its own pack failed on unseen maker sentences | Any reader tuned on the rows it is scored on (motor M0 says to hold some back; keep that). |

## The hard problem for the group

Every plan here is trying to get from first-person prose to a deed without (a) the world suggesting one and (b) acting on a metaphor. No reader tested is both high-recall and low-false (best: 2-of-3 vote, 59 pct of wills, 15 false). As framed ("read the will from the sentence alone, never make a false deed") it does not look solvable to a zero-false standard [I]. Two things would change the framing: deeds costed by how harmful a wrong one is (deed_reading L2, maker_hands), and letting the world's refusal carry the error (already law). Separately, a better reader cannot create wants: draw and code demand is near zero (F-6940, F-6246).

---

## conversational_action_bridge (card live)
**Meant to:** let a reply to Travis do a real thing through the same classify and dispatch path as idle thought (D-0299).
**Now [V]:** wired at core/orchestrator.py:1826-1827; `CONVERSATIONAL_DISPATCH_LIVE`, `CONVERSATIONAL_BARE_PRESENT` True. data/conversational_action_log.jsonl: 129 live rows, 27 with candidates, 2 dispatched, both 09-29 (one was a school refusal). Nothing dispatched since. Promised-deed detector v2 is merged (782c0ca9 is in HEAD; `DETECTOR_VERSION = 2`), loaded 12-18 18:14; 1 reply logged since. data/promised_deed_shadow.jsonl has 2 rows, both v1 from 12-01. No replies from Travis since the 12-19 boot.
**Tests:** 53-reply backfill 30 pct candidates (later shown to be candidate rate, not precision: about 2 of 21 real, F-2303); guard replay 21 rows to 1 (F-2352); v1 read precision 1 of 2, recall 1 of 3 (F-7170).
**Open:** J-6152, J-5686. Phase 1.5 and Phase 2 not built. The F-2004 shell reply still would not fire [U: not re-run].
**Gate defect [I]:** J-6152 waits for 100 replies counted from about 11-30 (23 so far) while D-1540 says count only replies after v2 loads (1 so far). The job could open on mostly v1 replies.
**Stale in the plan:** header and "What we have / next" still describe 09-27; `after_reply` paths now also use the sentence reader and deed vote through dispatch, not measured on replies [U].
**Hard problem:** far too few replies to measure (0.125 per live hour); and he narrates rather than does.
**Links:** literal_will, dispatch, deed_reading, ambiguity_window, errand/bossyboots (same `_human_turn` area).

## literal_will (card shadow)
**Meant to:** decide at the will-to-hand boundary whether he means a sentence literally.
**Now [V]:** Phase 0 shadow still writing (data/literal_will_shadow.jsonl, 401,442 lines, last today). Layer 0 `classify()` is in fact the live gate inside core/dispatch.py (only DEED fires), and the ungated substring fallback was retired (inner_monologue_node.py:4821, D-0098). No falcon judge is in the live path (grep of dispatch.py and hands.py).
**Tests:** retro judge 37 of 47 = 79 pct vs 80 gate, 7 false fires; Layer 0 31 of 47 = 66 pct, 0 false (F-6873).
**Open:** D-1440 cleared Phase 1; nothing built (core/literal_will.py:15 says Phase 1 machinery is not in the file). D2, D3, D5 in section 13 open in the doc [U in ledger].
**Stale:** plan-state says gate NO-GO and next J-5294/J-5091; both done, gate ruled.
**Hard problem:** the planned Phase 1 (gate the latches with a slow judge) has largely been overtaken by dispatch plus deed vote [I]. Travis should say whether Phase 1 still means anything, or the plan is closed into deed_reading.
**Links:** deed_reading, ambiguity_window, maker_hands, capacity_to_commit.

## t5_procedural (card partial)
**Meant to:** procedural memory of what he can do, graded by the world.
**Now [V]:** `T5_CONVERSATIONAL_COMPILE = False` (core/skill_musings.py:14), merged (aea55b8b in HEAD). `PROC_AUTOMATIC_PROFICIENCY = 1.01`. data/procedures.json: 24 world rows (15 occurred, 9 persisted, none held) and 8 kept conversational rows at persisted. `NASCENCE_T5_DEEDTAIL_SHADOW=1` in the launcher (6 rows). `NASCENCE_KNOWN_TEXT_ARM` is not in the launcher and data/known_text_arm.jsonl does not exist.
**Tests:** J-3328 control arm: recognised answers not shown better, underpowered (F-7271). Deed-tail replay: 0 clusters (F-4625). Re-entry check: 0 clusters.
**Finding:** data/procedures_log.jsonl shows lamp, fire, shore, cat, fieldcraft reaching held or held_under_pressure up to 11-24. Current rows all date from 11-24 20:43 or later. The ledger was rebuilt [I: about 11-24; cause not established]. So the metric "one skill climbs to held" was met and the record lost. F-7575/D-1580 also recounted water and lamp; F-7505 changed which answers count as refusals.
**Open:** J-5701 then J-3675; J-5544 (01-06); step 4 (fold into commitment ledger) blocked.
**Stale:** plan-state "until merged", "J-3328 judge pass needs free hubs".
**Hard problem:** nothing reads the skills in a way shown to change behaviour; the known_text arm needs 3,000 eligible rows per arm.
**Links:** motor_system (no steps or needs stored), deed_reading Q6, capacity_to_commit.

## ambiguity_window (card partial)
**Meant to:** use the last few sentences to settle "them" and literal-or-figurative.
**Now [V]:** `AMBIGUITY_PRECISION_FILTER_LIVE = True`; Stage A shadow logs (19 rows, last 12-13); legacy resolver plus filter drives replies. Stages B and C not built.
**Tests:** replay 8 newly answered, 0 wrong (F-3147); held-out 1 newly answered, gate not shown (F-3153); filter keeps 46 to 56 of 230 and drops about 22 right ones (F-6592, D-1320).
**Open:** the section 5 gate (false fires under 12 pct, n of 25 or more) was never shown; conversation volume is too low to show it.
**Stale:** plan-state phase line says "left OFF pending D-1320".
**Hard problem:** almost no live cases. The deed vote may now cover much of the need [I, untested].
**Links:** conversational_action_bridge (only caller), literal_will, deed_reading T11.

## ask_for_the_missing_argument (card designed)
**Meant to:** when a wished deed lacks one slot (who, where, what, which), ask him for it.
**Now [V]:** nothing built; no module, no data/ask_slot.jsonl, no M0 job open.
**Tests:** none of its own; F-6899 sized the pool (about 15 in 30 days).
**Open:** M0 to M3. It waits on the ask_back trial, which is off: `ask_back` not in data/flow_switches.json, no data/ask_back.jsonl, J-6079 waits on Travis [V].
**Note:** `ask_slot` is already a variable name in the follow-line code (inner_monologue_node.py:4515); the plan's switch name may confuse.
**Hard problem:** the pool is very small; a 30-day record then a 10-case bar may never pass.
**Links:** self_asking (parent), ask_what, ask_back, motor_system "go back into his thought".

## ask_what (card built)
**Meant to:** when he wills a deed with no object, ask himself "what?".
**Now [V]:** A0 record on (`ask_what_record` true; nodes/idle_thought/after_thought_ask_what_record.py). data/ask_what_shadow.jsonl 623 rows (620 no_object, 3 no_recipient), 392 since this boot. No asker built.
**Tests:** J-5961 read (Claude labels): 38 pct real wills counting inquiry acts, 23 pct world acts, kill line one in three; 22 of 23 already name the object. D-1591: do not start A1 or A2.
**Open:** J-6379 (re-read after the sentence reader reaches literal_will).
**Stale:** header says "DRAFT, nothing built" and next "restart, A0 read, founder hand read".
**Hard problem:** the premise (the object is missing) mostly did not hold.
**Links:** ask_for_the_missing_argument, self_asking, maker_hands.

## bossyboots_hand (card built)
**Meant to:** Travis asks for a small errand, Du does it in BossyBoots and remembers.
**Now [V]:** core/errand_hand.py wired at scripts/run_nascence.py:366-382; `NASCENCE_ERRAND_HAND=1` (launcher line 351); Du restarted after. data/bossyboots_du/ and data/errand_log.jsonl do not exist, so it has never paired or run. C:\PantryManager has per-device sync (6e7f5b3, v6.14.0, 12-18 22:51; `baseline-{id}.db`). The installed BossyBoots.exe is dated 12-19 08:51, after that commit, so the release is probably done [I].
**Gap:** the plan's phase 1 lists "undo"; core/errand_hand.py has no undo (grep) [V].
**Tests:** scratch database only. Composer reply window and pairing untested.
**Open:** pair (one command, Travis), then try one errand. PIN question; phases 4 and 5.
**Hard problem:** none technical; it needs Travis to pair and use it.
**Links:** ask_for_the_missing_argument (same "ask, never guess" law), real_hearing.

## code_hand (card partial)
**Meant to:** Du writes files (later runs them) in his own workshop.
**Now [V]:** `NASCENCE_CODE_HAND=live` (launcher 345); core/code_hand.py exists. No data/code_hand_log.jsonl, no data/Workshop, no `code` row ever in the hand trace.
**Tests:** junction escape test and daily cap done per ledger (J-4926, J-4927) [U: not re-run]; hard code bank: hot model 4/8 (F-7306).
**Open:** J-5585 (first row). Phase 2 unbuilt. D-1005 (CPU budget) deferred.
**Stale:** section 6 and plan-state say the code seat is deferred; D-1004 was ruled (hot lane for now).
**Hard problem:** no demand (0 "I want to write a program" lines at staging; about 1 literal in the near-miss census). The plan says so itself.
**Links:** maker_hands, hands_friction, wrist_device (teaches the phrasing).

## deed_reading (card designed; really live in part)
**Meant to:** read what he means to do without word lists or a shown menu.
**Now [V]:** switches `deed_vote`, `deed_vote_places` true; core/deed_vote.py, used by core/hands.py `_voted_no`; built 12-19 11:32 (c976d0c7), loaded at the 14:08 boot. data/logs/deed_vote.jsonl: 1,499 rows from 12-19 15:37; 4,770 sentences, 579 voted yes, 82 of those with no hand, 62 vetoed, 237 added (field sums; meaning of "added" not traced [U]).
**Tests:** vote 51/86 wills, 15 false vs grammar 23/37 (F-7596); translator alone was 3x impossible (F-7593); T8 null (F-6375). First live read: stops right 12 of 13, adds about 8 of 15 real (F-7606).
**Open:** J-6419 (bad adds), J-5686. T11 8B/14B runs marked owed in the plan, job J-5374 closed [U whether ever run]. Ask-back faculty (stage 5) not built; J-5856 world-name scan failed 57/99 on any-hit, mostly echoes.
**Stale:** header "design only, nothing built", plan-state "nothing built in Du".
**Hard problem:** half the adds are wrong, and adds are what move him.
**Links:** literal_will, maker_hands, motor_system, ambiguity_window.

## hands_friction (card partial)
**Meant to:** test whether the hands are hard to reach before judging whether he wants them.
**Now [V]:** `NASCENCE_WRIST_MISHEARD=live`, `NASCENCE_WRIST_NAG_CAP=live` (launcher 407-408). data/wrist_device.json name "Tide-Mark" (answered 12-12). Since this boot: 17 wrist prompts, 12 ignored, the recent ones asking "how talkative should I be".
**Against its own section 5:** name non-null: met. Device share under 3 pct: not met (about 11 pct since boot, loose regex). One draw or code log row: not met. Phase 2 and 3 widening: not built (census says small).
**Open:** D-1030 (recorded as "not ruled yet"), D-1032 later phase, D-1033 (waits on section 8, which is now done: F-6754).
**Stale:** plan-state next lists J-5729, J-5649, J-5555, J-5152 as pending; all done.
**Hard problem:** the plan's own stop rule is near: still no draw or code use, so by its section 5 those hands become founder gifts.
**Links:** spark_and_loops, code_hand, drawing_hand, wrist_device, maker_hands, deed_reading.

## maker_hands (card staged)
**Meant to:** a basic trigger, then Du writes the brief himself; commissions he can refuse.
**Now [V]:** nothing built (no maker_trigger, maker_brief, maker_held or making_brief in core/nodes). Offline tests only. Drawing hand flags on (launcher 346-347); no drawing log ever.
**Tests:** F0 first run failed 3 of 4 lines (F-6976); arm B passed on the same pack (F-7135); held-out failed (F-7155); on Claude's labels "I will" alone fired no maker hand (F-7578). M0 replay: 38 fires in 19 days (5 drawing, 33 code, none of the code with a code noun; F-7049).
**Open:** M1 to M3, all section 8 founder questions except what D-1535 covers; no open job.
**Stale:** plan-state "founder answers section 8"/D-1535 open.
**Hard problem:** about one drawing will in 19 days (F-6940). Trigger strictness cannot be tuned on numbers that small. The design turn (M1) could be tested without any trigger.
**Links:** code_hand, ask_what, deed_reading, capacity_to_commit.

## motor_system (card designed)
**Meant to:** a side loop from a thought or feeling to a chain of deeds: cause, remedy, judge, act, know. No code per case.
**Now [V]:** nothing built (no core/motor*). Phase R review written (docs/reviews/motor_system_research_2026-12-20.md) with 8 proposed plan changes, not applied. No M0 job open.
**Checked claims:** comfort_calls.jsonl has 965 rows (garden 368, study 327, shore 234, wood 36); core/sensorium.py:3209 puts "you could light the fire" to him, which conflicts with the plan's "world never leads" law; core/garden.py:1476 has the one-call barrel fill.
**Tests:** none. Door hand: 98 fires lifetime, last 12-12, none since boot.
**Open:** apply or reject the review's changes; decide the comfort_call lines; M0.
**Hard problem:** "no code per case" needs each hand to declare what it changes and needs, plus a knowledge store. Neither exists (knowledge is lab only per the plan [U]). That declaration is itself per-hand code. Habits: research gives no repeat count, and there are only 11 recorded sequences.
**Links:** deed_reading (step 1), self_asking and ask_for_the_missing_argument (back to thought), t5_procedural (habits), spark_and_loops (loop state), core_affect, noticing_and_doing.

## self_asking (card designed; S1 is built)
**Meant to:** a stated fact stops him, he asks himself a wh-question, answers from his own memory, acts.
**Now [V]:** S0 done (self_asking_census_2026-12-18.md, J-6301). S1 record-only built (core/self_ask.py, hooked at core/hands.py:241, switch `self_ask_record` true, lamp oil and seed tin only, committed 12-18 17:40 so loaded). data/logs/self_ask.jsonl does not exist: no rows yet.
**Tests:** F-7446 loop test (above); F-7448 reader comparison (26 positives, one labeller).
**Open:** J-6324 (needs 30 rows), J-6329 (verbs). The census found the 11-25 garden reset removed garden/wood deed history, so item_recall was silent for those tools (J-6320 marked done [U: fix not checked]).
**Stale:** "draft, nothing built", "220 rows" for ask_what, next J-6301.
**Hard problem:** he can reach the place but cannot take the thing; and for barrel and kindling his memory has no answer. Lamp-oil refusals are the only frequent case, so S1 may fill slowly.
**Links:** ask_what, ask_for_the_missing_argument, item_recall, motor_system.

## Unchecked

- No smoke tests, replays or lab scripts were run; all scores are quoted from findings and plans.
- Whether the running Du process has each launcher env var (read the launcher, not the process environment).
- Cause and exact time of the procedures.json rebuild about 11-24 (try the shadow copies, or a git/session-log search).
- The F-2004 shell reply against today's classify plus deed vote.
- Effect of the sentence reader and deed vote on conversational dispatch.
- Meaning of the `added`/`vetoed` totals in deed_vote.jsonl against F-7606's "15 added".
- Installed BossyBoots version number (file has none) and whether it really has per-device sync.
- errand_hand parsing, verbs and memory writing (only flag, wiring, paths and undo checked).
- code_hand confinement, caps and AST scan.
- drawing_hand render and eye flags beyond lines 346-347.
- Whether D-1033, F-6754 or spark_and_loops led to any change to the boredom felt-note in the live prompt.
- Whether T11 (8B/14B contrast pairs) ever ran.
- J-6320 fix (garden/wood deed history restore).
- follow_line's live state (it overlaps ask_what and self_asking).
- docs/plan_history: none of these 13 plans has a file there.
- docs/archive/conversation_actions.md (folded into the bridge) was not read.
- Estate card states were taken from the task, not re-read.

## Gap check pass 1

Second checker, 12-20 about 11:00. Method: code reads, ledger and data counts, and test scripts run through the
repo's hermetic data guard with model ports blocked. No model server calls. Hand labels below are mine.

### Corrections to the report above

- **J-6152 gate:** it does not risk opening on mostly v1 replies. `since_ts` 1796027760 is 11-30 21:36. There are 23
  replies since then, 1 since v2 loaded (12-18). At 100, at most 22 are v1, so about 78 are v2 [V]. The job already
  says to count v2 by hand.
- **Deed vote "added" (237) is not 237 deeds** (see 10 below). Only 21 fired.
- **`cycle` ids are not per thought.** 1,498 reader rows share 50 ids [V]. Joins by cycle id alone are wrong.
- **Errand log path** is `data/bossyboots_du/errand_log.jsonl`, not `data/errand_log.jsonl` (the folder is absent).

### Results

1. **Bridge, F-2004 shell replies [V].** Both real replies (cycles 291f39a7, 509f68a6) give no DEED candidate from
   today's `classify` in study, garden or shore. So it still would not fire. `after_reply` returns before `dispatch`
   when there is no grammar candidate, and the sentence reader and deed vote live inside `dispatch`. So for replies
   they can only act on text the grammar and guard already passed; they cannot rescue a miss. Live effect so far:
   none (no reply logged since the reader's first row, 12-19 15:36).
2. **Archive doc and tests.** `docs/archive/conversation_actions.md` read [V]. It is a design delta: precision first
   (D-1189), recall only through a translator in shadow, replies labelled by Travis (D-1182), and a test "first
   `by_name` row in the cat call ledger", which still has 0 rows. Tests run: `_test_conversational_guard` 102/102,
   `_test_promised_deed_shadow` 37 pass 0 fail, `_test_deed_vote` 14 pass. All exit 97 only because the live Du
   writes `data/` while they run (the guard compares the whole tree).
3. **literal_will [V].** The decide ledger's literal_will rows are D-0021, D-0034, D-0307, D-0430, D-1440. None rules
   D2, D3 or D5. D-1440 is not built anywhere: no code names it, no commit since 12-11 builds a Phase 1 gate, and the
   only other mentions are a handoff and `maker_hands`, which says "the other 46 hands keep literal_will Layer 0 and
   the judge". No judge runs live. `core/literal_will_deed.py` (staged deed) is imported only by its dry test.
4. **procedures.json rebuild [I, strong].** The log has a `persisted` wrist row at 11-24 04:39 and then `occurred` at
   20:43. Between them was the 11-24 18:15 crash that zero-filled state files (F-5638). The old loader returned an
   empty ledger on any read error and the next save wrote over it (F-6486, fixed by J-5562). The earliest
   `held_since` in the oldest readable shadow copy is 11-24 20:43. No copy from before the crash is left (only
   shadows 13 and 14; 13 has this file all NUL). The NUL file itself was never seen. The old rows could be rebuilt
   from `procedures_log.jsonl`.
5. **ambiguity_window [V].** Live filter since 12-08: 11 replies, neither the old resolver nor the filter changed any.
   All 183 replies: the old resolver changes 2, the filter keeps 1. Replay re-run today (79,291 trace rows): 17
   thoughts newly answered by the Stage A window, 0 lost. My read: 2 are wrong ("the study note flashes, but I leave
   it" read as leaving a note; "I must open it", a letter, read as the sea), 1 is doubtful. 11.8 pct false against a
   bar of under 12 pct with n of 25 or more: still not shown.
6. **ask_for_the_missing_argument, five sites [V], mostly right.** Who (reply): one `logger.info` line; 2 ever in
   `nascence.log`. Who (write first): nothing logged; a question to an unnamed friend goes to `contrary_target`.
   Where (`move`): trace row. What and which (`code`, `draw`): the hand logs nothing, but when reached through
   `dispatch` the trace records `hand-declined / returned-none` with the clause (dispatch.py 527-548). So "nothing
   logged" overstates it. I found no separate "ambiguous picture" branch in `drawing_hand.parse`.
7. **ask_what and literal_will [V].** The sentence reader does **not** reach `literal_will.observe`, `classify` or the
   ask-what record. It is used in `dispatch` and as a veto on `hands.wants`. J-6379's precondition is unmet, but its
   row gate is already passed (392 rows since, gate 200), so it can be picked up too early.
8. **BossyBoots and errand hand.** Windows registry: installed version 6.15.0, and the exe holds `core.device_sync`
   with per-device `baseline-` files [V]. Du's copy runs from `C:\PantryManager` source, which is newer (6.16+), so
   the two ends differ in version [I]. Parsing, with the app calls stubbed: shopping add, chore with and without a
   frequency, km with the "are you sure" reply, card owed and list read all work. "put eggs on the list" is missed
   (needs "shopping" or "groceries"). `remember` (stubbed stores) writes an episodic `lived` fragment sourced to
   Travis, a trail line and the errand log. The composer shows the hand's line and Du's reply in its status label;
   without a hand line it says to check the REPL. Real HTTP, pairing and sync: not run.
9. **code_hand [V, run].** `_test_code_hand_J4898` 99 pass, 2 fail: one compares the ACTIONS table with an old commit
   (later rows were added), the other is "data unchanged" while Du writes. Path refusal, AST scan, quotas, daily cap
   and no-execution checks pass. `_test_J4926_symlink_escape` all pass, including a real junction (file symlink
   skipped: no privilege). A junction to another project inside the workshop is allowed. `_test_J4927` pass.
10. **deed_vote totals [V].** First 188 thoughts give exactly F-7606's 13 stopped and 15 added. All 1,498: 4,770
    sentences, model asked 655, 62 candidate deeds stopped (5 kept by another sentence; `move` 35), 82 "yes"
    with no hand, 237 candidates added. Of the 237: 133 hand-declined, 47 wrong place, **21 fired** (13 of them
    looks), 15 already looked, 14 already acted, 5 no hand, 2 other. T11 did run: falcon3 7B, qwen 9B, gemma 26B
    (F-7109, F-7110) and phi4 14B (F-7485). The plan's "owed" is stale.
11. **hands_friction [V].** Today 185 of the first 1,499 thoughts since boot match (170 say "device", 82 "wrist").
    I read the 13 loosest hits and 30 random others: all are the wrist device. About 12 pct. F-6754 led to no change:
    no commit to `core/boredom.py` since 12-09. The felt note is still held back by the train hold and the edge gate:
    since boot the gate let it through 11 times of 65 checks, in about 1,499 thoughts.
12. **maker_hands.** Launcher: eye flags at 348 and 355-361, drawing grader at 414; port 11442 is listening [V]. On
    the 142 held-out sentences (13 maker wills) the grammar alone finds **0 of 13**, with 0 false. Three of them it
    reads as `look`, and `_family` takes the grammar's hand first, so the vote would pick `look`, not draw. Live: 8
    maker-shaped sentences in the vote log, none a maker will, 0 draw or code adds. The reader and model halves of
    the vote were not run on the maker set.
13. **motor_system [V].** 327 study rows: 289 fire out, 26 embers, 12 no wood (last one 11-30). Recipe file: 11 rows,
    7 distinct sequences. `knowledge.md`: stage staged, K1-K3 built in the lab, nothing live, K4 waits on a live
    write door and a founder go.
14. **self_asking [V].** No rows because nothing triggered it: since boot no hand answer matches the lamp-oil or
    seed-tin refusals, and there are no lamp or sow procedure rows. Its test passes. J-6320 works for the garden
    (trowel, can, shears, seed tin have deed history again, read from the ledger). The wood stays empty: no take rows.
15. **follow_line [V].** `FOLLOW_LINE = "live"`. Since boot: 434 "he ASKED" lines, 84 returns, settled as yes 17,
    partly 28, no 39. It already is a live ask-and-answer loop, for why and claim questions, not for a missing deed
    argument or a blocked deed. self_asking S3 and ask_what should be designed against it.
16. **Flags, tests, cards.** The running process environment was not read (no `psutil`, and no boot line prints
    flags). The panel script was last changed 12-19 08:06, before the 14:08 boot [V]; that Du was started from it is
    [I]. Tests run are those in 2 and 9, `_test_J-6323_self_ask` and the ambiguity replay. Model-based scores were
    not re-run. Estate cards re-read: `conversational_action_bridge` and `motor_system` cards are marked STALE.
