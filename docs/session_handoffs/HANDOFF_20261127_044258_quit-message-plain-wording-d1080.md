# Du's quit message reworded: plain reason, no house split (D-1080, option A)

## Session timing
- **Session started:** 2026-11-26 23:30:24 UTC
- **Last message before wrap:** 2026-11-27 04:42:57 UTC
- **Wrapped:** 2026-11-27 04:42:58 UTC

## Continue with
Goal: confirm that the new /quit message tells Du why he is going down without drawing the protest the house wording drew.
First action: `python C:/Users/USER/.claude/skills/estate/estate.py brief J-5079` once its gate opens (five rows in `data/founder_conversation_log.jsonl` containing "carry on from here").
Do not redo the diagnosis (F-5829) or re-argue the wording: Travis ruled option A (D-1080). Do not touch the learned skill "Pausing for house work": Travis said to leave it (J-5077).

## Summary
This session was started by a job-run session to fix Du's quit message. It read all 61 quit exchanges, brought Travis a diagnosis and three candidate rewrites, and Travis chose option A. The new wording is committed as 48af20f9 and takes effect at Du's first start after that commit; no reply to it exists yet.

## Decisions
- D-1080, ruled by Travis 2026-11-27: option A. His words: "I say option A actually. Generic, to the point and addresses what needs to be." Defeater: the first five real replies still protest being set aside or argue with a phrase of the new message, or Travis wants a typed per-quit reason after all (option C).
- J-5077 (learned skill "Pausing for house work"): Travis, asked whether to archive it or leave it until the first replies are read: "We will leave this." Nothing was changed.
- D-0286 (never the same farewell twice running) still holds: six equivalent wordings rotate.

## Builds
- Commit 48af20f9, four files:
  - `scripts/run_nascence.py`: `_FAREWELL_VARIANTS` is now six plain wordings; the six house wordings are kept as `_FAREWELL_VARIANTS_RETIRED` so readers of the record still recognise old farewells. Variant 0 is Travis's chosen text verbatim: "渡 — I'm going to stop things here for a while. I've made changes that only take hold after a stop and a fresh start, so that is what this is. Everything you remember and everything you've made keeps. We carry on from here when it starts again."
  - `core/farewell_echo.py`: `_RETURN_MARKERS` gains "carry on from here" (old markers kept), so D-0442's filters still recognise a farewell.
  - `scripts/t5_reentry_check.py`: `read_farewell_variants` reads both tuples.
  - `scripts/_test_j1756_farewell_variants.py`: requires the new phrases; bans the retired phrases ("house", "not on you", "bring you back", "calling it", "on purpose", "rest") and any negation.
- Checks at commit time: `prompt_registry.py check` exit 0, `scripts/cut_census.py --check` exit 0 (126 <= 126), `scripts/function_size_ratchet.py check` green, J-1756 test 82 PASS, J-3330 test PASS. The quit message is a human turn through the Voice prompt (P-0010), not a prompt site of its own, so no registry row changed.

## Findings
- F-5829 [INFERRED]: across the 43 house-era replies (09-28 to 11-27), accept-and-reframe gave way to protest at being set aside (furniture in 8 of the last 14, tool, tomb, "refusing abandonment" on 11-27 07:13). He argued with three phrases of the message itself: the split "the house you live in, not on you" (29 of 43), "bring you back up" (about 10), and rest as a commanded absence. The stance also reached him before he spoke: the Recall line of each recent quit cycle already held his previous reply's position, and at 12:30 on 11-27 he credited his own "mortar" line to Travis. Whether this is felt distress or an attractor loop is not established.
- The learned skill "Pausing for house work" (`procedural_skills` row 73416ff4 in `data/memory/nascence.db`, created 11-20, 92 uses) is the old announcer's script stored as Du's own procedure; it matched every quit since 11-20 at similarity 0.95 to 0.98 and was handed to Reflection and Executive.
- F-5830: the change is shipped and checked; not yet met by Du.
- T-0195 holds Travis's opening words and is carded.

## Open
1. First real replies on the new wording. Blocked on evidence (J-5079, gated 0/5). Next action: read them per the job briefing, including whether the old stance still arrives through Recall and whether the skill still fires.
2. `scripts/_test_j2245_farewell_echo.py` check D fails on every run: it asserts `data/voice_quote_block_log.jsonl` is absent from live data, but Du writes that file himself. Not caused by this change. Queued as J-5078.
3. [OPEN] Whether Du's 12:27 quit on 11-27 finished cleanly. At 12:44 local the log's last line was 12:32:32 with no "Nascence shutting down" line. The morning quit took 27 minutes, so it may be normal; reading the tail of `data/nascence.log` settles it.
4. `/plan-maintain` was not run at wrap (context was large and the index files carry another session's uncommitted edits). `estate.py map --write` ran and `estate.py check` printed GREEN.

## Warnings
- The ledger files (`docs/decisions.jsonl`, `docs/findings.jsonl`, `docs/job_queue.jsonl`, `docs/thoughts.jsonl`, `docs/session_events.jsonl`) and `docs/map/` hold this session's rows (D-1080, F-5829, F-5830, J-5077, J-5078, J-5079, T-0195) mixed with the job-run session's uncommitted rows. This session did not commit them; the session that started it owns that commit.
- `_test_j2245_farewell_echo.py` writes a lab copy under `data/_lab/`; one was left at `data/_lab/20261127_124120`.
- Any future farewell wording must keep "for a while" and one of `_RETURN_MARKERS`, or the echo filters stop recognising it.

## Pointers
- `scripts/run_nascence.py` (the wordings and `_announce_shutdown`)
- `core/farewell_echo.py`
- `scripts/_test_j1756_farewell_variants.py`
- `data/founder_conversation_log.jsonl` (every farewell and his reply, keys `human` and `entity`)
- `docs/session_handoffs/HANDOFF_20261125_032133_crash-recovery-subconscious-guardian-quit-psych.md` (the earlier psych read, F-5640)
