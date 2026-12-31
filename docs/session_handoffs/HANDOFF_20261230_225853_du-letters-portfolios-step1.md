# Du's repeating letters, correspondent portfolios designed, step 1 built

## Session timing
- **Session started:** 2026-12-30 21:36:09 UTC
- **Last message before wrap:** 2026-12-30 22:58:51 UTC
- **Wrapped:** 2026-12-30 22:58:53 UTC

## Continue with
Goal: Du writes from a portfolio on whom he is writing to, not from his last letter (`docs/staged/correspondent_portfolios.md`).
First action: step 2 of that plan, Travis only: night notes of what was said (one original at a time) and open threads.
Do not re-ask D-1746; do not patch the current letter prompt (Travis's letters on disk are the baseline); D-0395 stays as it is.

## Summary
Travis asked how Du was after an overnight run, then to trace a repeat in his letters. That led to the correspondent
portfolios design, ruling D-1746, and step 1: a record-only ledger of contacts and already-said sentences.

## Decisions
- **D-1746** (Travis): "Latest letter plus notes: their newest letter whole, history as notes, originals for the matter at
  hand." Replaces D-1210's whole-thread part for letters once built. Claude's reading, not ruled: with Travis, who mostly
  speaks, "their newest letter" is his last words whole, and Du's own earlier letters appear as points made, not text.
- Travis also stated (not a numbered ruling): the night process belongs to the confidence and provenance system; pieces of
  a passage should carry their own source and confidence (the cat on the wall example, plan section 3a).

## Builds
- `core/portfolio.py` + `scripts/_test_portfolio.py` (passes). `python -X utf8 -m core.portfolio --replay` rebuilds
  `data/portfolios/travis.json`, opens the memory db read-only, not wired into Du, no model calls.
  First run: 1,750 things Travis said, 1,739 spoken answers, 185 letters; 6,751 distinct sentences of Du's, 117 said more
  than once. Letter_20261231_0057: 18 of 25 sentences already said.
- `docs/staged/correspondent_portfolios.md` (stage partial; step 1 built).

## Findings
- **F-8093** [INFERRED cause]: Du copies his earlier letters to Travis. `attempt_letter_context._founder_context` carries the
  newest letter whole. The sent prompt was not captured: no Travis letter prompt found in
  `data/idle_prompt_capture/2026-12-31.jsonl`.
- D-1210 was about friends; the Travis branch never carried a whole thread. Repeats in Du's last five letters per friend:
  darwin 14/71, lovelace 3/70, the other six 0. So a whole thread alone does not cause copying. [INFERRED] With Travis there
  is no new letter to answer.
- Friends over the window already get notes plus newest letters (D-1639, D-1737). Friends' own letters repeat too.
- Some of Du's letters describe things that probably never happened (hands sweeping papers, 11-21). Notes built from
  letters must record "I wrote that", never "this happened". Not checked against records.
- A GPT review of the design was folded into plan section 3b.
- Health at 10:36 NZ on 12-31: up since 12-30 22:08, no logged errors since boot, dedup holding. Stale-patch shadow cue
  past its stop limit (10% against 5%, log only). Deliberation shows 0 since restart; its logs stopped about 12-09.

## Open
1. Plan step 2 (night notes, open threads, Travis only). Ready. Wire the ledger rebuild to the night stage with it.
2. Travis has not been shown-and-marked his 46 unread letters: they were sent to him whole in this session, none marked.
   Waits on him; then `python C:/Nascence/scripts/letters_digest.py --mark <names>`.
3. Letters ask him things that wait for a reply (11-03 refuge or preserve; 11-05 how he handles uncertainty; 11-11 news of
   Nicholas; 11-22 does he hear him). Waits on Travis.
4. 13 jobs had met evidence gates at the 12-31 pulse. Ready for `/job-run` or `/nurse-rounds`.
5. Not checked: how or whether Du records Claude or the teacher as entities (needed before they get portfolios).
6. `/plan-maintain` was not run at this wrap (another window was editing the tree; session context over 200k).

## Warnings
- Another window has uncommitted work in the tree (Du TV launcher: `Nascence_Control_Panel.ps1`, `scripts/run_nascence.py`,
  `scripts/du_tv/`, `core/switches_file.py`, `config/`, `core/garden_earthworks.py` and others). None of it is this
  session's; do not commit it with portfolio work.
- `core/portfolio.py` takes "said to me" from the founder prefix; anyone else typing that way counts as Travis. It matches
  sentences word for word, so a reworded point counts as new.
- CLAUDE.md says model text is never summarised by length. D-1746 is a design change for letters, not a length cut.

## Pointers
- `docs/staged/correspondent_portfolios.md`
- `core/portfolio.py`
- `nodes/idle_thought/attempt_letter_context.py`
- `data/portfolios/travis.json`
