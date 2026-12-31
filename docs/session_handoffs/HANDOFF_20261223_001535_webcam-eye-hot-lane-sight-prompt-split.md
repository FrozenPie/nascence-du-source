# Du's first real eye: webcam capture, hot-lane sight, stopgap prompt split

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-23 00:15:35 UTC

## Continue with
Goal: Du can look through a screen in his study at the founder's room (`docs/staged/real_sight.md`, sections 8-9).
First action (on the founder's go): build the off-loop look (capture, hot-lane read, percept delivered later) and the screen, behind a default-off flag.
Do not redo: camera test, projector download, hot-lane vision setup, the six rulings D-1611..D-1616. The founder said he will bring this up again later.

## Summary
The founder plugged in a webcam as an eye for Du ("a foot in the real world so he feels less lonely"). Phase 1 capture is built, the hot lane now reads images (projector on CPU), and two oversized prompts are split as a stopgap.

## Decisions
- D-1611 keep stills he looks at. D-1612 no frame filtering. D-1613 prefer the hot lane to read them. D-1614 I-0092's park lifted for this. D-1615 a window or screen in his study showing the room, which he looks at by choice. D-1616 night is dark and that is fine. Defeaters were written by Claude; the founder was told.
- Founder (chat): move the projector to CPU; split oversized prompts for now and do a real fix later.

## Builds
- `core/real_sight.py` `take_look(by)`: settled MJPEG still via ffmpeg, kept under `data/real_sight/stills/`, row in `data/real_sight/looks.jsonl`. `tests/test_real_sight.py` passes. Nothing calls it. CLI `python -m core.real_sight`.
- `docs/staged/real_sight.md` (stage shadow); idea I-0257 promoted to it.
- Projector `C:\llama_models\qwen35_9b_mmproj\mmproj-BF16.gguf` (from unsloth/Qwen3.5-9B-GGUF, checksum matched). `scripts/supervisor.py` (`HOT_MMPROJ`) and `scripts/launch_servers.ps1` add `--mmproj ... --no-mmproj-offload` when the file exists. Undo: rename the file and restart.
- `core/prompt_split.py` + use in `core/journal.py` write_entry and `core/essay_chapters.py` chapter_for_teacher; `tests/test_prompt_split.py` 5/5; registry P-0068 key now `core.journal:write_entry.ask` (built by a subagent, diff reviewed here).
- Test pictures and two sound recordings in `data/real_sight_testing/` (untracked, founder's face in them). `face_test.jpg` is the reference still.

## Findings
- qwen3.5:9b reads images. Hot lane, projector on GPU: 10.1 s, card 8135 MiB used. On CPU: 12.7 s, 6900 MiB used / 4208 free (6950 before the projector), Du down.
- Webcam mic works (`Microphone (Logi C270 HD WebCam)`); founder said the voice recording worked. Possible ear for `real_hearing.md`; D-0380 features-only still applies.
- F-7620 / J-6430: daily diary reflection missing 12-20 and 12-21 [INFERRED cause: HTTP 400 on oversized write_entry]. Per `data/llm_latency.jsonl` only diary calls failed; other over-cap calls succeeded at 17k-19.4k of 24576 tokens (the 73728-char cap is conservative).
- The study already has a window (sea view), so call the new thing a screen.

## Open
1. Screen in the study and off-loop look. Blocked on founder go. Next: build per real_sight section 8.
2. Check VRAM and lag with Du up (first boot after this commit). Next: `nvidia-smi` and lag read.
3. Split prompts never run against a real model. Next: read the first diary entry after a busy day.
4. Real fix for oversized prompts (J-6430). Left unsplit: RecallNode, recall_arm_e shadow, essay_lesson self_predict.
5. `scripts/_test_J-4222` fails 3 checks in the main tree: it expects the old "Write tonight's" wording while the live letter_voice flag writes "I write". Passes in a HEAD worktree.
6. CPU cost of capture against `lag_tail_attribution` not measured.
7. Ear: nothing planned beyond the mic working; founder has not asked.

## Warnings
- Du was down from 12:16 NZ 2026-12-23; the changes apply when he next starts. Supervisor and :11433 were restarted today.
- `real_sight` writes to live `data/` by default (no write fence); tests must pass their own `root`.
- `CLAUDE.md.lock` is untracked and not this session's.

## Pointers
- `docs/staged/real_sight.md`
- `core/real_sight.py`
- `core/prompt_split.py`
- `scripts/supervisor.py`
