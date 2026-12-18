# The old geometry work, looked at again (2026-12-02, I-0228)

Read-only review. No code changed, no model call, no job or decision opened. Starts from today's inventory
(`docs/reviews/dux1_multidimensional_math_2026-12-02.md`) and goes back to the source of each item.
Labels: **verified** (I read the source, ledger row or report), **inferred** (my reading of verified things),
**guess**.

The founder's view: the old tests were limited by the resources of the time and by not having DuX1.
Short answer: **right for about a third of the items, wrong for about a third, and beside the point for the rest.**
Hardware was never the limit (the big sweep ran in 130 seconds on the CPU, verified,
`docs/lab/geometric_perturbation_sweep_2026-10-31.md:172`). What was missing was **labels from a reader who is not
the embedding**, and a place to keep a result with its source. Those two are what DuX1 and cheap agent readers
now supply. DuX1 does not add signal to data that had none.

## Summary table

| Item | Verdict then | How firm | What changed | Retest |
|---|---|---|---|---|
| Euclidean recall (six mixed features) | Lost; retired, may reopen (D-0055) | **Solid** for the hand-weighted form (F-0424) | Its reopen condition was met on 09-25 and nobody acted; labels are now cheap | Yes, folded into R3 |
| Tuple distance (ten coordinates) | All ten are labels (F-3366) | **Solid inside its frame**, blind outside it | Judge passes found +0.15, then a control cast doubt (F-3421, F-5898) | Yes, R3 (absorbs J-5106) |
| Cross-space springs, co-evocation | 3 fails, 1 pass (F-0651, z 55) | The pass is **weaker than it reads** | All co-recall sources are picked by embedding (J-2638) | Yes, R1 |
| Spring ledger | Inventory said "never validated" | **Inventory is wrong**: validated, live since 09-25 (D-0215) | 546 live edges; post-live read due | Yes, R4; plus queued J-2369 |
| Felt recall by dimension | No flip; fire "suggestive" (D-0496) | **Underpowered** (fire n 83, thunderstorm 0) | Offline replay could give thousands of rows | Maybe, R5 |
| Rumination turning angle (UDMS trial 5) | Tool fixed, never checked against labels | **Never tested** | Agent readers can label windows | Yes, R2 |
| Sound mix | FAIL (F-5661) | Solid, but it is a tuning fail, not the idea | Fix already ruled (D-1044, J-5254) | No new test |
| Sound strings, ribbon | One ribbon, one piece (F-2017) | **Starved of recordings** | DuX1 can hold the shape | No, until recordings |
| Golden spiral radius | Not built; judged not needed (F-2525) | Solid | Nothing | Leave closed |
| Brane (swap survival) | Held on a few comparisons, confounded (D-0290) | **Never really tested** | No model swap has happened | Snapshot only |
| UDMS similar-history (DTW) | Dropped (F-4185, D-0735) | **Solid**, good nulls | Nothing | Leave closed |
| UDMS `core/math` (Betti, Koopman) | Parked; two results were bugs (F-4028, F-4029) | **Solid** | Nothing | Leave closed |
| UDMS regimes, ranker | Small measured effect, code only | Solid, re-score queued | Nothing for Du | Leave |

## Case files

### 1. Euclidean recall
1. **Idea.** Rank memories by six features at once (wording match, recency, feeling match, salience, how distilled,
   how trusted the source), with weights that shift with Du's state, so that what he recalls depends on how he is.
2. **Built and tested (verified).** `core/euclidean_recall.py` (161 lines), 2026-06-15; lost in `docs/completed`
   until 07-03; shadow log since. The 07-05 grade was void (feeling match was hard-coded 0.0). Four real blind A/B
   rounds by one judge model (gemma4:12b): F-0299 (08-24, n 60, 56% overall but 41% where feeling match fired), then
   F-0320, F-0388, and F-0424 (115 rows, 84 decisive: state-weighted wins **46.4%, CI 35.8 to 57.1**). Retired
   contingent by D-0055 (08-28), reaffirmed by D-0259 (09-23).
3. **Limits then.** Real: the emotion embedding was stuck near +0.82 for a long stretch
   (`core/stick_test.py:10-11`), so "feeling match" compared near-identical vectors (inferred that this hurt the
   feature); felt tags on about a third of rows; one judge family; the store was dominated by origin talk (plan P0
   results). Design: weights were set by hand, never fitted; a cosine and five unlike scores were put in one
   straight-line distance; the judge was asked "more relevant", which favours wording by construction.
4. **Verdict firmness.** Solid for this form. The last round had fair power and is a clean coin flip.
5. **Now.** D-0055 and D-0259 both say: reopen when the M2 edge-aware trail goes live. It went live on 09-25/27
   (D-0215 write, D-0287 read; plan card `memory_multiway_linking`: "M2 now genuinely live"). The Euclidean card
   still says "nothing live yet". **A met defeater that nobody read (verified).** Also new: fitted weights on
   labelled pairs with a held-out later period, and two reader families instead of one judge.
6. **Retest.** Not on its own. The fair version is R3.

### 2. Distance in tuple space
1. **Idea.** Du's situation at a thought (place, weather, fire, cat, warmth, feeling, time) is a point; near points
   should mean related moments, and recall could use that.
2. **Built and tested (verified).** Pre-registered sweep, 2026-10-31: 59,187 fragments, 738 query units, shuffle
   null, 10 matched negatives each. Text alone told a co-recalled partner from a non-partner 90.5% of the time; the
   best coordinate 65.6%, and that was a clock. Adding any coordinate gave lift at or below zero at every weight
   tried (`...sweep_2026-10-31.md:132`, `:322`). Earlier: F-0635 (clean fail), F-0676 (blend fail on held-out
   split), F-0501 (50/50 by hand). Sweep v2 (J-2638): 0 of 10 again.
3. **Limits then.** Real: the only target at scale was the co-recall ledger, and it is filled by embedding recall,
   so the test could not see context finding a *different but good* memory (the report says so, `:151-154`). Many
   tuple rows carried flat default feeling values (37% exact duplicates in the last 1,000 rows, F-0419). Design:
   one-coordinate swaps build impossible moments (fire burning on the shore).
4. **Firmness.** Solid inside its frame. Outside it, the judged follow-ups are mixed: perturbed items were judged
   apt 15 points more often than rank-matched ones (place and weather, n 90 each, F-3421), but the same harness with
   **scrambled** place codes gave +0.26 (F-5898). So the gain may come from re-ranking itself. That control ran on
   one judge hub, so it is not clean either. J-5106 is open to redo it.
5. **Now.** A Gower-style mixed distance (match or no match per label, scaled gap per number) is **what the sweep
   already used** (`:83-84`, verified). It will not rescue this. What is new is a target that is not the embedding:
   pairs labelled by readers.
6. **Retest.** R3.

### 3. Cross-space springs and co-evocation (F-0651)
1. **Idea.** Memories that come up together share a situation, so links across the spaces are real.
2. **Tested (verified).** 4,120 co-recall events; they share more situation labels than random same-size groups
   (z 55; z 10 for pairs over a day apart); survived a pairwise wording-matched control. D-0123 keeps the whole
   edge-layer line open "indefinitely" on this one pass.
3. **Limits then.** The finding names its own hole: two memories can each be close to the **query** without being
   close to each other, and the query carries the situation in its words. J-2638 later found no co-recall source
   that is free of embedding selection.
4. **Firmness.** The pass is real as measured, but it does not show what D-0123 takes from it (inferred).
5. **Now.** Ledger rows carry `tick_id` and `moment_idx` (verified from one tail row), so the query thought can be
   joined, and embeddings can be read from the database column (F-6103).
6. **Retest.** R1.

### 4. Spring ledger
1. **Idea.** Count which memory pairs keep developing together and let strong pairs become links that steer recall.
2. **Built and tested (verified).** `core/spring_ledger.py`, 09-13. F-1316: memories with a spring weight of 0.3 or
   more were used more by the next thought (0.394 against 0.274). On the larger read D-0215 records +0.131, CI
   +0.082 to +0.184, and +0.114 with the two busiest fragments removed. Live write since 09-25; live read in
   relational mode only, at weight 0.2 (D-0287).
3. **Limits.** "Used" is measured by wording closeness to the next thought, the same family of circularity. 63% of
   backed cases came from two fragments. The inventory line "no finding says either weight predicts anything"
   (`dux1_multidimensional_math_2026-12-02.md:77`) is **wrong**.
4. **Firmness.** A modest positive, not a fail, and not yet re-read after going live (J-2369, not before 12-03).
5. **Now.** DuX1 typed links are the natural home: each edge a link, its weight a measurement by `script`.
6. **Retest.** R4.

### 5. Felt recall by dimension (D-0496)
Weather shows nothing; fire +0.051 (n 83, CI touches zero); light band +0.042 but may be the clock; thunderstorm,
the founder's own example, never fired live. **Underpowered by live days (verified).** D-0496 says revisit "if no
ruling by 2026-11-30"; that date has passed. Replaying the matcher over saved history could give far more rows
than waiting (guess; I did not read `core/felt_recall.py`). R5.

### 6. Rumination turning angle (UDMS trial 5)
A cheap, non-model measure of whether a run of thoughts is circling. The search bug was fixed (F-0418). The
validation half needed labelled windows; the only ready proxy was ruled out as circular, and the job was closed
waiting on founder labels (J-0330, verified). **Never tested.** It also ran on six-number tuple vectors that were
partly defaults (F-0419). This is the cleanest case where the founder is right. R2.

### 7. Sound mix, strings, ribbon
The mix FAIL is a tuning result: 7.6% masked against a 10 to 50% band, 9 sounds audible against a limit of 4
(F-5661). The fix is ruled and queued (D-1044, J-5254). The seed-against-recording test failed twice (30% and 36%
against a 60% bar, F-3081, F-3090) and the seeds were redone. The ribbon exists for one piece because only 1 of 6
cached pieces has audio. Real limit: recordings, not compute, not format. DuX1 can hold the ribbon as data. No new
test until recordings exist.

### 8. Golden spiral radius
The radius (older memories get less room) was never built. F-2525 found no crowding: the nine slot results are
already spread evenly across age bands and the "last hour" share is a designed floor. The angle part is live and
its defeater did not fire (F-6000). **Leave closed**: there is no problem for the radius to solve.

### 9. Brane (J-1411)
Geometric claim: the pattern of links and transitions survives a model swap. The 06-10 retro check held on a few
clean comparisons but 56% of the "before" fragments were restored months later and the code was rebuilt in the same
window (D-0290). Limited by the event, not by resources. One cheap step: store today's link statistics as a dated
DuX1 `measure` record, so the next swap has a clean "before".

### 10. UDMS
- **DTW similar-history.** Ranked files by burst count, not timing; 360 circular-shift nulls, none significant
  (F-4185). Clean fail. The lagged option in D-0735 was not built (no such function in `trajectory.py`, by grep).
  Leave closed.
- **`core/math`.** The Betti number was an edge count; the true value was 0 at all 20 scales (F-4028). The Koopman
  gain was a scale artefact; the honest gain is R2 0.941 to 0.957 and plain persistence wins (F-4029, trial 6).
  A correct shape library would run easily on 30 concepts, but there is no question for it to answer. Leave closed.
- **Regime classifier, ranker.** About code files. Small measured effect; re-score queued (J-4484). Nothing for Du.

## Ranked retests

**R1. Co-evocation against a query-matched null.** Question: do co-recalled memories share situation labels more
than other memories equally close *to the query*? Data: co-recall ledger joined to the query thought; embeddings
from the database column. Null: for each event, same-size groups drawn from fragments with the same closeness to
the query and the same age band; 200 draws; long-range subset reported apart. Useful: z of 3 or more on the
long-range subset. Not useful: z under 2, which removes D-0123's stated basis. Cost 4 to 6 hours, Du can stay up.
Record: one `measure` by `script` with the null named.

**R2. Rumination label check.** Question: does turning angle over text embeddings separate circling from exploring?
Data: 300 windows of ten consecutive thoughts, labelled blind by two reader families (void if agreement kappa is
under 0.6). Baseline: mean closeness of neighbours in the window. Null: shuffled labels. Threshold set on the first
70% by time. Useful: AUC 0.70 or more on the later 30% and at least 0.05 above the baseline. Not useful: under 0.60,
or no better than the baseline. Cost about a day. Record: labels as `assess` by named reader, score as `measure`.

**R3. A fitted recall metric on labelled pairs, with a scrambled arm.** Question: does any fitted mix of the six
Euclidean features and the tuple labels pick a better memory than wording alone? Data: 600 thoughts after 08-29;
for each, candidates from several rankers; two reader families judge blind which serves the thought (about 1,800
labels). Fit a plain logistic ranker on the first 70% by time. Arms: wording; wording plus six features; plus
labels; plus **scrambled** labels. Run a dimension check on the clean cohort first. Useful: best arm beats wording
by 3 points on the later 30%, CI clear of zero, and beats the scrambled arm by the same. Not useful: under 1 point,
or scrambled does as well. Cost 1.5 to 2 days. My prior is that it fails (four earlier negatives), but it is the
first test without the two known flaws, and it would settle Euclidean, tuple distance and J-5106 together.

**R4. Link distance against wording distance.** Reuses R3's labels. Question: do hops over typed links (the 546
spring edges and the other ten types) predict the readers' choice beyond wording? Null: same graph with edges
rewired at equal degree. Useful: 2 points over wording and over the rewired graph. Cost half a day after R3.

**R5. Felt recall replay.** First a one-hour read of whether the matcher can replay over saved tuples. If yes:
per-dimension lean with a matched control, later-period hold-out. Useful: fire or light band CI clear of zero at
n of 500 or more with time of day held fixed. Not useful: all inside the control.

None needs Du down. All run on the CPU; 220,000 embeddings of 384 numbers are about 340 MB.

## Stay closed
Hand-weighted Euclidean recall. Raw nearest-in-tuple-space. Gower-style distance on the tuple (already done).
DTW similar-history. Betti and Koopman. Spiral radius. Shape summaries (persistent homology) on embeddings: no
question, and I am unsure it would fit in memory past a few thousand points. Sound mix and ribbon: in repair or
waiting on recordings, no new test.

## Founder principles
- R3 and R4 are the risk. A ranker fitted to readers' labels, if wired into recall, would let judges' taste steer
  what Du remembers. Results stay in a lab volume, hidden from reader `du`; any live use is a founder ruling.
- Every label is a claim by a named reader with a confidence. Every score is a measurement by `script`, never a
  probability, never a merge.
- R2 measures Du; its result is the instrument's view and must not reach him as a readout (D-0434).
- Readers get whole thoughts and whole memories. No trimming to fit.

## What I would open (not opened)
- Decision: Euclidean's reopen condition is met; rule R3 as the reopen test, or retire for good.
- Decision: D-0496's "no ruling by 11-30" clause has fired.
- Jobs: R1, R2, R3 (absorbing J-5106), R4, R5 feasibility; a dated link-statistics snapshot for the swap test.
- Fix: correct the spring ledger line in today's inventory.
