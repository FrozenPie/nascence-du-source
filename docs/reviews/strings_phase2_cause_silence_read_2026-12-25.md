# Strings Phase 2: why place lines fired novelty on every tick while cause lines stayed silent

Job J-6523, 2026-12-25. Follows F-7751 (J-5369, the failed D-1174 re-read). Read-only: stored logs and state
files only, no model calls, no code changed. Plan: `strings_and_sheets` (Phase 2, cause as object, shadow).

## Answer

Two separate causes produced the fail. Neither is a cause line that should fire and does not.

1. **Place novelty that never cleared was the dispatch bug J-6154 fixed on 12-17.** It is gone. Nothing to change.
2. **The silent cause lines are in cold start.** A cause line was born when the shadow was switched on
   (11-18 / 11-19) with a sample count of zero. Its place lines have counted since 08-28. Under 20 samples a line
   may only fire novelty, so the cause line cannot answer a drought or spike its place fires.

The briefing asked whether the place novelty should clear after its event is seen, or the cause line should fire
with it. Neither. The place rule is right as it now stands. The cause line needs its places' history.

## Numbers

Window: first boot on 4314950e (11-30 21:46 UTC) to 12-25 01:45 UTC, 9,404 ticks, 259 causes with rows.
Sources: `data/transport_cause_shadow.jsonl`, `data/transport_shadow.jsonl`, `data/transport_lines.json`,
`data/transport_cause_lines.json`. Scripts are in the session scratchpad (`J-6523_analyze.py` to `J-6523_analyze6.py`).

### Novelty (44,780 of 54,134 place would-fire rows)

- The 44,780 rows come from 15 place lines. 9 of them fired on every row they had (32,294 rows).
- `core/transport_manager.py` `dispatch_tick` clears a line's novelty only when that line wins the tick. Before
  bb7b30c4 a spike or drought of weight 1.0 to 1.5 outranked a pending novelty (weight 1.0) and then failed the
  1.5 threshold, so the tick had no winner and the novelty stayed pending (F-7175a).
- bb7b30c4 loaded at the 12-17 11:45 UTC boot. The queue drained one line per tick: 12 novelty winners between
  12-17 13:04 and 13:17 UTC, `life:freshwater_limpet:wood` at 13:08.
- After 12-17 13:20 UTC: 4,828 ticks, 3 place novelty rows, 3 lines, each fired once. Place lines with novelty
  still pending today: 0 of 516.
- The five novelty-only silent causes (limpet, chinook salmon, royal albatross, hawk moth, horsehair worm:
  22,725 rows) had each fired their cause novelty before the window, so the cause side had nothing left to fire.

### Drought and spike (165 of the 170 silent causes)

- Every one of the 170 silent causes has a cause line made by `observe()` (none adopted, none missing). All 170
  fired at least once before the window, 168 of them as novelty.
- 162 silent causes had a place drought fire. Only 2 of the 162 carried any cause candidate in the window, and no
  cause weight reached 1.5.
- State of the cause line at each moment its place fired drought: cold start 7,319 rows, warm 2 rows. 160 of the
  162 were in cold start at every such moment.
- Cause lines today: 407, of which 221 have fewer than 20 samples (median 19). Place lines: 516, median 32
  samples. 303 of 407 cause lines were born 11-18 or 11-19. 369 cause lines are more than a day younger than
  their oldest place line; 355 hold under 80 pct of their places' summed sample count.
- The baselines themselves agree: cause gap average over shortest place gap average, median 0.96, within 10 pct
  for 61 pct of causes. So once a cause line is warm it should judge drought much as its place does.
- These are not only would-fire rows. 215 real dispatch winners in the window (200 drought, 10 spike, 5 novelty)
  belong to causes in the silent set.

### Why the J-5360 fix did not reach them

`_adopt_missing_causes` copies place history into a cause line only when the cause has **no** line. A cause that
was observed even once after 11-18 already has a line, with its own short count, and is skipped.

### A second, smaller fault in the measure

The reader counts a place line as firing on every tick it is over threshold. A cause line is consumed in shadow
state the first time it fires. So the place column counts levels and the cause column counts edges. Counted as
edges (a fire that starts a run), the window holds 534 place fires (253 drought, 266 spike, 15 novelty) against
303 cause fires, not 54,134 against 303. The pass or fail on the silent-cause bar does not depend on this, but
the headline ratio does.

## What I recommend (shadow only, nothing built here)

1. In `core/transport_cause_shadow.py`, make the cold-start test for a cause line use its places' history: the
   earliest place `first_ts` and the summed place `n_total`, read from transport_manager state (read-only), when
   those are larger than the cause line's own. A cause is as old as its oldest place.
2. In `scripts/transport_cause_shadow_read.py`, add an edge count for place fires beside the level count, and
   accept a start time so a re-read can begin at the boot that loads the fix.
3. Re-read 7 live days after that boot. The bar stays D-1174's: no warm cause line silent while its places fire.

Left alone, the fail would shrink by itself as cause lines pass 20 samples, but slowly: rare causes (a creature
heard twice a month) would stay cold for months.

## Not established

- Whether warm cause lines will then fire more often than their places. The gap averages agree, but the cause
  line merges place events inside 60 seconds into one, so its rate is lower by construction. The re-read answers it.
- Cold-start state per moment was rebuilt from each cause line's stored recent timestamps (cap 64) and its present
  count, assuming one sample per event. If events carried more than one sample the true count was lower, which
  makes the cold-start reading stronger, not weaker.
- The two lines D-1174 first named (`cat:state:a grey shape between the trunks@wood`, `life:lamp_moths`) have no
  rows or one row in this window, so this read says nothing new about them.

## Ledger

Finding, decision and build job ids are in the J-6523 close note and on the `strings_and_sheets` card.
