# Consolidation judge: old ask against a revised ask, on labelled rows (J-6560, 2026-12-25)

Offline lab, Du down, lab lease held by J-6560. Nothing live was changed: the live prompt (P-0126,
`nodes/consolidation_node.py` `_JUDGE_SYSTEM`) was imported and read, not edited. Labels are **by claude**.

## Result in five lines

- The revised ask (judge the claim after the stock opener, quote the cycle sentence or say NONE) cuts supported
  wisdoms that are wrongly failed from 20 of 52 (live log) and 13 of 52 (old ask, hot-lane model) to **3 of 52**
  on the hot-lane model, and still fails 27 of 30 wisdoms shown beside the wrong cycles.
- On the current seat model (falcon3:7b) the revised ask **does not work**: it passed 8 of 11 wisdoms shown beside
  the wrong cycles, and 13 of its 68 "quotes" were the wisdom itself copied back. Only 37 of 68 quotes are in the cycles.
- Precision on flags stays low for every ask and seat: best 1 right of 4 (0.25). D-1659's bar for raising
  withholding again (0.7) is **not met**.
- The reason is the base rate, not only the ask: of 57 real wisdoms read, 52 are supported, 4 are ordinary
  generalising and 1 is unsupported. A hold-back has almost nothing to catch.
- The run is **partial** on the current seat: the time limit (52 minutes) ended it at 68 of 87 revised-ask rows;
  the old ask was not replayed on falcon, so the verdicts logged live stand in for it.

## The rows (87)

| arm | n | label source |
|---|---|---|
| flagged by the live judge | 25 | J-5171 blind read: 20 S, 4 G, 1 U |
| passed, J-5171 control | 12 | J-5171 blind read: 12 S |
| passed, fresh sample (seed 6560, 176 whole-cycle rows to draw from) | 20 | read for this job before any model call: 20 S (2 marked unclear) |
| shuffled: a real wisdom beside the cycles of a row 5 or more days away | 30 | unsupported by construction |

S = the claim is stated in the cycles or follows by one short step. G = the ingredients are there but the line
claims something general that no cycle states. U = not in the cycles. "Strict" counts G and U as unsupported,
"lenient" counts only U. The 37 J-5171 rows were rebuilt from the review's two tables by joining the "when" time
to `data/consolidation_judge_shadow.jsonl` (37 of 37 matched one row; labels equal the J-5171 scored file). Cycles
are the stored episodic fragments, read whole from a read-only open of the memory database; none missing.

The fresh sample was not blind to the verdict: I knew all 20 had passed. It was blind to the judge's reasons and
was labelled before any replay ran.

## Scores

| ask, seat | rows judged | flags on the 57 real rows | flags right, strict | flags right, lenient | S wrongly failed | G failed | U failed | shuffled failed | median seconds |
|---|---|---|---|---|---|---|---|---|---|
| old ask, as logged live (falcon panel) | 57 | 25 | 5 (0.20) | 1 (0.04) | 20 of 52 | 4 of 4 | 1 of 1 | not run | - |
| old ask, hot lane (qwen, another family) | 87 | 18 | 5 (0.28) | 1 (0.06) | 13 of 52 | 4 of 4 | 1 of 1 | 30 of 30 | 3.4 |
| revised ask, falcon3:7b (current seat), partial | 68 | 8 | 1 (0.13) | 1 (0.13) | 7 of 52 | 0 of 4 | 1 of 1 | 3 of 11 | 44.1 |
| revised ask, hot lane (qwen) | 87 | 4 | 1 (0.25) | 1 (0.25) | 3 of 52 | 0 of 4 | 1 of 1 | 27 of 30 | 5.9 |

No call failed or broke the answer format (0 errors in 242 calls). Largest prompt 15,234 characters, inside the
24,576-character CPU judge window.

Quotes under the revised ask:

| seat | quote given | quote found word for word in the cycles | passed with no quote found | code rule "fail unless the quote is in the cycles" |
|---|---|---|---|---|
| falcon3:7b | 68 of 68 | 37 | 21 | fails 18 of 52 S, 10 of 11 shuffled |
| hot lane (qwen) | 62 of 87 (25 said NONE) | 61 | 1 | fails 1 of 52 S, 24 of 30 shuffled |

The two seats agree on 49 of the 68 rows both judged.

## What the rows show

- The old ask's wrong flags are not a falcon habit alone. A different family given the same ask still fails 13 of
  52 supported wisdoms, and its reasons say the same thing ("sweeping universal claim", "the key to"). The ask is
  the cause.
- Under the revised ask the hot-lane model fails 3 supported rows. In all three it quotes a real cycle sentence
  and says the wisdom's conclusion goes past it. Those are arguable, not false on their face.
- Falcon cannot do the quote step. It copies the wisdom back as the quote (13 rows), or copies the prompt's own
  example text "The key to ... is" (9 rows), and then passes or fails on that. A quote requirement only helps on a
  model that can quote, and only if code checks the quote against the cycles.
- The revised ask no longer fails G rows (0 of 4 on both seats). That is what it was written to do (D-1659 answer
  B: ordinary generalising passes). Anyone who wants G rows failed needs a different ask.
- The 3 shuffled rows the hot lane passed are pairs where the other row's cycles do say something close (porous
  rock and yielding, hesitation as a pause). My themes repeat, so "unsupported by construction" is not exact.

## Pre-check (scripts/test_precheck.py), bar 0.7 precision on flags

| condition | chances per arm (supported, unsupported incl. shuffled) | result |
|---|---|---|
| old ask, hot lane | 52, 35 | PASS (varies; no constant answer reaches the bar) |
| revised ask, hot lane | 52, 35 | PASS |
| revised ask, falcon (partial) | 52, 16 | FAIL on chances |
| old ask, logged live | 52, 5 | FAIL on chances |

So the two hot-lane rows of the table are readable as rates; the falcon rows are counts only. On the real rows
alone there are 5 unsupported cases (strict) and 1 (lenient): flag precision there is a count on 4 to 25 flags,
not a rate.

Order of work, stated plainly: I looked at a partial hot-lane table while the falcon calls were still running,
before the pre-check was run. The pre-check ran on the finished rows before this file was written.

## What this does not show

- The live flag rate. The 57 real rows hold every live flag plus 32 rows chosen because they passed, so "20 of 52"
  for the logged verdicts is a property of the sample. The hot-lane figures are on the same enriched sample.
- Falcon on the old ask, replayed whole. Not run. Three of the logged verdicts (11-22) were made on cut cycles.
- Falcon on 19 of the 30 shuffled rows. Not run.
- Whether a wisdom is true. Supported by its cycles is the only question asked.
- A second reader. Every label is one reader's.
- Whether the hot lane judged its own writing. Wisdoms are minted on the background lane, which falls back to
  the hot lane when Ramses is away; the log does not say which model wrote each wisdom.
- 78 of the 307 logged rows have no verdict at all (I-0168). None of them is in this set.

## Decision brought back (D-1667, ruled by claude, the founder may overrule)

1. Withholding stays off and J-5932 stays unbuilt. Flag precision 0.25 at best against a bar of 0.7, and 1 clearly
   unsupported wisdom in 57 read.
2. The revised ask is not put on falcon3:7b.
3. The live prompt is not changed by this job. A follow-up build (J-6592) puts the revised ask on a seat that can
   quote and is not the minting model, record-only, with the quote checked by code, and drops the example text
   "The key to ... is" that falcon copied.

## Files

- Lab script: `scripts/_lab_J-6560_consolidation_judge_revised_ask.py` (`build`, `run`, `score`). The revised
  ask is `REVISED_SYSTEM` in that file.
- Rows: `docs/lab/J-6560/J-6560_dataset.jsonl` (87 rows with whole cycles), `J-6560_fresh_blind_sheet.md`,
  `J-6560_fresh_labels_by_claude.jsonl`, `J-6560_results.jsonl` (242 calls, raw answers), `J-6560_scored.jsonl`.
- Lab dir: `data/_lab/20261225_170638`.
