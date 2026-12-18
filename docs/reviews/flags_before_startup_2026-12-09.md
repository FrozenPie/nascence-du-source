# Switches before the 2026-12-09 start-up

Read-only audit. Nothing was flipped, edited, restarted or run against a model.

Du last booted 2026-12-09 07:30 and no `core/` or `nodes/` commit came after it (`pending_restart.md`), so the code
behind every flow switch loads at the next start. The "restart first" condition in the 12-08 checklist is met.

A live flip needs your own hand (D-0189). "travis" means your ruling; "claude" means a ruling made under your 12-07
delegation. Claude's staging rule was: record-only first, then one behaviour change at a time, a day apart for anything
that calls a model.

Launcher lines go in `Nascence_Control_Panel.ps1` after line 373, before `& $PYTHON scripts\run_nascence.py`.
Flow switches: `python scripts/flow_switch.py on NAME` (undo with `off`).

## FLIP NOW

### Group 1: record only, nothing Du reads changes

| Switch | Command or line | Authority | What it changes for Du | How sure |
|---|---|---|---|---|
| `own_act_link` | `python scripts/flow_switch.py on own_act_link` | D-1216, D-1218 (travis), J-5560 | Nothing. Links his questions to what came back. | High |
| `not_done_record` | `... on not_done_record` | D-1292 (travis, record first), J-5609 | Nothing. | High |
| `noted_match` | `... on noted_match` | D-1293 (travis, record first), J-5611 | Nothing. | High |
| `wake_stack_probe` | `... on wake_stack_probe` | J-5570 | Nothing. Records stalls. | High |
| `reflection_freight_record` | `... on reflection_freight_record` | J-5720 (names you as owner; no decision) | Nothing. | Medium |
| `NASCENCE_ASSOC_VERIFY` | `$env:NASCENCE_ASSOC_VERIFY = "shadow"` | D-1276 (claude), J-5589 | Nothing. Counts stale recall vectors. | High |
| `NASCENCE_KEYWORD_SHADOW` | `$env:NASCENCE_KEYWORD_SHADOW = "1"` | D-1257 (claude), J-5726 | Nothing. File a read job. | High |
| `NASCENCE_EPOCH_STRATIFY_SHADOW` | `$env:NASCENCE_EPOCH_STRATIFY_SHADOW = "1"` | D-1257 (claude), J-5726 | Nothing, but one extra CPU-lane call per session epoch. File a read job. | High |
| `NASCENCE_ROLE_PHRASE_CAPTURE` | `$env:NASCENCE_ROLE_PHRASE_CAPTURE = "1"` | J-5436 (claude, stage 1) | Nothing. | High |
| `MODEL_TERMS_LEDGER` | `core/epistemic_state.py:53` set `True`, commit by path | J-5436 (claude, stage 1), J-4089 | Nothing. Log only. | High |
| `SKETCH_SHADOW_LIVE` | `git apply docs/lab/J-5308_sketch_flag_on.patch`, run `scripts/_test_spatial_sketch_J2661.py`, commit | J-5308 (claude) | Nothing. The patch still applies (checked). | High |

### Group 2: changes what Du reads, does or stores

| Switch | Command or line | Authority | What it changes for Du | How sure |
|---|---|---|---|---|
| `NASCENCE_DEEPMEM_FIRST_ASK` | `$env:NASCENCE_DEEPMEM_FIRST_ASK = "1"` | D-1281 (travis), J-5687 | A new idle deep-memory question gets one real answer. Today it gets nothing (J-5549). | High |
| `skip_pass3` | `python scripts/flow_switch.py on skip_pass3` | D-1217 b (travis), J-5557 | Removes a hot-lane call whose output only the observer reads. | High |
| `NASCENCE_GL_SOURCE_WORD` | `$env:NASCENCE_GL_SOURCE_WORD = "1"` | D-0733 (travis), J-5436 | Grounded-learning lines say "(book)" or "(my study note)". Ruled 11-09, never set. Claude had put it in stage 2. | High on authority, medium on timing |
| `NASCENCE_WRIST_MISHEARD` | `$env:NASCENCE_WRIST_MISHEARD = "live"` | D-1100 B (travis), J-5555; J-5151 done | Clears the wrong device name once and says one line. You never set the wording: `core/wrist_misheard.py:17` "Sorry, I misheard earlier. I still have no name." | Medium until you accept the line |
| `NASCENCE_INGRESS_DREAM_JSON` | `$env:NASCENCE_INGRESS_DREAM_JSON = "1"` | D-1255 (claude), J-5726 | A dream that is raw JSON is rejected. | Medium-high |
| `NASCENCE_INGRESS_READING_BOILERPLATE` | `$env:NASCENCE_INGRESS_READING_BOILERPLATE = "1"` | D-1255 (claude), J-5726 | Book boilerplate is kept out. | Medium-high |
| `NASCENCE_ESSAY_SHORT_TITLE_PHRASE` | `$env:NASCENCE_ESSAY_SHORT_TITLE_PHRASE = "1"` | D-1256 (claude), J-5726 | Far fewer wrong cross-book matches (F-5766). | Medium-high |
| `JUDGE_BROKE_GUARD` | `core/lane2.py:1248` set `True`, commit | D-1256 (claude), J-5726 | Fewer "broke" overcalls (F-5402). | Medium-high |
| `cat_tom_visit_shape` | add `"cat_tom_visit_shape": true` to `data/life_flags.json` | D-0881 Q1 (travis) asked for the shape; J-5290 flip ruling (claude) | The tom comes wall, step, saucer. Watch the first 24 h. | Medium |

D-1255 and D-1256 say "staged singly". If you want each problem to have one cause, add one of those four per restart.

## WAIT

| Switch | Waits on |
|---|---|
| `stand_batches` (D-1296 travis) | Ruled and built. Next in the one-a-day queue (J-5634). |
| `peer_notes` (D-1297 travis) | Same queue (J-5637). |
| `week_all_entries` (D-1301 claude) | Same queue (J-5655). |
| `return_sittings` (D-1290 travis) | Same queue (J-5604). Not with `hold_filter`. Settle the follow-line conflict below. |
| `essay_sections` (D-1340 travis), `essay_groups` (D-1302 travis) | Same queue. J-5788 says flip them together; J-5652 and the checklist want one over-window essay measured first. |
| `stand_scan_batches` (D-1318 travis) | Same queue. **No open job owns this flip.** |
| `list_whole` (D-1282, 1283, 1286, 1287), `tier_c_whole` | Your flip when wanted (J-5750, J-5753). Not urgent only because of staging. |
| `consolidate_hot` (D-1298) | Same queue. J-5638 still expects a 16384 dreamer window; it is 8192 again. |
| `take_reads_state`, `second_look_record` (D-1316 travis) | Record only, but they add model calls. Add one at a time (J-5676, J-5677). |
| `train_fork_shadow` | Same: record only with model calls (J-5673). |
| `stand_check` | Record only with up to 4 calls a day (J-5610). |
| `WONDER_REASK`, `NASCENCE_EMOTION_PRIOR_CLEAN` | Claude's stage 2: after one boot with stage 1 (J-5292, J-5377). |
| `NASCENCE_KNOWN_TEXT_ARM` | Stage 3 (J-5377 queue, J-3675). |
| `COUPLING_RAISED_DOSE` (D-0910 travis, GO) | Offline test J-5520, not done. |
| `PERCEPTION_INTERNAL_EVENT_TYPE_ON` (D-1266) | The small check in J-5614 (which other event types reach the Emotion prompt). |
| `KING_TIDE_GATE_ENABLED` (D-0694 travis) | Your number of days, or "8 is fine" (J-5615). |
| `teacher_grade` | J-5660 closed, but it only built the lab tool. The model read is J-5725, in progress; `docs/lab/J-5725_data/` holds only a short `run.log`. |
| `hold_filter` (D-1212) | J-5735: its 4-hour gate is met, the read is not done. |
| `ask_back` | Failed its replay today (J-5422, F-6755). New wording first (J-5798). |
| `tension_reopen` (D-1332) | Fresh-pair test (J-5739). |
| `give_back` (D-1253) | The count of cancelled idle ticks. |
| `own_prior` (D-1213) | A design talk about the unbounded notes block. |
| `noted_show`, `noted_move` | Your read of the match sample (J-5611). |
| `stand_span` | Evidence from idle scans (J-5737). |
| `stand_view_integrity`, `stand_view_anchor` | J-5706 read (8 shadow rows so far). |
| `book_bag_no_aim` | J-5773 (1 of 20 rows). |
| `why_lesson` | Cold item check (J-5771). |
| `FOLLOW_LINE` live to shadow (`core/follow_line.py:66`) | Ruled and queued (J-5685), but see contradiction 1. |
| `DECOMPOSED_CRITIC_INTERNAL_FRAMING_ON` (listed ORPHANED) | J-3748. J-5335 closed today near the pass bar (F-6756). The flag alone changes no live row (`core/schema.py:1250-1255`). |
| `PROMOTION_LIVE` | A separate founder go (D-1327). |
| `COMMITMENT_KIND_MATCH` | 10 labelled rows (J-5656). |
| `NASCENCE_ASSOC_VERIFY=1` | The shadow read first (J-5589). |

## LEAVE OFF

| Switch | Why |
|---|---|
| `obs_grades` | You overruled it as built (D-1194). |
| `closing_words_recall` | Built (J-5738); I found no ruling to turn it on and no open job. |
| `seat_resolver` | Does nothing without a live row in the seat table. |
| `ALIGNS_TWO_STEP` (`core/guidance_behavior_judge.py:106`) | Built to try another way (D-1279); I found no flip ruling. |
| `WRITE_AHEAD_LIVE` | J-5377 ruling: stays off (hot lane load). |
| `EMOTION_CURIOSITY_SHADOW` | Same ruling. |
| `STAGE_B_ENABLED`, `JUDGE1_ADAPTIVE_TIMEOUT_ON`, `JUDGE_ORDER_SHADOW_ON`, `WAGER_CURIOSITY`, `WEATHER_CLIMATOLOGY_ENABLED`, `TIDELINE_FIELD_TERM` | D-1266. |
| `FELT_RECALL_LIVE` | D-0908. |
| `DONE_WHEN_SECOND_CALL_LIVE` | D-0915 (J-5620). |
| `TAG_CAPTURE_SHADOW` | D-0525 (J-5616 may reopen it). |
| `TRANSPORT_LIVE` | D-0294. It gates nothing. |
| `NUDGE_LIVE` (ORPHANED) | Promotion is founder-gated; its shadow already runs by default. |
| `CHAPTER_DESCENT_SHADOW` (ORPHANED) | Off by D-1277. Not really orphaned. |
| `LOD_RETRIEVAL_SHADOW` (ORPHANED) | Turned off on purpose (D-1294, J-5622). |
| `ENABLE_UNIFIED_INFERENCE` (ORPHANED) | Its comment requires a correlation that I have not seen shown. |
| `DOUBT_SEED`, `ESTATE_ASK_LIVE`, `SHADOW_ENABLED` (pursuit close), `THIN_ATTRACTOR` | Each has an open owner job (J-2951, J-5155, J-5708, J-5756 per the manifest); no flip ruling checked. |
| Reentry ingredient arm (`COMMIT_SHADOW`) | Already off, as ruled (J-5327). |
| `NASCENCE_STATE_XLOCK` | D-1265: a later watched restart. |
| Other ingress filters and D-1256's other five | Ruled off pending reads. |

## Already as ruled

`AMBIGUITY_PRECISION_FILTER_LIVE` is `True` (D-1320, `core/ambiguity_window.py:56`). The 12-08 checklist still says it
stays off. 33 of the 69 flow switches are on.

## Contradictions and stale lines

1. J-5685 says set `FOLLOW_LINE` to shadow (pause delivery). D-1290 and `return_sittings` (J-5604) need live delivery to be read. J-5685 itself says to bring this to you.
2. `restart_flip_queue_2026-12-07.md` lists `WRITE_AHEAD_LIVE` as on (line 5) and off (line 24), and `WONDER_REASK` twice (shadow staged, and stage 2).
3. `essay_groups`: flip with `essay_sections` (J-5788) or wait for a measurement (checklist, J-5652).
4. Reverse case: `NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT` is still set (`Nascence_Control_Panel.ps1:346`) although its read is done; J-5445 is open to remove it. J-5444 may still want payloads, so check before removing.
5. `pending_restart.md` says `NASCENCE_SOMATIC_NOTE` has no reader. It does (`core/somatic_note.py:42`).
6. D-1255, D-1256 and D-1257 were ruled on 12-07 for "a watched restart" and none has been carried out, although Du has booted since.

## Limits

Env flags that no document or ruling named were not searched for one by one. Replay figures are quoted from findings,
not rerun. Switch behaviour comes from the code line or the switch's own description; nothing was run with a switch on.
