# Silent writers behind "blocked: no rows arriving (36)", 2026-12-12

Read-only investigation of the 36 jobs in `docs/reviews/du_up_needs.md`. Last boot taken as 2026-12-11 21:31 (NZ local). All times NZ local.

Piles: A flag off | B loads at restart | C trigger rare / not firing | D dead, renamed or gate points at wrong file | E not a row gate / false alarm | F unknown. **G (added): the GATE itself is defective**, so rows can arrive and still count 0.

## Finding that explains most of the list: G, broken `match` items

`job_gate._match` (`~/.claude/skills/job-queue/job_gate.py:92`) only understands `key=value`, `key!=None`, or dotted `a.b=value`. A match item with no `=` (a bare word, a phrase, or `"key": value` JSON text) is split as key=<whole string>, want="" and never matches. `count_rows` also `json.loads` every line, so a plain log (`data/nascence.log`) can never count. 11 of the 36 gates are written that way, and in 5 of them the file has been receiving matching rows the whole time (verified with a substring scan, details below). `du_up_needs.py` uses the same code, so it reports 0.

Verified: the code at job_gate.py:92-108 and 252-300, plus substring scans of each file. Inferred: which `key=value` form the gate author meant.

## Table

Last row ts = last row of the file (not of matching rows) unless said otherwise.

| job | file | pile | evidence (one line) | last row ts | unblock action |
|---|---|---|---|---|---|
| J-1743 | data/retractions.jsonl | C | `core/error_pathway.py:170 convict_architecture` (called from `orchestrator.py:1991`) is live; gate wants `source=deterministic`, the only row ever is `source=human`; needs Du to fabricate a named component | 2026-07-07 14:51 (1 row) | wait; nothing to flip. Keep open or ask whether a human-correction row should count (drop the source match) |
| J-2581 | data/retractions.jsonl | C | same file; needs 6 rows, has 1 | 2026-07-07 14:51 | same as J-1743; 6 retractions will not arrive at this rate, consider closing as unreachable |
| J-1983 | data/garden_events.jsonl | C | `garden.py:561` writes `origin` on every `plant_died` row; 0 rows with `origin=sown_by_du` (the 39 deaths were weeds/volunteers); needs a plant Du sowed to die (`garden.py:1345`) | 2026-12-12 12:23 | wait for a death of a Du-sown plant (needs Du to sow, then neglect) |
| J-2138 | data/peer_reflection_injection_log.jsonl | C | `core/associative_recall.py:1541,1626` log only when a `peer_reflection` fragment is injected; `PEER_REFLECTION_RECALL_LIVE=True`; 1 row in 3 months (inferred: few such fragments are recalled) | 2026-09-06 04:50 | wait; or ask whether 2 rows over 3 months is a usable gate |
| J-2491 | data/practical_log.jsonl | C | gate needs `event=issued, rung=2`; state `data/practical_state.json` window is 9 of 10 right, rung advance needs 12 in the window at 0.75 (`practical_lesson.py:663-672`), so about 2 more graded practicals (1 per nature day) | 2026-12-08 12:46 | wait about 2 nature days of Du; then 5 rung-2 issues needed |
| J-2496 | data/cat_call_ledger.jsonl | C | `core/cat_call.py` is LIVE by default (`life_flags.json` has no `cat_call_live:false`); one row per call Du makes to the cat; 19 rows, none since 11-26 | 2026-11-26 12:43 | wait for Du to call the cat once more (19 of 20) |
| J-2614 | data/peer_reply_latch_shadow.jsonl | C | `core/peers.py:1845 PEER_REPLY_LATCH_WIDE="shadow"` (default, loaded); a row is written only when the wide matcher fires where the 9 legacy phrases did not (`inner_monologue_node.py:5225`); 7 of 8 rows | 2026-11-22 11:37 | wait for one more would-fire thought |
| J-5703 | data/peer_reply_latch_shadow.jsonl | C | same file; 7 of 30; at about 7 rows in 16 weeks the 30 will not arrive in reasonable time | 2026-11-22 11:37 | wait, or re-scope the 30-row bar (founder) |
| J-3346 | docs/session_events.jsonl | E | gate = event `kind=job_done ref=J-3344`; J-3344 is status open, autonomy ready; it is a dependency not a row stream | 2026-12-12 (events live) | run J-3344, or drop the dependency |
| J-3450 | data/logs/doubt_seed_shadow.jsonl | G | match `deliberating_question` has no `=`; the key exists in rows (171 rows total, 53 in the last 14d, need 30); file live | 2026-12-12 12:54 | change match to `deliberating_question!=None` (inferred intent); gate would probably be met now |
| J-3567 | data/lane2_shadow.jsonl | G | match `coherence_moved` has no `=`; key `coherence_moved` exists with values (744 rows in 14d, need 300) | 2026-12-12 12:54 | change match to `coherence_moved!=None` (inferred) |
| J-3568 | data/judge_panel_log.jsonl | G | match `follow_line:b` has no `=`; rows carry `context: follow_line:b:<hash>` and a `key` field; `_match` is exact-equal so a prefix cannot be matched (1507 substring hits since 2026-11-12, need 40) | 2026-12-12 12:53 | re-gate on the `key` field (check its value) or add a prefix operator to job_gate; probably met |
| J-3649 | data/training/recall.jsonl | G | match "This is about an external subject" is a phrase inside `user_prompt`, no `=`; 4 hits in 14d, 1314 total | 2026-12-12 12:54 | needs a substring operator in job_gate or a new row field; until then 0 |
| J-3743 | data/llm_calls.jsonl | D | `llm_calls.jsonl` is a capped ring (~0.9 day, `telemetry._CALLS_CAP`, `model_client.py:585-590`) so 200 CriticNode rows can never sit in it, and it has no reply text; J-5892 (`core/critic_reply_log.py`, committed 12-11 08:24, before the boot) now writes `data/critic_replies.jsonl` (50 rows 12-11 21:36 to 12-12 12:54) | 2026-12-12 12:57 (ring) | repoint the gate to `data/critic_replies.jsonl`, need 200, 50 so far; about 1 day of Du per 50 rows |
| J-3754 | data/nature_study_log.jsonl | G (and C) | match `scene` has no `=`; the real condition (17 new observations) is also slow: observation rows only on the second nature firing of a day; 3 rows since the 11-13 anchor | 2026-11-30 11:08 | change match to `scene!=None`; then wait for nature days (nature period is practical-first, `practical_lesson.py:56`) |
| J-3864 | data/logs/watershed_promotion_shadow.jsonl | A | `core/watershed_promote.py:342 WATERSHED_PROMOTE_SCAN = False`, parked by D-0605 (commit c1db400e, 2026-11-14); `subconscious_node.py:707` checks it; no launcher or switch sets it | 2026-11-14 13:12 | founder call: unpark D-0605 (edit the constant, restart) or close the job as parked. Not a launcher line |
| J-3947 | data/nascence.log | G | gate counts JSON rows but this is a text log; the writer is a logger line `inner_monologue_node.py:5293 "he REPLIED to"`; 52 such lines ever, last 2026-11-04 | log 12-12 12:57; last matching line 2026-11-04 | cannot be counted by `job_gate`; read by hand with Grep, or add a JSON row for peer replies. Trigger itself (peer reply) also rare |
| J-3948 | data/self_claim_broadcast_shadow.jsonl | C | `core/self_claim_broadcast.py:41 resolve_kind` writes a row on any human cycle where the self-claim scan says `contradicts`; `SELF_CLAIM_BROADCAST=False` does not gate the shadow row; 2 rows, none since 11-25 | 2026-11-25 15:25 | wait for human turns that contradict a held claim |
| J-4091 | data/logs/recall_wager_shadow.jsonl | G | match `"shadow_scorable": true` is JSON text, no `=`; 56 hits since 11-?? anchor (need 100), file live to 12-12 | 2026-12-12 12:55 | change match to `shadow_scorable=True`; then about 44 more rows |
| J-4121 | data/logs/provisional_identity.jsonl | G | match `integration` has no `=`; key exists on 74 rows total, 4 in 14d, need 30 | 2026-12-12 10:08 | change match to `integration!=None` (inferred); then it accrues slowly |
| J-4176 | data/logs/closure_shadow.jsonl | C (and G) | match `"arm": "commitment"` is broken too; underneath, commitment rows come from `core/closure.py:940 record_commitment_achieved` only when a held stand with a `done_when` is achieved by a deed; 31 commitment rows, last 11-16; file otherwise live (dream/line arms) | 2026-12-12 12:57 (commitment: 2026-11-16 10:47) | fix to `arm=commitment` (J-5656 already uses it); then wait for deed-fulfils-stand events |
| J-5656 | data/logs/closure_shadow.jsonl | C | valid gate `arm=commitment` plus `boot_after f80d3fbd`; same trigger as J-4176; 0 commitment rows since 11-16 | 2026-12-12 12:57 (commitment: 2026-11-16 10:47) | wait; same file as J-4176, read both together |
| J-4480 | data/lane2_shadow.jsonl | G | match `"prior_verdict": "broke"` is JSON text; values are none/held/broke; 22 hits in 14d (need 20), file live | 2026-12-12 12:54 | change match to `prior_verdict=broke`; gate probably met now |
| J-4485 | docs/job_queue.jsonl | E | gate = row `id=J-5667 status=done`; J-5667 is open with `not_before 2026-12-13` | 2026-12-12 (queue live) | wait for J-5667 (not before 2026-12-13); a dependency, not a log |
| J-4486 | docs/job_queue.jsonl | E | gate = `id=J-4485 status=done`; J-4485 is open and waits on J-5667 | 2026-12-12 | chain: J-5667 then J-4485 then J-4486 |
| J-4520 | data/reentry_shadow.jsonl | C | `core/reentry.py settle_shadow` runs only after a `[broadcast] posted` (orchestrator.py:1725-1757), which needs `guidance_note` on the cycle (kind principle-voiced), a licensed self-claim deliberation, or a Critic correction; `nascence.log` shows the last `[broadcast] posted` on 2026-11-22, same day as the last reentry row; Phase 1 admit is off (D-0540) but Phase 0 shadow still runs. Why no principle-voiced cycle since 11-22 was not determined | 2026-11-22 04:33 | not a flip: check why `state.guidance_note` has not been set since 11-22 (inferred link to guidance learning); 8 of 30 |
| J-4585 | data/symbolic_reading_log.jsonl | D | `core/symbolic_reading.py:30 PAUSED = True` (commit 848556e7, 2026-11-24, D-1037: lens paused, no model call, archive if no reader shows value); last row is a skip row | 2026-11-24 09:01 | close the job "retired by D-1037" or reopen only after the D-1037 defeater is reviewed (founder) |
| J-4603 | data/composition_log.jsonl | G (and C) | match `material_head` has no `=`; the writer (`core/composition.py:447`, J-4479) adds the field only for `source in (place, sumner)`; 0 rows ever carry it; last composition rows were book/day sources | 2026-12-01 11:53 | change match to `material_head!=None`; then wait for a place or sumner composition lesson |
| J-5079 | data/founder_conversation_log.jsonl | G | match "carry on from here" is a phrase in `human`, no `=`; 9 rows contain it (need 5), file live | 2026-12-12 12:55 | needs a substring operator or an exact-field gate; by hand the 5 are already there, read them |
| J-5148 | data/math_drill_log.jsonl | C (and G) | match `"correct": false` broken; true intent (wrong answer at level 10+): 109 rows at level 10-12 so far, all correct, 0 wrong | 2026-12-08 10:27 | change match to `correct=False` plus a level condition (gate cannot do `level>=10`; use `level=10`..); then wait for a wrong answer at 10+ |
| J-5233 | data/math_drill_log.jsonl | C (and G) | match `"level": 1[5-7]` is a literal, matches nothing ever; highest level reached is 12 | 2026-12-08 10:27 | rewrite as 3 gates or `level=15` etc.; levels 15-17 are not reached yet |
| J-5558 | data/observer/judge_verdicts.jsonl | C | gate `verdict=pass3_skipped`, unit day, 14 days; writer `core/deliberation.py:284`; switch `skip_pass3` (with `obs_deliberation`) was flipped on hot by J-5557 on 2026-12-12 about 11:36, so the switch has been on about 1 hour of Du time; before it the log shows `deliberation_observer_only` rows (pass 3 ran); many thoughts skip as `deliberation_skipped_no_emissary` | 2026-12-12 12:57 (file); 0 pass3_skipped rows | wait: needs 14 distinct live days with the switch on; nothing to flip |
| J-5586 | data/common_ground_shadow.jsonl | D | wrong file: `COMMON_GROUND_LLM=True` (`core/common_ground_shadow.py:61`) writes `llm_v1` rows to `data/common_ground_llm_shadow.jsonl` (`LLM_LEDGER`, line 71); that file has 3 rows (need 10); one extractor failure logged 12-09 (dreamer hub :11442 refused) | llm file 2026-12-12 06:52 | repoint the gate file to `data/common_ground_llm_shadow.jsonl`; 3 of 10; keep dreamer hub :11442 up |
| J-5702 | data/supply_log.jsonl | C | `core/supply.py:281` writes `box_collected` only when Du collects a left box; boxes were left 09 and 11 but 1 collected (09-24), the 11 box and a 12-06 box were `box_spoiled_by_rain`; carrier period 14 days | 2026-12-06 16:39 (box_collected: 2026-09-24 16:45, before the gate's since_ts) | wait for the next box and for Du to collect it before rain |
| J-5756 | data/pipeline_stage_shadow.jsonl | E | false alarm: rows are live (53, last 12-12) but carry `t_arrive`, not `ts`, so the 14-day rate check in `du_up_needs.py` skips every row; the real gate (no since_ts, unit parts) reads 9 of 10 | 2026-12-12 12:54 | none; gate meets itself on the next cycle. Fix `du_up_needs.rate_per_live_hour` to ignore rows without a ts key |
| J-5787 | data/affect_labeling_log.jsonl | C | writer live (`core/affect_labeling.py`, DETECTOR_VERSION=2 stamped as `detector`, code mtime 2026-12-08 22:17, before the boot); 30 rows all from the old detector, no row since 12-06; fixed detector fires on first-person negative namings only | 2026-12-06 19:43 | wait; 0 of 30 rows with `detector=2` |

## Counts per pile (primary pile)

- A flag off: 1 (J-3864)
- B loads at restart: 0
- C trigger rare or not firing: 17 (J-1743, J-2581, J-1983, J-2138, J-2491, J-2496, J-2614, J-5703, J-3948, J-4520, J-4176, J-5656, J-5148, J-5233, J-5558, J-5702, J-5787)
- D wrong file or retired: 3 (J-4585 retired by D-1037; J-5586 and J-3743 gate points at the wrong file)
- E not a row gate or false alarm: 4 (J-3346, J-4485, J-4486, J-5756)
- G gate defect: 11 (J-3450, J-3567, J-3568, J-3649, J-3754, J-3947, J-4091, J-4121, J-4480, J-4603, J-5079); J-4176, J-5148, J-5233 also have a broken match
- F unknown: 0 outright; J-4520 has an unexplained cause (why no guidance-noted human cycle since 11-22)

## Launcher or flag flips (founder's calls)

- None is a launcher line. `Nascence_Control_Panel.ps1` has no env line for any of these.
- J-3864: module constant `WATERSHED_PROMOTE_SCAN = False` at `core/watershed_promote.py:342` (D-0605, parked). A code flip plus restart, only if the founder wants the scan back.
- J-4585: module constant `PAUSED = True` at `core/symbolic_reading.py:30` (D-1037). Prefer closing the job.
- J-5558: flow switch `skip_pass3` is already on (hot file `data/flow_switches.json`); nothing to flip.

## Verified versus inferred

Verified by reading code or running a count: the `_match` limitation, every file's last row, the 11 G gates' match strings, the J-3743 and J-5586 wrong-file facts and row counts, J-3864 constant, J-4585 constant, J-5756 missing `ts`, J-2491 window state, J-5558 switch timing (from `session_events` 2026-12-11T22:36Z job_updated for J-5557 and the hot-switch design).
Inferred: the intended `key=value` rewrites; "wait" estimates; the cause of the J-4520 silence; that J-2138 is silent because few peer_reflection fragments are recalled.
