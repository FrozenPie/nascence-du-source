# Ready-job backlog, sorted (2026-12-31, read-only)

106 rows from `job_queue.py list --ready --limit 200`. The READY flag also sits on gated and dated rows.
Du is down: last log line "Nascence shutting down", 2026-12-31 11:05.

| Group | Jobs |
|---|---|
| 1. Can start now | 26 |
| 2. Waiting on Du running, rows or another job | 63 |
| 3. Stuck, stale or held | 12 |
| 4. Dated | 5 |

## Needs Travis (read this first)

- **J-6229**: mark the 13 past "would-fire" cases as real contradictions or not. Sheet: `docs/reviews/evidence_reads_2026-12-26_GH.md`.
- **J-5560**: hand-read the 30 linked rows. Sheet: `docs/reviews/evidence_reads_2026-12-26_D.md`. Open question: read these old-rule rows now, or wait about 25 live days for new ones.
- **J-6615**: decide whether to turn `refusal_memory` on. It is off, so the job can never fill.
- **J-3675**: decide whether to turn `NASCENCE_KNOWN_TEXT_ARM` on. It is off, so the job can never fill.
- Later, not yet: **J-6546** (a flip after 231/500 rows; its "launcher line 390" may be out of date since the switches file), **J-5664** (he is asked at day 30; now 7), **J-6725** (weakness prior value, 16/20), **J-6622** (live-cue build question), **J-6611** (D-1658 defeater, 112/300), **J-3376** (possible retire/threshold call).

"Claude judges labels" (12-16) may cover J-6229 and J-5560, but D-1511 and the J-5560 job both name him.

## 1. Can start now (26)

LAB = model calls, do it while Du is down (he is). CPU = offline compute. Read = reading only.

| Plan | Job | Kind | What |
|---|---|---|---|
| guidance_learning | J-6733 | LAB ~2.5 h, isolated | Does uptake of a human line survive clearing history |
| judgement_visitor | J-6765 | LAB ~30 min, isolated | Visitor letter, paired 35 batch (includes a prompt edit) |
| prompt_registry | J-6773 | LAB ~25 min, isolated | Critic internal wording V3 |
| prompt_registry | J-6770 | Read | Why the Critic approves drafts for another message |
| literal_will | J-6764 | LAB, isolated | Rules-first cascade on new frozen rows |
| technical_positioning_audit | J-5275 | LAB, long (est. 24-48 h), isolated | Memory benchmarks |
| arrival_hook | J-6772 | CPU, isolated | Drop self-matches in night arrivals |
| decoupled_judge_pattern | J-6779 | CPU, isolated | Age-controlled read-count replay |
| du_capability_assessment | J-6769 | CPU | Why recall loses to plain search |
| du_capability_assessment | J-6317 | Read | Refused retries (about 106 of 100 live h, my estimate) |
| epistemics_phase_c | J-6774 | Build, CPU | Path 2 witness probe, remove Path 1 |
| curiosity_goals_dreams | J-6778 | CPU | Trace short self-question lines, design, replay |
| du_recall_lens_upgrades | J-6775 | Build + read | Recall lens 2 anchor |
| t4_watershed | J-6776 | Read | Check gemma refusals on hearings |
| peer_correspondence_plan | J-6777 | Build | Letter notes one letter at a time |
| second_voice_paths | J-6780 | Design/build | Remind, doubt, notice as separate records |
| ignition_promotion_build | J-6486 | Read | Gate met (33 promoted rows) |
| arousal_carried_affect_build | J-6759 | Read | 51 carried rows exist |
| closure_law | J-5656 | Read + flip | 19 commitment rows, needs 10 |
| (no plan) | J-6453 | Read + flip | Look-verb rule; 17 fired willed rows |
| (no plan) | J-6612 | Read | 18 lapsed-want rows |
| (no plan) | J-6617 | Read | Attention rows exist (980) |
| (no plan) | J-6716 | Read | Sampler rows 12-27/28 and 12-30/31; check J-6579 is merged |
| (no plan) | J-6732 | Read | 31 tension-revival rows |
| post_restart_checks | J-6783 | Read | Light-event gate threshold, then open a decision |
| project_boxes | J-6781 | Docs | Missing index fields |

The tree has uncommitted edits (portfolio files, `inner_monologue_node.py`, `orchestrator.py`), so another session may be working there. Check before J-6777.

## 2. Waiting on Du running, rows or another job (63)

**First start after today:** J-6782 (0/2 live h), J-6785 (first sleep with portfolio notes on).

**Live hours**
- J-6752 13/48
- J-6616, J-6622, J-6750 28.3/48
- J-6628, J-6636, J-6503, J-6717 28.3/72
- J-6639 28.3/288
- J-3376, J-6649, J-6726 28.3/336
- J-2656 104.5/1375
- J-6706 120.7/168
- J-5569 155.7/336
- J-4283 339/720

**Live days**
- J-6085 0/1
- J-6147 1/14
- J-6729 2/14
- J-6730 2/7
- J-6699 2/8
- J-6728 3/28
- J-6749 3/7
- J-5664 7/30
- J-6258 11/30

**Rows**
- Nearly there: J-5442 15/16, J-5264 45/50, J-6725 16/20
- Half or more: J-6687 18/30, J-6715 15/30
- J-5930 33/150, J-3947 2/5, J-6756 2/5, J-6249 4/10, J-6546 231/500, J-6611 112/300, J-6722 131/300
- J-3661 38/150, J-6761 77/400, J-6754 61/200, J-6755 9/30, J-6152 43/100
- J-6163 4/20, J-6705 7/27, J-6762 7/20, J-6648 13/40, J-6239 1/5, J-6700 4/60
- J-6718 2/20, J-6707 2/25, J-6757 80/1302
- Zero so far: J-6229 0/3, J-2491 0/5, J-2581 0/5, J-6654 0/3, J-6696 0/30

**Switched on, no output file yet (watch these):** J-5830 (0/10 offers), J-6731 (0/1 live rows).

**Not Du hours:** J-6753 1091/1105 (UDMS dossier calls), J-6768 (waits J-6753).

**Waits on Travis and time:** J-5560 (`own_act_link` flip already done).

## 3. Stuck, stale or held (12)

| Job | Problem |
|---|---|
| J-6784 | Stale: step 2 is already built and switched on (commit 69024d6f, plan card). Close it. |
| J-6615 | `refusal_memory` is off. No rows can arrive. |
| J-3675 | `NASCENCE_KNOWN_TEXT_ARM` is off. File never written. |
| J-3879 | `core/becoming_nodes.py` flags are all False (shadow only as shipped). No file. |
| J-4614 | Fills only if the hot model is ever swapped. The boot detector has logged none. |
| J-2242 | Needs one 108 h boot. Longest so far 33.1 h. |
| J-2546 | Needs one 192 h boot. Longest 16.3 h. |
| J-2655 | Needs 3100 rows within one boot (several days unbroken). |
| J-1983 | Waits for a `sown_by_du` garden event. None ever; fourth pull. Ask whether to retire it. |
| J-6771 | Waits for a decision that mentions "v3 metaphor swap". None may ever be opened. |
| J-6766 | Waits on J-5033, which is open but not in the ready list. Check why. |
| J-4584 | Held by Travis's 11-28 ruling until the second_voice_judge plan reports. Do not ask him. |

## 4. Dated (5)

| Job | Date | What |
|---|---|---|
| J-2793 | 01-01 (tomorrow) | Retire P-0020 curator shadow |
| J-4025 | 01-02 | Maths-of-mind confirmatory fit on December |
| J-5544 | 01-06 | Monthly T5 re-entry check |
| J-6767 | 01-16 | tiny_bonsai calibration read |
| J-6703 | 01-27 | New maths-of-mind window |
