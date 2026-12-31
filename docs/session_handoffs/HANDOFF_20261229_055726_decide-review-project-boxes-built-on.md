# Job run, decide-review, and project boxes built and switched on

## Session timing
- **Session started:** 2026-12-28 04:44:48 UTC
- **Last message before wrap:** 2026-12-29 05:57:25 UTC
- **Wrapped:** 2026-12-29 05:57:26 UTC

## Continue with
Goal: finish `docs/staged/project_boxes.md`. First action: read the three open boxes in full for personal data and
secrets, ideally before Du's next start, because the box functions are now live in the launcher. Do not rebuild the read
door, catalogue or device functions, and do not re-ask D-1742..D-1745 or the skit notes (founder: keep them).

## Summary
A job run over the queue was merged and committed, eight open decisions were ruled, and the project boxes (other
projects given to Du through DuX1 and his wrist device) were built through phase 3 and switched on. The walkthrough
is approved but not built.

## Decisions
- D-1732..D-1735, D-1737, D-1739, D-1740, D-1741: ruled by travis; follow-ups J-6774..J-6780, J-5943 closed.
- D-1742: an ignored walkthrough step waits, re-asked up to 3 times, then next boot.
- D-1743: open on day one: Bootfolk portraits, skits, habits research.
- D-1744: the device says the walkthrough is Travis's asking.
- D-1745: one-task exception to "the world answers, never leads".
- Founder in chat (not in the ledger): walkthrough wording (plan section 6a) approved; skit app and test notes are
  left in; box functions switched on and committed.

## Builds
- `65962613` plan rulings and walkthrough; `3724c63e` phases 0-1: `scripts/dux1n/boxdoor.py`, `boxshape.py`,
  `build_boxes.py`, `scan_open_boxes.py`, tests, volume `data/project_boxes/`.
- `f2a277c6` phase 3: `core/wrist_boxes.py`, one call in `core/dispatch.py`, `scripts/_test_wrist_boxes.py`,
  `NASCENCE_WRIST_BOXES="live"` in `Nascence_Control_Panel.ps1`.
- DuX1 tests 124 passed, new wrist box test green.

## Findings
- Day one is small: 1 portraits file, 6 served skit files (4 untouched originals hidden), 1 habits file.
- The served skits still carry 131 "App action:" lines, "Tests" notes and Gemini-to-Claude headings.
- `_test_wrist_device_J4896.py` fails one check ("no file created") because `data/wrist_device_log.jsonl` already
  exists from live use; the check does not isolate that.
- A box deed stops other dispatch hands acting on the same sentence. The inner monologue's own latches could still
  react to "I read" [OPEN: not tested].

## Open
1. Full read of the open boxes: only openings read by eye; pattern scan found no secrets, emails or phone numbers
   (`docs/reviews/project_boxes_open_scan.md`). Next: read them whole.
2. Box labels are drafts. Founder input: approve, rename or unlist.
3. Walkthrough (phase 4) and the memory it saves: not built. Whether that memory survives ageing is unchecked.
4. Box functions never run against Du or the real volume; lookup speed unmeasured (plan section 10 wants 250 ms).
   Next: after his next start, read the box log and `data/wrist_device_log.jsonl`.
5. Pictures, code and drawing links (phase 5).
6. Ready and not run: J-6764, J-6765, J-6769, J-6770, J-6772..J-6780; long Du-down runs J-6733, J-5275 (D-1738's
   test 2 also pending).

## Warnings
- The boxes are LIVE at the next start, before any shadow run and before the walkthrough, so Du gets no introduction.
  Off switch: the `NASCENCE_WRIST_BOXES` line in the launcher.
- Three pushes not made: nothing from this session is pushed.
- Outside this repo from the job run: `session-wrap/session_handoff.py` (J-6737) uncommitted; `C:\UDMS` branch
  `J-4486-docties` not merged (J-6768 waits for J-6753). `stand_check_v2` flow switch on (J-6704), starts at next boot.
- `CLAUDE.md.lock` (empty, 12-08) is not ours and stays untracked.

## Pointers
- `docs/staged/project_boxes.md`
- `core/wrist_boxes.py`
- `scripts/dux1n/boxdoor.py`
- `docs/reviews/project_boxes_open_scan.md`
- `Nascence_Control_Panel.ps1`
