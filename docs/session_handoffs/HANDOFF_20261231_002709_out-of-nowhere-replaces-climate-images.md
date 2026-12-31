# Out of nowhere: the climate images are gone, dropped questions are recorded

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-31 00:27:09 UTC

## Continue with
Goal: get dropped questions ready to come back to Du (`docs/staged/out_of_nowhere.md`, step 3). First action: ask
Travis how to handle size, since whole essays come back as related memory (median 7.6k, max 27k characters). Do not
redo the trace of the door or the source survey, and do not switch the line on before he has read the samples.

## Summary
Travis asked about Du's "door left ajar". It was a fixed climate image in our code, driven by failed recall wagers.
He ruled the imagery out; the nine images and one hint are removed, and dropped questions are now assembled and
logged only (commit 12bed444).

## Decisions
Founder, in chat, this session:
- No imagery imposed on a thought. A plain "Out of nowhere I think of this." only. All nine images go.
- What returns: dropped questions and promises. Unanswered people are OUT until the idea is more refined.
- It never comes as one bare sentence: when, where, what he was doing and thinking, and related memory come too.
- Related memory is books, acts and people first; his own musings only when nothing else fits.
- Audio (overheard) lines are dropped from related memory for now; hearing gets its own session.
- "I like what you have decided. You may proceed" (to Claude's reading of a GPT review): no auto-reopen of a
  returned question; a lapsed intention is "Something I meant to do", not a promise; at most three a day, up to five
  memories, never cut to fit; images removed first.

## Builds
- `core/out_of_nowhere.py`, `nodes/idle_thought/seed_part_out_of_nowhere.py`, one call line in `_think`;
  `OUT_OF_NOWHERE_RECORD=1` in `config/du_switches.env`; log `data/logs/out_of_nowhere_shadow.jsonl` (no rows yet).
- Removed: `_SURFACING_SYMBOLS`, `surfacing_symbol()`, `state.climate_symbol`, its cooldown, the reflection line,
  the completion_tension executive hint. P-0007 marked stale.
- `scripts/_test_out_of_nowhere.py`, `scripts/out_of_nowhere_preview.py`,
  `docs/reviews/out_of_nowhere_preview_2026-12-31.md` (20 samples).

## Findings
- F-8095: completion_tension is driven by failed factual_recall wagers. The measured side is a constant 0.5
  (`core/recall_wager.py`, REAL_OUTCOME False). One of 150 tensions contributed. Removing the image does NOT fix
  this pressure; it still warps retrieval and drives telemetry.
- Du gets a drive but not its cause: D-0434 withholds these tensions from model-bound text.
- F-4752: two revisit conditions of D-0447 / D-0448 looked tripped in Oct-Nov; follow-up unchecked.
- Promises: `commitment_active.json` (144) cannot separate kept from unkept. `data/intentions.json` "lapsed" (100)
  is the source for unkept deeds.
- Curiosity questions have no recoverable originating thought. Dream questions are a template and are excluded.
- `frontier.resolve()` needs status open, so an answer to a returned question is not stored there.
- Build choices not ruled by Travis: 3-hour gap, 30-day rest per item, 0.15 roll, similarity floor 0.45, questions
  without "?" excluded.

## Open
1. Size and echo of related memory: founder input. Next: show him the samples and discuss; no trimming to fit.
2. Where returns and answers are recorded (append only, beside the question): not built. Needed before step 3.
3. Step 3 (switch on for questions) after he reads about 20 samples.
4. Step 4 lapsed intentions: needs the "done later" check against `hands_trace.jsonl`.
5. Hearing lines: separate session, then revisit dropping them.
6. The recall wager's constant 0.5 still feeds climate pressure (F-8095): founder call (REAL_OUTCOME).
7. Some older "[Travis said to me]" memories read like model text [INFERRED]; source unchecked.

## Warnings
- Du was DOWN at the last check and none of this has run on a live Du.
- Other sessions have uncommitted edits in this tree (`core/thermal.py`, `docs/plans/*`, `docs/decisions.jsonl` and
  more). Commit by path only.
- CLAUDE.md's switch notes name the Control Panel; current flags live in `config/du_switches.env`.

## Pointers
- `docs/staged/out_of_nowhere.md`
- `docs/reviews/out_of_nowhere_preview_2026-12-31.md`
- `core/out_of_nowhere.py`
