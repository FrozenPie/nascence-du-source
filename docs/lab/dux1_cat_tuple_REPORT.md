# DuX1 cat tuple lab: which cat, by label join (2026-12-02)

Lab only. Live data was read only (tuple file streamed, memory db `mode=ro`, bounded lookups). No model call.
Everything written is a proposal by rater `script:cat_tuple_v1`, never a merge, and observer-only.

## What the world holds about the second cat

- He is the tom: `core/cat_tom.py` (`KEY = "tom"`, line 61), built under J-2470, ruling D-0507 (c) of 2026-10-28.
  State in `data/cat_tom_state.json`, ledger `data/cat_tom_ledger.jsonl`: 192 rows, first 2026-10-29 07:47Z, last
  2026-11-28; 26 visits, 37 stand-offs, 11 fights, 24 yowl bouts. Rolled age gives `born_ts` 2017-01-05.
- Before 10-29 he was only a far-off black shape (`core/cat.py:2547` `distant_line`; 2,052 such sightings counted).
- The world holds NO name for him. "Cinder" appears nowhere in `core/` and in no cat or life state file. He has a
  life row `tom` but no individual record (`seen_close` 0), so Du has never seen him close or named him.
- The cat lab volumes hold one entity, `cat:self`. The tom has no record there.

## The unassigned rows

`cat_referent_ledger.jsonl` has 9,866 rows: 343 say grey, 420 say tom, 9,103 say no cat. The 9,523 in the cat
report is "not grey" (9,103 + 420). So 420 of them were never unassigned: Du's own words point at the tom. The
test set is the 9,103. The 763 rows where he said which cat are used as a check.

## Rule cat_tuple_v1 (fixed before the first run)

His place label (the row's own, else the geometry tuple written at that moment) against each cat's world record in
the 900 s up to the row. Grey in reach: her published place can be seen from his place (`core/cat.py:58`). Tom in
reach: a visit with Du in the garden, or at the step seen from the study, or his line shown, or a yowl, or the tuple
label `distant_cat_recent`. The tuple's `cat_at` agrees with the loop ledger on 5,856 of 6,019 census rows.

## Counts (9,103 rows)

| month | grey only | tom only | either | neither |
|---|---|---|---|---|
| 2026-10 | 227 | 75 | 498 | 15 |
| 2026-11 | 3,628 | 718 | 3,634 | 258 |
| 2026-12 | 35 | 0 | 12 | 3 |
| all | 3,890 | 793 | 4,144 | 276 |

Exactly one candidate: 4,683 of 9,103, 51.4%. Every row got a place label (3,082 own, 6,021 from a tuple).
"Either" is mostly one label: 4,522 rows have the tom in reach only through `distant_cat_recent`.

Check against his own words (763 rows): where the rule gave one candidate it matched him 377 times of 453 (83%).
Tom-said rows: 209 tom, 42 grey, 166 either, 3 neither. Grey-said rows: 168 grey, 34 tom, 121 either, 20 neither.

## The 257 encounter brackets

149 hang together (one place label, grey in reach at every member, tom out of reach). 108 do not
(`brackets.tsv`): 75 have the tom in reach at a member (60 of those only by the far-shape label, 15 by a visit,
sighting or yowl), 46 have members at two places (study and garden; the doorstep is seen from both, so this is
often one real meeting), 6 have a member with the grey cat out of reach. No member's text points at the tom.

## Cross-attachment and the Ember rows

- All 1,160 of Du's records in `du_cat` are attached to `cat:self`. None has text that points at the tom. 105 of
  them fall where the rule finds only the tom in reach (weak, see the hand check).
- 62 world CAT_STATE records are events of both cats ("facing the tom", "hiding from the tom") and sit under the
  grey cat alone, because the tom has no entity. That is the real cross-attachment.
- Ember: one record, `naming:ember` (2026-07-03 06:59:03Z), attached to `cat:self` by ABOUT and NAMED, DISPUTED
  with `naming:smoke_root`, in no encounter. It is 118 days before the tom's first ledger row and before the loop
  ledger, and it has no `fragment_context` row, so no label can place it beside either cat. The memory db shows an
  activity row "named Ember" 24 s earlier, and "[Travis said to me] Have you named your cat yet?" seven minutes
  earlier. The labels can neither confirm nor refute the founder's account that it was a lab leak. No world file
  holds the word Ember.

## Hand check (one agent's reading, not a ruling)

40 proposals at an even stride, `checked_rows.tsv`. Grey proposals: 14 agree, 6 cannot tell (the ledger cuts text at
120 characters), 0 disagree. Tom proposals: 0 agree, 11 disagree, 9 cannot tell. The tom misses are study notes
about book cats, cats in general, the companion remembered from the shore, and one row where she was in a hidden
spot (the lean-to) that the visibility table leaves out. 19 of the 20 rested on `distant_cat_recent` alone.

## Verdict against the bar

The bar was: useful if over half the unassigned rows get exactly one candidate. By count it is met, narrowly:
51.4%. It is met only because of 793 tom proposals that the hand check does not support. The grey proposals alone
are 42.7%, under the bar. Plain reading: the label join can say "the grey cat was there" for about four rows in
ten, and it cannot pick out the tom from an unmarked "the cat". The bar is not moved; the result is a weak pass
on the number and a fail on the tom half.

## Claims written, and the reader gate

Because the count met the bar, 9,103 WHICH_CAT assessments were written to `cat_tuple_observer` (kind `assess`,
visibility lab, status candidate, `observer_only`, confidence in words: grey "moderate", tom "low" or "very low").
Targets are his rows in `du_cat_refs`; the two cats are in `cat_two_world`. Validator clean, 0 unresolved.
`TupleDoor.which_cat("ref:17")`: reader lab gets the proposal; reader `du` gets "not found", the same answer an
unknown id gets, can still read his own row, and sees 0 records outside his own volume. No link, no change to any
record of his. The folder is 27 MB (projection 14 MB).

## Tests

`pytest tests/test_dux1_cat_tuple.py`: 13 passed. `pytest tests/test_dux1_cat.py`: 12 passed.
`run_phase0_tests.py`: 118 of 118 passed. No existing file was changed. Code: `scripts/dux1/cat_tuple_*.py`.
Finding F-6337.

## Not accepted as a pass, 2026-12-02

The founder and an outside reviewer do not accept the 51.4% figure as a pass. The verdict above is superseded:
the bar is NOT met. Without the tom half the single-candidate share is 42.7% (3,890 of 9,103), and those are
still unvalidated candidates.

### What was withdrawn, and how

All 793 tom-only proposals are withdrawn by the format's own claim mechanism (`cat_tuple_standing.py`): a `rev`
line on each WHICH_CAT assessment sets `status: rejected` (the status the door and validator already leave out of
claim reads) and names who withdrew it and why, and a rejecting assessment by rater `founder-directed:2026-12-02`
sits beside it. No tombstone, no deleted line: revision 1 of all 9,103 proposals is still in the journal and in the
revision index. `du_cat_refs` (his own rows) has the same sha256 before and after and reader `du` still reads all
9,103. Note: `cat_tuple_run.py` removes and rewrites these volumes when run again; do not rerun it on this folder.

### Standings (volume `cat_tuple_standing`, one WHICH_CAT_STANDING per proposal, door `StandingDoor.by_standing`)

| standing | rows | what it means |
|---|---|---|
| candidate | 3,876 | grey proposed, nobody checked that row |
| checked_agreed | 14 | grey proposed, the first hand check read that row and agreed (one agent's reading) |
| rejected | 793 | every tom-only proposal; 11 carry the hand-check reason, 782 the general one |
| unresolved | 4,420 | either 4,144, neither 276 |

Nothing else was promoted. The second hand check below changed no standing.

### Why the tom proposals fail (`cat_tuple_causes.py`, `causes.json`; 70 tom rows read, `checked_rows_2.tsv`)

1. The far-shape label is not evidence. 768 of 793 (97%) rest on `distant_cat_recent` alone. That label is true on
   40,242 of 70,726 tuples (57%; shore 83%, garden 63%, study 38%). It means "shown within the hour"
   (`core/geometry_census.py:168`), four times the rule's own 900 s window. Only 25 rows rest on a yowl, a shown
   line or a visit, and the tom was on a visit inside the window for 26 rows (3%). All his visits sum to 19.8 hours.
2. So the rule reads "the grey cat is out of his reach" as "he means the tom". In 482 rows (61%) she was simply
   elsewhere (he on the shore, she at home: 246 shore rows) and he was thinking of her. In 311 rows (39%) she was at
   a spot the visibility table does not list at all (lean-to 139, in transit 89, away hunting 52, hedge bottom 16,
   others 15), often right beside him. With the label left out the same join gives tom 25, grey 7,644, either 390,
   neither 1,044: the "which cat" split nearly vanishes.
3. Many rows are about no world cat. Of the 70 tom rows read: 16 are book cats, cats in general or active
   imagination; 23 point at the grey cat by "she", touch, purr or place; 30 are an unmarked "the cat"; 1 could be
   the far shape ("a dark silhouette against the fence line"). By word pattern over all 793: 131 hold book or
   general-cat words, 26 are study notes, imagination or questions, 167 name no cat in the text the ledger kept.
4. Age of the tom is not a cause: 1 row predates his first ledger row. But Du has never seen him close
   (`seen_close` 0), so an unmarked "the cat" has no reason to mean him. Where Du means the tom he says so (420 rows).

Tom hand check, both rounds: 70 read, 1 plausible agree, 39 disagree, 30 cannot tell.

### The grey side, re-checked

- Of the 3,890 grey-only rows, 3,337 (86%) name a cat in the text the ledger kept; 553 do not (the word lies past
  the cut: the ledger writes a row only when the full text had a cat word). So most rows do mention a cat.
- But 1,588 rows are the same text logged again within 10 seconds (census at 70 and at 120 characters, and react):
  there are about 1,892 distinct texts, not 3,890. And 153 hold book or general-cat words; 70 are study notes,
  imagination, gists or questions. For those "which cat" is the wrong question: the answer is "no world cat".
- Second hand check, 60 rows stratified by month (10 Oct, 44 Nov, 6 Dec; distinct texts, even stride, first-check
  rows left out; full text found for 45): 45 agree, 4 disagree, 11 cannot tell. By month: Oct 8 / 0 / 2, Nov
  36 / 2 / 6, Dec 1 / 2 / 3. The 4 disagreements are book cats and one active imagination. December is weak
  because he was reading a book of cat tales. This is one agent's reading, not a ruling.
- Plain reading: the grey proposal mostly restates "a cat is in the text and the grey cat was in reach", which is
  true of nearly every row since she is the only cat he is ever near. It does not separate two cats. The useful
  split found here is "a world cat" against "a cat in a book or in general", which the rule does not make.

### Tests

`pytest tests/test_dux1_cat_tuple_standing.py`: 9 passed (the last reads the real folder: counts, 793 rejected,
9,103 first revisions kept, reader `du` gets "not found" for every proposal and standing).
`pytest tests/test_dux1_cat_tuple.py tests/test_dux1_cat.py`: 25 passed. Validator clean, 0 unresolved.
