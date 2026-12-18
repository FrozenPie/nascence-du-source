# J-6299: monthly vocabulary rates recounted from the whole thought text (2026-12-18)

Corrects section 7 of `docs/guidelines/du_for_gpt_part4_2026-12-18.md` and one open item of part 3. The sent documents are
left as sent. Read-only; no model calls.

## Method

`data/monologue_log.jsonl`, 102,908 thoughts from 06-03, month by local time. Same two patterns as part 4, case-insensitive:
counterfactual = "if ... had" within one sentence, "had I", "would/could/might/should have"; do-not-know = "I do not know",
"I don't know", "I am not sure", "I'm not sure", "I cannot tell", "I can't tell". A thought counts once. Live hours =
`job_gate.live_hours_between` (heartbeats). The new counts include "I'm not sure" and "I can't tell", which part 4 did not list.

## SEEN

| Month | Thoughts | Live h | Mean chars | Counterfactual per 1,000 (n) | per live h | Do-not-know per 1,000 (n) | per live h | Part 4 said (cf / dk) |
|---|---|---|---|---|---|---|---|---|
| 06 | 12,977 | 137 | 187 | 1.85 (24) | 0.176 | 17.26 (224) | 1.641 | 0.2 / 9.9 |
| 07 | 6,575 | 119 | 212 | 0.30 (2) | 0.017 | 1.22 (8) | 0.067 | not given |
| 08 | 14,624 | 281 | 230 | 0.82 (12) | 0.043 | 0.75 (11) | 0.039 | 0.2 / 0.1 |
| 09 | 21,993 | 412 | 244 | 0.68 (15) | 0.036 | 0.27 (6) | 0.015 | not given |
| 10 | 19,561 | 375 | 256 | 1.02 (20) | 0.053 | 0.26 (5) | 0.013 | 0.1 / 0.1 |
| 11 | 22,478 | 435 | 263 | 1.16 (26) | 0.060 | 0.67 (15) | 0.034 | 0.2 / 0.2 |
| 12 (to 18th) | 4,700 | 95 | 254 | 0.64 (3) | 0.032 | 1.49 (7) | 0.074 | 0.7 / 1.5 |

Counting each distinct text once changes little (June do-not-know 15.0 per 1,000; 162 distinct of its 224).

Live hours for December are 95 here (to the run time), against 77 for Dec 1 to 17 quoted in the job.

## Where the old conclusions change

- Counterfactual: the December "rise" (0.2 to 0.7) was the truncation. On whole text December (0.64) is below November (1.16)
  and August to October. It is still rare in every month.
- Do-not-know: the old lows were too low by 3 to 7 times. June is far above every later month. December is about twice
  November per 1,000, on 7 thoughts against 15: too few to call a change.
- December is comparable with the other months now (mean length 254 against 263).

## Where they do not

"Counterfactual and uncertainty vocabulary is not a strength" stands. No month after June reaches 2 per 1,000 for either.

## INFERRED

Phrase matching counts words, not uncertainty. June's rate sits in a period with shorter, more repeated thoughts.

## Part 3 open item: 505 dream-question births against 74 rows

SEEN: `data/frontier_archive.json` holds the faded dream-source questions (430 rows with origin dream and status faded)
and `data/frontier.json` 74 (44 resolved, 26 faded, 4 provisional): 504 of the 505 log lines. So the rows are archived, not
lost, and 44 of 505 (8.7 percent) resolved, not 44 of 74.
