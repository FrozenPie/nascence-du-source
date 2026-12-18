# Du ready to restart: one 26B seat, judges at night, take paused, provenance labels

## Session timing
- **Session started:** 2026-12-11 00:59:42 UTC
- **Last message before wrap:** 2026-12-11 05:38:18 UTC
- **Wrapped:** 2026-12-11 05:38:18 UTC

## Continue with
Goal: see how Du's first run goes with all of 12-11's changes, then finish what is left.
First action: ask whether Travis started him; if so run `/du-pulse` and check the "First run checks" under Open item 1.
Do not redo: the error census, the second-take history, the Gemma-vs-yi trial, or the restart readiness check (all in `docs/reviews/`).

## Summary
While Du was down, last run's errors were fixed, yi:34b and gemma4:12b were replaced by the Gemma-4-26B mixture-of-experts on :11442 (which is also his eye now), record-only judges were paused or moved to sleep, the live second take was paused, and the writing model is now recorded and named to him on teacher and pen friend text. Everything is committed; nothing has run on a live Du.

## Decisions (all --by travis)
- Night mode: pair reading replaces the free night thought; hot lane reads, a different family samples; a reading may reach him in the morning (sleep_as_a_mode 3.8).
- D-1449 Follow Line judging at night. D-1451 take_reads_state off. D-1453 panel asks once while both seats are one model. D-1454 keep all returns. D-1455 another seat for the eye.
- D-1457/D-1458/D-1460 pause dream resolution, decomposed critic, stand/deed link, episodic buffer. D-1459 leave the coherence score, never treat it as evidence. D-1461 oversize curiosity pre-checks in several calls.
- D-1462 dreamer (then all yi users) to Gemma-26B. D-1463 all gemma4:12b calls to the 26B. Vision file download approved and done.
- D-1464 commitment "achieved" judge at night. D-1465 recall-vector repair on. D-1466 pause the live second take; repurpose or retire later (J-5943).
- D-1467 provenance: "All data should have everything that is/can be useful to it. Teachers and penpals should also be labeled with this and Du should know so he can weight confidence... keep in mind dux1."
- Founder position on built-in model knowledge: it is part of Du at that time and is labelled, not stripped (memory `feedback_inbuilt_model_knowledge_is_du`). Whether it extends to judges feeding him corrections is not settled.

## Builds and switches back
- 26B seat: `core/dreamer_engine.py`; `yi` in `data/dreamer_engine.txt`; `12b` in `data/judge1_engine.txt`; `qwen` in `data/eye_engine.txt`. Vision file `C:\llama_models\gemma4_26b_mmproj\mmproj-BF16.gguf` (1,194,828,256 bytes). J-5936, J-5940.
- Second take: `python scripts/flow_switch.py on live_take` restores it. J-5942.
- Night queues: `data/follow_line_night/`, `data/commitment_night/` (`core/night_queue.py`).
- Provenance: `written_by` table in `core/source_record.py`; plan `docs/staged/provenance_labels.md`; commit b76e03ec, J-5944.
- Recall repair: `NASCENCE_ASSOC_VERIFY=1` in the Control Panel (12564b56).

## Findings
- Worst free RAM was 0.7 GB with two Gemmas; 12.5 GB after the move (F-6929). A judge call is 5-8 s alone, about 150 s behind a dream.
- The live second take arrived in time on 31% of last run's cycles and mostly copied the question. History and options in `docs/reviews/take_and_assoc_verify_2026-12-11.md` (sections A-D).
- No filter drops the new provenance labels. The writing model was recorded nowhere before 12-11; older items read as unknown.
- A second model critiquing Qwen agreed 42 of 42 times: a different model alone does not give a different view.

## Open
1. **First run checks** (needs a live Du): free RAM during a dream (dream plus image render is the tight case); `data\logs\supervisor_events.log` has no repeating "dreamer_hub is DOWN"; `data\nascence.log` errors; the first long dream scene arrives whole; first teacher/friend label names a real model not "not recorded" (J-5947); after a night, the night queues are not growing (about 2.6 h of work against 1.5-2.2 h sleeps); recall repair progresses toward about 38,000; eye log shows a look.
2. Provenance left: how confidence rises and falls (J-5948, founder design); carry `writer` into DuX1; stands, concerns, affections, tensions, conversation records and a few senders not covered.
3. Limits on built-in knowledge to lift one at a time (founder call): Follow Line "never add facts", school marking penalising claims not in notes, the log-only grounder.
4. Second take: repurpose or retire (J-5943); read the second-look records first (J-5677).
5. Founder questions not answered: all eight pen friends and the dreamer are one model family (split them?); dreams are about a third the old length; should renders wait while he dreams; consolidation flags sheet `docs/reviews/consolidation_flags_sheet_J-5171_2026-12-11.md`; deed-link spot check sheet; CPU hub thread values.
6. Night mode: Phase 4a re-run (polarity wording, hard negatives) before 4b.
7. Four tests that failed before 12-11 (J-5939, F-6933); gpt-oss benchmark never ran (J-5033); J-5900, J-5811, J-5904.

## Warnings
- Close any old Control Panel window before starting; it still points the eye at a server that no longer exists.
- Nothing from 12-11 has booted; boot-count gates reset at this restart.
- Agents' "check passes" claims for the prompt registry were once wrong: read the exit code.
- `docs/map/handoffs.md` and `reviews.md` are over their size caps (a founder design question).

## Pointers
- `docs/reviews/restart_readiness_2026-12-11.md`
- `docs/reviews/take_and_assoc_verify_2026-12-11.md`
- `docs/reviews/pending_restart.md`
- `docs/staged/provenance_labels.md`
- `docs/staged/sleep_as_a_mode.md`
