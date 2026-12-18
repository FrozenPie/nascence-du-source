# Overnight lab sweep while Du was down (job-run waves 1-7, 2026-11-27 to 11-28 NZDT)

## Session timing
- **Session started:** 2026-11-27 04:45:05 UTC
- **Last message before wrap:** 2026-11-27 18:46:43 UTC
- **Wrapped:** 2026-11-27 18:46:44 UTC

## Continue with
Goal: triage what the lab sweep produced. First action: `python C:/Users/USER/.claude/skills/decide/decide.py list --open` and rule or batch D-1087, D-1089, D-1090, D-1091 (`/decide-review`). Then read the output of the seven jobs whose results were truncated (J-4141, J-4147, J-4359, J-3956, J-3718, J-4641, J-2673) with `estate.py get` or `findings_log.py` rather than rerunning them. Do NOT rerun closed jobs, and do NOT run model-heavy lab jobs concurrently on the judge hubs again (see Warnings). The live `data/` leak check was never run: do that before starting Du.

## Summary
Founder asked to punch out all ready LAB jobs while Du is shut down, GPU jobs first, then CPU, until 10 am. Seven job-run waves (about 55 jobs, ~7M subagent tokens) ran from about 22:00 11-27 to 07:20 NZDT 11-28; most closed with findings F-5841..F-5902, several spawned follow-ups. Lab data, scripts and plan-state notes are committed (12352a68); ledgers are tool-owned and left to their tools.

## Decisions
No founder rulings were made. Decisions OPENED by agents (all awaiting Travis): D-1087 (serve hot lane from llama-server? J-4616 showed no idle speed gain, F-5862), D-1089 (point "bears" tiebreak at gemma4:12b; 0.68 on n=25, F-5867), D-1090 (production-panel positive control failed, F-5873), D-1091 (Judge1 seat for consolidation/bears: falcon, mixtral with 180 s ceiling, or a third model, F-5902). Earlier, D-1079/D-1081/D-1082 were already open.

## Builds
- Waves: w1 (J-4598, J-3328, J-4131, J-2673, J-3083, J-3552, J-3718, J-4185), w2 (J-4650-4653 substrate chain, J-4714, J-4742, J-4904, J-5083, J-4097, J-4138), w3 (J-4616, J-4150, J-4169 hot-lane chain; J-5024, J-4143, J-4464, J-4166, J-4145), w4 (J-4034, J-4125, J-4137, J-4136, J-4725; J-4644, J-4290, J-4730, J-5085), w5 CPU (J-4355, J-4356, J-3785, J-4357, J-3563, J-3401, J-3509, J-4358, J-4463, J-4472, J-5088, J-5086, J-4110, J-4103, J-3662), w6 CPU (J-5072, J-5070, J-3349, J-3593, J-4611, J-4141, J-4147, J-4359, J-3956, J-3718, J-4641, J-2673), w7 (J-3593/J-4611 analysis, J-4591, J-4583).
- Key findings: F-5849 scars-as-traversal-cost beat reset (synthetic); F-5854 reaction-diffusion territories recover no structure; F-5855 strain-triggered reorganisation adds nothing; F-5856 spring detects shifts faster than weight difference but not CUSUM, no compactness; J-4714 tuple at t does not predict t+1; F-5847 gist grader b2 catches 2/3 known errors with 4% false rejects (but J-5086 then showed b2 fails all three bars on unseen gists); F-5843 command-r7b pole-gate stillness clashes 6/10 to 1/10; F-5846 D-0802 clause retention 77%; F-5862 llama-server no idle speed gain; F-5863 system-prompt shrink does not carry the anchor-idiom drop; F-5864 first-person self-gists pass echo and grading tests; F-5867 gemma4:12b bears tiebreak 0.68; F-5868 relatedness judge wording sweep failed; F-5869 Lane 2 arm C still marks literal percepts; F-5870 vision eye ~3.5 s/image warm, gemma4:12b hallucinates on blank backgrounds; F-5871 coherence-why wording stays; F-5873 positive control failed (echoed 1.00, separation 0.00); F-5875 METAPHOR_PASSAGE_V2 stays False (0/36 flips); F-5877 same-lesson production-panel control passes; F-5881 same-lesson gate fails P2 (86% kept vs 100%, bar within 10 pts); F-5892 two-family SOLIDIFY control (gemma 11/35 real vs 4/35 control, falcon does not discriminate); F-5897 T4 delta line raises warranted 0.286 to 0.386; F-5899 social backfill 79.6 s/row, ~49 h full; F-5900 follow-line gate failed (no arm reached 70% "I"-start); F-5901 hub speeds (falcon ~10 tok/s, gemma ~5, yi ~2.6, two concurrent hubs each ~1.7x slower); F-5902 lighter seat beats longer timeout for Judge1.
- Spawned follow-ups: J-5085, J-5086, J-5090, J-5092, J-5096, J-5102, J-5107, J-5108 (and others agents recorded; check `job_queue.py list --since`).
- Committed: 12352a68 (lab data/scripts/plan notes, 139 files), b3f2a2b3 (J-4904 prompt-writer harness, by that agent), plus docs/lab commits by some agents (abe1305f etc.). Earlier this session: 04c7e8f2 (two handoffs); the two stale `.bak_closeout_20261121` scripts were deleted.

## Fixes
No production code fixed. `core/` and `nodes/` untouched; cut_census, function_size_ratchet and prompt_registry checks all green at wrap.

## Findings
- The wave-1 slowdown was self-inflicted: 8 agents on the CPU judge hubs gave 2.5 min per ruling. The hot lane :11433 (1080 Ti) is fast (~5 s/call) and several jobs need no hub at all; waves 2-4 went GPU/hub-free, waves 5-6 ran CPU with 4 chains and sequential calls. Hub speed measured quiet is in F-5901.
- Panel composition drift: since D-1039 JUDGE_1 and JUDGE_2 are both falcon3:7b, so "agreement" is one model voting twice (affects J-4355, J-3328, J-4252, D-1090, D-1091). mixtral on Ramses :11438 is 22-115 s/call.
- Several jobs found already executed earlier (J-4125, J-4644): closed with a note, not rerun.
- Every J-4611 prompt logged PROMPT OVER BUDGET (13425 chars, sent whole): a prompt-design item for the founder.
- plan_state notes warned that older "What we need / next" subsections may contradict new notes in several plans; nobody hand-edited them.

## Open
1. D-1087, D-1089, D-1090, D-1091: founder rulings (`/decide-review`).
2. Seven jobs with unread results (J-4141, J-4147, J-4359, J-3956, J-3718, J-4641, J-2673): read via `findings_log.py list` / `job_queue.py show`, record anything missing.
3. Live `data/` leak check never run; agents saw file counts change (22957 to 22960, 274 changed files) unattributed; other agents and the supervisor also write there. Check before restarting Du.
4. J-3349 blocked until the role-phrase capture flag (NASCENCE_ROLE_PHRASE_CAPTURE) is on in a Du run; J-4742 needs Du running; J-3328/J-4252 need a panel/judge-key design call; J-4131 (mixtral arm ~8 h) and J-2673 (~21 h of rulings) need a reduced sample or overnight run.
5. ~29 lab jobs remain open (mostly the above plus follow-ups). The final "wave 8" was not run (stopped at 07:20, 2.5 h before the deadline, at the founder's wrap request).
6. Hot lane was left with command-r7b loaded (ctx 4096); J-4136's agent noted it once showed nothing loaded: check before Du starts.

## Warnings
- Do not launch more than 3-4 model agents against the CPU judge hubs at once; run hub calls sequentially per agent.
- Untracked scratch files remain in `docs/lab/` (`*.bak`, `*_claim/_brief/_evidence.txt`): deliberately not committed.
- Du was last shut down at 12:47 NZ 11-27; hubs/supervisor stayed up. Never `git stash/reset/checkout --/restore/clean` in C:\Nascence.
- Workflow agents used job ids as `--session`, so `session_handoff.py rollup` for this session shows only the wrap event; use findings F-5841..F-5902 and the job list instead.

## Pointers
- `C:\Nascence\docs\lab\` (per-job `J-NNNN_data` dirs and reports)
- `C:\Users\USER\.claude\projects\C--Nascence\5d40143e-6c34-46f2-a0ca-77ae8f2c76ff\subagents\workflows\` (per-wave journal.jsonl with full agent results)
- `C:\Nascence\docs\reviews\plan_maintain_run.md`

## Addendum (same session, after the sweep): decide-review and the second-voice judge idea
- Decide-review (39374fc0): ruled D-1079, D-1081..D-1090 by Travis in chat. D-1091 (Judge1 seat) deliberately left open; it is reframed by the new plan `docs/staged/second_voice_judge.md` (I-0213). Start the next session there: it is research, not a build, and states the founder's words, what exists (Left Lane / Emissary, panel), the open design choices, and a suggested research order.
- Leak check (data/ telemetry): about 3,700 lab model-call rows leaked into live append-only logs after Du's 12:47:35 shutdown (llm_calls 1,273, llm_latency 1,269, thought_station_log 462, judge_panel_log 149, judge_inputs_log 53, lane_breaker 10, llm_json_parse_fail 2); intentions.json and social_moves_state.json are unchanged in content versus the pre-shutdown state ring. NOT repaired: truncating each log back to its first post-shutdown byte (offsets found; save the tails first) awaits Travis's go and should happen before Du starts.
