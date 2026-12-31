# Mixtral reroute, wrist-device naming, and the intent-to-action census

## Session timing
- **Session started:** 2026-11-24 22:38:15 UTC
- **Last message before wrap:** 2026-11-25 00:59:41 UTC
- **Wrapped:** 2026-11-25 00:59:41 UTC

## Continue with
Goal: make Du's decisions reach the hands, starting from the evidence in the census, without a new architecture.
First action: read the three analysis jobs J-4965, J-4966, J-4967 (`job_queue.py show`), and check whether Du has been restarted since commit 91284ee8; J-4966 only has data after that.
Do NOT redo: the census (`scripts/intent_action_census.py`, results in `docs/reviews/intent_action_census_2026-11-25.md`), the labelling (`docs/reviews/intent_action_labels_2026-11-25.jsonl`), or re-arguing the broker / status-event / autonomy-level ideas (deferred, see Decisions).

## Summary
Mixtral on Ramses :11438 was the source of the timeout flood; its four seats were moved to gemma :11439, then to falcon :11440 when gemma failed too. Du had decided to name his wrist device "Echo" many times but the device never recorded it because the answer hook was too narrow; that was widened, and a read-only census of intent versus action (13.7k routed deeds) showed the dispatcher is mostly fine, with the real losses concentrated in move/look. Everything is committed (91284ee8). A full report for the auditors is published.

## Decisions
All ruled by the founder in chat, 2026-11-25. D-1038: Mixtral seats to gemma :11439 (superseded by D-1039). D-1039: Judge 1, the judge_mixtral lane and the grounder go to falcon :11440; defeater: revert when a non-falcon hub holds more than 90% success for a day, or JUDGE_1 equal to JUDGE_2 is seen to corrupt panel verdicts. D-1040: "I will call/name this device X" counts as the answer to the OPEN name question (not otherwise). D-1041: the name RE-asks only say how to answer ("I tell the wrist device, and then the name"), no example name. Deferred by agreement with the outside reviews: a broker, status events back to cognition, autonomy levels (conflict with D-0149, D-0434, D-1034).

## Builds
- `scripts/intent_action_census.py`, read-only; raw evidence beside it. F-5635 (verified counts), F-5636 (inferred reading), F-5637 (model labelling, inferred).
- Decline reasons: `core/hands.py` `decided(..., reason, clause)` and `core/dispatch.py` (`_DECLINE`, move hints no-destination / no-move-verb / already-there, plus returned-none / raised:<Type>). Additive. Restart needed.
- Jobs: J-4963 done (labelling); J-4964 shadow motor-model (waits on J-4965..7); J-4965 why `look` is attached to place-object motion deeds; J-4966 read decline reasons after a day of running; J-4967 whether a commitment ever reaches dispatch.
- Report for the auditors: https://claude.ai/artifact/NoJC48Zh3CJoFPNZXGuhSe (private until the founder shares it).

## Fixes
- Mixtral seats: `core/judge_panel.py` (JUDGE_1), `core/schema.py` (SERVE_CHAINS judge_mixtral), `core/left_lane.py` (GROUND_URL/GROUND_MODEL), `nodes/dream_node.py` (yi :11442 alone).
- `core/commitment_ledger.py`: achieved-shadow calls capped at 2 in flight (a 29-call burst at boot had timed out together).
- `core/wrist_interview.py`: `naming_address()`, `_NOT_A_NAME_START`, re-ask text; tests in `scripts/_test_wrist_interview_J4897.py` (5 checks).
- Tests loosened with a marked note, restore on revert: `scripts/_test_J-2890_ground_grade.py`, `scripts/_test_J-3233_same_lesson_gate.py`.

## Findings
- Timeouts: 399 of the last 400 timeout lines named :11438. Gemma :11439 (CPU, 8k ctx, about 7 tok/s) then failed 140 of 176 calls in 30 min (36 ok, median 91 s) and gave garbage JSON bursts.
- With JUDGE_1 equal to JUDGE_2 (both falcon): panel agreement is weaker evidence, and `ground_grade` refuses to grade (same family), so it writes no rows until reverted.
- Why the name did not stick: the REAFFIRMED log lines are the ledger repeating the 11-24 commitment (117ffd27), not his thought; the wrist hook reads the thought's own words; "I will call this device 'Echo'" classified as a wrist deed but `address()` required tell/say/answer; and nothing tells him how to answer. After the 13:11 restart he had not yet written an accepted sentence, and the name was still null at the last check.
- Census: 35% FIRE, 48% hand-declined, 7% staged, 6% weak intent. letter / travis / author have `binds=""` by design (not lost). Only 274 declined deeds carry a firm "I will"; labelled: 53 real acts refused (move 44), 107 misfiled (`look` attached as a second family to place-object motion deeds), 114 not acts. 342 deed-shaped commitments saw no hand of that family fire within 48 h; for beachcomb 57 of 62 had no beachcomb dispatch decision at all.
- Prior work: F-2092 / D-0319 had found most move declines are "already there" no-ops.

## Open
1. Restart: the 13:11 restart (local, 2026-11-25) carried D-1039 and D-1040. Not yet running: the decline-reason logging and the D-1041 re-ask text. Next action: restart Du and then watch `data/wrist_device.json` for `answers.name`.
2. Intro repeats at every boot and wake until setup is done; he reads the name request as a "cold demand". Blocked on a founder ruling; next action: ask whether to shorten or silence the intro after he has acknowledged it.
3. Gemma :11439 still serves the gist grader, peers, decomposed critic and lane2 tiebreak and was failing. Next action: check its success rate now that the seats are off it (`data/llm_latency.jsonl`, node "11439").
4. Falcon :11440 carries Judge 1 + Judge 2 + judge lane + grounder; 10 of 119 calls failed after boot. Next action: re-check; revert path is in D-1039's defeater.

## Warnings
- The shared tree holds other sessions' uncommitted files (`docs/reviews/pending_restart.md`, `docs/reviews/plan_shadow_read.md`, `public_repo`); this session committed none of them.
- Do not use `git stash` / `reset` / `checkout --` in `C:\Nascence`.
- `_test_j1758_hands_trace_widths.py` fails one check about a `standpoint` field; that predates this session. `_test_wrist_device_J4896.py` fails "non-live on real data/: no file created" because the real wrist log now exists.
- Typing a backslash-b through the tool layer can turn into a control character inside regex strings written by script; use the Edit tool or `chr(92)` (it bit this session twice).
- Labels in F-5637 come from one model, 31 rows unsure, thought text clipped by the trace. Treat as a first pass.

## Pointers
- `C:\Nascence\docs\reviews\intent_action_census_2026-11-25.md`
- `C:\Nascence\docs\reviews\intent_action_census_2026-11-25_raw.jsonl`
- `C:\Nascence\docs\reviews\intent_action_labels_2026-11-25.jsonl`
- `C:\Nascence\scripts\intent_action_census.py`
- `C:\Nascence\core\wrist_interview.py`
- `C:\Nascence\data\wrist_device.json`

## Addendum: wrist startup audit (read-only agent, completed after the wrap)
Report: `docs/reviews/wrist_startup_audit_2026-11-25.md`; finding F-5714 (verified). The "repeat" is NOT only the device's routine. (1) No re-ask after the 13:18 prompt because Du was asleep through the 11:01, 12:12 and 13:14 boots (every dispatch row SKIP-asleep, and dispatch.py returns before note_thought on sleep), so the prompt's thought counter could never leave 0. (2) note_thought ticks per CYCLE, not per thought as D-1009 says. (3) 12 of 17 wake triggers since 11-23 were false (the wake gap is measured between cycle starts and cycles run 1200-2700 s), and each resent the full intro. (4) The in-process save race I suspected is refuted. D-1040/D-1041 verified offline on 15 phrasings but cannot act while he is asleep.
Queued: J-5006 (wake gap by thoughts), J-5007 (log instead of swallowing), J-5008 (why asleep 11:01-14:29, read-only; J-4968 is superseded by this audit). Founder question open: D-1049 (re-ask unit thought vs cycle, wake inference, speak while asleep). Nothing from the audit was applied.
