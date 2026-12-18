# DuX1 converter fixes 1-3 built in the lab (J-5202, D-1126..D-1128, 2026-11-30)

Founder approved all three in chat (rulings D-1126, D-1127, D-1128). Lab only: nothing in Du reads DuX1, no live data changed
(sha256 of nascence.db, wal, shm, moments, world_substrate, dream_log identical before and after the full run; guard files
`docs/lab/J-5197_data/guard_j5197_{before,after}5199.json`). Code: `scripts/dux1/convert_fixes.py` (new, additive),
`convert.py` (`memory_records` gains `skip_stub_ids`, default unchanged), tests `scripts/dux1/tests/test_fixes.py` (11 tests, in the
runner), full-scale check `scripts/dux1/j5199_full.py`, numbers `docs/lab/J-5197_data/j5199_full_result.json`.

## What each fix does
1. **memory_links (D-1126).** One `rel` per row: id `link:<parent>:<child>:<type>`, type `DISTILLED_FROM/1`, `RELATES_TO/1`,
   `DUPLICATE_OF/1`, parent to child as stored, weight and created in the body, `evidence` says "none recorded". distilled_from and
   relates_to are Du-visible, duplicate_of is lab (the dedup script's mark; converter reading, not a ruling). A link to a hidden or
   missing fragment is lab; a missing endpoint gets an EXTERNAL stub, so nothing is dropped (7 fragment ids).
2. **part_of backfill (D-1127).** 710 scenes whose text starts `[Dream <id>, scene n/m]` get a `PART_OF/1` rel (`rule:prefix`); 282
   unprefixed scenes get one to the dream_log row whose text equals theirs exactly (`rule:text`, that row's minted id). All 992 are
   `by script`, `status candidate`, `origin inferred`, lab, with a versioned rule and the dream_log sha. The source's own 1,990
   edges are untouched, and a scene whose prefix disagrees with its source edge would be left alone and listed (0 occurred).
3. **dream_log (D-1128).** 1,165 `DREAM/1` blocks, the row kept whole (`src.pk` is the line number). 861 use the source dream_id,
   304 are minted `dream:legacy_<ts>` from the row's own ts (a collision would add `_L<line>`; 0 occurred). The id-only dream stubs
   are gone (0 left): the dream ids the edges name are now real blocks.

## Full scale (scratchpad copy; 200,715 fragments)
| Check | Result |
|---|---|
| Records written | memory 241,407, links 42,692, rules 992, dreams 1,165; volumes 1,218 MB + 0.8 MB + 4.8 MB; write 34 s |
| Validator (V01-V13) | 0 errors, 52 s |
| Round trip, every row compared | fragments 0 of 200,715, edges 0 of 27,221, links 0 of 42,685, dream_log 0 of 1,165 mismatched |
| part_of rule | 710 prefix + 282 text, 0 conflicts, 0 with no block, 0 ambiguous, 0 no match; 1,990 already edged |
| Dream scenes with part_of | 2,982 of 2,982 (was 1,990) |
| Fragments with any relation in DuX1 | 49,082 = 24.45% (edges alone: 6,965 = 3.5%) |
| Phase 0 test suite | 76 of 76 pass (65 before + 11 new) |

## What this does not change, said plainly
- 75.5% of fragments (151,633) still have no relation anywhere: no writer links ordinary thoughts, readings or actions (fix 4, a design call, not applied).
- 2,082 `transformed_into` edges are still dropped (destination ids that are not fragments; essay capstone sources). Not part of these fixes.
- The relational-retrieval re-test has not been re-run. The 282 minted-id scenes and 992 rule records are lab candidates; whether they should become Du-visible is a later ruling.
- Correspondence exchange ids (fix 5): the source has none. Unchanged.
