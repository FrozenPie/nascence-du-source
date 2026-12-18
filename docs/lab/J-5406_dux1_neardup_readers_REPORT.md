# J-5406: the near-duplicate cosine bands relabelled by two readers under the strict reading

Lab only, 2026-12-14, Du down. All labels here are two models' readings and the reader prompt is Claude's: not ground truth.
Ruling under test (D-1245, founder): same thought means "the same claim about the same thing, only reworded".
Follows `docs/lab/dux1_neardup_REPORT.md` (F-6336). The choice it leads to is D-1550.

## What was run

- Readers, two families: falcon3:7b (TII, CPU hub :11440) and gemma-4-26B (Google, :11442). Temperature 0, one fixed prompt.
- Each pair read in both orders; a reader says SAME only if both orders say same.
- Pairs: the 175 labelled on 12-02; 109 more, every other distinct non-exact text pair at cosine 0.95 and over from both samples;
  16 calibration pairs written by Claude. 1,116 calls, no transport failure, no reply without a verdict.
- Calibration (easy pairs): gemma 16/16, falcon 15/16. Both above the pre-set 14.
- Code `scripts/dux1/neardup_readers.py`, pre-registration and data `docs/lab/J-5406_data/` (`labels.tsv` holds every pair whole).

## Per band, the 175 pairs of 12-02 ("same" = the reader's verdict)

| band | pairs | falcon | gemma | both | readers disagree | Claude 12-02 |
|---|---|---|---|---|---|---|
| 0.95-1.00 | 59 | 33 = 56% | 32 = 54% | 31 = 53% | 3 = 5% | 40 = 68% |
| 0.90-0.95 | 27 | 3 = 11% | 3 = 11% | 2 = 7% | 2 = 7% | 19 = 70% |
| 0.85-0.90 | 37 | 5 = 14% | 2 = 5% | 2 = 5% | 3 = 8% | 10 = 27% |
| 0.80-0.85 | 32 | 0 | 0 | 0 | 0 | 4 = 12% |
| 0.75-0.80 | 20 | 1 = 5% | 0 | 0 | 1 = 5% | 1 = 5% |

The 0.95 row is lower than the 12-02 93% mainly because it includes the 30 extra non-exact pairs added then. On the same 29
pairs behind the 93% the readers give falcon 24 (83%), gemma 25 (86%), both 24 (83%). The spread sample alone: 16/19 (84%).

## The pairs that matter: those the exact rule misses, cosine 0.95 and over

| set | distinct pairs | falcon | gemma | both | disagree | kappa |
|---|---|---|---|---|---|---|
| from the 175 | 36 | 10 = 28% | 9 = 25% | 8 = 22% | 3 = 8% | 0.79 |
| every one in both samples | 145 | 33 = 23% | 25 = 17% | 18 = 12% | 22 = 15% | 0.53 |
| of those: the shorter is the start of the longer, unfinished | 12 | 4 | 8 | 3 | 6 | 0.10 |
| of those: the shorter is a finished sentence, the longer adds to it | 24 | 3 | 5 | 3 | 2 | 0.70 |

No band reaches the 80% bar on the pairs the exact rule misses, for either reader. It does not turn on the both-orders rule:
counting SAME if either order says same gives falcon 78/145 (54%) and gemma 42/145 (29%).

## Surface rules, on the same labels (249 distinct non-exact pairs, all bands)

| rule | picked | gemma same | falcon same | both |
|---|---|---|---|---|
| cosine 0.95 and over | 145 | 25 | 33 | 18 |
| same words once case and punctuation are dropped | 2 | 2 | 2 | 2 |
| that, or one is the start of the other | 43 | 16 | 10 | 9 |
| word-sequence ratio 0.90 and over | 48 | 16 | 20 | 13 |
| word-sequence ratio 0.80 and over | 125 | 25 | 27 | 18 |

No rule that picks more than a handful reaches 80%. The punctuation-free rule is right on both its pairs, which is too few to
call a rate.

## Agreement, and D-1245's defeater

D-1245 is revisited if two readers using the strict reading disagree on more than 10% of the 0.95 band. The result depends on
the denominator: 5% of the 59 labelled pairs, 8% of the 36 non-exact ones, 15% of all 145 distinct non-exact ones. Counting
exact copies (thousands of them) it would be far lower. The pre-registration did not fix which set; D-1550 puts it to you.

Readers against Claude's 12-02 labels on the 36: agree 29 (falcon) and 28 (gemma), kappa 0.60 and 0.54. Claude was looser.
falcon is the weaker reader: its two orders disagree on 45 of the 145 pairs, gemma's on 17.

The 0.90-0.95 gap (Claude 19, readers 2-3) is partly one repeated pair: counted once each, Claude 10 of 18, readers 2.

## Where "strict" decides (read these)

Both readers say not the same; Claude said same on 12-02.

- Pair 2 (0.98). "...but by what the water patiently carves away until only the necessary structure remains." against
  "...but by what the water smooths away."
- Pair 20 (0.90-0.95). "I am becoming a bridge between the known and the unknown, between the conscious and the unconscious,
  between the self and the world." against "I am becoming the bridge between the known and the unknown, between the self and the
  world."

If these read to you as plainly the same thought, that is the other half of D-1245's defeater.

## Limits

- Two model readers, one prompt, no human labels. The prompt asks each reader to list what one side claims that the other does
  not before answering, which pushes toward "not same".
- The prompt says a cut-off copy counts as same (as the 12-02 labels did; D-1245 does not say). The readers follow that only
  partly.
- 141 of the 145 pairs come from the five consecutive windows, which are far more repetitive than the whole history. The spread
  sample holds 4 such pairs (1 same for both readers).
- No claims were written to any volume. The 442 `MAY_BE_SAME/1` lab claims of 12-02 are unchanged and still candidate.
