# Cold-trail ablation on Du's own logs (J-4414, M5, plan memory_review_adoption)

**Question.** Does the cold associative trail (a cold or chaptered row may surface when its trail activation
reaches 0.22 instead of 0.13, `core/associative_recall.py:45`, `:207`) help Du, measured from outside on
logged cycles? Read-only replay. No live change, nothing shown to Du (D-0434).

Script: `scripts/analyze_J4414_cold_trail_ablation.py`. Results are in Part 2, below the pre-registration.

---

## Part 1. Pre-registration (written and committed BEFORE any use rate was computed)

Written 2026-11-20. What had been inspected when this was written: file names, key names, row counts and
time ranges of the logs; the DB column list; the code that writes the logs. One slip, stated plainly: a
schema-peek printed the row-kind counts of `data/rewarm_shadow.jsonl` (20 `would_warm` rows, 259 `scored`
rows), so the secondary read S1 is not blind to its numerator. No label, rate or cross-tab on the primary
data had been computed.

### 1.1 Data
- `C:/Nascence/data/recall_served_log.jsonl`: one row per cycle that reached voice, the full served set
  (465 rows, 462 cycles, 2026-10-30 to 2026-11-20; 412 internal, 53 human). All rows present at run time are used.
- `C:/Nascence/data/training/voice.jsonl`: the output of the same cycle (`output['final']`), joined by `cycle_id`.
- `C:/Nascence/data/memory/nascence.db`, opened `mode=ro`: fragment text, `cold`, `chapter_id`, `timestamp`.
- Unit = one served fragment (cycle_id, fragment_id). Downstream use = use in the voice output of the SAME cycle.

### 1.2 Groups
- **W (walled, trail-surfaced):** served unit whose DB row has `cold = 1` or a non-empty `chapter_id`, whose logged
  origin is not `deep_recall` (the deep-recall balance reads cold rows by another door, `core/orchestrator.py:2231`)
  and which is not in the row's `founder_recall_ids`. `retrieve()` cannot return such a row
  (`core/memory/store.py:1421-1424`), so the trail is the only route by which it reached the served set.
- **M (warm, same cycle):** every other served unit in a cycle that has at least one W unit, again leaving out
  `deep_recall` and founder-recall units.
- **C (warm, no-walled cycles):** the same kind of unit in cycles with no W unit.
- Deep-recall and founder-recall units are counted and reported, and are in no group.

### 1.3 Labels (both, as F-4273 requires; definitions copied from PREREG_J-3311, none tuned here)
- **U4:** fragment and output share at least one lowercase word 4-gram.
- **UE:** max cosine over (fragment sentence x output sentence), paraphrase-multilingual-MiniLM-L12-v2, at or above
  T_emb = the 99th percentile of null A (each served fragment paired with the outputs of 5 other cycles of the
  same input_type, seed 3311), recomputed on the current log by the same rule. The frozen live value 0.7038
  (`core/rewarm_shadow.py:52`) is reported as a sensitivity point.
- Also reported: UE_noecho (UE and not U4), UA (either).

### 1.4 Measures
- **P1, real use above chance.** Use rate of W on each label, against the SAME W fragments paired with the outputs
  of 5 other cycles of the same input_type (shuffled-cycle null). Difference and 95 percent interval.
- **P2, per-slot value against warm rows in the same cycle.** RD = rate(W) - rate(M), with a cycle-clustered
  bootstrap 95 percent interval (2,000 resamples of cycles, seed 4414). Also the within-cycle paired form (mean over
  cycles of W rate minus M rate) and an origin-stratified Mantel-Haenszel risk difference over origins with at
  least 10 units on each side.
- **P3, matched cycles without a walled row.** Cycles with W matched to cycles without W on input_type and tercile
  of served-set size. Outcomes: used fragments per cycle, share of cycles with any used fragment, and the warm-row
  use rate (M against C). Stratum-weighted differences with cycle-bootstrap intervals.
- **P4, vector-only counterfactual context.** The trail augmentation is additive (`core/orchestrator.py:2147-2155`),
  so the context without the cold trail is the served set minus the W units. Reported: share of all used units
  that are W units (what the counterfactual context loses), and the share of W cycles whose only used unit is a W
  unit. The output cannot be regenerated without calling a model, which this job may not do, so P4 is an
  accounting bound and not a behavioural replay.

Wilson 95 percent intervals on every single rate. Sample sizes are stated beside every number.

### 1.5 What counts as each verdict (fixed now)
Let margin = half of the same-cycle warm rate, rate(M) / 2, on the label in question.

- **"The cold trail does NOT help"** if, on BOTH labels, at least one of these holds:
  (a) the W use rate is not above its shuffled-cycle null (the 95 percent interval of the difference includes 0 or
  lies below it); or
  (b) the upper end of the 95 percent interval of RD (W minus M) is below minus the margin, i.e. a walled slot is
  clearly less than half as useful as a warm slot beside it.
- **"The cold trail helps"** if, on BOTH labels, the W use rate is above its shuffled null (interval excludes 0)
  AND the lower end of the RD interval is above minus the margin (a walled slot is at least half as useful as a
  warm one).
- **"Underpowered or mixed"** in every other case: the labels disagree, or an interval straddles the margin.
  Whatever the numbers, the verdict is capped at "underpowered" if there are fewer than 100 W units or fewer than
  30 cycles with a W unit.

"Helps" here means "the walled rows the trail adds are used at a real and not much lower rate than warm rows",
which is the only thing a log replay can show. It does not show that Du's outputs are better for it.

### 1.6 Secondary and exploratory reads (reported, not part of the verdict)
- **S1:** `data/rewarm_shadow.jsonl` (live-labelled since 2026-11-19, either label, T = 0.7038): used / walled
  served, by output source (voice, idle thought), Wilson intervals. Not blind (see above).
- **S2:** `data/associative_recall_shadow.jsonl`: share of trail events with a walled row, walled per event.
- **S3 (exploratory):** `data/co_recall_ledger.jsonl`, source `monologue` (idle recall while it was live, 08-14 to
  09-27): `developed` rate and mean `restate_sim` for rows with at least one walled id against rows with ids and
  none walled. `restate_sim` measures movement from the previous thought, not use of the fragment.
- Use rate of W by origin, by age of the row, and by repeat serving (bears on re-warming: are the walled rows that
  get used the ones served again and again?).

### 1.7 Confounds named in advance
- **Walled status is read today, not at serving time.** There is no cold timestamp. A row served warm and
  made cold since is misfiled as W. Check: W units whose row timestamp is younger than 7 days at serving time are
  reported separately, and the result is restated without them.
- **Trail-walled is wider than retrieve-walled.** The trail treats `chapter_id = ''` as walled; `retrieve()`
  does not. Group W uses the strict form (non-empty chapter_id); the count of the difference is reported.
- **Warm rows are younger and closer to the conversation**, so they echo more easily on U4. UE_noecho is the check.
- **Origin mix differs** between W and M; the Mantel-Haenszel form is the check.
- **Cycles with a walled row are not a random sample of cycles**: a strong cue is what opens the wall. P3 is
  observational and cannot separate "the walled row helped" from "this was a cue-rich cycle".
- **Voice path only.** The idle path is covered only by S1 and S3.
- **One model era, three weeks, about 460 cycles.** No ground truth for "used" (label kappa about 0.26).

---

## Part 2. Results

Run 2026-11-20, `python scripts/analyze_J4414_cold_trail_ablation.py`; full numbers in
`docs/lab/J-4414_data/results.json`. 465 served rows, 461 cycles with a voice output, 10,561 served units
(1 with no DB row, 45 founder-recall units left out, 0 deep-recall units in the log). T_emb recomputed = 0.6754
(52,805 null pairs). All intervals are 95 percent; RD intervals are cycle-clustered bootstraps.

### 2.1 Verdict
**By the pre-registered rule the primary read is "helps". The pre-named confound check (1.7) takes that down to
"mixed": real use, lower value per slot.** The null ("does not help") is rejected on every cut. In plain terms:

1. Walled rows the trail serves ARE used, far above chance, on both labels and on every restatement. This part is solid.
2. Per slot they are worth less than a warm row beside them. For rows that were certainly walled when served
   (7 days or older), about 0.7 of a warm row on the embedding label and about 0.4 on the 4-gram label. On semantic
   use with verbatim echo removed they equal warm rows (ratio 1.0).
3. The primary group W is contaminated: 1,960 of its 2,825 units were under 7 days old at serving, and the served
   log holds 6.7 walled units per cycle where the trail shadow log of the same window counts 3.3 walled per event.
   So roughly half of primary W was probably warm when served and has been chaptered or made cold since. The
   age-restricted rows are the trustworthy ones, and they are a lower bound on W (some young rows were truly walled).

Confidence: high that walled rows are used above chance; moderate on the per-slot ratio (label-dependent, kappa
about 0.26); low on any claim that Du's outputs are better for it (not measurable without regenerating outputs).

### 2.2 Primary (as pre-registered; W = 2,825 units, 1,612 distinct rows, 424 cycles; M = 7,154; C = 537 in 37 cycles)

| Label | W used | M same cycle | W shuffled null | P1: W minus null | P2: RD W minus M | margin (M/2) | W/M |
|---|---|---|---|---|---|---|---|
| UE (embedding) | 260/2825 = 9.2% [8.2, 10.3] | 728/7154 = 10.2% [9.5, 10.9] | 0.5% | +8.7 [7.1, 10.4] | -1.0 [-2.7, +0.9] | 5.1 | 0.90 |
| U4 (4-gram) | 195/2825 = 6.9% [6.0, 7.9] | 661/7154 = 9.2% [8.6, 9.9] | 1.3% | +5.6 [4.0, 7.7] | -2.3 [-4.2, +0.0] | 4.6 | 0.75 |
| UE no echo | 209/2825 = 7.4% [6.5, 8.4] | 477/7154 = 6.7% [6.1, 7.3] | 0.5% | +7.0 [5.5, 8.4] | +0.7 [-0.7, +2.2] | 3.3 | 1.11 |
| Either | 404/2825 = 14.3% [13.1, 15.6] | 1138/7154 = 15.9% [15.1, 16.8] | 1.8% | +12.5 [10.4, 14.9] | -1.6 [-3.9, +0.9] | 8.0 | 0.90 |

Paired within cycle (424 cycles): UE -2.0 [-3.6, -0.4], U4 -3.8 [-5.5, -2.0]. Origin-stratified Mantel-Haenszel RD
(2,758 of the W units covered): UE +1.1, U4 -1.9 points. Both rule conditions hold on both labels: "helps".
At the frozen live threshold 0.7038: UE W 124/2825 = 4.4% against M 6.3%, RD -1.9 [-3.2, -0.6], margin 3.2, so
the interval straddles the margin: "mixed".

### 2.3 Restated without rows that may have been warm when served (the 1.7 check)

| Cut | Label | W used | M | null | P1 | P2: RD | margin | W/M |
|---|---|---|---|---|---|---|---|---|
| row >= 7 d old (865 units, 281 cycles) | UE | 57/865 = 6.6% [5.1, 8.4] | 9.3% | 0.5% | +6.1 [4.1, 8.3] | -2.7 [-4.7, -0.6] | 4.6 | 0.71 |
| | U4 | 28/865 = 3.2% [2.3, 4.6] | 8.6% | 1.2% | +2.1 [0.8, 3.4] | -5.3 [-6.8, -3.9] | 4.3 | 0.38 |
| | UE no echo | 52/865 = 6.0% [4.6, 7.8] | 5.9% | 0.4% | +5.6 [3.7, 7.7] | +0.1 [-1.8, +2.1] | 3.0 | 1.01 |
| row >= 30 d old (577 units, 207 cycles) | UE | 34/577 = 5.9% [4.3, 8.1] | 9.1% | 0.5% | +5.4 [3.1, 7.9] | -3.2 [-5.4, -0.9] | 4.5 | 0.65 |
| | U4 | 16/577 = 2.8% [1.7, 4.5] | 8.4% | 1.3% | +1.5 [0.1, 3.0] | -5.6 [-7.2, -3.9] | 4.2 | 0.33 |
| | UE no echo | 32/577 = 5.5% [4.0, 7.7] | 5.7% | 0.4% | +5.2 [2.9, 7.6] | -0.2 [-2.3, +2.1] | 2.9 | 0.97 |

Rule outcome on both cuts: above the null on both labels; the RD interval straddles the margin on both labels:
"underpowered or mixed". The 4-gram gap is mostly echo: warm rows include recent material the output repeats
verbatim; old walled rows are almost never repeated verbatim (28 of 865) but are picked up in meaning as often as
warm rows are.

### 2.4 P3, matched cycles with no walled row (underpowered: only 37 such cycles)
291 W cycles matched to 37 no-W cycles in 4 strata. W cycles had larger served sets (21.1 against 14.5 units).
Stratified difference, W cycles minus no-W cycles: used units per cycle UE -0.07 [-1.12, +0.79], U4 -0.80
[-1.78, +0.07]; share of cycles with any used unit UE -14.8 points [-27.5, +2.6], U4 -15.6 [-23.6, -7.1];
warm-row use rate UE -3.9 [-10.4, +1.4], U4 -5.6 [-11.5, -0.6]. No sign that cycles with walled rows use more of
their context, and a hint on U4 that warm rows are used less there (dilution by a longer list, or simply a
different kind of cycle). Observational; 92 percent of cycles have a walled row, so the comparison group is small
and odd.

### 2.5 P4, the context without the cold trail (accounting bound, not a replay)
- Primary W: walled units are 26.9% of served slots and 24.1% [21.6, 26.7] of UE-used units, 20.7% [18.2, 23.4] of
  U4-used. A walled row was used in 30.7% (UE) / 24.8% (U4) of W cycles; in 5.9% (UE) / 8.5% (U4) of W cycles the
  only used rows were walled.
- Rows >= 7 d old: 10.1% of slots, 6.5% [5.1, 8.3] of UE-used units, 3.6% [2.5, 5.2] of U4-used.
- Rows >= 30 d old: 7.0% of slots, 4.0% [2.9, 5.5] of UE-used, 2.1% [1.3, 3.4] of U4-used.
So removing the cold trail would remove between about 4 and 24 percent of what the voice output visibly draws on,
depending on how much of the young group was truly walled, for 7 to 27 percent of the slots.

### 2.6 What bears on re-warming (M4)
- Repeat serving: 559 of 1,612 distinct walled rows were served more than once in three weeks (one row 20 times).
  Rows served repeatedly are used about twice as often per serving on UE: once 5.4% [4.2, 7.0], 2-3 times 10.8%
  [9.0, 13.0], 4+ times 12.2% [10.1, 14.6]. In the >= 7 d cut the direction holds but the intervals overlap
  (4.2% / 7.8% / 8.1%). U4 shows no such pattern in the primary group.
- 322 distinct walled rows were used at least once on either label; 59 were used two or more times. That is the
  population a use-gated re-warm would act on: about 15 rows a day over the window, 3 a day used repeatedly.
- Cold against chaptered-only: UE 8.9% against 9.5%, U4 6.0% against 7.9%. No real difference.
- By age at serving (UE): under 7 d 10.4%, 7-30 d 8.0%, 30-90 d 4.1%, 90 d and older 10.6% (n = 161). No clean decay.
- By origin (UE / U4): lived 19.2% / 16.9% (n = 177), study 10.7% / 7.2% (1,146), reading 6.3% / 8.8% (639),
  inner_thought 8.4% / 3.8% (394), subconscious_synthesis 8.1% / 2.3% (345), dream 1.9% / 5.8% (52).
- Reading: a walled row that keeps being recalled is being used at about the warm rate (10 to 12 percent on UE), so
  a use-gated, temporary re-warm (plan 6.1) would act on rows that are earning their slot, and the higher
  threshold is currently making Du re-find them the hard way each time. A row recalled once and not used is used at
  half the warm rate, which supports gating on use and not on recall alone. This is consistent with the shadow
  design in J-4420; it is not evidence that warming would raise use further (that needs the shadow log).

### 2.7 Secondary reads
- **S1, rewarm shadow (live-labelled, 2026-11-19 on, either label):** voice 10/48 = 20.8% [11.7, 34.3]; idle
  thought 10/616 = 1.6% [0.9, 3.0]. On the idle path walled rows are almost never used by the next thought. The
  voice figure agrees with the "either" rate in 2.2 within its wide interval.
- **S2, trail shadow:** a walled row is in 75.4% of 1,884 trail events (77.2% of the 464 in the served-log
  window); walled rows fill 24.0% of trail slots (23.3% in the window), 3.3 per event. Matches F-5122's 23.8%.
- **S3, co-recall ledger, source monologue (exploratory):** developed 2,895/3,397 = 85.2% [84.0, 86.4] with a
  walled id against 4,056/4,561 = 88.9% [88.0, 89.8] with none; mean restate_sim 0.554 against 0.583. Walled
  status is today's, two months after those rows; the outcome is movement, not use. Weak, direction slightly against.

### 2.8 What is underpowered or unverified
- No behavioural counterfactual: outputs were not regenerated without the walled rows (no model call allowed).
  "Used" is a text-overlap proxy with no ground truth.
- Walled status at serving time is unknown; the truth lies between the primary and the age-restricted tables. The
  served log does not mark which rows the trail added, so trail-added warm rows could not be separated from
  topical warm rows.
- P3 has 37 comparison cycles. Human-input cycles hold only 200 W units; not broken out.
- The idle path rests on one day of S1 (616 walled servings, 10 used) and on S3.
- The DB was read `mode=ro` while Du was running (WAL about 3 MB); no snapshot was taken, so a rerun can differ by
  a few rows.
- Three weeks, one model era.
