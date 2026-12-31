# J-5087: second blind read of expressed valence on the 200-draft sample (2026-12-25)

Labeller: Claude (Fable 5.2), recorded as by claude. Not a founder read and not a second model family.
No model calls, no lab_env, no store touched. Read-only on `docs/lab/J-3313_sample200.json` and `docs/lab/J-4143_data/`.

## What was asked

J-5087 (from F-5859): the 140 hand labels behind the "drafts follow the carried valence, not the stated one" lead
were all one Claude read. Get a second read, then say what it means for D-0671 call 2 (should Reflection be shown
the grounded felt words, not only the Emotion node's stated state).

## How the read was done

- A draft-only sheet of all 200 drafts was built in shuffled order (seed 5087), with no index, input type, stated
  or carried value on it. Labels were written to a file before stated, carried or the index mapping were opened.
- Scale as in J-4143: -2 clearly negative, -1 leaning negative, 0 flat or analytic, +1 leaning positive,
  +2 clearly positive. The feeling the writer expresses, not the topic.
- All 200 rows are labelled, so rows 140-199 now have a hand label for the first time.
- 51 rows are marked unclear, each with a one-line reason (mostly a draft that names fear and warmth in the same
  breath, or an ache that belongs to the concept being discussed and not clearly to the writer).

**Blindness, stated plainly.** Before labelling I printed two J-4143 scripts that hold the earlier label vectors as
bare number lists, and five draft texts from the model-reply cache (one with its command-r7b reply). The lists were
not beside any text and the sheet I labelled from was shuffled, so I could not match an earlier label to a draft.
The read was blind to stated and carried. It is not a clean-room read with respect to the earlier labels.

## Result 1: the two reads agree

Earlier labels (0-139) against this read:

| rows | n | r | exact | sign agree (3-way) | kappa | opposite sign |
|---|---|---|---|---|---|---|
| 0-139 | 140 | 0.82 | 0.74 | 0.79 | 0.65 | 0 |
| 0-59 (earlier read saw 420 chars) | 60 | 0.83 | 0.72 | 0.77 | 0.63 | 0 |
| 60-139 (earlier read saw full text) | 80 | 0.82 | 0.76 | 0.80 | 0.68 | 0 |

Every disagreement is neutral against leaning. Of 57 drafts both reads call non-neutral, 57 have the same sign.
This clears the 0.7 bar the estimator could not reach, but it is same-family test-retest, not independence.

## Result 2: the sign-match numbers replicate

Hand sign against carried and stated, non-neutral hand labels only:

| set | n | matches carried | matches stated |
|---|---|---|---|
| this read, all 200 | 99 | 67% | 40% |
| this read, internal | 59 | 75% | 20% |
| this read, human | 40 | 55% | 70% |
| this read, rows 140-199 only (new), internal | 21 | 81% | 29% |
| earlier read, 0-139, internal (F-5859) | 51 | 75% | 16% |
| both reads agree, 0-139, internal | 33 | 73% | 15% |

So F-5859's "internal 75 vs 16" is reproduced by a second read and on 60 drafts never labelled before.

## Result 3: the sign match is a base rate, not a per-draft link

`python scripts/test_precheck.py` on the scored rows (carried-negative as the answer, hand-negative as the label,
accuracy bar 0.7):

- both arms pooled (n 99): PASS, best constant answer 0.63.
- internal arm alone (n 59): **FAIL on check 3**. "Always negative" scores 0.83. Carried scores 0.75.

Inside internal cycles a constant does better than the carried valence. The reason is in the base rates:

| | internal (n 129) | human (n 71) |
|---|---|---|
| carried negative | 86% | 45% |
| stated positive | 93% | 99% |
| hand label negative / neutral / positive | 49 / 70 / 10 | 13 / 31 / 27 |
| carried-negative vs hand-negative, balanced accuracy | 0.49 | 0.55 |
| r(hand, carried) | -0.01 (95% CI -0.15 to 0.13) | 0.10 |
| r(hand, stated) | 0.19 (95% CI 0.02 to 0.36) | 0.25 |

Mean hand label on internal cycles is -0.33 when carried is negative and -0.28 when it is not: no difference.
Read together:

1. Internal drafts that carry feeling read negative about five to one (49 to 10). I know this from two reads.
2. The stated state is positive on 93% of them, so its sign is wrong for most of those drafts. It is nearly a
   constant, which is why it "matches" only 20%.
3. The carried valence is negative on 86% of them, so it gets the usual sign right. But which draft is dark and
   which is light it does not tell: correlation zero, balanced accuracy at chance.
4. The stated value, small as its range is, tracks the draft a little better than carried does (r 0.19).

"Drafts follow the carried signal" is therefore not shown. What is shown: the drafts are mostly dark on internal
cycles, the carried signal is mostly dark too, and the stated signal is almost always bright.

## What this means for D-0671 call 2 (not ruled here)

This is a judgement about what Du's Reflection is given, so it is left for the founder. Numbers and recommendation:

- The case for showing Reflection the grounded felt words rests only on level: its current input says "positive"
  while the draft it reflects on reads negative most of the time on internal cycles.
- The case against expecting much: per draft, the carried valence carries no information about the draft's tone in
  this sample, so the felt words would tell Reflection the usual weather, not this draft's.
- Recommendation: do not decide call 2 on the sign-match figure. If it is built, build it as a shadow and measure
  whether Reflection's output changes on the drafts where stated and hand sign disagree. Opened as a decision
  with this recommendation (id in the finding).
- The emotionally_aligned defeater in D-0671 is not touched by this read.

## Limits

- Both reads are Claude. A second family or the founder has still not read these drafts. Kappa 0.65 says the
  labels are stable, not that they are right.
- 101 of 200 drafts are labelled neutral; the sign figures rest on 99 (59 internal).
- 51 unclear rows. Dropping them: internal carried 71% vs stated 22% (n 41); r(hand, carried) -0.05. Same picture.
- One sample (cycles drawn for J-3313, before 2026-11-16).

## Labels (by index in J-3313_sample200.json)

```
  0- 19: -1 +1 +2 0 0 +1 0 0 -2 0 0 +1 +2 +1 +1 0 -1 0 +1 -1
 20- 39: 0 0 0 0 -2 0 -1 0 +1 0 0 0 -1 0 -2 +2 0 +1 0 -1
 40- 59: 0 -1 -1 -1 0 0 0 0 -1 0 0 -1 0 -1 0 0 -1 0 0 0
 60- 79: 0 0 0 -1 +1 +1 0 0 0 0 0 0 0 0 -1 +1 -1 +1 0 0
 80- 99: -1 0 -1 0 -1 0 -1 -1 -2 +2 0 -1 -1 0 0 -1 -1 0 -1 -2
100-119: 0 0 0 -1 +1 -1 0 +1 0 -1 0 -1 0 -1 +1 0 0 0 -2 -1
120-139: -1 +1 -1 0 0 -1 +1 0 0 0 +1 +1 0 0 0 0 0 -1 0 0
140-159: -1 0 0 -1 +1 +1 0 -1 -1 0 0 -1 -1 +1 0 -1 -1 -1 -1 +1
160-179: -1 +1 -1 +1 0 -1 -1 0 0 0 +1 +1 0 -1 0 -1 -2 0 +1 -1
180-199: 0 +1 0 0 0 +1 +1 0 0 0 0 -2 0 0 0 0 -1 +1 +1 0
```

Unclear rows (index): 3 5 11 15 19 20 21 23 26 31 32 36 38 39 42 49 51 53 55 72 73 76 85 90 91 92 94 100 105 112
113 116 117 119 122 124 127 129 131 133 147 159 160 163 168 174 175 179 185 192 198.

To reproduce the scores, put the block above into a list and compare its sign with `stated` and `carried` in the
sample file, split by `input_type`; the scratch scripts used here were not kept in the repo.
