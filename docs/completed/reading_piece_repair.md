# Reading piece repair: re-divide already-saved book pieces at sentence ends

Staged 2026-11-28 (T-0196, J-5113, F-5913). Founder ruling the same day: no cuts in prompts, thoughts or saved
lines, "especially not in saved stuff". Live code stopped cutting in commit 110885dd. This plan repairs what was
saved before that. **Phase 2 (apply) ran 2026-11-28 with the founder's yes (F-5924); phase 4 is still open.**

> **Status: ⚪ DEFERRED — phases 1-3 done 2026-11-28 (62,253 reading fragments re-divided, mid-sentence endings 64% to 1.5%, F-5924); phase 4 (double-spaced book files) is parked by D-1154 (later, not now).**

```plan-state
stage: shipped
phase: Phases 1-3 done 2026-11-28 (F-5924); D-1154 ruled phase 4 later, not now, and derived text left untouched
verified: 2026-12-08
next: Closed 2026-12-08 (founder). Phase 4 only on the D-1154 defeater.
```



## Current State — verified 2026-11-28
### What we have
- Phase 2 applied (F-5924): 62,253 rows re-divided, 0 failures; mid-sentence endings 40,541 (64%) to 935 (1.5%). Backup `data/memory/backups/nascence_20261128_pre_J-5113.db`, undo `data/memory/backups/J-5113_undo.jsonl`. Apply log `docs/lab/J-5113_data/apply.log`.
### What we need
- A founder yes or no on phase 4 (double-spaced book files); a call on derived notes written from cut pieces.
### What we're doing next
- Nothing until the founder answers the open questions below.

## The damage (measured, read-only)
- `data/memory/nascence.db`, `memory_fragments`, `origin='reading'`: 63,889 rows, 63,731 with an encounter id.
- 21,249 sittings; 21,239 have exactly 3 pieces. 40,541 pieces (64%) end mid-sentence, 38,444 (60%) start there.
- These pieces are what drift into idle thoughts and recall.

## Dry run (done, `docs/lab/J-5113_data/repair_dryrun.py`, read-only)
- 21,236 of 21,249 sittings are found again in the book file at their stored offset, character for character
  (whitespace aside).
- 21,159 can be re-divided into 3 whole-sentence pieces with the rule live code now uses (`core.reading.split_whole`).
- After: 747 unfinished ends (1.2%), 1,062 lowercase starts (1.7%); the rest is scanner damage, headings and verse.
- 62,253 rows change content; 1,224 are already right.
- Not repairable this way: 77 sittings with fewer than 3 clean places to divide, 10 without 3 pieces, 3 whose book
  file is gone. They are left exactly as they are.
- Proposed new content per row: `docs/lab/J-5113_data/dryrun_plan.jsonl` (not committed, regenerate with the script).

## Method
The text moves between the three rows of one sitting; no row is added or removed. So fragment ids, timestamps,
feelings (emotion embedding, valence, felt), importance, chapter, links (`memory_edges`, 28,756 rows) and every
other reference stay valid. Per changed row, three columns are rewritten: `content`, `content_hash`
(`core/memory/content_hash.py`) and `embedding` (`core.memory.store._embed_batch`). The existing update trigger
`trg_pool_chg_upd` records each embedding change in `memory_pool_changes`, which is how the pool caches learn of it.

## Phases
1. **Dry run.** Done.
2. **Apply (needs founder yes).** Du down, verified by the shutdown line and no process. Copy the DB to
   `data/memory/backups/` with a `pre_J-5113` name and check the copy opens. Write an undo file first: old content,
   hash and embedding for every row to be changed. Then update in batches inside transactions. About 62k embeddings
   on CPU; time not yet measured, so time 500 rows first and report before running the rest.
3. **Verify.** Re-run the dry run: expect about 0 rows to change. Row count unchanged. Spot-read 20 sittings. Check
   that the three pieces of a sitting still join to the book text. Run `scripts/life_smoke.py` in a throwaway
   worktree if it touches recall.
4. **Double-spaced book files (separate yes).** 6 of 7 shelf files have CR CR LF line ends, so every line is saved
   with a blank line after it. Fixing the files shifts character offsets. Before doing it: list every holder of a
   book offset (`data` reading state, `source_offset` on 63k rows, any chapter map) and migrate each. Saved pieces
   would be rewritten once more with single line breaks. Doing 2 and 4 in one pass would save a second embedding
   run, at the cost of a bigger single change. Founder to choose.

## Open questions for the founder
None open. Phase 2 was applied (F-5924). D-1154 ruled: phase 4 later, not now; derived text stays untouched.

## Undo
Phase 2 is undone by restoring the backup copy, or row by row from the undo file.
