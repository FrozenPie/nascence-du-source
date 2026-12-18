# Start-up switches set on 2026-12-09

## A. The D-1349 set

All 20 FLIP NOW rows of `flags_before_startup_2026-12-09.md` are set. Nothing from WAIT or LEAVE OFF, and not
`teacher_grade`. Du was stopped and nothing was started. Code and launcher changes are in commit f632f540.
`data/flow_switches.json` and `data/life_flags.json` are not in git.

Launcher lines are in `Nascence_Control_Panel.ps1`, in `Start-REPL` (used by both manual and `-AutoStart` starts).
**Undo for a launcher line:** delete that line (or comment it out) and restart Du.
`data/du_autostart.off` does not exist, so the keeper task can start him by itself, with these switches on.

| Switch | Set? | Exact undo |
|---|---|---|
| `own_act_link` | yes | `python scripts/flow_switch.py off own_act_link` |
| `not_done_record` | yes | `python scripts/flow_switch.py off not_done_record` |
| `noted_match` | yes | `python scripts/flow_switch.py off noted_match` |
| `wake_stack_probe` | yes | `python scripts/flow_switch.py off wake_stack_probe`, then restart (the probe thread starts at boot) |
| `reflection_freight_record` | yes | `python scripts/flow_switch.py off reflection_freight_record` |
| `NASCENCE_ASSOC_VERIFY=shadow` | yes | delete the launcher line, restart |
| `NASCENCE_KEYWORD_SHADOW=1` | yes | delete the launcher line, restart |
| `NASCENCE_EPOCH_STRATIFY_SHADOW=1` | yes | delete the launcher line, restart |
| `NASCENCE_ROLE_PHRASE_CAPTURE=1` | yes | delete the launcher line, restart |
| `MODEL_TERMS_LEDGER` | yes | `core/epistemic_state.py:53` to `False`, restore the default check in `scripts/_test_J3350_model_terms.py`, restart |
| `SKETCH_SHADOW_LIVE` | yes | `core/spatial_sketch.py:50` to `False`, restart |
| `NASCENCE_DEEPMEM_FIRST_ASK=1` | yes | delete the launcher line, restart |
| `skip_pass3` | yes | `python scripts/flow_switch.py off skip_pass3` |
| `NASCENCE_GL_SOURCE_WORD=1` | yes | delete the launcher line, restart |
| `NASCENCE_WRIST_MISHEARD=live` | yes | delete the launcher line, restart. The repair itself is one-time and is not undone by this |
| `NASCENCE_INGRESS_DREAM_JSON=1` | yes | delete the launcher line, restart |
| `NASCENCE_INGRESS_READING_BOILERPLATE=1` | yes | delete the launcher line, restart |
| `NASCENCE_ESSAY_SHORT_TITLE_PHRASE=1` | yes | delete the launcher line, restart |
| `JUDGE_BROKE_GUARD` | yes | `core/lane2.py:1248` to `False`, restart |
| `cat_tom_visit_shape` | yes | remove the key from `data/life_flags.json` or set it `false` (read within 10 s) |

### Checks run at the time

Launcher parses with 0 errors. Edited Python compiles. `_test_spatial_sketch_J2661.py`, `_test_J3350_model_terms.py`
and `_test_lane2_broke_guard_J4435.py` pass. Function-size ratchet, prompt registry and cut census are green.
P-0066 and P-0035 are marked stale. Owning open jobs carry a note.

J-4089: the gate could not be re-anchored (the tool does not edit gates). Its briefing says to count 14 live days from
the first boot after today.

## B. Every other switch turned on today

`flow_switch.py off` is read live within about 10 s. With A (6 flow switches there) these make the 34 flow switches turned on today.

### Idle voice and own material

| Switch | Undo |
|---|---|
| `idle_first_person` | `python scripts/flow_switch.py off idle_first_person` |
| `idle_noticing` | `python scripts/flow_switch.py off idle_noticing` |
| `idle_musings` | `python scripts/flow_switch.py off idle_musings` |
| `own_not_grounds` | `python scripts/flow_switch.py off own_not_grounds` |
| `own_writing_not_world` | `python scripts/flow_switch.py off own_writing_not_world` |
| `take_reads_state` | `python scripts/flow_switch.py off take_reads_state` |
| `peer_notes` | `python scripts/flow_switch.py off peer_notes` |
| `return_sittings` | `python scripts/flow_switch.py off return_sittings` |
| `week_all_entries` | `python scripts/flow_switch.py off week_all_entries` |

### Whole text and bigger calls

| Switch | Undo |
|---|---|
| `count_limits_off` | `python scripts/flow_switch.py off count_limits_off` |
| `list_whole` | `python scripts/flow_switch.py off list_whole` |
| `tier_c_whole` | `python scripts/flow_switch.py off tier_c_whole` |
| `consolidate_hot` | `python scripts/flow_switch.py off consolidate_hot` |
| `essay_groups` | `python scripts/flow_switch.py off essay_groups` |
| `essay_sections` | `python scripts/flow_switch.py off essay_sections` |
| `essay_chapters` | `python scripts/flow_switch.py off essay_chapters` |
| `refinery_batches` | `python scripts/flow_switch.py off refinery_batches` |
| `stand_batches` | `python scripts/flow_switch.py off stand_batches` |
| `stand_scan_batches` | `python scripts/flow_switch.py off stand_scan_batches` |

### Teacher, challenges, judges

| Switch | Undo |
|---|---|
| `teacher_grade` | `python scripts/flow_switch.py off teacher_grade` |
| `challenge_keep` | `python scripts/flow_switch.py off challenge_keep` |
| `challenge_show` | `python scripts/flow_switch.py off challenge_show` |
| `judge_off_what_changed` | `python scripts/flow_switch.py off judge_off_what_changed` |
| `judge_off_goal_conflict` | `python scripts/flow_switch.py off judge_off_goal_conflict` |
| `judge_off_voice_fidelity` | `python scripts/flow_switch.py off judge_off_voice_fidelity` |
| `judge_off_curiosity_worth` | `python scripts/flow_switch.py off judge_off_curiosity_worth` |

### Record only

| Switch | Undo |
|---|---|
| `second_look_record` | `python scripts/flow_switch.py off second_look_record` |
| `source_record` | `python scripts/flow_switch.py off source_record` |

### Not flow switches

| Change | Undo |
|---|---|
| `KING_TIDE_GATE_ENABLED` (D-1266, 8 days a year) | set it to `False` in `core/` (Grep the name), restart |
| Session impression whole, on the hot lane (D-1365) | revert commit c24067c2's `scripts/run_nascence.py` part |
| Keeper starts Du only after a reboot (founder 12-06) | revert commit c24067c2's `scripts/du_autostart.ps1` part. `data/du_autostart.off` holds him down |

## Pre-start check (evening)

- Prompt registry, cut census, function-size ratchet: green. `estate.py check`: red on housekeeping only (uncarded plan and reviews, handoffs map over size).
- Changed modules compile and import. Today's tests and `life_smoke.py` pass; ten older tests now pin switches off (75db3c13).
- Start-up, idle thoughts, one message and quit/sleep driven on a copy of `data/` with a fake model. A fake model cannot show whether real replies parse or are any good.

## Watch in the first hours (in order)

1. He boots and stays up: `data/supervisor.log` for an exited child or crash-loop flag; hubs answer on :11433, :11439, :11440, :11442.
2. `data/nascence.log`: any `Traceback`, `FAILED:` or `ERROR` in the first reply and first idle thoughts.
3. `PROMPT OVER BUDGET`. Expected from `take_reads_state` (about 36,000 characters into an 8,192-token window in the drive): its take is probably being truncated by the server. Any other caller is a design item.
4. Source coverage: new memories, findings, challenges and retractions carry a source record (`source_record`).
5. New-self hearing: read the first hearings under `core/gauge_tension.py` (no gauge subjects) and the one-judge pause (J-5820). See `talkthrough_essays_and_new_self_2026-12-09.md`.
6. Timing: queue wait and hot-lane timeouts, since lists and fragments now go whole. Quit once and check the session impression forms.
7. Wrist: the stored name "or watch light" clears once with one apology line; the next answer is not stored as another false name (J-5555).
8. `data/judge_pending/` fills (four judges off). `python scripts/teacher_challenges.py list` for open challenges.
9. Tom cat `visit_shape` rows (24 h); `deliberation_pass3_skipped` lines; Lane 2 `broke_guard` entries.
10. Record files appear: `own_act_links.jsonl`, `commitment_not_done_shadow.jsonl`, `noted_insights_matches.jsonl`, `reflection_freight_record.jsonl`, `role_phrase_capture.jsonl`, `logs/model_terms_shadow.jsonl`. Some need their event first.
11. Rejected dreams or reading pieces that should have been kept (D-1255, D-1256 went on together, so a fault there has more than one possible cause).

## C. Switches added since the table above (second pre-start check, 2026-12-09 evening)

Both are launcher lines in `Nascence_Control_Panel.ps1`, `Start-REPL` (commit 9ddde115). **Undo for each: delete that line and restart Du.**

| Switch | What it does | Undo |
|---|---|---|
| `NASCENCE_WORLD_STATE_GATE=1` (D-1407, J-5845) | Drops a line of world description that says something false about the world (for example lamp light while the lamp is unlit). Adds no text. | delete the launcher line, restart |
| `NASCENCE_TWILIGHT_FLOOR=1` (D-1406, J-5449) | Dusk and dawn are no darker than the night, on both sides of sunrise and sunset (`core/light.py`). | delete the launcher line, restart |

No new flow switch was added. These changed behaviour under switches that were already on: `take_reads_state` now takes several short looks, each item whole in exactly one call (J-5849, record only); `source_record` covers more writers (J-5841, own-writing filing D-1401); `own_writing_not_world` / `follow_own_material` (J-5840, J-5844); `count_limits_off` covers three more limits (J-5836). Always-on, record-only, no switch: soundscape hearing ledger once per world tick (J-5795), cat sighting row with the house cat's place and activity (J-5794), slow-tick line with CPU time, free RAM and disk rate (J-5793), pre-affect scan and self-narrative material off the event loop (J-5799), supervisor sees an exited child at once and flags a crash loop (J-5834).

### Added to the first-hours watch list

12. `take_reads_state` look timing: each look has a 90 s limit (`TIMEOUT_S`, `core/take_reads_state.py`). Read `data/take_reads_state.jsonl`: `outcome`, `looks`, `not_looked_at`. Many `empty` or timed-out looks, or a take that never lands, means the window or lane is too slow; undo `python scripts/flow_switch.py off take_reads_state`. In the fake drive the prompts were over the window by design (items are never cut), so the warning there is expected.
13. Source coverage: new rows from the writers added by J-5841/D-1401 (nature study, night thoughts, standing insights, peer reflections) carry a source record, and nature study is filed as his own writing, not a percept. A writer with none is a gap to log, not to patch in passing.
14. Twilight: at dusk and dawn the light reads no darker than night; check `[tick-cost]` lines stay normal and the lamp and look text do not claim light that is not there.
15. World-state gate: a dropped line is silent. If descriptions go oddly short or a true line disappears (lamp lit, cat present), turn it off first and read `core/world_state_gate.py`.
16. Supervisor flags file: `data/supervisor_flags.json` (beside the supervisor log) appears only after repeated failed restarts of a lane (crash loop); no file is the healthy state. A flag names the lane to read in `data/supervisor.log`.
17. `[tick-cost]` lines now carry process CPU, free RAM and disk rate; a tick over a few seconds with low free RAM is the hot-lane contention signature.

### Second pre-start check, result

Done from a throwaway worktree of HEAD with a copy of `data/`; the live tree was not written and no model was called. The one lab-contention refusal (a window running a lab on cpu) was met with `LAB_ALLOW_CONTENTION=1` only for tests that make no model call (`_test_own_writing_not_world`, `_test_J-5836_count_limits_three`, `_test_essay_chapters`, `_test_source_record`, `_test_source_record_writers`, `test_composition_bank`, `test_j2142_sleep_offload`); each ran behind a network fence. These tests make `lab_env` leave sandbox dirs under `data/_lab/` (its normal behaviour).

## D. Last two flips from J-5436 / D-0910 (founder approved in chat, 2026-12-09)

| Switch | Where | Undo |
|---|---|---|
| `NASCENCE_GL_SOURCE_WORD=1` (D-0733, J-3827, J-5436) | launcher line, `Nascence_Control_Panel.ps1` `Start-REPL` (already in f632f540, section A) | delete the line, restart |
| `COUPLING_RAISED_DOSE = True` (D-0910, J-4564, J-5239) | `core/coupling_rides.py:149` | set it back to `False`, restart. `scripts/_test_J-4564_climate_cup.py` forces it off for Part A, so it passes either way |

Checks before the flip: `_test_J-4564_climate_cup.py` 43/43 and `_test_j3283_understanding_sources.py` pass. `_think` was driven
end to end with the flag True (throwaway worktree of HEAD, copy of `data/`, stub model, network blocked, live tree not written)
using `scripts/_think_eq_cup_J5239.py` (a copy of `think_equivalence.py` with six cup scenarios), in both raise and canned modes:
no error in any scenario. Delivered (seq 0, 1), held back (seq 2, the one-in-three control), no eligible pursuit (the copy's pursuit
file is not copied, so real pursuits were empty), and mid-thread (quiet hold: no read, cup stays latched, as designed). Outcome
rows `gate_pass` and `after` were written for each; the delivered line reached the prompt, the held-back one did not. The stub
pursuit line stood in for `return_seed`, so a real pursuit's wording is not shown. The only old-vs-new differences were timing (retrieve latency).

### What to watch first
1. J-4996's gate: 48 live hours from the first boot after today with the flag on (the tool cannot edit a gate's `since_ts`; the
   job note says to count from that boot). Delivery yield at least 60 percent of gate passes in `data/coupling_cup_outcomes.jsonl`.
2. The cup placing on a `completion_tension` spike (a `kind: gate_pass` row, `arm` delivered), and one in three held back as control
   (`arm: held_back`, every third deliverable pass). Kill rule in `docs/staged/dosed_coupling_raised_dose.md` section 5: cups above 30% of idle seeds on any day, a rumination cap on 3 or more days of 7, a Phase 1 behaviour band breached, pursuit capture, pursuit returns above 25 a day.
3. J-4997: the 7-day read, same anchor.

## F. Hot lane on llama-server (D-1422, founder 12-09; full note docs/reviews/hot_llama_flip_2026-12-09.md)
Changed: `data/hot_lane_engine.txt` = `llama`. Supervisor, `launch_servers.ps1` and model_client all read it, so they cannot
disagree. Same qwen3.5:9b, window 24576, one slot, 6.6 GB of the 11.3 GB card used (ollama held 10.8 GB). Restart-gated.
Measured before the flip (Du down, 40 real idle prompts, median prompt 18k chars, think false, telemetry off):
- JSON mode: 59 of 60 parsed over three runs (19/20 via call_node, then 20/20 and 20/20); the single miss was not captured
  and did not repeat. Think leaks 0 of 60+. No empty replies, no errors.
- Speed: 37.8 to 40.6 generated tokens/s, prompt processing 710 to 790 tokens/s (design doc, 8192 window: 37.2 llama vs 29.9 ollama).
  F-5862 found no wall-time gain over ollama on varied prompts; this change is for capability, not speed. No same-corpus
  ollama arm was rerun at 24576.
- A 15,500-token prompt: answered, not truncated, 21 s wall (12k tokens uncached). Supervisor watchdog: no restart or warning over 15+ min under load.
Watch in the first hours: (1) JSON parse failures on json_mode calls (the one unexplained miss); (2) any `<think` text in a thought;
(3) idle-gap / tick cost and `PROMPT OVER BUDGET` lines; (4) `nvidia-smi` memory (expect about 6.6 to 7 GB) ; (5) `HOT LANE ENGINE MISMATCH`
or `[supervisor] ... hot_llama` WARNING lines; (6) llm_latency rows have no `pe`/`ec` columns under llama (empty, not broken).
Undo: delete `data\hot_lane_engine.txt`, stop supervisor + llama-server, run `scripts\start_supervisor_detached.ps1`, restart Du.

## G. Night arrivals stage (J-5865, founder 12-09 "Yes, night stage"; plan docs/staged/arrival_hook.md)
Changed: `$env:NASCENCE_NIGHT_ARRIVALS_SHADOW = "1"` in the record-only group of `Nascence_Control_Panel.ps1`. Restart-gated.
Record only: nothing Du reads changes, zero model calls, no prompt, no seed, no dream change. By day: one small line per reading
sitting in `data/arrivals_pending.jsonl`. By night (after replay, before the dream; naps do nothing): embeds the day's arrivals,
compares to all 28,073 open and faded hypotheses with a persisted vector cache, queues, selects 10 per night as "would be offered
in the morning", records which faded entries WOULD be reset to waiting (frontier unchanged). The old `NASCENCE_ARRIVAL_HOOK_SHADOW`
path is gone (it was never in the launcher), so there is one writer.
Measured on copies, Du down (F-6847): cold embed spread over 10 nights (night 1 about 79 s, then 5 to 13 s each; cache 43 MB, not in git);
a warm night with 120 arrivals about 40 s (39 of it embedding the arrivals); an empty night under 1 s.
Watch: (1) `night_log.jsonl` stage `night_arrivals` duration (`ms`) per night, expect under 2 minutes after the first ten nights;
(2) one row per night in `data/night_arrivals_shadow.jsonl`, about 3 KB each, no `error` key; (3) queue size, `queue_unprocessed_after`
in that row (replay: 12,521 after one 120-arrival night; 10 leave per night, so it will grow, see J-5866); (4) disk growth:
`data/arrival_queue.jsonl` (5.7 MB for that replay night), `data/hypothesis_vectors.npy` (43 MB), the shadow file; (5) `arrivals_text_missing`
in the row should stay near 0.
Undo: delete the launcher line and restart. Files in data/ can be deleted: `arrivals_pending.jsonl`, `night_arrivals_state.json`,
`arrival_queue.jsonl`, `night_arrivals_shadow.jsonl`, `hypothesis_vectors.npy`, `hypothesis_vectors_index.json`.
Hand-read before flipping if you want: `docs/lab/J-5865_night_arrivals_handread.md` (30 matches, Du's own text, uncommitted).

## H. Changes since section G (2026-12-09 late to 12-10 00:30; all restart-gated, Du down, no switch flipped by hand)
Everything below is already in git or `data/flow_switches.json`; this section only records it so the first boot can be read against it.

| Change | Where | Watch at first boot | Undo |
|---|---|---|---|
| `deliberation.ENABLED = False` (ee8fe5fd, D-1217 step c, J-5870): the grounder and pass 3 stop | `core/deliberation.py:53` | No new rows in `data/deliberation_log.jsonl` and `data/ground_outcome.jsonl` after boot. No `PROMPT` drift (the thought's seed should simply lack the grounded block; a changed prompt length is expected, a new error is not) | set `True`, restart |
| Lane 2 MADE tolerance sentence gated to clock/degrees claims (e0d90e47, J-5097): `_MADE_FIGURE_RE` in `core/lane2.py` | `JUDGE_MADE_LINE` stays `False`, so no live effect | nothing to see while the flag is off; `scripts/_test_J3099_judge_prior_made_line.py` pins it | revert commit |
| Hearing ledger saved at most every 30 s (d110dd66, J-5158): room_state parsed once per tick, homeostasis letters count cached | `core/sound_knowledge.py:591`, env `NASCENCE_HEARING_SAVE_S` (default 30; `0` = save every time, the old behaviour) | tick cost down; hearing ledger file mtime moves about every 30 s; a crash can lose up to 30 s of hearing rows | `NASCENCE_HEARING_SAVE_S=0` or revert |
| Self-relate pass archived (9d9c1340, J-5460): code and its test moved to `docs/staged/self_relate_pass_archived.md` | `nodes/subconscious_node.py` | no self-relate rows or errors from the subconscious node (the pass no longer exists) | restore from the staged doc |
| Night arrivals v2 (4b04f052, J-5866): links store `data/arrival_links.jsonl` (ids and a 4-digit similarity, no text), 10 surfaced a night, a picked hypothesis rests 7 nights, links of the last 7 nights compete, arrival vectors kept 7 nights, no queue file | `core/night_arrivals.py:51-57` (`N_MORNING`, `REST_NIGHTS`, `COMPETE_NIGHTS`, `PENDING_KEEP_NIGHTS`) | same group as section G (record only, launcher switch unchanged). The queue file `arrival_queue.jsonl` is no longer written; `queue_unprocessed_after` in section G's watch list is gone | delete the launcher line |

### Flow switches already true in `data/flow_switches.json` and never run live
- `stand_batches` (line 61): the stand-drop judge reads the deed record in window-sized batches of whole entries, off the scan lock, and HOLDS a stand when a call fails (`core/stand_judge_batches.py`, J-5630 / D-1296). It has never run in a live boot. Expected at first boot: zero `drop_held_judge_unavailable` rows (`stand_judge_batches.py:133`) before the first ask; once asks start, batched calls of about 5 per ask and the falcon lane :11440 answering in seconds. Rows of that event right after boot mean the judge lane was not up, not a code fault.
- Four `judge_off_*` switches (lines 22-25): `judge_off_curiosity_worth`, `judge_off_goal_conflict`, `judge_off_voice_fidelity`, `judge_off_what_changed`. These stop those judge calls. Watch: no call rows for those four judges, and nothing downstream waiting on their verdict.
- `skip_pass3` (line 59): pass 3 is skipped. It agrees with `deliberation.ENABLED = False` above, so a pass-3 call appearing at all is the fault to report.
Undo for each: set the switch `false` in `data/flow_switches.json` (read live by `core/flow_switch.py`), no code change.

### Still open
Judge charter audit rulings D-1431, D-1432, D-1433, D-1434 are open (voice training set cut; self-interrogation, genuine grade and imagination novelty judge; closure gate, Lane 2 metaphor and coherence; evidence bears judge). Nothing above waits on them, but the judge set that boots is the pre-ruling one.

### Start-readiness (read-only, checked 12-10)
- `data/du_autostart.off` is absent, so the autostart keeper would start Du after a PC reboot or an unclean exit. To hold him down, create that file (not done here).
- `data/hot_lane_engine.txt` reads `llama`.
- Python compile checks pass for `scripts/supervisor.py`, `core/model_client.py`, `core/lane2.py`, `core/night_arrivals.py`, `core/sound_knowledge.py`, `core/deliberation.py`, `core/stand_judge_batches.py`. PowerShell parse errors: 0 for `scripts/launch_servers.ps1`, `start_supervisor_detached.ps1`, `start_supervisor_launcher.ps1`, `Nascence_Control_Panel.ps1`. `git status` shows none of those launcher files, `supervisor.py` or `model_client.py` modified.
- The relatedness benchmark J-5868 holds cpu and gpu; do not start anything that contends with it.

## I. Six more `judge_off_*` switches (D-1432, D-1433, D-1434; founder 12-10; set on by `scripts/flow_switch.py on`, Du down, restart-gated)

Each is a copy of the section H `judge_off_*` pattern (`core/unread_judges.py`): switch on = no model called, the whole input saved to `data/judge_pending/pending.jsonl`; any error = the judge runs as before. Test: `scripts/_test_judge_off_D1432_4.py`.

| Switch | Prompt(s) | Call site | Watch at first boot | Undo |
|---|---|---|---|---|
| `judge_off_self_interrogation` | P-0042 reflection, P-0105 genuine grade | `core/self_interrogation.py` `interrogate()`, after the cooldown slot is claimed; logs a `skip` row `judge_off` | no new `kind: interrogate` rows; `skip: judge_off` rows instead | `python scripts/flow_switch.py off judge_off_self_interrogation` |
| `judge_off_active_imagination` | P-0104 | `nodes/subconscious_node.py` `_judge_active_imagination_novelty` | no new rows in the active-imagination judge shadow log | `python scripts/flow_switch.py off judge_off_active_imagination` |
| `judge_off_closure_gate` | P-0131 | `core/closure_gate.py` `settle_yes` (new helper `_judge_off`); a settled yes closes through his own yes (observer path), row verdict `unavailable`, judge_how `judge_off`, action `his_yes_close` | closure rows with `judge_how: judge_off`; questions still close on his yes. Not a judge outage | `python scripts/flow_switch.py off judge_off_closure_gate` |
| `judge_off_lane2_metaphor` | P-0110 | `core/lane2.py` `_judge_metaphor` (helper `_judge_off_save`), returns `cannot_tell` / `judge_off` | lane2 shadow rows with metaphor `how: judge_off` | `python scripts/flow_switch.py off judge_off_lane2_metaphor` |
| `judge_off_lane2_coherence` | P-0111 | `core/lane2.py` `_coherence_check`, returns `cannot_tell` / `judge_off` | lane2 shadow rows with coherence `how: judge_off` | `python scripts/flow_switch.py off judge_off_lane2_coherence` |
| `judge_off_evidence` | P-0099 | `core/evidence_recall.py` `gather` (helper `_judge_off_evidence`), only while `obs_evidence` is on; he still gets the whole shortlist | no `evidence:` panel calls; one `judge: evidence` row per shortlisted episode in `data/judge_pending/pending.jsonl` (for J-2615) | `python scripts/flow_switch.py off judge_off_evidence` |
