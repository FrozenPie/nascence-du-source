# DuX1 J-5203: how reliable is a prefix join of moments to fragments? (lab, 2026-11-30)

Du stopped. Read-only on COPIES of `moments.jsonl`, `nascence.db`, `-wal`, `-shm` (scratchpad `moments_join/`). No `core` import. Nothing
committed, retired or edited; `moments.jsonl` untouched (D-1131). Scripts `scripts/dux1/j5203_*.py`; data `docs/lab/J-5203_data/`
(`join_results.json`, `extra_checks.json`, `era_checks.json`, `fit_grid_rest.json`, `sample_frozen.json`, guards).

## Live data unchanged (measured)
`guard_j5203_before` (17:54) vs `after` (18:02): size, mtime_ns and sha256 identical for moments.jsonl (750,308,475 B, 7433a799...),
nascence.db (a488483c...), -wal (d93372ba...), -shm (d694d858...). No leak. These are also identical to the J-5177 hashes.

## Design (measured)
Sample frozen first: seeded (5203) random 10,000 of 82,630 moments by line index, written to `sample_frozen.json`, sha256
`8aaf39f58733cd955f71d762976e52d858d6ba430776518d38ec11d811eb0003`, before any join was run. Rule constants were chosen on the other
72,630 moments only (`j5203_fit.py`, `j5203_explore*.py`), then run once on the sample.

**Rule.** Normalise as J-5177 (NFC, whitespace runs to one space, strip). A moment with normalised length 20 or more has as candidates
every fragment, any origin, any time, whose normalised text equals the moment text, or starts with it when the raw thought is exactly
220 characters (the cut length; 46,034 of 72,630 non-sample moments are exactly 220). It is **matched** only if (a) exactly one
candidate exists, (b) that fragment is the sole candidate of exactly one moment, and (c) the two timestamps differ by 120 s or less.
Time is a check, never a tie-breaker (D-1123). The 120 s value covers 99.94% of the independent-key pairs in the fit set. The
independent key is `fragment_context.own_moment_ts`; it was used to choose the constants and to score, not to join.

## Result on the held-out sample (10,000 moments, measured)
| class | moments | share |
|---|---|---|
| matched | 9,400 | 94.00% |
| no fragment starts with the text | 498 | 4.98% |
| ambiguous, one moment to several fragments | 29 | 0.29% |
| ambiguous, one fragment claimed by several moments | 71 | 0.71% |
| unique but timestamps more than 120 s apart | 2 | 0.02% |

With a binomial 95% interval of about plus or minus 0.5 points the hit rate is 93.5% to 94.5%. The fit set gave 94.17% and all
82,630 gave 94.15% (77,799 matched), so the sample is not unusual.
- **Embeddings.** Equal-text matches (3,487): embedding equals fragment `embedding` bit for bit in 3,487. True-prefix matches
  (5,913): bit-identical in 0; cosine median 0.970, 1st percentile 0.847, minimum 0.680, against 0.615 at the 99th percentile for random
  moment-fragment pairs (max 0.705); none of the 5,913 fall under the random p99. Over all moments, 1 of 49,475 prefix pairs is bit-identical.
- **Timestamps.** Matched gap median 1.04 s, p95 6.2 s, max 105 s. The two excluded pairs are 138 s apart and more (all moments: 7).
- **Independent key.** 1,993 sample moments carry an own_moment_ts. 1,980 are matched to exactly that fragment, **0 matched to a
  different fragment**; the other 13 are classed ambiguous (12) or time-conflict (1). Fit set: 14,154 agree, 0 disagree. All moments:
  16,134 agree, 0 disagree; and for the 16,134 matched fragments that carry a key, 0 point to a different moment.
- A window-bound join (candidates only within 120 s) would have matched 20 more of the 29 forward-ambiguous sample moments (164 of 241
  over all). That is nearest-time folding of duplicate text, which D-1123 refuses; those stay out here.

## Mismatches, counts and 3 ids each (ids only; full list in `join_results.json`)
- Own-key disagreement: 0, so no example exists.
- Forward ambiguous (241 over all moments; sample 29): moment line 13053 (2 candidates), 19967 (4), 23101 (4).
- Reverse ambiguous (496; sample 71): moment lines 1843, 1905, 2577. Structure: 95 fragments claimed by 496 moments, every group has
  identical moment text, gap between moments median 9,130 s (so separate events with the same text). One text accounts for 236 moments
  (the "finished this book" thought); this is the same population as the 302 of D-1123.
- Time conflict (7; sample 2): moment lines 15041, 74429; earliest gap 138 s.
- No match: sample lines 4, 29, 31. All moments 4,084.

## What stays standalone (measured, all 82,630)
4,831 moments, 5.85%: no_match 4,084, reverse ambiguous 496, forward ambiguous 241, time conflict 7, below the 20-character floor 3.
The two ambiguity classes total 737 (the prefix rule adds cases beyond D-1123's 302 equal-text ones; that the 302 sit inside them was
not cross-checked id by id, inferred). All of them stay standalone.

## Limits (read these before relying on the number)
1. **The independent key covers only the newest fifth.** own_moment_ts exists on 16,207 moments, all in the last timestamp quintile. The
   older four fifths have no independent identity key, so the zero-disagreement result is measured for recent moments and inferred for
   older ones. Support for the older eras that is measured: equal-text pairs are bit-identical in every quintile (28,324 of 28,324),
   the prefix cosine median is 0.969 to 0.973 and the matched gap median is 0.4 to 1.8 s in every quintile (`era_checks.json`).
   That supports, but is not proof of, identity.
2. The no_match share is not even: 3,536 of 16,526 moments in the oldest quintile (21%) and 548 in the second have no candidate,
   none after. Why was not investigated (inferred: fragments rewritten or removed; not checked).
3. Matches are by text, so "same event" is inferred from a unique 20+ character prefix plus time and vectors; a duplicated moment with
   unique text would still pair with the one fragment (checked only through the reverse-uniqueness test).
4. Prefix pairs do not share the embedding. The join does not make the moment `emb` redundant for 49,475 pairs; it can only be
   dropped for equal-text pairs (28,324). Whether the moment `emb` embeds the cut or the full text was not tested (no model run).
5. Snapshot only, Du stopped, one rule, no human check of pairs.

## Verdict
For the fold as a **candidate** (D-1122, D-1124): the rule is safe on every test available. On the held-out sample it found no case
where the join contradicted the independent key, no timestamp gap above 105 s, and no vector far from random. It puts 94.0% (sample)
of moments on a unique candidate, with about 6% staying standalone. This is conditional on limit 1: for 80% of the moments the identity
evidence is indirect. A prefix match remains a candidate, not a merge; D-1122's defeater (a prefix joining two different events) was
not triggered in what could be checked.

## Question for the founder
Is indirect evidence (equal-text vectors bit-identical, prefix vectors close, time within seconds) enough for the older four fifths
of the moments, or should those wait for an independent key (for example stamping fragments with the moment id at write time) before
the fold treats them as the same event?
