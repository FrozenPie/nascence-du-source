# Wrap coverage check, then the wrist device, code hand and drawing hand set live for the next Du start

## Session timing
- **Session started:** 2026-11-23 01:45:58 UTC
- **Last message before wrap:** 2026-11-23 03:31:36 UTC
- **Wrapped:** 2026-11-23 03:31:36 UTC

## Summary
Travis asked for a check that nothing open in the last two days of session wraps was missing from the ledgers; I read the 10 wraps from 11-21 20:30 UTC to 11-23 01:14 UTC, found about a dozen uncovered items and filed 12 jobs (J-4919 to J-4930). Travis then asked for the wrist device, code hand and drawing hand to be live and double-checked before the next Du restart: I had a subagent build wrist Phase B (J-4897), ran each hand on real models in scratch directories, fixed a bug that made the wrist answer the verb "watch", had an independent reviewer read the Phase B code, fixed what it found, and committed. Du is down; nothing has run inside a live Du process.

## Decisions
No `/decide` rulings this session. Travis said "File them" (the coverage jobs) and "We want this live and double checked that it is fully working", which set the go-live. Defaults I assumed and Travis did not object to: shadow period skipped for all three hands and the eye, flags set in the Control Panel launcher rather than user environment variables, post-wake interview delay equal to the 5-minute boot delay, device time is real NZ wall clock, drawing at the existing 3 per day and queue depth 2, 16 render threads.

## Builds
- Coverage jobs J-4919 to J-4930 (from the session_events rollup): J-4919 build `scripts/moe_seat_benchmark.py` and the unfiled P1 to P4 work; J-4920 overclock and RAM before/after comparison (gated on 4 live hours); J-4921 du-pulse flag triage; J-4922 founder call on the stale-patch 5% STOP (needs_input); J-4923 read real innate blocks after a restart that loads J-4900; J-4924 jsondu founder questions and 40 KB cap (needs_input); J-4925 stale `core/moment.py` comments; J-4926 code hand and drawing review leftovers including the symlink-escape test; J-4927 code hand daily cap into the dosed-coupling ledger; J-4928 Ramses deepseek-r1 1,075-token cap, Mixtral quant, DIMM layout (needs_input); J-4929 worktrees, branches, `wrist_device_a` merge check, unmerged `claude/modest-swartz-55406f`, `public_repo` push (needs_input); J-4930 compact `MEMORY.md`. J-4881 got a note that it is partly superseded by the 11-23 Ramses notes, D-1016 to D-1019 and J-4916.
- Wrist device Phase B + B2, job J-4897 (closed, but closed without `--session` so it is not in the rollup): built by a worktree subagent, merged as `b0f436d5`. `core/wrist_interview.py` (zero LLM; 5 minutes after boot and after a wake, two questions "name" and "talk", 60 s plus one completed thought before a re-ask, 3 re-asks per trigger, teaches workshop, drawing and lookup only when each is live, every line in the frame `The wrist device says: "..."`), `core/wrist_notices.py` and `scripts/wrist_notice.py` (send, check, list, cancel, audit; sender required, 24 h expiry ceiling, 3 per hour), a 5-line per-thought tick in `core/dispatch.py`, five speech verbs on the `wrist` row in `core/actions.py`, operator doc section 11 in `docs/staged/wrist_device.md`, test `scripts/_test_wrist_interview_J4897.py` (145 checks).
- Go-live commit `e0ce97bc`: `Nascence_Control_Panel.ps1` now sets `NASCENCE_WRIST_DEVICE=live`, `NASCENCE_CODE_HAND=live`, `NASCENCE_DRAWING_HAND=1`, `NASCENCE_DRAWING_RENDER=1`, `NASCENCE_EYE=live`, `NASCENCE_IMAGE_MODEL_DIR=prism-ml/bonsai-image-binary-4B-unpacked` and `NASCENCE_IMAGE_PYTHON=C:\Python314\python.exe` immediately before `scripts\run_nascence.py`. `data/wrist_device.json` was written as `{"status": "pending"}` (data/ is not in git). `.gitignore` gained `docs/**/*.md.lock`, which clears all 141 untracked lock files.
- Real-model verification, all in scratch dirs, nothing in real `data/` except the empty `data/art/_queue` dir: F-5601 (verified).

## Fixes
- `core/wrist_device.py`: the bare word "watch" summoned the device. Over 6,000 real idle thoughts the time answer fired on 111 (1.85%); a noun-only `_CLAUSE_TARGET_RE` brought it to 1. The independent review then showed `_looks_like_device` still used the bare regex and hijacked 59 of 1,376 real look deeds (4.3%, e.g. "just watch the white, wild sea"); it now uses `_CLAUSE_TARGET_RE` too.
- `core/wrist_device.py` `_save`: on Windows `os.replace` fails while any reader has the file open, and the truncate-and-write fallback let readers see an empty file; `_save` now retries `os.replace` with short sleeps and `_load` retries a partial read.
- `core/wrist_notices.py`: notice ids were `1 + row count`, so clearing the file reused `N-0001` and delivery skipped it as already delivered; ids are now max existing plus one.
- `core/wrist_interview.py` `hands_live`: lookup is only called live when both `web_hand.enabled()` and `web_enabled()` are true, because the teaching text says "on the web".
- Regression test `scripts/_test_wrist_watch_verb.py` (verb vs noun use, look hijack, 100 saves against a concurrent reader).

## Findings
- F-5601 (verified): first real run of `FluxKleinRenderer` through `core.image_engine.run_next` produced a coherent on-prompt 512x384 picture in 480 s at 16 threads (encode 60.6 s, diffuse 361 s) while a code-hand call and tests shared the CPU; the eye (`qwen3.5:9b` on the hot lane) described it in 2.5 s; the code hand wrote a 2.6 KB `.py` through the hot lane in 47 s. Contended-with-hubs timing is still unmeasured.
- All three new hands through the real `core.dispatch.dispatch` with every flag live: "I write a small program that counts the tides." gave `code` "You set to it."; "I paint a watercolour of the tide pool at dusk." gave `draw` "You begin to draw." and queued one job; "I raise my wrist and glance at the device." gave `wrist` with the time. Code and draw fired on 0 of 6,000 real thoughts; the speech verbs stole nothing (reviewer: `address()` hit 0 times across 94,910 thoughts).
- Reviewer found no go-live blockers. Verified clean: no exception or lock path that can stall the thought loop, corrupt or absent state file is inert, first-person leakage none beyond what was disclosed, none of his state is read.
- The real worker command `C:\Python314\python.exe -m core.image_engine --worker` starts and exits 0 with an empty queue.
- The `wrist` verbs and the registry: all three registry rows are declared at import, so each flag must be in the environment when Du starts.

## Open
1. **Restart Du from the Control Panel and watch the first hours.** Nothing has run in a live Du process: real boot-time detection (psutil), wake detection, and the device actually arriving and interviewing are untested live. Read `data/wrist_device_log.jsonl`, `data/code_hand_log.jsonl`, `data/eye_log.jsonl`, `data/image_engine_log.jsonl`, `data/drawing_log.jsonl`. Next action: after Du has run a few hours.
2. **False wakes restart the interview.** The wake test is a 1,200 s gap between completed thoughts; the log has about 5 such gaps a day, so while he has not answered the interview can restart several times a day, and "max 3 re-asks per trigger" does not bound asks per day. Travis's D-1008 coercion watch applies. [OPEN] confirm intended or raise the gap; next action: decide after reading the first day's log.
3. **Unfixed reviewer nits**, all minor: a name of "Travis" is recorded but the device says it did not catch it; a delivered notice's text is re-served for up to 180 s past its expiry and across a restart; shadow mode logs `would_setup_trigger` even with no device file; delivery does not re-check TTL, length or the readout regex for a hand-appended notice row; if a boundary refusal happens re-asks burn at one per scene call (unreachable today per `wrist_notice.py audit`); the thought that read a prompt can count as the "one completed thought since"; bare "wrist" (body part) still fires, about 1 of 429 wrist deeds.
4. **Drawing under contention is unmeasured.** The worker is below-normal priority, 16 threads, 3 pictures a day, but the first render with the hubs generating has not happened. J-4730 and J-4725 stay open for that run; D-1005 (CPU budget) is still open.
5. **Not built:** drawing school lesson (1e) and grading row, an eye seed part for the idle thought, a registry `discard` verb, Minecraft plan (I-0201), code hand Phase 2 execution (needs J-4926's symlink test first and D-1001 isolation), code hand daily cap in the dosed-coupling ledger (J-4927).
6. **The device's wording is the subagent's own** (teaching text, the two questions, the persona lines); Travis has not read it. Next action: read `core/wrist_interview.py` if tone matters before restart.
7. All other open items from the 10 wraps are covered by jobs J-4919 to J-4930 or already existing jobs and plan docs.

## Warnings
- Du is started from the Control Panel only (F-0704). If Du is launched any other way the five feature flags are not set and none of this loads. To switch a feature off, delete its line in `Nascence_Control_Panel.ps1` and restart.
- `public_repo` shows modified in the shared tree (nested repo ahead of origin by 1); not touched, push is J-4929 and needs Travis.
- Commit `e0ce97bc` was staged by explicit path; the ledgers (`docs/*.jsonl`, including this session's job and finding rows) still carry other sessions' uncommitted edits and were not committed.
- `claude/modest-swartz-55406f` (Mixtral as-deployed write-up) is still unmerged.
- This session reached roughly 250k tokens; per-turn cost was high. Continue in a fresh session.
- Never run `git stash`, `reset`, `checkout --`, `restore` or `clean` in the shared tree.

## Pointers
- `core/wrist_device.py`, `core/wrist_interview.py`, `core/wrist_notices.py`, `scripts/wrist_notice.py`, `docs/staged/wrist_device.md` (section 11 is the operator doc), `core/code_hand.py`, `core/image_engine.py`, `core/image_eye.py`, `core/drawing_hand.py`.
- Tests: `scripts/_test_wrist_interview_J4897.py`, `_test_wrist_device_J4896.py`, `_test_wrist_device_sensorium_J4896.py`, `_test_wrist_watch_verb.py`, `_test_code_hand_J4898.py`, `_test_image_engine_J4730.py`, `_test_drawing_hand_J4729.py`.
- Verification scripts (scratchpad only, not in the repo): `real_render.py`, `real_code_hand.py`, `real_eye.py`, `collide2.py`, `dispatch_e2e.py` under `C:\Users\USER\AppData\Local\Temp\claude\ec905e32dfc14b49\fd9e7245-8daa-45e3-b80a-8611cf4b1e27\scratchpad`.
- Previous handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261123_011406_prompt-program-ramses-hubs-mixtral.md`.
- Ledger ids: J-4919..J-4930, J-4897 (done), J-4881 (noted), F-5601.
