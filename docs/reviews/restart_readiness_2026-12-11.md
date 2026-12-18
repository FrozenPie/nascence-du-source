# Restart readiness, 2026-12-11 evening (J-5937)

**Verdict: GO WITH WATCH ITEMS.** One boot hazard was found and fixed (3c918cd4). Memory headroom is thin and is a
founder question (J-5938). Du was not started. All model servers started for the check were stopped.

## Fixed during the check

- **Two dreamer copies on Full Start (F-6927).** `launch_servers.ps1` starts Gemma on :11442 and does not wait for it.
  `supervisor.ensure()` then saw 503 and started a second one, and Windows let both listen. `scripts/supervisor.py`
  now waits when a llama-server is already loading. Checked against a real server: one process.
- **J-5921.** `scripts/test_world_ledger_ask.py` no longer reaches the live ledger (c017c9e7). 4 fake rows removed from
  `data/co_recall_ledger.jsonl`, 210600 to 210596 lines. Backup: `data/co_recall_ledger.jsonl.bak_J5921_20261211`.
  No sibling-tick store held them.

## Static and smoke

- 2424 files under core/, nodes/, scripts/ compile except `scripts/archive/_patch_world.py` (archived, never imported).
- 519 core/ and nodes/ modules and `run_nascence` import in a clean worktree. No undefined global names in the changed files.
- The four launch .ps1 files parse. All six supervisor specs have their binary and model files.
- `scripts/life_smoke.py`: ALL OK. It tests world stores, not the orchestrator.

## Servers (no Du, no supervisor loop)

All six start: hot :11433, judge1 :11439, judge2 :11440, take :11445, eye :11446 healthy within 50 s; dreamer :11442
healthy 14 s after launch when alone with a warm file cache. Tiny requests answered on hot, judge1, judge2; the eye
described a test image (37 s); take answers on `/api/chat`, which is the path the code uses.

## Memory (F-6928, J-5938)

| working set / private, GB | |
|---|---|
| judge1 (resident) | 14.7 / 9.6 |
| take (resident) | 8.2 / 5.3 (6.9 before use) |
| judge2 (lazy) | 8.2 / 5.3 |
| hot | 1.2 / 7.3, GPU card 6.9 of 11 GB |
| dreamer awake | about 25 of free RAM; released when it sleeps |
| eye while looking | about 7.5 (earlier measurement, J-5924) |

Free RAM: 53 GB before; 24 GB with the others loaded and the dreamer asleep; **0.7 GB** low point with the dreamer awake.
Du himself is about 3 GB and is not in that figure.

| | alone | all three at once |
|---|---|---|
| dream, waking | 42 s | 108 s |
| judge2, 500 tokens | 51 s | 93 s |
| take, 500 tokens | not measured at 500 | 88 s |

With the dreamer already awake the dream generated at 3.6 tokens a second against about 10 alone. The prompt was the
largest real J-5918 trial input (2660 tokens, an extraction, about 50 tokens out), so the time for a long scene is an
extrapolation: a few minutes, inside the 1500 s timeout. In the first run the dreamer's first load, with everything else
loading and working, had not finished after about 7 minutes.

Revert to the old dreamer: put `yi` in `data/dreamer_engine.txt`, stop and start the servers, then Du.

## Tests

All tests changed or named in today's commits pass except four that fail the same way at 89b4d1f6 (before today),
J-5939: `_test_J-2910_empty_cargo.py`, `dream_close_reason_judge_test.py`, `stand_deed_link_test.py`,
`tests/test_flow_W3.py` (2 of 22).

## Repo checks

function_size_ratchet green; cut_census green (120 <= 126); prompt_registry OK (one warning: P-0021 DEAD with a caller).
estate check: two uncarded review sheets are now carded; `handoffs.md` and `reviews.md` are over their size cap (the tool calls it a design
question). `data/nascence.log` still carries PROMPT OVER BUDGET lines for the hot lane (88k chars against 73,728).

## Flags the manifest calls orphaned (all off)

- `CHAPTER_DESCENT_SHADOW`: observe-only reading of which chapter members lie near the present cue.
- `WRITE_AHEAD_LIVE`: write curiosity ignition questions ahead, in idle gaps.
- `deliberation.ENABLED`: the three-pass grounded-why.
- `LOD_RETRIEVAL_SHADOW`: level-of-detail retrieval shadow; D-1294 switched it off.
- `CRITIC_INTERNAL_SHADOW_ALONGSIDE`: shadow critic beside internal drafts.
- `DECOMPOSED_CRITIC_INTERNAL_FRAMING_ON`: internal-draft framing for the decomposed critic.
- `EMOTION_CURIOSITY_SHADOW`: candidate seven-channel curiosity prompt (D-0555 phase 1).
- `NUDGE_LIVE`: reader that surfaces a real transport surprise.
- `ENABLE_UNIFIED_INFERENCE`: scaffold, disabled by design.

## Start and first hour

Open the Control Panel (`Nascence_Control_Panel.ps1`) and press **[1] Full Start**.

- `data/logs/supervisor_events.log`: expect "dreamer_hub is already loading ... waiting" or "adopted"; no repeating
  "dreamer_hub is DOWN". Entries from 16:52 to about 17:45 today are this check, not Du.
- Task Manager: one llama-server for :11442, and free RAM when a dream or a peer note runs.
- `data/nascence.log`: transport errors, "all servers exhausted", Tracebacks, PROMPT OVER BUDGET.
- First dream scene: that it arrives from `gemma-4-26b-a4b` and reads whole.
- New files should begin filling: `data/critic_replies.jsonl`, `data/night_likelihood.jsonl` (night only).

## Not verified

The orchestrator itself (no boot, no cycle); the Full Start script run end to end; a long dream scene; the eye and a dream
at the same moment; a cold-disk boot after a machine reboot; Ramses lanes.

## Update: judge-1 and the eye moved to the 26B (J-5940, D-1463)

- **Close any Control Panel window opened before this change and open a new one before [1].** An old window still points
  the eye at :11446, which is no longer started.
- :11439 (gemma4:12b) and :11446 (eye ollama) are not started. :11442 serves dreams, all eight friends, the former
  judge-1 calls and the eye (vision projector, CPU), and now sleeps after 900 s idle, not 60.
- Started with `launch_servers.ps1` (no Du): hot, :11440, :11445, :11442 only. Judge call 5 to 8 s alone, a look 10 s;
  behind a 146 s dream the judge answered at 149 s and the look at 159 s (client limit 900 s).
- **Free RAM at the worst point 12.5 GB** (was 0.7), dreamer, :11440, hot generating and a look queued. GPU used by the
  hot lane only.
- First hour: no `transport error` for :11439; eye rows in `data/eye_log.jsonl` say `looked`.
- Revert: `12b` in `data/judge1_engine.txt` (judge-1), `qwen` in `data/eye_engine.txt` (eye); stop and start servers, then Du.
