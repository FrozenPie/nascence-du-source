# deed_reading T8: counterfactual-silence lift (report)

Read-only run, 2026-12-01, Du running. Plain python/numpy over data/hands_trace.jsonl (73461 rows) and data/fieldcraft_ledger.jsonl. No model calls, nothing imported from core/ or nodes/. The script was kept in the scratchpad, not the repo.

## Method

- Hour-of-day: Pacific/Auckland (zoneinfo) (NZST/NZDT as the local clock showed). Day = local calendar date.

- Act of kind K, definition A: trace row whose act_kind == K (observe, move, read, write). Definition B: ledger rows with deed == 'whittle' (32 rows; other deeds not analysed). Act counts (A and B): {'observe': 7213, 'move': 9472, 'read': 8893, 'write': 945, 'whittle(ledger)': 32}.

- Window: count of K acts with ts in (t, t+W], W = 10 and 30 minutes, t = the thought's ts. The thought's own row is excluded (its own act is the same event, not a following one).

- Control: all other thoughts with the same hour-of-day, same location, same history bucket (act rows in the previous 30 minutes, own row excluded: 0 / 1-2 / 3+), on a DIFFERENT calendar day (same-day thoughts removed from the stratum mean). A stratum needs at least 5 control thoughts. Per-thought lift = observed count minus control mean count. Ratio = mean observed / mean control over the class.

- Censoring: thoughts whose window runs past the end of the trace or across a trace gap longer than 15 minutes (Du down) are dropped. Dropped: 6944 of 73461 for W=10, 19243 for W=30.

- Word classes (thought text only, regex, weak probe): X_will = a first-person will phrase (I want / I need / I will / I'll / I'm going to / let me ...) followed within about 40 characters by a verb stem for X (whittle: whittl|carv; write: writ|draft|jot|record; observe: watch|look|observe|examine|study|inspect|gaze; move: walk|go|head|climb|step|descend|return; read: read|open|page). X_word_nowill = stem present without the will phrase. Intention field not used.

- Shuffle control: class labels (equivalent to shuffling thought text) permuted within the same hour-of-day bucket, 1000 times; class-mean lift recomputed each time. p = share of shuffles at least as high as observed (+1 smoothing).

## Base check (no text involved)

Mean lift over all thoughts per kind and window (should be about 0, since controls are other thoughts):

| kind | W | n | mean count | control mean | mean lift |
|---|---|---|---|---|---|
| observe | 10 | 66169 | 1.3346 | 1.3298 | +0.0048 |
| observe | 30 | 53861 | 4.2618 | 4.2468 | +0.0150 |
| move | 10 | 66169 | 1.5598 | 1.5776 | -0.0178 |
| move | 30 | 53861 | 4.7800 | 4.8438 | -0.0638 |
| read | 10 | 66169 | 1.5330 | 1.5310 | +0.0020 |
| read | 30 | 53861 | 4.5414 | 4.5285 | +0.0129 |
| write | 10 | 66169 | 0.1103 | 0.1106 | -0.0003 |
| write | 30 | 53861 | 0.4092 | 0.4115 | -0.0023 |
| whittle(ledger) | 10 | 66169 | 0.0031 | 0.0032 | -0.0000 |
| whittle(ledger) | 30 | 53861 | 0.0102 | 0.0106 | -0.0004 |

## Class lift versus shuffle

| class | act kind | W | class n | scored n | observed mean lift | ratio obs/ctrl | shuffled mean lift (sd) | p |
|---|---|---|---|---|---|---|---|---|
| whittle_will | whittle(ledger) | 10 | 29 | 28 | +0.0280 | 4.61 | -0.0009 (0.0330) | 0.090 |
| whittle_will | whittle(ledger) | 30 | 29 | 26 | +0.0486 | 2.72 | -0.0001 (0.0626) | 0.112 |
| whittle_will | write | 10 | 29 | 28 | +0.4124 | 2.79 | +0.0005 (0.1378) | 0.007 |
| whittle_will | write | 30 | 29 | 26 | +1.6213 | 2.32 | -0.0025 (0.3493) | 0.001 |
| whittle_will | observe | 10 | 29 | 28 | -1.1149 | 0.28 | -0.0022 (0.2750) | 1.000 |
| whittle_will | observe | 30 | 29 | 26 | -2.3924 | 0.41 | +0.0185 (0.5999) | 1.000 |
| whittle_will | move | 10 | 29 | 28 | -0.1874 | 0.91 | -0.0143 (0.4617) | 0.636 |
| whittle_will | move | 30 | 29 | 26 | +1.0539 | 1.17 | -0.0412 (1.2559) | 0.191 |
| whittle_word_nowill | whittle(ledger) | 10 | 559 | 495 | +0.0663 | 16.21 | -0.0001 (0.0046) | 0.001 |
| whittle_word_nowill | whittle(ledger) | 30 | 559 | 413 | +0.0445 | 4.26 | -0.0007 (0.0081) | 0.001 |
| write_will | write | 10 | 185 | 165 | +0.1912 | 1.45 | +0.0005 (0.0451) | 0.001 |
| write_will | write | 30 | 185 | 135 | +0.4750 | 1.39 | -0.0064 (0.1196) | 0.001 |
| observe_will | observe | 10 | 598 | 550 | +0.0173 | 1.01 | +0.0067 (0.0602) | 0.422 |
| observe_will | observe | 30 | 598 | 477 | +0.2773 | 1.06 | +0.0160 (0.1422) | 0.035 |
| move_will | move | 10 | 2267 | 2082 | +2.1160 | 2.09 | -0.0177 (0.0494) | 0.001 |
| move_will | move | 30 | 2267 | 1732 | +5.9817 | 2.03 | -0.0629 (0.1478) | 0.001 |
| read_will | read | 10 | 1098 | 990 | +0.7888 | 1.46 | +0.0009 (0.0550) | 0.001 |
| read_will | read | 30 | 1098 | 824 | +1.6004 | 1.32 | +0.0156 (0.1427) | 0.001 |
| write_word_nowill | write | 10 | 1948 | 1767 | +0.0799 | 1.29 | -0.0002 (0.0113) | 0.001 |
| write_word_nowill | write | 30 | 1948 | 1392 | +0.2051 | 1.23 | -0.0068 (0.0323) | 0.001 |
| observe_word_nowill | observe | 10 | 14596 | 13280 | +0.1065 | 1.08 | +0.0049 (0.0106) | 0.001 |
| observe_word_nowill | observe | 30 | 14596 | 10934 | +0.2501 | 1.06 | +0.0175 (0.0255) | 0.001 |

## What the shuffle showed

Shuffled lift is near zero in every row: shuffled class means sit within about 0.02 of zero for rare kinds and within 0.07 for move at W=30, under half a null standard deviation in each case. Pass line (shuffled lift near zero): MET. Caveat: this is close to guaranteed by construction, since a within-hour shuffle of labels cannot carry timing signal and the base lift is already about 0 (table above). What it does show is that the observed lifts are not an artefact of leaky matching: same-size, same-hour-mix random subsets come back to zero.

Observed lifts that clear the shuffle (p about 0.001): write_will -> write (ratio 1.45 at 10 min, 1.39 at 30), read_will -> read (1.46, 1.32), move_will -> move (about 2.0 in both windows), write_word_nowill -> write (1.29, 1.23), observe_word_nowill -> observe (1.08, 1.06, small). observe_will -> observe has essentially no lift (1.01, 1.06; p 0.42, 0.035). So thoughts saying they will write, read or move are followed by about 40 to 100 percent more writing, reading and moving than matched moments. Observe is the exception: looking is so common (about 1.3 acts per 10 min) that the words add almost nothing.

## Whittle-will question (the plan's weak probe)

- whittle_will (29 thoughts, 26 to 28 scoreable): whittle-deed rate in the next window is 4.6x matched control at 10 min and 2.7x at 30 min, but that is 0.03 and 0.05 extra deeds per thought; p = 0.09 and 0.11. Direction as hoped, not distinguishable from the shuffle. Absolute counts are 1 to 2 deeds; the ledger has only 32 whittle deeds in total.
- whittle_word_nowill (stem present, no first-person will phrase; 559 thoughts, 413 to 495 scoreable): ratio 16.2 at 10 min and 4.3 at 30 min, p = 0.001 at both. The loose word probe lifts more than the will-form probe. Small counts (control rate about 0.004 per 10 min), and the regex will-form likely misses real wills (cut at 200 characters, or phrased as "the wood waits for my knife"). It says thoughts naming whittling or carving precede whittle deeds; it does not say the first-person form is the better marker.
- whittle_will -> write: +1.6 writes per 30 min (ratio 2.3, p 0.001, n 26) and -2.4 observes. Whittle-will thoughts sit in a different activity mode from their matched stratum. Worth a human look; may be a few long whittle sessions (n small, thoughts within a session not independent).

## Honest limits

- F-6246: 26,967 of 73,078 trace thoughts are cut at 200 characters, so a will late in the thought is invisible to the word classes. Window counts are unaffected.
- Blocked or refused wills leave no trace; only executed acts are observable. This measures whether an act of that kind followed, not whether the will was honoured, and cannot see a will withdrawn or never sent to the hands.
- Lift is by timing and kind only. A will thought can be a symptom of the same moment that causes the act (same session, same mood), not a reading of intent. Matching on hour, location and 30-minute history reduces but does not remove session clustering. The shuffle is per-thought, not per-session block, so p values are optimistic.
- Stems are crude ("go", "look", "record" match many non-will uses). These are weak probes as specified, not a reader.
- The thought's own act is on its own row and is excluded from the window, so the most direct will-then-deed pairs (same row) are not counted.
- Time zone is Pacific/Auckland, so DST shifts mid-series; hour buckets follow the local clock.
- Ledger whittle is 32 events, so every whittle result has very wide error.
- For rare kinds (write, whittle) most per-thought lifts are 0 minus a tiny control mean, so the top-30 list is dominated by thoughts that sit just before a burst of acts; that is timing, as the task states.

## Files

- docs/lab/deed_reading_T8_top30.md: 30 highest next-30-minute lift thoughts (write or observe), full text as in the trace, unjudged.
