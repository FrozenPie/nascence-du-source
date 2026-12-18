# J-3325: blinded different-family pair judge on cross-book symbolic-lens pairs

Run 2026-11-16/17 (pairs, falcon3 first pass, hand labels) and finished 2026-11-28. READ-ONLY lab: pairs built under `lab_env.isolate(db='empty')`; no Du code or live store edited. Data and scripts: `docs/lab/J-3325_data/` (`build_pairs.py`, `judge_run.py`, `judge_run_J-3325.py`, `analyze2_J-3325.py`, `pairs.json`, `judge_*.jsonl`, `hand_labels.json`). Parent review: `docs/reviews/J-3140_symbolic_reading_repurposing.md` (option B). Rulings in play: D-1037 (lens paused; archive if no reader shows value), D-0675.

## Question
If two study notes from different books got the same non-stock lens symbol, is that a shared image, or a word match?

## Design as run (and where it departs from the briefing)
- Source: `data/symbolic_reading_log.jsonl`, symbols normalised, 17 stock symbols excluded. Judges see title + 300-char reading for each side; the symbol word is never shown. Writer is command-r7b.
- Three arms of 200 pairs each, shuffled together (600): shared symbol (random draw from all cross-book shared-symbol pairs), random cross-book pairs with DIFFERENT symbols matched on month, and each sampled anchor's embedding-nearest cross-book neighbour (arm 3).
- DEPARTURE 1 (cost): CPU judge hubs took 5 to 50 s per call, so the full 600 x 3 families was out of reach. Scored the first 100 pairs per arm (300 pairs, pids already shuffled) with falcon3; the first 60 per arm (180 pairs) with gemma4:12b and mixtral:8x7b. Granite ran on all 600 (fast) as the "second look" only.
- DEPARTURE 2: the briefing's "all ~773 shared pairs" is a 200-pair sample here; "judge families" are falcon3, gemma4 and mixtral (three families, none is the writer). phi3 has no hub.
- Judge prompt unchanged after seeing results; temperature 0; JSON yes/no plus one line. No tuning.
- Hand labels (100 pairs): written by an earlier Claude session on 2026-11-16, so they are MY label, a sanity check and not the judge. Arm split of the hand sample: 24 shared, 37 random, 39 embedding.

## Results (yes-rate, n in brackets)
| judge | shared | random | embedding-nearest | shared minus random |
|---|---|---|---|---|
| falcon3 | 0.160 (100) | 0.000 (100) | 0.090 (100) | 0.16 |
| gemma4:12b | 0.100 (60) | 0.000 (60) | 0.050 (60) | 0.10 |
| mixtral:8x7b | 0.267 (60) | 0.000 (60) | 0.220 (59) | 0.27 |
| granite (second look, n=100/arm) | 0.94 | 0.57 | 0.91 | 0.37, but see below |

- Granite says yes to 81 percent of everything, to random pairs 57 percent of the time: the D-0530 constant-answer behaviour. Agreement with falcon3 is 0.28 (kappa 0.04). It carries no weight.
- Judge agreement (same pairs): falcon3-gemma4 0.94 (kappa 0.49, n 180); falcon3-mixtral 0.88 (kappa 0.45, n 179); gemma4-mixtral 0.89 (kappa 0.43, n 179). Raw agreement clears the 0.7 bar, but most of it is shared "no"; kappa is moderate.
- Hand sanity vs judges (n 100): falcon3 0.73, gemma4 0.72, mixtral 0.82 agree with my labels. My labels are far more generous on the shared arm: 19 of 24 shared pairs yes (0.79), random 0 of 37, embedding 12 of 39 (0.31). The judges recover few of them: of my 19 shared "yes", falcon3 says yes to 3, gemma4 to 1, mixtral to 6; they said yes to none that I called no. So the judges are strict (high precision, low recall) against a looser human sense.
- New reach (criterion b): of the shared pairs falcon3 accepted (16 of 100), 5 are not within the embedding top 5 (31 percent); gemma4 1 of 6; both falcon3 and gemma4 accepted 4, 1 new. 40 of the 100 shared pairs are embedding-top-5 anyway.
- Accepted count (criterion "at least 100 accepted"): scaled to the 773-pair universe, falcon3 about 124, gemma4 about 77, mixtral about 206. Unstable around 100.

## Verdict against the pre-registered criteria
- (a) shared minus random of at least 0.30: NOT MET by any judge (0.16, 0.10, 0.27). Mixtral comes closest. Agreement of at least 0.7 is met in raw terms.
- (b) at least 30 percent new reach: met by falcon3 (31 percent, n=16), not by gemma4 (1 of 6); n too small to call.
- Archive trigger (gap under 0.15, or fewer than 100 accepted): gemma4 triggers it (0.10; about 77 accepted); falcon3 sits just above it (0.16); mixtral does not trigger it.
- So the shadow would-link build (J-3327) is NOT supported by this lab. It is not a clean archive trigger either: the picture splits on judge strictness. Under the strict reading "same image in the same sense" a shared lens symbol is a shared image in roughly 10 to 27 percent of pairs, above the random floor (0.0) but little above embedding-nearest pairs (0.05 to 0.22), so it adds little over what the embeddings already find. Under my looser hand label it is mostly real (19 of 24), but that is one labeller on 24 pairs.
- Founder note: D-1037 already says archive the lens if no reader shows value, and accept the no-model option if the reader gap stays near 0.15. The strict judges put the gap at 0.10 to 0.16 for two of three families, which is "near 0.15". The call (archive vs a looser re-test) stays with the founder; nothing was ruled here.

## Caveats
- Sample, not full pass: 100/60 per arm, SE about 0.04 to 0.06 on the shared arm.
- The 200-pair arms were drawn from all pairs; the log has no passage or note id (F-3918), so the judge saw only the 300-char readings.
- The random arm is 0.00 for every strict judge, which makes the gap equal to the shared yes-rate; a floor effect, so ratios would overstate.
- Hand labels are from one Claude session, not blind to arm.
- Live-store check: `data/symbolic_reading_log.jsonl` mtime is 2026-11-24 (unchanged); pairs were built under isolate(db='empty'); judge scripts only POST to Ramses/local CPU hubs. The live nascence.db mtime moved during this session (13:55 on 11-28), but no process of this job opens it, so it is another session's write.
