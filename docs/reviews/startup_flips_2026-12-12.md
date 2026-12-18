# Start-up switches set on 2026-12-12 (J-FLIP)

Claude, under Travis's chat delegation 2026-12-12 ("look at doing all the flips we can"). Du was UP and was not restarted.
Every row takes effect only at Du's next start (code for these was committed after his 2026-12-11 21:31 boot).
Launcher lines are in `Nascence_Control_Panel.ps1`, `Start-REPL`. **Undo for a launcher line:** delete the line and restart Du.
Flow switches live in `data/flow_switches.json`; undo with `python scripts/flow_switch.py off NAME`.

| Job | Switch | What changed | Undo | Effect at |
|---|---|---|---|---|
| J-5445 | NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT | launcher line REMOVED (read done, F-6380); helper stays, default off | re-add `$env:NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT = "1"` | next start |
| J-5755 | hot_model_swap_detector | launcher runs `scripts\hot_model_swap_detector.py --session boot` before run_nascence; no model call | delete the line | next start |
| J-5775 | NASCENCE_CAPTURE_IDLE_PROMPTS | launcher `= "1"`; idle-thought prompts whole to data\idle_prompt_capture, 30 days | delete the line | next start |
| J-5748 | NASCENCE_TIER_INDEX_SHADOW | launcher `= "1"`; observe-only | delete the line | next start |
| J-5668 | NASCENCE_PLANT_CAUSE_SHADOW | launcher `= "1"`; log-only | delete the line | next start |
| J-5761 | NASCENCE_ESSAY_SOURCE_LABELS | launcher `= "1"`; capstone prompts label other books' facts | delete the line | next start |
| J-5983 | NASCENCE_EPOCH_SPLIT | launcher `= "1"` (D-1489 part 1) | delete the line | next start |
| J-5614 | PERCEPTION_INTERNAL_EVENT_TYPE_ON | `nodes/perception_node.py:16` False -> True (D-1266). Read first: Emotion already drops the "Event type:" line when input_type == internal; only timer/research/autonomous/dream cycles see the line, and for them "input" becomes "internal". event_type is read nowhere else. Label only | set it back to False | next start |
| J-5984 | flow switch refinery_partition | on (D-1489 part 2) | `python scripts/flow_switch.py off refinery_partition` | next start (code committed 12-12 11:43) |
| J-5985 | flow switch prompt_call_provenance | on (D-1487 option 1, hash-only, record only) | `python scripts/flow_switch.py off prompt_call_provenance` | next start (code committed 12-12 11:50) |
| J-5988 | flow switch creation_facts | on (D-1479, record only) | `python scripts/flow_switch.py off creation_facts` | next start (code committed 12-12 12:09) |

Already on, found and verified (no change made): J-5615 (core/world_objects.py:289-292 KING_TIDE_GATE_ENABLED True, 8 days, committed), J-5292 (WONDER_REASK True), J-5308 (SKETCH_SHADOW_LIVE True), J-5589 (NASCENCE_ASSOC_VERIFY "1"), J-5555/J-5729 (WRIST_MISHEARD/NAG_CAP "live"), J-5638 (consolidate_hot on). Held, untouched: J-5701, J-5709, J-5986, J-5290.

## Wave 3 (J-FLIP3, 2026-12-12)

| Job | Switch | What changed | Undo | Effect at |
|---|---|---|---|---|
| J-5992 | flow switch name_resolver_shadow | on (record only, data/name_resolver_shadow.jsonl) | `python scripts/flow_switch.py off name_resolver_shadow` | next start (code newer than 12-11 21:31 boot) |
| J-5990 | flow switch enactments_off_loop | on (deed read in worker thread, own sqlite connection, falls back inline on failure, same rows) | `python scripts/flow_switch.py off enactments_off_loop` | next start; read data/wake_stall_stack_probe.jsonl after |
| J-5991 | NASCENCE_MATH_WAYDOWN | launcher `= "1"` at Nascence_Control_Panel.ps1:420 (D-1491 Claude-ruled; J-5982 tests pass; fail-open) | delete the line | next start |
| J-5994 | dream_echo_guard, dream_pole_cut_guard | SKIPPED: no ruling covers them, J-5922 notes do not call them safe, they change dream text | (would be) `python scripts/flow_switch.py on NAME` after a ruling | - |

Post-boot-read-only jobs noted (flip applied, read owed at NEXT boot, left open and ready): J-5292, J-5555, J-5729, J-5589, J-5638, J-5386, J-5308, J-5755, J-5775, J-5761, J-5668, J-5983, J-5984, J-5985, J-5988.
