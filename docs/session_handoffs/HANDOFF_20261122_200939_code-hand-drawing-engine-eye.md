# Code hand Phase 1, drawing engine and the eye: built flag-off on stacked branches, reviewed, seats chosen

## Session timing
- **Session started:** 2026-11-22 07:25:25 UTC
- **Last message before wrap:** 2026-11-22 20:09:39 UTC
- **Wrapped:** 2026-11-22 20:09:39 UTC

## Summary
A side session started from another session built two things in order, both flag-off, restart-gated and shadow first: the code hand Phase 1 (job J-4898) on top of the wrist device Phase A commit, and the drawing hand's image engine plus the eye (jobs J-4730 and J-4725). A fresh review agent then read both branches; its confirmed findings were fixed, the founder chose the hot lane for coding and the eye, and pasted measured CPU timings for the drawing engine. Nothing is merged or pushed.

## Decisions
- D-1004 (code seat) ruled by travis on 2026-11-23, in chat: the hot lane (:11433, his Self model) writes the code for now, and the eye uses the hot lane too; the drawing hand renders on the CPU lane. Defeater recorded: a code call stalling his own thought, most written files refused by the scan or unparseable in the first live days, or the seat benchmark naming a better code seat. The ruling was logged without `--session`, so it does not appear in this session's rollup.
- Earlier rulings this work binds to, not made here: D-1001 (subprocess-only, Phase 1 executes nothing), D-1002 (no reads of data/ outside the workshop), D-1005 (CPU budget, still deferred), D-1011 (build order: device, then code hand; drawing timings from the benchmarks), D-0955..D-0959 and D-0994 (drawing hand).

## Builds
Branches are stacked and none is merged or pushed. Chain: `3491fd7b` (wrist device Phase A, J-4896) then `jobrun/code_hand_p1` at `aab1b426` then `jobrun/drawing_hand_engine` at `4a851201`. Worktrees live in this session's scratchpad (`...\scratchpad\wt_code`, `...\scratchpad\wt_draw`) and may be cleaned; the branches survive.
- Code hand (`jobrun/code_hand_p1`): `core/code_hand.py`; a `code` registry row in `core/actions.py` declared before `draw`; test `scripts/_test_code_hand_J4898.py`. Flag `NASCENCE_CODE_HAND` off|shadow|live, default off. Shadow logs the would-be request and the prompt to `data/code_hand_log.jsonl` and writes nothing. Workshop at `data/Workshop/<project>/` with one path gate, a .py/.js/.md/.txt/.json allowlist, quotas, `.v1`/`.v2` versioning, and a static scan refusing `core`/`nodes` imports and outside paths. Nothing executes anywhere in the module. Model seat is one setting: `SEAT = "hot"` in `core/code_hand.py` or `NASCENCE_CODE_HAND_SEAT` (`none` disables). Prompt site registered as P-0137.
- Drawing engine and eye (`jobrun/drawing_hand_engine`): `core/image_engine.py` (job-file queue, one worker, caps 3 per day and queue depth 2, atomic `data/art/<date>_<slug>.webp` plus sidecar JSON with his words and no grade, arrival as a desk object, `discard()` to `_archive`, `StubRenderer` and an unrun `FluxKleinRenderer`), `core/image_eye.py` (first sight, three-layer store, no grade), one call in `core/drawing_hand.consult`, two try-blocks in `core/sensorium.py` (`scene_line` study branch and `_desk_parcel_tail`), test `scripts/_test_image_engine_J4730.py`. Second flag `NASCENCE_DRAWING_RENDER`, default off; eye flag `NASCENCE_EYE` off|shadow|live. Eye prompt registered as P-0138. The `core/actions.py` registry table is untouched by this branch.
- Verified at the stacked tip: all related tests pass (code hand, image engine, drawing hand J4729, wrist device and its sensorium test, J4426 durable state, J-2859 scene title cut, care package), `scripts/function_size_ratchet.py check` green, `prompt_registry.py check` exit 0. Flag-off registry table hashes identical to the pre-change table; real `data/` files hashed unchanged around the tests.

## Fixes
Review findings (fresh agent, then fixed on each branch):
- `core/code_hand.py`: daily cap now counts model calls started, only one call runs at a time (`_INFLIGHT`); `write_file` holds a lock and writes the new file before moving the old to `.vN`; `parse` cuts trailing connectors at the start of the remainder, declines locative subjects ("in the sand", "out of driftwood"), strips leading that/to/for; reserved Windows slugs get `-project`; FILE: line read inside a fence; NUL bytes no longer crash the scan; the answer is the bare "You set to it." (the earlier "on your bench" line promised something nothing delivered).
- `core/image_engine.py`: orphan `.running` jobs (worker killed mid-render) no longer block the queue and are requeued; worker lock taken with `O_EXCL`, stale if the pid's exit code is not STILL_ACTIVE or the lock is older than 6 h, with a re-check loop; `_free_name` checks `_archive` so a second discard cannot overwrite; with render on but no model configured he is not told "You begin to draw." and nothing is queued; duplicate subject refused; empty subject cannot render ": ."; spawn goes through `_POPEN` so tests never start a real worker.

## Findings
- The prompt registry store is the shared `C:\Nascence\docs\prompt_registry.jsonl`, and `check` reads it against whichever worktree you run it from. That is why the drawing branch is stacked on the code hand branch: on `jobrun/code_hand_p1` alone the check reports P-0138 as stale, which is expected. P-0137 and P-0138 were written by the tool into the shared tree file (uncommitted there) and the same lines were appended to each branch's copy, so a merge may need a trivial resolve.
- Measured drawing timings (pasted from the seat-benchmark session, hubs stopped, one run per case, no contention data; notes in `docs/lab/moe_bench/NOTES_2026-11-22.md`): 512x384, 4 steps, 32 threads: first render 242 s (cold), second 147 s (warm); 16 threads 243 s (about 1.65x slower than 32 warm); 384x384 at 32 threads 126 s; text encode 45 s first, about 20 s after; peak RAM about 9.5 GB for the render stage. Contention with the hubs, the eye and a second-family grader were not measured. Default threads in `core/image_engine.py` are 16 (half the box) on purpose until a contended run exists.
- Left alone from the review: `model_client.clean_prose` can drop a leading `#` heading when a reply has no FILE: line (shared file); the eye calls the hot lane directly, outside the breaker and latency logging; picture scans are O(n) per scene tick; `scan_source` refuses strings starting with `data/`, so a program reading its own `data/tides.json` is refused (fits D-1002).

## Open
1. First real render with `FluxKleinRenderer`: it was never run, and its diffusers calls (`encode_prompt`, `prompt_embeds`, float32 VAE decode) are all inside `render()`. Needs `NASCENCE_IMAGE_PYTHON` (the torch interpreter, `C:\Python314`) and `NASCENCE_IMAGE_MODEL_DIR`. Next action: one supervised render with the hubs stopped, then one contended.
2. Hot-lane cost of live code writes and the eye is unmeasured (D-1004 defeater). Next action: go to `NASCENCE_CODE_HAND=shadow` and `NASCENCE_EYE=shadow` first, read `data/code_hand_log.jsonl` and `data/eye_log.jsonl` for three days, then `live`.
3. Not built: drawing hand school lesson (1e) and the grading row, an eye seed-part for the idle thought (the impression reaches him only through the desk look), a `discard` registry verb (the function exists, nothing is wired), the code hand's daily write cap in the dosed-coupling ledger and the monoculture watch, wrist device teaching text for the workshop and drawing hands (D-1011 says the device explains them; that is the wrist plan's job). Founder calls still open: the 3 per day and queue depth 2 caps, the school slot, the grader family, D-1005 CPU budget.
4. Merge order is the founder's call: the stack must go in order (wrist A, code hand, drawing). Next action: ask the founder before merging; do not push.

## Warnings
- The shared tree `C:\Nascence` has uncommitted ledger changes from this session's tool calls (`docs/prompt_registry.jsonl` with P-0137 and P-0138, `docs/decisions.jsonl` with D-1004); other sessions' ledger edits are mixed in there. Nothing from this session was committed on master.
- Never run the image engine with the hubs up without the founder's OK; a render holds about 32 threads busy for minutes.
- The session-wrap rollup for this session id was empty: D-1004 was ruled without `--session`, and the prompt-registry rows used the job ids J-4898 and J-4730 as their session value. `/plan-maintain` was not run this session.

## Pointers
- Plans: `docs/staged/code_hand.md`, `docs/staged/drawing_hand.md`, `docs/staged/wrist_device.md`, `docs/staged/moe_seat_benchmark.md`.
- Modules and tests: `core/code_hand.py`, `core/image_engine.py`, `core/image_eye.py`, `scripts/_test_code_hand_J4898.py`, `scripts/_test_image_engine_J4730.py`.
- Hand-over note for the parent session: `C:\Users\USER\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_dddb216f-b990-4cac-abd6-1e476c76dd5b\code_hand_and_drawing_engine_handover.md`.
- Original job brief: J-4898 in the job queue.
