# Plan estate audit, live-fault fixes and per-area research (a delegation trial)

## Session timing
- **Session started:** 2026-12-19 21:36:45 UTC
- **Last message before wrap:** 2026-12-20 21:41:42 UTC
- **Wrapped:** 2026-12-20 21:41:43 UTC

## Continue with
Goal: use the research to decide what to do with the plans, nothing built until Travis says so.
First action: read `docs/reviews/plan_research_2026-12-20/README.md`, then go through its "Decisions only the founder can make" with Travis; after that the psychology expectations in `docs/staged/master_by_psychology.md` (the open item from the previous handoff).
Do not redo the audit, the area research or the fault fixes. Do not retire any plan because a test failed: Travis's rule is retire only when the idea failed. Nothing is committed yet.

## Summary
Travis asked for the session to be spread over subagents and workflows to keep this window small. Agents audited all plans (82 agents), then fixed the live faults that were real bugs, then researched 14 plan areas against outside literature (45 agents). No plan's idea was found to have failed. All of it is uncommitted.

## Decisions
- Travis, in chat: "We build nothing yet. We research." A plan is retired only if its idea failed, never because a test failed. Saved as memory `feedback_retire_the_idea_not_the_test`.
- Travis chose "Fix live faults" after the audit; the fixes below were made at his request. No ledger rulings were made.

## Builds
Fixes (all uncommitted, live at next restart, the supervisor itself must restart for the first two):
- `scripts/supervisor.py`: boot grace 90 s to 240 s; `_sync_take_hub` re-takes the second-voice hub each watch pass.
- `core/sound_string_shadow.py` log rotation; `scripts/dux1/extras.py` `strings_file()` so DuX1's byte pin still reads.
- `core/practical_lesson.py` `nature_firing_due`, call changed in `nodes/inner_monologue_node.py` (about line 3296). A failing nature observation can now retry every 5 minutes until its period ends.
- `data/sound_strings_constructed.json`: 15 rejected keys removed (D-0966), backup `.bak-2026-12-20`.
- `core/world_objects.py` surge only takes shore objects and returns strays to the mantel; `core/spatial_tideline.py` wording.
- `core/life_shore.py` `BENCHED` (14 creatures), bestiary cast files corrected, tunnelweb out of `core/wood_dig.py` NORTH_ONLY.
- `core/deed_vote.py:58-59` calls `observe_payload`; `_test_J-6157` passes.
- 14 benchmark prompts no longer carry `gold_class` (`data/lab/du_benchmark_fixtures_p0.json`, gitignored, backup kept; `docs/lab/J-5684_data/gold_banks.json`). Earlier scores on those cases stay tainted.
- `scripts/_test_care_package.py` uses temp stores. New `scripts/restore_reading_state.py` (dry run: 35 to 416 books, 18 to 190 completed).
Jobs filed by the reviewer: J-6424 ask-who (D-1430), J-6425 heeded/ignored counter (needs_input), J-6426 creatures, J-6427 regenerate 15 strings, J-6428 reading restore with Du down (needs_input), J-6429 judge queue (needs_input). Logged without `--session`.

## Fixes
Reviewer found no regressions across 87 tests (HEAD vs modified, throwaway worktrees). Several tests fail at both (encyclopedia, cat, episodic_buffer, practical_lesson and others); `generic_look_resting_items` failed only modified because its canary watches live stores. Ratchet, cut census and prompt registry were green.

## Findings
- Audit: `docs/reviews/plan_audit_2026-12-20/REPORT.md` (279 plans: 87 live, 72 partly built, 41 logging only, 28 design only, 16 dead, 35 documents). Late checks in `late_*.md`.
- Four "faults" were not faults: peer letters (silence is intended, D-1430), warmth from his own letters (D-0764 waits on J-5569), heeded/ignored counter (`earned_only` does what C-076 meant), moment recall (design, D-1429).
- Research: `docs/reviews/plan_research_2026-12-20/` (README, 14 area pairs, `collaboration.md`, `retire_and_merge_v2.md`). Main points: only narrow methods failed, most weak results are weak tests or wiring; the biggest shared gap is that the result of an act does not return to needs, goals, claims or intentions [INFERRED]; F-6754 (boredom note, 2.1% to 29.2%) was measured where live code holds the note back. Of the audit's 16 retire candidates, 8 can move, 2 merge, 6 stay.
- Source figures were mostly not re-counted; most labels are one reader (Claude), not blind.

## Open
1. Commit the fixes, audit and research: not done; Travis was asked and has not answered. Next: commit by explicit path (shared tree, no stash or reset).
2. A restart for the fixes to take effect, plus the supervisor restart: Travis's call, and Du-down windows are deliberate.
3. Reading history restore J-6428: blocked on Du being stopped, founder input. The restore script's refusal path was tested on temp copies only; an `--apply` command was blocked by auto mode and not retried.
4. Founder decisions listed in the research README (random withholding on the live mind, D-1034 for world lines, D-1440 `literal_will`, whether D-1334's defeater fired, others).
5. Kiwi study note with the wrong sex incubating, cat's empty food tins, disk at about 11% (`docs/reviews/plan_audit_2026-12-20/disk.md`): Travis only.
6. `/plan-maintain` not run for this session's job and plan changes. Next: run it in the fresh window.
7. Psychology expectations group by group with Travis (carried from the previous handoff).

## Warnings
- Other sessions' uncommitted ledgers (`docs/*.jsonl`) and older untracked files are in the same tree; stage by path only.
- Thought T-0254 was logged under a wrong session id (248125289206), so the rollup misses it.
- Subagents broke their limits twice (a recursive grep under `data/`, extra words in web queries), so restate limits in every brief.
- The earlier `retire_and_merge.md` is superseded by `retire_and_merge_v2.md`.

## Pointers
- `docs/reviews/plan_research_2026-12-20/README.md`
- `docs/reviews/plan_audit_2026-12-20/REPORT.md`
- `docs/reviews/plan_research_2026-12-20/retire_and_merge_v2.md`
- `docs/reviews/plan_research_2026-12-20/collaboration.md`
- `scripts/restore_reading_state.py`
- `docs/staged/master_by_psychology.md`
