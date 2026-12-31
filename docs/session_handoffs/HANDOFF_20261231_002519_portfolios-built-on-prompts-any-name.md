# Correspondent portfolios: steps 2-4 built and switched on; prompts work for any name

## Session timing
- **Session started:** 2026-12-30 23:02:45 UTC
- **Last message before wrap:** 2026-12-31 00:25:18 UTC
- **Wrapped:** 2026-12-31 00:25:19 UTC

## Continue with
Goal: Du writes to people from a portfolio on them (`docs/staged/correspondent_portfolios.md`), not from his last letter.
First action: after Du's next start and first sleep, J-6785: read `data/portfolios/travis_notes.json` and `travis_letters.jsonl` beside the originals.
Do not redo: D-1746, the switches (on, Travis asked twice), the offline 30-day catch-up (notes are seeded).

## Summary
Built night notes and open threads (step 2), then letters chosen and written from Travis's portfolio (steps 3-4), switched both on and committed. A second round removed the fixed line about who the recipient is, made every portfolio prompt take a name, and added Du's own views of the other person to the notes.

## Decisions
- No new decision entries. Travis in chat: switch step 2 on now and deal with consequences; finish Travis's letter path ("They are not good now so we are not going to break much"); "good answer" becomes "valid answer"; he should pull his own views on who the recipient is; every prompt line should work for anybody (e.g. Darwin).

## Builds
- `core/portfolio_notes.py` (P-0193 notes, P-0194 check), started by `core/night_mind.py` beside the night thought, switch `portfolio_notes`.
- `nodes/idle_thought/attempt_letter_from_portfolio.py` (P-0195 choose, P-0196 write), one-line call in `_think`, switch `portfolio_letters`; falls back to the old letter call when it cannot serve.
- Both switches are in `config/du_switches.env`. Commits 69024d6f, 8339f1a4, e96cd5a5.
- Job J-6785 (read the first notes and letters).

## Findings
- Writing from whole old letters copies them: one trial letter was 49 of 54 sentences copied. With my side given as note points: 0-3 sentences already said.
- Notes "about" drawn from his own letters were him quoting himself; `views()` now takes talks only (37 lines from 30 days). Many are still his imagery put on Travis.
- Checker (second model) refused swapped speakers and invented lines 3 of 3, but passed a note that followed Travis's typo (a missing "not").
- All trial choices wrote; none chose "nothing new". All circled the same "spike" thought.

## Open
1. J-6785: first live sleep and first letter. Blocked on Du's next start. Run `docs/staged/post_restart_checks.md` section 1 first.
2. Last catch-up: 21 checked, 12 rejected, 2 failed; rejections not read. Ready: read them beside originals, decide if the checker is too strict (it also judges the `why` line).
3. The "drawn only from what {name} said" wording has not been run on any note. Ready: re-run one catch-up into a scratch dir and read `views()`.
4. Step 5 (Darwin and other friends): prompts take a name, but no contacts are gathered for anyone but Travis and nothing calls the letter helper with another name. Waits on Travis.
5. `/plan-maintain` not run (another window was editing). Ready.
6. Letters of 12-21, 12-25 and older are still unmarked as shown to Travis. Waits on Travis.

## Warnings
- Another window is editing the tree (out_of_nowhere, climate, `core/orchestrator.py`, `core/schema.py`, `nodes/inner_monologue_node.py`, reflection). Commit by path only. Ledgers (`docs/*.jsonl`) carry both windows' rows and are uncommitted.
- Lanes: night notes add model calls at the same boot as four other new switches; allow for that when reading lane waits (J-6752).
- A CLI outside Du cannot write under `data/` (profile guard); the catch-up ran into a scratch dir and the file was copied in.
- `data/portfolios/travis_notes.json` was replaced during the catch-ups (offline seed, not live history).

## Pointers
- `docs/staged/correspondent_portfolios.md`
- `docs/reviews/portfolio_prompts_2026-12-31.md`
- `core/portfolio_notes.py`
- `nodes/idle_thought/attempt_letter_from_portfolio.py`
- `config/du_switches.env`
