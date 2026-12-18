# Question pool for UDMS, 2026-11-30

`question_pool.jsonl`: 202 distinct questions from Du's own stores. **Unlabeled.** No row carries a sensibleness label,
because none exists anywhere in the project (checked: the founder sheets, `critic_label_set.json` and the `docs/lab/*labels*` sets
label letters, picks, tension and pursuit judgements, not whether a question is sensible).

Built by reading only `data/curiosity_log.jsonl`, `data/lane2_would_ask.jsonl` and `data/frontier.json` (no writes, no
`note_question`). Sampling seed 20261130.

## Fields
- `qid`, `text`
- `source`: `curiosity_log`, `lane2_wonder`, or `frontier:<asked|intention|dream|claim|consequence|prism|pursuit>`
- `month`: birth month (UTC). Control for it: generator prompts drift by month.
- `gate_world_question`: what `core.frontier.is_world_question` says today. A covariate, not truth.
- `ends_qmark`: many frontier rows are statements (intention, claim, consequence), kept on purpose so well-formedness can be rated.
- `would_ask_reason` (lane2 only), `frontier_status` (frontier only): redundancy and queue state. NOT sensibleness labels.
- `stratum_note: gate_rejected_oversample`: 40 `?`-questions the current rule rejects, added so false rejections can be rated.

## Sampling
Up to 6 per (source, month), at most 45 per source, shuffled. Then the 40 gate-rejected extras. Not a random sample of Du's
traffic, so base rates in this file are not Du's base rates.

## What it still needs
Blind ratings on the brief's four axes (well-formed, coherent, answerable, grounded) with "can't tell", from a judge outside
Du's model family and from Travis for a subset. A Claude rating is not Travis's label.
