# A durable gold set for evidence bearing (J-6309, 2026-12-19)

Read-only and offline: no model or embedding calls, no code, flag or live-data change. Du was down.
Files under `docs/lab/J-6309_data/`: `build.py` (sample), `gold.jsonl` (170 rows: fragment id, ask timestamp, question
hash, label; no Du text), `yes.json`, `score.py`. Question and passage are re-read from `data/evidence_log.jsonl`,
`data/judge_pending/pending.jsonl` and `memory_fragments`; rerunning `build.py` reproduces the sample only while those
sources are unchanged, the ids in `gold.jsonl` stay valid as they grow.

## Sample and labels

170 pairs: 110 where both panel seats had voted (`evidence_log`) and 60 asked while judging was off (`pending`),
round-robin over four similarity bands and two sources (follow_line, other), seed 6309. Claude labelled them with the
P-0099 rule from a sheet showing only question, origin and whole passage (no votes, no score). Metaphor was not scored
down. Two conventions, both debatable: a bare action line ("observe X") counts only when the question asks for his own
past instance of exactly that thing; a passage that only shares a topic word counts as no. One rater, one pass.

**41 of 170 bear (24%).** By origin: study 11/27, reading 20/68, lived 4/13, action 4/51.

## Cheap signals (AUC, bootstrap 95% interval)

| Score | all 170 | judged 110 |
|---|---|---|
| cosine (stored at ask time) | 0.72 [0.63, 0.81] | 0.66 [0.53, 0.78] |
| rare-word overlap | 0.69 [0.60, 0.77] | 0.70 [0.59, 0.81] |
| cosine + 0.3 x overlap | 0.74 [0.65, 0.81] | 0.69 [0.59, 0.80] |

The sum is not measurably better than cosine (difference interval -0.03 to +0.06). Keeping the top half by cosine gives
precision 0.35, recall 0.73; the top quarter 0.43 / 0.44.

## Stored panel verdicts (110 judged pairs, 26 bear)

| Verdict rule | accuracy | precision | recall | kappa |
|---|---|---|---|---|
| answering "no" to everything | 0.76 | - | 0 | 0 |
| both seats yes | 0.75 [0.67, 0.83] | 4/9 | 4/26 | 0.12 |
| either seat yes | 0.75 [0.66, 0.82] | 15/32 | 15/26 | 0.35 |
| seat 1 | 0.74 | 4/11 | 4/26 | 0.09 |
| seat 2 | 0.76 | 15/30 | 15/26 | 0.38 |
| agreed votes only (87 pairs) | 0.82 [0.72, 0.88] | 4/9 | 4/15 | 0.23 |

Seat order is as logged; the models behind each seat changed over the period (F-6453), so the seat rows are not a
model comparison.

## What this says

- No panel rule beats "no to everything" on accuracy; what the panel adds is which pairs it says yes to (about 0.45 to
  0.50 precision against a 0.24 base rate).
- The strict both-yes rule misses most bearing pairs (recall 0.15).
- Cosine, already computed, ranks about as well as anything cheap here. None is good enough to filter with, and a
  threshold that drops passages would be a cut (D-1291). No threshold is proposed and nothing is changed.

## Limits

Stratified sample, so the 24% is not the population rate. Stored cosines predate the whole-text re-embed (J-6263).
Claude's labels are a model's judgement, not ground truth. The yes count is small, so intervals are wide.
