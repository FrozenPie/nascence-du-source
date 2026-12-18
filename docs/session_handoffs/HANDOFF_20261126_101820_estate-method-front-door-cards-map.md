# Estate method: front-door tool, cards and generated map built for the planning estate; four founder questions open

## Session timing
- **Session started:** 2026-11-26 09:58:10 UTC
- **Last message before wrap:** 2026-11-26 10:18:19 UTC
- **Wrapped:** 2026-11-26 10:18:20 UTC

## Continue with
Goal: get Travis's rulings on D-1068..D-1071 (cold ledgers, old ideas and thoughts, finished plans in live folders, the big map docs), then build the phase each unlocks. First action: show him `docs/staged/estate_method.md` section 8, or run `/decide-review`. Phase 2 (J-5043, move job-run briefs and the ledger `show`/`list` commands onto the estate tool) needs no ruling and can start now. Do NOT close, drop or move anything on the triage docket without opening the item: the nominations are leads, and several card-writing agents read less of each doc than they were told to. Do NOT re-run the research; the five reports are in `docs/reviews/estate_method_research_2026-11-26/`. Nothing from this session is committed.

## Summary
Travis asked for an overnight pass on the mess of plans, jobs, ideas and thoughts: a structure with several levels of detail, archiving and rules, read only by AI. Five agents researched outside practice and audited the toolchain and three months of transcripts. The result is one new tool (`estate`), a short authored card for every live plan and open idea and thought, a generated `docs/map/` with a 3 KB front door, a triage docket, a 16-rule guideline and a pointer in CLAUDE.md. Nothing in any plan or ledger was closed, moved or edited.

## Decisions
- D-1068 open: move done jobs older than 30 days to monthly cold files.
- D-1069 open: who may drop old or absorbed ideas and thoughts.
- D-1070 open: build a plan move command and move the 20 finished plans.
- D-1071 open: what to do with ROADMAP.md, AWAITING_EVIDENCE.md, skill_index.md.
- Design choices made by Claude, not rulings: cards live in a side store, not as a new field in six tools; plan folders stay (2026-09-27 ruling respected); timers nominate and never close.

## Builds
- `C:\Users\USER\.claude\skills\estate\estate.py` + `SKILL.md`: get, brief, find, list, triage, map, cards, check.
- `docs/estate_cards.jsonl`: 459 cards (154 plans, 305 open ideas and thoughts).
- `docs/map/`: MAP.md, plans.md, work.md, intentions.md, cold.md, triage.md (generated).
- `docs/guidelines/estate_method.md` (rules), `docs/staged/estate_method.md` (plan), CLAUDE.md section.

## Findings
- F-5785 (verified): estate text is 37.2% of all tool-result characters; subagents make 91% of plan reads; four ledger subcommands make 69% of tool output; a plan card is 1.6k characters against a 17.2k body.
- First docket: 341 nominations (89 nominated ideas/thoughts, 69 old thoughts, 62 old ideas, 21 open jobs on closed plans, 20 finished plans in live folders, 20 plans over cap, 18 card flags, 12 jobs on cold plans, 11 plans with no block, 8 off-vocabulary stages).

## Open
1. D-1068..D-1071. Next: founder rules.
2. Phase 2 reader migration. Next: J-5043.
3. Phase 6 handoffs and reviews index. Next: J-5044 (design first).
4. Skill registration gap for `estate`. Next: J-5045 (filed by skill-manager scan).
5. Uncommitted: all of the above, including CLAUDE.md. Other sessions have edits in the tree; stage by explicit path.
6. `/plan-maintain` was not run by this session.

## Warnings
- [INFERRED] Card quality is uneven: agents read 20 to 60 lines of each plan, and one idea batch read only the first 330 characters of each record. Good enough to route by; not evidence.
- The estate tool has no automated test file yet. It was exercised by hand on the live stores (read-only) and its only writes are the card store and docs/map.
- CLAUDE.md now tells every session not to Read plan docs whole. Revert by removing the section headed "Read the planning estate through the front door".
- `estate.py find` requires every word to match; one-word searches work best.

## Pointers
- `docs/staged/estate_method.md`
- `docs/guidelines/estate_method.md`
- `docs/map/MAP.md`
- `docs/reviews/estate_method_research_2026-11-26/`
- `C:\Users\USER\.claude\skills\estate\estate.py`
