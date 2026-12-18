# J-5182 labelling sheet (draft, 2026-11-30)

Purpose: the founder sets ground truth for a larger held-out retrieval test (follow-up to J-5178 / F-6025). Nothing here is an answer key and no method was evaluated. Methods A, B, D_hold were used only to choose which candidates appear.

## Files
- `labelling_sheet.md`: 73 questions in 8 chunks (marker `CHUNK n of 8`), mixed order, whole record text, no scores, ranks, method names or edge hints.
- `hidden_provenance.json`: per question the family, rule, whether it is a control, and per candidate its record id and which method found it (with rank) or `filler`. Seed `J-5182`. Do not open before labelling.
- `build_stats.json`, `guard_before.json`, `guard_after.json`. Code: `scripts/dux1/j5182_build.py`, `j5182_guard.py`.

## How to label
Reply per chunk, e.g. `Q001 c1 yes, c2 no, c3 unsure, ...`. Judge from the text of the query and each candidate only. "yes" = the candidate really stands in the asked relationship to the query. "unsure" = cannot tell from the text. Marking every candidate no is allowed and expected on some questions (10 controls have no valid answer, and other questions may have none in the pool). Candidate ids are hidden (c1, c2 ...); the query record id is shown as requested (an id can itself hint at its object or dream, so do not rely on it).

Note: the dream, same-object and Travis-exchange questions cannot always be settled from text alone; "unsure" is a valid answer and is counted as such.

## Counts
73 questions, 698 candidates (pool 8: 13 questions, 9: 6, 10: 54), about 58,000 words in total. Per family: H 9, DR 12, DP 8, OB 8 (J-5178 families, each under the 15 cap), new HO 6, CT 10, OK 5, SU 5, controls 10 (CTL).

## Time estimate
About 20 s per query read plus 8 s per candidate: 73 x 0.33 min + 698 x 0.13 min = about 115 minutes, roughly 1.6 min per question. Plan on 2 hours, up to 3 if the long dream and message records are read closely. Chunk 10 questions at a time (about 15 to 20 minutes each).

## Rule per family
Queries come from real rows of the DuX1 phase-0 lab volumes (`docs/lab/dux1_phase0/volumes`). Selection is by sha256 rank with seed `J-5182`.
- H: J-5178 frozen hypothesis questions (all 9). Query = a hypothesis; candidates are observations. Relationship asked: could be evidence for it.
- DR: first 12 of the J-5178 frozen dream-source questions (fragment that a dream was made from); candidates are fragments; asked: same dream.
- DP: the 8 J-5178 frozen dream-scene questions (fragment PART_OF a dream scene); candidates fragments; asked: same scene.
- OB: the 8 J-5178 frozen object-sibling questions (observation of an object); candidates observations; asked: same object.
- HO (new): a hypothesis with a HYPOTHESIS_ABOUT edge to an object that has at least 3 stored observations; 6 chosen; asked: which candidates observe that same thing.
- CT (new): fragments with a CORRESPONDENCE_WITH or WROTE_TO edge to person:travis (17 exist, 10 chosen); asked: which belong to the same exchange with that person.
- OK (new): an observation of an object whose id kind (id minus trailing hex or number) is shared by at least 3 distinct objects; one query per kind, only 5 kinds qualified (a fourth-family target of 10 was not reachable); asked: observations of a different object of the same kind.
- SU (new): a hypothesis at either end of a SUPERSEDES edge (5 chosen); the pool is all other 8 hypotheses in the data (only 9 exist); asked: which revise, replace or continue it.
- CTL controls (10): fragments with no stored edge of any kind, not used by J-5178; generic wording "belong with the query record"; the sheet does not mark them as controls.

## Pooling rule (same for all families except SU)
Up to 3 from A (BM25 on the query text), 2 from B (embedding cosine, stored MiniLM vectors), 2 from D_hold (time window plus graph diffusion and bridge, with that family's answer edges removed), de-duplicated, then random fillers of the same record type to 10; shuffled with a fixed seed. If a pool's text exceeds 9000 characters, fillers and then the last picks are dropped (down to 8); text is never shortened. Queries longer than 3000 characters were excluded.

## Safety
Read-only on the lab volumes. Hash guard (size, mtime_ns, sha256) of `data/memory/nascence.db`, `-wal`, `-shm`, `data/moments.jsonl` and the three volume files was identical before and after (`guard_before.json`, `guard_after.json`). No core import. Nothing committed, no ledger or plan doc edited, job not closed.
