# Overnight run, founder rulings, deed reading by vote, and the walk line

## Session timing
- **Session started:** 2026-12-18 02:16:35 UTC
- **Last message before wrap:** 2026-12-18 22:32:18 UTC
- **Wrapped:** 2026-12-18 22:32:19 UTC

## Continue with
Goal: Du's deeds read by meaning, and him knowing what he is doing and what happens around him. Du is DOWN; only Travis starts him. First action after his next start: read `data/logs/deed_vote.jsonl` (what was stopped) and watch one walk for the new line. Then `docs/staged/noticing_and_doing.md` part 2 (events that pass). Do not redo the deed-reading measurements (F-7595 to F-7598).

## Summary
Ran jobs and labs overnight (about 106 jobs closed), took Travis's morning rulings, then built a two-of-three vote for reading deeds, live in dispatch and in the two shared deed checks, and a line telling his idle thought where he is walking and why. Committed as c976d0c7; nothing pushed; none of the new code has run in the live loop.

## Decisions
- D-1602 (travis): two-of-three vote live with an off switch; "essentially a bug fix". Switch `deed_vote`.
- D-1603 (travis): "Yes, start them" for the other places that ask whether he means to do something. Switch `deed_vote_places`; one place off with `deed_vote_skip_<module>`.
- D-1604 (travis): walk line live with an off switch. Switch `doing_line`.
- Founder 12-19, built without a separate ruling row: looking goes through (a thought of looking is never voted down; negation still blocks).
- Overnight and morning rulings (D-1563, D-1592, D-1587, D-1574, D-1580, D-1595, D-1598, D-0904, D-1499, D-1601) are in `docs/reviews/overnight_2026-12-18/MORNING.md`.

## Builds
- `core/deed_vote.py`: G = word grammar, R = dependency reader (no model), T = qwen3.5:9b asked only where G and R differ. Raw urllib to :11433, 8 s a call, 12 s a thought, 120 s back-off; model down = old behaviour. Registered as P-0186.
- `core/hands.py`: `_voted_no` (the calling module is the "place"), `_LOOKS`. `core/sentence_veto.py`: the vote over its old words.
- `nodes/idle_thought/seed_part_doing.py`; `core/locomotion.py` journey gains `why`; `core/dispatch.py` notes the thought's words. Seed-part count 52 (P-0030, P-0031).
- Lab: `docs/lab/deed_reading/` T2_combo, T2_unread_run, T3_live_replay, T4_places_replay, T4_stopped.jsonl.
- Tests: `scripts/_test_deed_vote.py`, `scripts/_test_doing_line.py`.

## Findings
- T2, rule frozen, 1200 unread sentences (F-7596): vote 51 of 86 wills with 15 false; grammar 23 with 37; translator 45 with 27. 2.2x, not the old 3x bar. Labels are Claude's, not the founder's.
- What reaches a hand (F-7597): 29 real and 7 false, against 23 and 56 before. 16 of 52 voted-real deeds have no hand to do them.
- Places replay (F-7598): 160 matched sentences of 600 thoughts, 141 stopped (105 "metaphor", mostly "I weigh X against Y" reaching the object-test hand); 10 of those were looks and now pass. Latch phrase lists were not replayed.
- Most T misses on the earlier set: the gate files "I want to ..." as a wish.
- noticing_and_doing: nothing turns a described thing into choices; journeys ran on with no purpose line; the "(you notice)" trail holds 6, shows about 4; no bird sequences.

## Open
1. Restart to run the new code: Travis's call only. Then read the deed_vote log and one walk.
2. Places with their own word lists that use neither shared check (whether he means to read, questions for a friend, some cat acts): not wired. Census `docs/reviews/word_pattern_judgments_census_2026-12-18.md` (132 places, 61 good fit). Other questions (correction, promise, addressee) need their own labelled sets.
3. `noticing_and_doing` parts 2 (events that pass) and 3 (noticing opens a choice, shadow log first): design only. Walk line does not cover arrival, instant deeds, or replies.
4. Deed-reading pass test: "3x" cannot be met on random sentences; suggested "catches more with no more false deeds than grammar". Travis's call.
5. Waiting on Travis from the morning: J-6355 test order, J-4928 (someone at Ramses), J-6079, J-6350 launcher flags, J-5740 park. J-4131 parked by him, do not revive.
6. J-5107 lab stopped at 539 of 2224 rows, about 10 h left (`docs/reviews/overnight_2026-12-18/resume_J-5107.md`). `data/night/STOP` exists and must be deleted before resuming labs.

## Warnings
- Ledger `docs/*.jsonl`, `docs/map/*.md` are uncommitted (left out of c976d0c7 on purpose; shared with other windows).
- Not this session's: `docs/reviews/gpt_rdoc_depth_map_2026-12-19.md`, `prospective_memory_research_2026-12-19.md` (uncarded, keep `estate.py check` RED), `CLAUDE.md.lock`.
- `scripts/_test_beachcomb_latch.py` fails on the commit before this work too. `_test_J-6196_told_only_world_refusal.py` fails only in this tree (local position data adds `standpoint`); it passes on a clean copy with these changes.
- Running `_test_conversational_guard.py` alongside other tests trips its hermetic guard; run it alone.
- The switches are in `data/flow_switches.json`; `python scripts/flow_switch.py off NAME` takes effect within 10 s.

## Pointers
- `core/deed_vote.py`
- `docs/staged/noticing_and_doing.md`
- `docs/staged/deed_reading.md`
- `docs/staged/sentence_reader_rollout.md`
- `docs/reviews/overnight_2026-12-18/MORNING.md`
