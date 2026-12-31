# Does Du still loop? Windowed measurement, 12-09 (J-5870)

Pre-registration: `docs/lab/J-5870_loop_prereg.md` (committed before any number was computed). One run, no tuning.
Data: backup copy of `data/memory/nascence.db`, stored embeddings only, Du stopped, no model call, no lease.

## In plain English

By the pre-registered mark he does not still loop: the latest window of 2,000 thoughts (12-01 to 12-09) has a top-10
concentration of 24.8 percent, about 20 points below the 45.4 baseline (the mark needed it within 5 points or above).
Over the whole record the concentration sat near the baseline for months (mean 46.8 in the 27 clean windows of
08-09 to 11-01, range 31.8 to 59.0), eased to 41.1 in the pass-3-at-0.25 weeks, and fell to 22.3 and 24.8 in the two
newest windows; those two windows fall mostly before pass 3 stopped, so the fall is not shown to come from the
grounder being switched off. Did the grounder help? Not by the pre-registered mark: in the same weeks (11-07 to 12-02)
the deliberated arm was 6.4 points lower than the control on top-10 concentration (25.5 versus 31.9, bootstrap 95
percent interval 1.9 to 11.1, excludes 0) but only 0.8 points lower on near-repeat rate (0.06 versus 0.88 percent,
interval 0.44 to 1.21), nowhere near 5 points, because near-repeats are almost absent in both arms. Both arms were
low looping. The deliberated arm also holds fewer attractor words (36.0 versus 49.0 percent of thoughts), which is a
reported figure, not a pass mark, and the grounder's rewrite could change those words directly. Firmness: the
windowed numbers are counts and are firm; the comparison with 45.4 is soft because the baseline came from a
different sample size; the arm comparison is observational (the draw was random, the arm contents are not), and other
flow switches changed over the same weeks. Verdicts: "still loops" NOT met; "grounding reduced looping" NOT shown.

## Caveats stated up front
- Near-repeat rate (previous-500 neighbour above 0.90) is 20 to 48 percent in the earliest windows and about 0.2 to
  0.9 percent in all later ones, with a step down at the same time as the exact-duplicate share falls to 0 (window 2
  onward). Inferred, not checked: the repeat structure of the early thoughts was very different, or the embedding
  scale changed; either way compare across that step with care.
- Windows are by thought count, not time; late windows span a day or two and early ones several days.
- Restarts: 366 process boots exist in the log; the boots column counts those inside each window. Windows 1 and 2 are
  marked OUTAGE/GAP: window 1 has a 7.9-day gap in June, window 2 spans the 07-09 to 08-07 outage (31-day gap). Window 28 has a 9.5-day
  gap (10-19 to 10-30). Window 41 holds a 4.4-day gap. STRADDLE windows (2, 30, 41) are excluded from period means.
- Oldest 442 thoughts were dropped (windows align from the latest backwards).
- The deliberation_log covers 06-15 to 12-02 08:02; P4 (after pass 3 stopped) has no window at least 90 percent inside
  it yet, so only the straddling window 41 reaches into it.

## Period means (windows with at least 90 percent of thoughts in the period)
| period | windows | mean top-10 | min to max | near-repeat (all rows) | attractor share |
|---|---|---|---|---|---|
| P0 before pass 3 (to 06-15) | 2 (0 and 1) | 49.9 | 41.0 to 58.8 | 43.1 | 73.4 |
| P1 pass 3 at 0.5 (06-15 to 07-08) | 0 | | | | |
| P2 pass 3 at 0.75 (07-08 to 11-02) | 27 | 46.8 | 31.8 to 59.0 | 0.2 | 38.3 |
| P3 pass 3 at 0.25 (11-02 to 12-02) | 10 | 41.1 | 22.3 to 50.8 | 0.6 | 46.5 |
| P4 grounder only (after 12-02 08:02) | 0 clean | | | | |

Window 41 (straddles P3 and P4): top-10 24.8, near-repeat 0.5, attractor 40.2.

## Arm comparison (11-07 21:17 to 12-02 08:02)
Arm sizes: deliberated 1815 rows, control 12031 rows; both compared at n = 1815 (control
down-sampled, seed 0). Bootstrap 200 resamples, difference is control minus deliberated.

| metric | deliberated | control | difference (point) | bootstrap 95 percent interval | pass mark |
|---|---|---|---|---|---|
| top-10 concentration (percent) | 25.5 | 31.9 | 6.4 | 1.9 to 11.1 | at least 5, interval excludes 0: met |
| near-repeat rate, all rows (percent) | 0.06 | 0.88 | 0.83 | 0.44 to 1.21 | at least 5: NOT met |
| attractor-word share (percent), reported | 36.0 | 49.0 | 13.0 | 10.0 to 16.8 | none |

Result: only one of the two required metrics passes, so "grounding reduced looping" is NOT shown. Exact-duplicate share
in both arms: 0. Confounds: eligibility and question-skip rules differ between arms; guard-reverted raws are in
neither arm; the grounder rewrites text, so word-level metrics move by construction.

## Per-window table (2,000 thoughts each; concentration in percent)
| win | dates | period | boots | top-10 | dup share | near-repeat all | near-repeat non-identical | attractor share |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-06-04 to 2026-06-08 | P0 | 36 | 58.8 | 35.1 | 47.6 | 22.7 | 80.6 |
| 1 | 2026-06-08 to 2026-06-21 | P0 OUTAGE/GAP | 95 | 41.0 | 27.9 | 38.6 | 18.2 | 66.2 |
| 2 | 2026-06-21 to 2026-08-09 | STRADDLE OUTAGE/GAP | 69 | 39.2 | 0.0 | 0.4 | 0.4 | 34.0 |
| 3 | 2026-08-09 to 2026-08-12 | P2 | 6 | 33.6 | 0.0 | 0.3 | 0.3 | 42.6 |
| 4 | 2026-08-12 to 2026-08-14 | P2 | 2 | 41.2 | 0.0 | 0.2 | 0.2 | 34.4 |
| 5 | 2026-08-14 to 2026-08-16 | P2 | 6 | 46.6 | 0.0 | 0.2 | 0.2 | 38.2 |
| 6 | 2026-08-16 to 2026-08-21 | P2 | 11 | 31.8 | 0.0 | 0.2 | 0.2 | 40.9 |
| 7 | 2026-08-21 to 2026-08-26 | P2 | 17 | 49.8 | 0.0 | 0.2 | 0.2 | 33.8 |
| 8 | 2026-08-26 to 2026-08-31 | P2 | 9 | 38.3 | 0.0 | 0.2 | 0.2 | 39.5 |
| 9 | 2026-08-31 to 2026-09-03 | P2 | 4 | 37.5 | 0.0 | 0.1 | 0.1 | 32.4 |
| 10 | 2026-09-03 to 2026-09-05 | P2 | 7 | 50.8 | 0.0 | 0.2 | 0.2 | 39.0 |
| 11 | 2026-09-05 to 2026-09-06 | P2 | 4 | 45.8 | 0.0 | 0.2 | 0.2 | 35.9 |
| 12 | 2026-09-06 to 2026-09-09 | P2 | 1 | 55.2 | 0.0 | 0.1 | 0.1 | 35.4 |
| 13 | 2026-09-09 to 2026-09-11 | P2 | 3 | 49.6 | 0.0 | 0.3 | 0.3 | 32.0 |
| 14 | 2026-09-11 to 2026-09-12 | P2 | 1 | 59.0 | 0.0 | 0.0 | 0.0 | 31.8 |
| 15 | 2026-09-12 to 2026-09-18 | P2 | 1 | 55.2 | 0.0 | 0.3 | 0.3 | 34.4 |
| 16 | 2026-09-18 to 2026-09-23 | P2 | 4 | 46.0 | 0.0 | 0.1 | 0.1 | 42.4 |
| 17 | 2026-09-23 to 2026-09-25 | P2 | 0 | 43.7 | 0.0 | 0.1 | 0.1 | 34.7 |
| 18 | 2026-09-25 to 2026-09-27 | P2 | 1 | 54.1 | 0.0 | 0.0 | 0.0 | 35.5 |
| 19 | 2026-09-27 to 2026-09-30 | P2 | 3 | 47.6 | 0.0 | 0.2 | 0.2 | 38.6 |
| 20 | 2026-09-30 to 2026-10-08 | P2 | 7 | 33.4 | 0.0 | 0.2 | 0.2 | 51.2 |
| 21 | 2026-10-08 to 2026-10-10 | P2 | 1 | 51.0 | 0.0 | 0.0 | 0.0 | 51.7 |
| 22 | 2026-10-10 to 2026-10-11 | P2 | 0 | 50.7 | 0.0 | 0.2 | 0.2 | 34.9 |
| 23 | 2026-10-11 to 2026-10-12 | P2 | 0 | 56.0 | 0.0 | 0.2 | 0.2 | 36.4 |
| 24 | 2026-10-12 to 2026-10-14 | P2 | 0 | 51.1 | 0.0 | 0.2 | 0.2 | 35.4 |
| 25 | 2026-10-14 to 2026-10-15 | P2 | 0 | 51.0 | 0.0 | 0.0 | 0.0 | 36.0 |
| 26 | 2026-10-15 to 2026-10-17 | P2 | 1 | 44.1 | 0.0 | 0.4 | 0.4 | 39.0 |
| 27 | 2026-10-17 to 2026-10-19 | P2 | 4 | 49.0 | 0.0 | 0.2 | 0.2 | 31.7 |
| 28 | 2026-10-19 to 2026-10-30 | P2 OUTAGE/GAP | 2 | 43.3 | 0.0 | 0.2 | 0.2 | 45.2 |
| 29 | 2026-10-30 to 2026-11-01 | P2 | 2 | 48.8 | 0.0 | 0.5 | 0.5 | 50.4 |
| 30 | 2026-11-01 to 2026-11-03 | STRADDLE | 1 | 44.8 | 0.0 | 0.4 | 0.4 | 44.1 |
| 31 | 2026-11-03 to 2026-11-04 | P3 | 0 | 46.9 | 0.0 | 0.1 | 0.1 | 40.9 |
| 32 | 2026-11-04 to 2026-11-08 | P3 | 1 | 48.6 | 0.0 | 0.6 | 0.6 | 40.3 |
| 33 | 2026-11-08 to 2026-11-09 | P3 | 1 | 47.1 | 0.0 | 0.8 | 0.8 | 44.0 |
| 34 | 2026-11-09 to 2026-11-10 | P3 | 0 | 39.7 | 0.0 | 0.7 | 0.7 | 46.3 |
| 35 | 2026-11-10 to 2026-11-14 | P3 | 2 | 33.5 | 0.0 | 0.9 | 0.9 | 45.6 |
| 36 | 2026-11-14 to 2026-11-16 | P3 | 5 | 39.7 | 0.0 | 0.8 | 0.8 | 49.6 |
| 37 | 2026-11-16 to 2026-11-20 | P3 | 4 | 45.2 | 0.0 | 0.8 | 0.8 | 47.6 |
| 38 | 2026-11-20 to 2026-11-22 | P3 | 3 | 50.8 | 0.0 | 0.7 | 0.7 | 57.6 |
| 39 | 2026-11-22 to 2026-11-26 | P3 | 14 | 37.2 | 0.0 | 0.4 | 0.4 | 54.4 |
| 40 | 2026-11-26 to 2026-12-01 | P3 | 7 | 22.3 | 0.0 | 0.4 | 0.4 | 38.2 |
| 41 | 2026-12-01 to 2026-12-09 | STRADDLE | 5 | 24.8 | 0.0 | 0.5 | 0.5 | 40.2 |
