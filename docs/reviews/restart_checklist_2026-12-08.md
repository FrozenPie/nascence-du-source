# Restart checklist, 2026-12-08

Du's last boot: 2026-12-07 21:16. Built from `git log` since then and `docs/reviews/pending_restart.md` (regenerated today).
Nothing here was flipped, restarted or edited by this session.

## Never run against a real model

The jobs in this wave worked while Du was up and made no model calls. I found no live model run for any of it. In particular:

- `teacher_grade`, `stand_batches`, `peer_notes`, `week_all_entries`, `essay_groups`, `return_sittings`, `stand_check`, `consolidate_hot`: new model prompts or new call patterns, all OFF.
- `noted_match` / `noted_show`, `NASCENCE_DEEPMEM_FIRST_ASK`: not run live.
- Changes that are ON at boot and touch what a model reads or writes (letter junk check, Recall de-echo, conversation seed, closure composer skip, follow-line "It touches", whittle wording): not seen live.
- Some tests were refused because Du was up (see "While Du is down").

## While Du is down (in this order)

0. If the machine might reboot while you work, create `data\du_autostart.off` (a reboot starts him). Delete it afterwards.
1. J-5635 junk letter, first: `python scripts/remove_junk_letter_J-5635.py --write`. Dry run today: 1 junk letter queued, not yet in the box, 1 junk thread row. If it says the letter reached the box, it changes nothing.
2. J-5636: `scripts/test_peers_idle_unload_wait.py`, `scripts/test_peers_regenerate_on_degenerate.py`, `scripts/test_peers_silence_backoff_J3189.py`, `scripts/_test_J-3118_stance_judge_detail.py`.
3. J-5594: `scripts/_test_procedural_memory.py` (needs more than 120 s), `scripts/_test_j2578_refusal_kind_shadow.py`.
4. Optional launcher lines in `Nascence_Control_Panel.ps1`, which only take effect at a boot:
   - J-5555: `$env:NASCENCE_WRIST_MISHEARD = "live"` beside `NASCENCE_WRIST_DEVICE`. The parser fix it waited for (J-5151) is merged. It clears the wrong device name once and says one line (you may reword `LINE` in `core/wrist_misheard.py` first).
   - J-5589: `$env:NASCENCE_ASSOC_VERIFY = "shadow"` (counts stale recall vectors, heals nothing).
5. Optional lab, needs a model: J-5660 teacher prompt on sample pieces (required before `teacher_grade`).

## What loads at the next restart, with no switch

Behaviour changes:
- J-5658: no closure composer call while `obs_closure` is on (it is on).
- J-5640: the conversation seed stays empty until a live exchange in this run.
- J-5625: Recall removes the echoed tail from the newer turn-memory shape too.
- J-5633: a peer letter carrying model template tokens is regenerated, then skipped.
- J-5647: the 600-character cut is gone from an unused letter path (no live change).
- J-5591: a follow-line return no longer repeats a sentence under "It touches".
- J-5450: follow-line generation sends whole grounds in groups. It looks to have been running since the last boot already (F-6548).
- J-5623: "whittle the wood / block" reaches the whittling hand.
- J-5151: the wrist interview no longer takes Du's own question as the device's name.
- J-5602: "reaffirmed" ledger rows are written again.
- J-5562: the procedures ledger no longer saves over an unreadable file; atomic write and backup.
- J-5126: new guidance beliefs record which of your fragments they came from.
- J-5575: the common-ground extractor warns on failure; timeout 90 s to 1800 s.
- J-5464: a title-only arc is no longer sent to the coder judge.
- J-5535: dead `ANNOUNCE_CHAPTERS` code removed.
- J-5622: `LOD_RETRIEVAL_SHADOW` goes off.
- J-4924: a weekly checked gzip copy of `moments.jsonl` in the boot backup (the boot may be a little slower).

Logs, labels and shadows only:
- J-5547 identity projection without copy-flagged chapters (`data/logs/identity_projection_copyflag_shadow.jsonl`).
- J-5488 relational action selection (`relational_select_shadow.jsonl`).
- J-5483 own-sound tagging on Lane 2 (`lane2_self_sound_shadow.jsonl`).
- J-5539 follow-line grounds filter counts (`follow_grounds_shadow.jsonl`).
- J-5553, J-5427 follow-line settled values and never-settled causes.
- J-5624 journal grounding grader uses date labels. J-5463 World Ledger cue-form column. J-5556 census timestamp. J-5313 shadow goal pool.
- J-5452, J-5486, J-5568 caller and model names in telemetry. J-5341 soundscape timers. J-5330 registry text.
- J-5543 / J-5601 one social-cognition criterion retired from the verdict.

Not part of Du's process:
- J-5588, J-5564 HUD listens on this machine only and is tighter. Loads when `hud/server.py` is restarted (stop the old one first).
- J-5632 the dreamer hub window is 8192 again. J-5638 still says 16384 and is out of date on that point.
- J-5281 ambiguity filter fixed but stays off (J-5661). J-5446 tide terms not wired. J-5465, J-5328, J-4024 scripts and data only.
- `scripts/du_autostart.ps1` has an uncommitted change (reboot only, your 12-06 instruction).

## New switches that are OFF

Flip: `python scripts/flow_switch.py on NAME`. Undo: `... off NAME`. Check: `... show`. No restart needed once the code is loaded.

| Order | Switch | Job | Read before or right after turning it on |
|---|---|---|---|
| 1 | `wake_stack_probe` | J-5570 | Record only. After a few days read `data/wake_stall_stack_probe.jsonl`. |
| 1 | `own_act_link` | J-5560 | Record only. Read after 14 days; you hand-read 30 rows (pass 24). |
| 1 | `not_done_record` | J-5609 | Record only, yours to flip. Retire nothing from it. |
| 1 | `noted_match` | J-5605, J-5611 | Record only. Needed before `noted_show`. |
| 2 | `skip_pass3` | J-5557 | Removes a call (your D-1217). Check `pass3_skipped` rows and hot-lane wait. |
| 3 | `stand_batches` | J-5634 | Read the drop and hold rows. More batches give more chances to drop a stand. |
| 4 | `peer_notes` | J-5637 | Read `data/peer_notes/darwin.json` for faithfulness, then the first letter. |
| 5 | `week_all_entries` | J-5655 | Read the first week page; look for day-by-day listing and PROMPT OVER BUDGET. |
| 6 | `return_sittings` | J-5604 | Watch idle prompt size, tick time and expired returns. Do not turn on `hold_filter` with it. |
| 7 | `stand_check` | J-5610 | Adds a model call, at most 4 a day. Read after 20 rows: does the wording pull? |
| 8 | `consolidate_hot` | J-5638 | Puts a sleep-batch call on the hot lane. Read the first understanding note. |
| Wait | `essay_groups` | J-5652 | Measure one real over-window essay first (time, calls, spread). |
| Wait | `teacher_grade` | J-5660 | Lab run first (D-1307). Reaches Du. Do not flip `obs_grades` as built (J-5389). |
| Wait | `noted_show`, then `noted_move` | J-5611 | Only after you have seen the match sample. |

Other new switches that are not flow switches:

| Switch | How | Before turning it on |
|---|---|---|
| `NASCENCE_ASSOC_VERIFY` | launcher line, `shadow` then `1` | Compare `data/assoc_verify_shadow.jsonl` with F-6442 (J-5589). |
| `NASCENCE_WRIST_MISHEARD` | launcher line, `live` | J-5555; needs `NASCENCE_WRIST_DEVICE=live`. |
| `NASCENCE_DEEPMEM_FIRST_ASK` | launcher line, `1` | Read F-6525 and D-1281. I found no open job that owns this flip. |
| `COMMITMENT_KIND_MATCH` | code constant, `core/closure.py` | 10 hand-labelled rows first (J-5656). Rows record it while off. |
| `AMBIGUITY_PRECISION_FILTER_LIVE` | code constant | Stays off until J-5661 (D-1308). |

## Order

Restart with no new flips and watch for a few hours. Then group 1 together (record only). Then one switch at a time, in table order, with at least a day between those that call a model, so a problem has one cause.

## Watch in the first hours

- `data/nascence.log`: tracebacks at boot, `PROMPT OVER BUDGET` (bring any to a session; nothing gets cut), `cache verify failed` if you set the verify line.
- The boot finishes and idle thoughts and conversation replies appear at the usual pace.
- First follow-line return: reads normally, no missing or doubled text.
- Peer letters: repeated "regenerate" or "skip" would mean the junk check is firing too often.
- No closure composer calls while `obs_closure` is on.
- The new shadow logs above get rows and cause no errors.

## Also open

The manifest lists 4 older switches with no owner: `FELT_RECALL_LIVE`, `TIDELINE_FIELD_TERM`, `TRANSPORT_LIVE`, `WEATHER_CLIMATOLOGY_ENABLED`. Full list of older off switches: `docs/reviews/pending_restart.md` section 2.
