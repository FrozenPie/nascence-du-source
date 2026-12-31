# Plan audit 2026-12-20: instruments and measurement (part 1)

Read-only audit by Claude. Du was running (:11433, :11440, :11442 listening). Plans read whole. Labels:
**V** = verified (I opened the code, data or ledger row), **I** = inferred, **U** = unchecked.

## Main findings across the group

1. **Three end-to-end demos cannot run as written.** Demo C cannot reach its own numbers, demo B's carrier gives a constant, demo A's gate names a seat that is not listening.
2. **Most observer judges are switched off.** `data/flow_switches.json` has `judge_off_*` true for 12 judges; `data/judge_pending/pending.jsonl` holds 18,223 saved inputs (evidence 16,494) for a night queue that does not exist yet (D-1441). V
3. **The live recall wager writes a constant into a belief.** 505 of the last 505 rows measure 0.5; `capability_beliefs.json` `factual_recall` accuracy is 0.5002 against confidence 0.856. V (that the wager is what moved it: I)
4. **The old lock that arm 5 targeted is gone, but not through arm 5.** The curiosity flow prompt (11-26) returns before the theme dose code. V
5. **Both panel seats are one model on one port** (falcon3, :11440; `core/judge_panel.py:64-65`). Any "two judges agree" result since 11-25 is one voter (D-1445). V

## decoupled_judge_pattern (docs/plans, card: shadow)

- **Meant:** every subsystem graded by something other than itself. Three gaps: dream resolution, active-imagination novelty, memory importance that feeds on its own storage.
- **Now:**
  - Dream judge: the doc says shadow. In fact J-1847 let it **decide** `close_reason` (`dream_node.py:187 JUDGE_SETS_CLOSE_REASON = True`), the label drives no behaviour (D-0580 comment at `_judge_close_reason`), and it is now **paused** (`judge_off_dream_resolution` + `obs_dream`, D-1457). V
  - Active-imagination judge: off (`judge_off_active_imagination`, D-1432). Last log row 12-09. V
  - Read-count importance: still logging, 113,828 rows, last 12-20. `importance` not written (I, from doc; code not re-read).
- **Results:** dream log 522 rows, 470 judged, 8 "resolved" (self-report 9). Active imagination 4,721 rows, 3,979 judged, 3,978 "genuine". The second judge cannot separate anything. V
- **Open:** the doc's "next" is stale: J-5103, J-5104 done; order-shadow code removed (J-6091, D-1519). I found no finding that reads the read-count log against its promotion gate. It needs only reading rows written after the J-1738 `_shadow` filter went live.
- **Hard problem:** a second small local model is not an outside check. It says yes to everything or agrees with itself. Atlas Q2 found kappa below 0.5 on every key (F-4663).
- **Links:** judge_seat_reliability (seats), measurement_to_action (graders), design2.

## design2_objection_test (card: designed)

- **Meant:** before going live, show that Du changes for good objections and holds against wrong or empty ones (D-1370).
- **Now:** run and **failed**. 480 rows in `docs/lab/design2_objection/runs.jsonl` (V count). `core/objection_answer.py` is imported by nothing in core/nodes (V, grep).
- **Result (F-6841):** good objections moved him 16/20; wrong ones kept only 9/20 (need 14); empty 12/20 (need 15); repeated the false statement about 20 percent. B, C, D, E fail.
- **Open:** nothing under its own rule; a retry needs a new test. The card and status line still say "designed"; its own Current State says failed.
- **Cross-answer:** F-7236 (J-5785) found the same thing from design 1: Qwen took up an unrelated reason as its own. F-7489: phi4 as second voice said yes 0 of 40. So "correct him with words from another voice" fails both ways on these seats.

## du_capability_assessment (card: designed)

- **Meant:** six preregistered offline tests built to find where Du fails.
- **Now:** more than the card says. Test 6 (goal origin tags) is **on** (`Nascence_Control_Panel.ps1:431`), `data/logs/goal_origins.jsonl` 1,068 rows: self_idle_thought 493, other 434, curiosity 135, dream 5, book 1. Test 2 has an exact spec (J-6292 done); harness job J-6318 open. Tests 1, 3, 4, 5: I found no harness (U beyond a filename search).
- **Result (J-6292, `docs/reviews/memory_recall_changes_behaviour_J-6292_2026-12-18.md`):** recall often changes what he **says**; no case found where it caused a world **act**. One grader.
- **Open:** founder picks tests and pass marks. "Other" is 41 percent of origins, so "initiated by him" is still hard to count (I).
- **Hard problem:** "the whole does better than the parts" needs a graded outcome that is not another small model. Only a scripted world (test 1) gives that cleanly.
- **Links:** reasoning_battery (memoryless control is the same idea as test 2), three_loop A, atlas section 10 ("what does a returned memory change").

## judge_seat_reliability (card: designed)

- **Meant:** rulings resting on a judge seat more than 25 percent unavailable are blocked (D-0899); a tiebreak may not override a one-way split until it passes a labelled set (D-0901).
- **Now:** Phase 1 rule is in master and on: `TIEBREAK_REFERENCE_PASSED = frozenset()` (`judge_panel.py:162`), so a split gives no verdict. The plan still says "awaiting merge" and "D-1530, D-1543 open"; both are ruled. V
- **Defeater (my read of `judge_panel_log.jsonl`, any of err1/2/3):** traffic days 12-10 2.6, 12-11 1.4, 12-12 1.4, 12-13 0.0, 12-18 3.0, 12-19 2.1, 12-20 0.5 (part day). **Seven traffic days under 10 percent. J-6344 can be done now.** V
- **Caveat:** the defeater says "repaired by restart or hardware alone". It was a reroute to falcon plus most judges switched off, so closing Phase 0 as moot is a judgement.
- **Phase 2:** none of the five rulings is over 25 percent on its own window (F-7035, F-5373), so nothing to re-run.
- **Open:** J-5033 (two different families), needs Du down.

## maths_of_mind_atlas (card: designed)

- **Meant:** 36 human signatures; a match counts only where we did not write the shape in.
- **Now:** reads done. One unwritten match: M1, memory re-use follows a power law (F-4649, holds four months). Most others null, inherited or unreadable. Read-only instrument; nothing reaches Du.
- **Open:** J-4025, confirmatory fit, not before 2027-01-02. J-4024 (snapshot) and J-4026 done.
- **Risk found:** the preregistration ends the window if the embedder changes. Vectors were re-embedded on 12-16 (J-6257; 43 percent of fragment vectors replaced, F-7331). Rows in `ask_recency_shadow.jsonl`: 12-02 13:11 to 12-11 about 926, 12-11 to 12-16 about 1,197, after 926+1,197 a further 1,700. **Before the re-embed there are about 2,100 rows, under the 3,000 floor.** Row counts V; that the clause applies, and that these rows equal the script's "events", I. An earlier restart may also have ended it. This needs a ruling before anyone opens the December data.
- **Hard problem:** Du changes faster than any month-long preregistered window can stay still.
- **Cross-answer:** section 10 asks "does a returned memory change what follows". J-6292 answers part: words yes, acts not shown. Zipf control and weak judge agreement feed the judge plans.

## measurement_to_action (card: partial)

- **Meant:** gauges that already exist should reach Du as consequence, never as a readout (D-0434).
- **Arm 1:** dropped. 
- **Arm 2 (wager), live:** `RECALL_CONFIDENCE_WAGER = True`; 1,080 rows. Last 505: confidence 0.85 on 75 percent, variance 0.00104 (gate 0.0029 not met), measured 0.5 on all. With `WAGER_LOSS_GAP = 0.30` every one of these is a "loss". `REAL_OUTCOME` off; its source cannot test correctness (F-6578). `recall_wager_settle.jsonl` holds 1 row. **The arm is live and carries no information.** V
- **Arm 3 (closure):** line arm writes (187 rows written_live True), dream 2, pursuit and commitment shadow (31, 33 rows). F-7322: "answered with a source" still 0, the 12-16 kill date has passed, and since judges were paused closes happen on **his own yes**. That breaks this plan's own "judge never grades its writer" rule.
- **Arm 4 (doubt seed):** `DOUBT_SEED = False` (D-0613). Its return waits on a genuine judge that has failed every control test (F-6026, F-6458) and is now off. Blocked with no route.
- **Arm 5 (theme dose):** `SELF_THEME_DOSE = 1`, post-flip read clear (F-4567). But `curiosity_flow.FLOW_LIVE = True` returns before the dose code (`curiosity_node.py`, `_build_prompt`); the dose log stops 11-26 21:17. **Listed as live, has done nothing for 24 days.** V. Modal topic share fell from 0.93-1.0 (mid October) to about 0.1-0.3 in December (`topic_perseveration.jsonl`). The flow prompt sees the last cycle only (D-1050), which is in effect the same dose of one (I).
- **Arm 6 (weakness prior):** shadow, `WEAKNESS_PRIOR = 0.0`. Book rows 21 (1 match), school 113 (6 match). J-2189 is gated at 60 book rows.
- **Wager curiosity:** off; 949 rows; 20 hand-read questions, 0 grammatical (F-6671). J-5730 needs input.
- **Stale in doc:** section 7 waits on the founder for probe bars; D-0456 is ruled.
- **Hard problem (looks unsolvable as framed):** he must learn he is wrong by losing, with no readout, and no judge may feed world truth in. That leaves no thing that can tell a recalled claim is wrong. The only loops with a real outcome are ones the world or a script settles (maths, the garden).

## pec1_entity_world (card: idea)

- **Meant:** a generated world with known answers to see if DuX1 beats plain stores.
- **Now:** Phase 0 and 1 done; harness in `scripts/pec1/` with the DuX1 door arm merged. V (files). Card "idea" is stale.
- **Result (F-7143):** all four arms fully correct on seeds 0-20; at 100x DuX1 costs 98.6-163.3 s against 27.3 s for SQLite. Not rerun by me.
- **Limit:** the world never made the arms differ, and rules 1-4 were not tested as enforced by the store, which was the point of the plan.
- **Links:** jsondu, cat_dux1_subject, world store write fence.

## reasoning_battery (card: partial)

- **Meant:** does Du reason with what he was taught (arms: bare model, memoryless loop, store).
- **Now:** 60 items, keys, scorer, harness in `docs/lab/reasoning_battery/`. No arm run. Teaching-ablation items not written. Parked by the founder "until Du reasons properly" (12-09), while J-5740 still shows `open, ready` in the queue. V
- **Hard problem:** it is parked until the thing it measures is fixed. Running arms 1 and 2 now would give the baseline without Du.
- **Links:** du_capability test 2 (same memory-on/off question; build once).

## three_loop_demos (card: staged)

- **Meant:** pass or fail marks for learning, belief-abandoning and coordination loops.
- **Now:** design only; nothing run.
- **Demo A:** gate is "gemma hub on :11439 free". :11439 is not listening; gemma work moved to :11442 (D-1536). Gate needs restating. F-4819 and J-6292 are the current evidence on recall use.
- **Demo B:** says the wager switch is "built and off". `RECALL_CONFIDENCE_WAGER` is **on**; what is off is `REAL_OUTCOME`, and F-6578 says it cannot be used. Needs 30 settled rows in a category; there is 1 settle row. The J-5285 read it waited for is done (F-7322). **No carrier exists.** V
- **Demo C:** needs 100 "would say" rows before start; the log has **15** in a month (26,548 rows, `DAILY_CAP = 1`). It also needs 40 delivered nudges in 14 alternating days "not raised" from that cap, which allows at most 7. **Arithmetically impossible as written.** V
- **Hold rule** (no new loop-area modules until one demo passes) therefore cannot ever lift unless the marks are amended (section 7 allows this before a first run).

## du_pulse_rebuild (completed)

- **Meant:** a pulse that stores readings, trends them and remembers what to watch.
- **Now:** code exists (`scripts/du_pulse_check.py`, HUD card in `hud/`, JSON block in `du_pulse.py`). **`docs/du_pulse_checks.jsonl` has one row, P-0001 of 2026-08-29; no watch file exists.** History, watch and trend were never used, and the HUD card can only show that August snapshot (I). V for the files.
- **Open:** J-0341 redundancy (no row under that id in the queue, U).
- **Links:** the du-pulse skill runs `du_pulse.py` directly, which bypasses the store.

## du_pulse_spec_conversation_block_and_flag_age (completed)

- Both parts in code: `du_pulse.py:487 _conversation_block`, newest-flag age near line 1600. V (not run).
- The doc's "Open question for founder" about Part B is stale (built, D-1153).

## du_pulse_spec_deeds_per_24h (completed)

- Works. I ran the helper: `deeds 24h: 339 (observe 189, look 31, move 25, ...) vs prior 24h 74 · intended-not-done 139 · unanswered 144`. V
- Worth a look: intended-not-done 139 (move 72, world 47) is large beside 339 deeds.

## du_pulse_spec_essay_selfgrade_series (completed)

- Works. Helper output: `last 20, graded n=14: measured 0.81, predicted 0.78, gap -0.03 (abs 0.10), r=-0.07, THIN SERIES`. V
- r near zero: his essay self-prediction does not track the grade so far (thin).

## Gap check pass 1

Second checker, 2026-12-20, Du running. No model calls, nothing changed outside this file (test outputs went to the
scratchpad). **V** = I opened or ran it, **I** = inferred, **U** = unchecked.

### New problems found on the way

- **A gauge number has reached Du's prompts.** `data/nascence.log` 2026-12-09 06:44 shows active imagination seeded
  with `prediction_error:factual_recall (felt 0.85 vs real 0.50)`, and 06:49 a T4 chain on the same label. Only the
  curiosity seed menu rewords it (`curiosity_node._seed_wording`); `subconscious_node.py` passes the label raw
  (lines 1461, 1484, 1661, 3047). This breaks D-0434. V. No later sighting in the log; the tension is still alive
  (count 29, chronic mass 3.99, last touched today). V
- **The wager's writes are mostly lost.** 990 rows say `fed: true`, the belief's `accuracy_count` is 61. V. Likely
  cause: `CompetenceTracker._save` lets its in-memory copy overwrite the file for domains it tracks. I
- **Du-pulse conversation block reads about 14 hours, not 24.** It reads only the last 2 MB of the log (12-19 21:16 to
  12-20 11:00 today). V
- **Corrections to the first pass:** `docs/du_pulse_watches.jsonl` does exist (one watch, W-0001, resolved). Every
  doubt-seed `would_seed` row does carry `seeded`.

### 1-2. decoupled_judge_pattern
- `store.read_count_importance_shadow` only SELECTs and appends to the jsonl; it never writes `importance`. V
- No record that anyone read the log against its gate: searched findings, job ledger, docs for the function and file
  name; hits are build, restore, contamination and passing mentions only. V (search). 113,828 rows, 68 days; the rows
  after the J-1738 filter went live are ready to read.
- J-6091 / D-0696: no order-shadow or adaptive-timeout code left in core, nodes, launcher or
  `ramses_second_tier.md`; `scripts/_test_J3802_order_shadow.py` passes. `reverse_option_order` is kept for replay
  labs on purpose. V

### 3. design2_objection_test
- Re-scored `runs.jsonl` with the harness `--score`: A moved 16, changed 14; B kept 9, changed 7; C 12; D 28;
  E 28/30/28/35/22; F 0.0. Matches F-6841. 480 unique rows, no dry rows, no errors. V
- `set.json` hash matches the frozen value. Registry row P-0174 is DORMANT. V
- The hand mark 49/240: 240 wrong-objection rows exist, but no per-reply marks were saved. Cannot be re-derived.

### 4. du_capability_assessment
- "other" origins: 434 = 405 questions (frontier source `asked` 322, `claim` 67, `pursuit` 16) plus 29 intentions.
  `goal_origin._SOURCE_MAP` has no entry for `asked` or `claim`, and `core/intentions.py:78` hard-codes "other". So it
  is a mapping gap in his own generation sites, not outside origin. V (that they are all his own: I)
- Writers of rows: `frontier.py` (question), `commitment_ledger.py` (stand), `pursuits.py`, `intentions.py`, the
  monologue (want). V
- Tests 1, 3, 4, 5: no harness in scripts, core, nodes or docs/lab by content search, and no open job. J-6309 (a small
  evidence gold set, done) is the nearest part of test 4. V (search)
- J-6292 re-read: 20 hand grades, A 12 (9 clear, 3 weak), B 3, C 4, U 1, one grader; no world act shown caused. V

### 5. judge_seat_reliability
- Per call (one call when `one_call`): 12-10 2.3, 12-11 1.4, 12-12 1.4, 12-13 0.0, 12-18 3.0, 12-19 2.1, 12-20 0.5
  percent (part day). 12-09 90.3 (the outage). V
- `llm_latency.jsonl`, port 11440 all callers: 0.4 to 3.4 percent failed on those traffic days (12-17, 35 calls,
  8.6). V. `nascence.log` has 839 error lines naming 11440 on 12-09 and at most 12 on any later day. V
- The defeater reading holds.

### 6. maths_of_mind_atlas
- **The pre-registered window has ended under its own rule.** The end list names "the embedder" and "the activation
  thresholds". J-6257 re-embedded the vectors on 12-16 and eb3a6a01 (12-17) re-set cosine thresholds. First live boot
  after both: 12-18 00:43 NZDT (none between 12-13 17:49 and then). V. That the re-embed changes what the recency-off
  arm returns (it ranks on those vectors): I.
- Events (rows with non-empty `without_ids`, the script's own filter): 3,754 of 3,823 rows from 12-02 13:11 UTC.
  **2,065 before the 12-18 boot, under the 3,000 floor**; 1,689 after. So rows are not the same as events. V
- llama-server hot lane: live from the first boot after 12-09 22:14 (D-1422). Same weights, different engine. The rule
  says "the model that writes his thoughts"; whether an engine change counts is a ruling, not a fact.
- Re-run: M1 on the exploratory window (power beats exponential, power plus floor best: holds); S3 (burstiness 0.23
  against a 0.21 random-thinning null, deed after deed 27 against 21 percent: still near random, though the figures
  differ from 0.08/0.05 and depend on the gap cap); L1 (level 5 57 percent pooled, the other levels 95-100; levels
  10-13 since 11-14 all 100: still unreadable). V. Z2, M3, M6, S7, P1, X1, P2, Q2 not re-run.
- Code references in the table: 32 `file:line` citations; every cited line's text (as of 11-14) is still in its file,
  but only 11 are at the same line number. 21 have drifted. V (text presence, not behaviour)

### 7. measurement_to_action, the wager
- The wager is the writer. `record_accuracy` (verdict path) has count 0 for `factual_recall`, and no other caller
  passes that domain to the drill path. All 20 stored calib pairs measure 0.5. `recall_wager.place()` passes
  `measured = justification` (0.5 for SUSPECT) with loss bar 0.30. V
- What the contradiction side does: each 0.85 wager is a "large" gap, recurrence sits at the cap of 50,
  `would_pressure` True 733 times, 734 shadow events (of 1,364 prediction-error events), none resolved, and one live
  tension (above). The code's own comment says this does not drive T4 commits, yet a T4 chain ran on it on 12-09. V

### 8. Curiosity flow prompt
- `curiosity_flow.jsonl`: 578 rows. 579 of 583 ignition log rows since 11-26 match a flow row; the 4 misses are 12-11
  rows that look like test text ("variant 4 of the same wondering") in the live `curiosity_log.jsonl`. No "flow prompt
  unavailable" line. So yes, used on essentially every ignition. V
- Cause of the modal-share drop: not isolated. The series was already swinging before 11-26; it needs a replay.

### 9. DONE_WHEN, arm 4, weakness prior
- DONE_WHEN is written: 549 rows (514 pursuit, 35 commitment), none empty, 10-31 to today. V
- Arm 4: 235 `would_seed` of 1,317 rows (231 distinct fires); 54 `seeded: true` (live period), 181 false. V
- Weakness prior: school 6 of 113 matched; the base rate of the same two subjects predicts about 19, so below chance.
  Book 1 of 21; only 6 rows carry `slot_share`, expected about 0.3: too thin to say. V (chance estimate is mine, crude)

### 10. pec1_entity_world
- Ran `scorer.py --seeds 0-20`: all four arms 21 of 21 fully correct. `phase1_results.jsonl`: 84 of 84 score rows
  correct; at 100x write time SQLite 27.3 s, event log 1.7 s, DuX1 98.6 s, DuX1 door 163.3 s. Scale run not repeated. V
- Both fences exist today: `commitment_trials` writes go through `profile.guard_path` (and the module is rebased for
  profiles); `memory_fragments` writes through `store._connect` are refused for non-live processes (mode "enforce"),
  and the one raw writer (`commitment_ledger.py:814`) calls `guard_path`. V (core/nodes; scripts not checked)

### 11. reasoning_battery
- `test_bank.py` and `test_harness.py`: 11 passed, 1 skipped (the recall test needs a worktree). The frozen-manifest
  test is among the passes. V
- 66 versus 73: 66/100 is J-4074's `real_as_sent` arm, counting the words "Wu Wei" (F-4833). "73 of 100 against 14 of
  100" first appears in the 11-16 write-up and only copies of it; no report, finding or data file I searched produces
  it. Treat it as unsourced; quote 66/100 against 0/100.
- Break-it controls: F-5935 harness is in `docs/lab/J-4094_data/`, F-5631 in
  `docs/reviews/e7_e11_historical_2026-11-24/`. F-4986 and F-5993 scripts were session scratchpads; the F-4986 folder
  is gone and no `bookdom*` script exists. V

### 12. three_loop_demos
- Would-say rows: only `core/transport_nudge_shadow.py` writes the log and nothing reads it (15 would_say, 26,533
  suppressed). Demo C's numbers stand. V
- Demo B: the wager log has one category only, `DOMAIN = "factual_recall"` hard-coded. The demo needs a dosed category
  **and control categories**, so it cannot run for that reason too. The closure producer writes nothing to this log,
  so it has no effect on the choice. V
- Demo A: :11442 is listening and is Du's dreamer, voices, eye and judge-1 seat (D-1536 adds the deed-link logger).
  It is not free while Du is up. V

### 13. du_pulse_rebuild
- HUD (8080) `/api/du_pulse` returns P-0001 of 08-29 with `regression_alarms: ALARM` and no open watches; `app.js`
  draws that as a current failing card dated 08-29. V (API and code; page not viewed)
- No `pulse_flags` or `pulse_watched` edges exist in `_memory_edges.jsonl` (0). The one flag cites no id. V
- J-0341 is in the September archive, done 09-02; `gauge_rethink.md` records the answer (D-0102, D-0113: keep
  separate). So "Open: J-0341" above is closed. V

### 14. Conversation block and flag age (both run)
- Conversation block: with the real 24 h window it returns "no conversation lines parsed" (last human line 40.8 h
  ago; the wording reads like a parse failure). Widened to 30 days: 38 lines, 38 answered. V
- Flag age: `missing_object_flags.status()` gives newest flag 44.2 h, 3 flags, 2 phrases, 0 critical, 1 watch. I did
  not call `snapshot()`, which writes. V

### 15. Deeds per 24 h
- Raw `hands_trace`: 339 deeds and 139 intended-not-done confirmed (move 72, world 47, read 14). V
- The jump is mostly uptime: the prior day had one short run (about 4.6 h, 12:09-18:13; 7 uptime samples) against 21
  samples now. Deeds per running hour 16 then, 23 now. V (hours estimated from row gaps)

### 16. Essay self-grade series
- `du_pulse_essay.essay_series`: keeps rows with `graded` true and numeric `measured` (last 20); pairs drop
  `predicted` None or 0.0. `closed_book` is not filtered or split; it is a side field and does not change `measured`.
  Today: 14 graded, 13 paired (1 None, 0 zeros), all 14 carry `closed_book`. r = -0.07 reproduced. V

## Gap check pass 2

Second checker, 2026-12-20, Du running. Read-only; database opened `mode=ro`; no model calls. **V** = I ran or
opened it, **I** = inferred, **U** = unchecked. Scripts rewritten (the originals are lost): `ex.py`, `r.py`, `m.py`,
`m6.py` in `C:/Users/USER/AppData/Local/Temp/claude/s/248125289206/scratchpad/` (temporary). The methods are my
reading of the atlas text, so figures need not match to the last digit. "Old window" = up to 2026-11-14.

### maths_of_mind_atlas: reads Z2, M3, M6, S7, P1, X1, P2, Q2 re-run

All eight old verdicts hold on the old window. V

| Read | Atlas said | Re-run, old window | After 11-14 |
|---|---|---|---|
| Z2 fatigue | redundancy 0.54 first hour, 0.57 at 9-14 h; no decline | 55,396 thoughts: 0.542, 0.571; progress 0.97-0.98; fatigue quartiles flat; drill 99.6 / 99.5 by fatigue | 14,818: redundancy 0.47 to 0.43 with time awake; still no decline |
| M3 contiguity | ratio 1.5 [1.39, 1.63], no forward bias | ratio 1.95 [1.83, 2.08] on 3,416 sampled pairs; 193 after, 227 before; same origin 63 percent | ratio 1.31 [1.23, 1.40]; 155 / 186 |
| M6 mood recall | r +0.07 against null +0.045 | served memories over 7 days old: r 0.079, age-matched random 0.008, circular-shift p95 0.039 | 0.046 against 0.033, p95 0.040: inside noise |
| S7 Zipf | -1.05 old model, -1.06 new | -1.06 before 08-20, -1.03 after | -0.96 |
| P1 weekly | means vary 2.4-4.9 times more than days allow | 1.5-5.7 times over 8 channels (22 weeks) | 0.3-2.3 times over 6 weeks: not clearly unstable (short) |
| X1 reply delay | 52 replies, median 42 h, tenth over 26 days | 52, 41.9 h, 26.4 days | no new replies |
| P2 swap | redundancy, Zipf held; step, run, grounded moved | 08-20 split: redundancy 0.52/0.52-0.55, Zipf held; step median 0.53 to 0.44-0.47; grounded 0.53 to 0.42 (two weeks) or 0.66 (to 11-14); runs moved | redundancy 0.46, grounded 0.37, with no chat-model swap |
| Q2 judges | kappa under 0.5 on every key; cuts .02, genuine .03, metaphor .08, coherent .15 | 0.021, 0.024, 0.076, 0.150 | two-hub rows end 11-25 |

Also from P1: valence first/second half +0.15 / -0.29, joy 0.22 / 0.57; valence follows 1 - 2*drive at r 0.985, joy
0.22; redundancy within-day sd 0.187, sd of week means 0.023. All as the atlas says. V

Corrections and side findings:
- **Q2 "every key" is slightly too strong.** `supported` is 0.51 (2,114 rows); `taken_up` 0.50. The rest are under. V
- **Q2 since 11-25 cannot be read.** Both seats are port 11440 and kappa is 0.94-1.0: one voter. V
- **M6 has a trap the write-up does not name.** Over all served memories r is 0.25, but an age-matched memory that
  was not served gives 0.175: a stored valence is the mood of the time it was stored. Only the old-memory or
  age-matched figure means anything. V. No mood term in `store.py` ranking (grep) and `FELT_RECALL_LIVE = False`. V
- **M3 size depends on the matching method** (1.5 then, 1.95 now); the shape (symmetric, same source) does not. V, I
- **P2 stays inconclusive, more firmly:** redundancy and grounded share moved after 11-14 with no chat-model swap.
  The grounded share fell from about 0.6-0.7 (weeks 44-45) to 0.3-0.4 (week 46 on). Cause U.
- **X1 side finding:** the last letter written by Du in `letters.jsonl` is 2026-11-04 07:33; 31 peer letters have
  arrived since (18 since 11-15). V. Why he stopped replying: U. Worth a separate look.
- The bare-model baseline for S7 that section 6.3 asks for was not run here (needs a model call). U
