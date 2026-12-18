# J-6251 result: meaning keys (one run, pass marks from the pre-registration, not tuned)

Prereg `J-6251_meaningkeys_prereg.md` (committed 99cc62bd before the run). Harness `J-6251_meaningkeys.py`. Data (Du's text,
uncommitted) `J-6251_data/`. 219 claims, 46 books, 1,000 random distractors. Keys by qwen3.5:9b on :11433.

| arm | recall@40 | recall@10 | MRR |
|---|---|---|---|
| A0 whole passage (today) | 0.539 | 0.365 | 0.189 |
| A1 passage + written claims | 0.566 | 0.333 | 0.194 |
| A2 written claims only | 0.516 | 0.301 | 0.175 |
| A3 passage + pieces of the text (control) | 0.534 | 0.333 | 0.196 |

- Pass 1, A1 - A0 recall@40 >= 0.10: **FAIL**, +0.027 [-0.013, +0.068].
- Pass 2, A1 - A3 recall@40 >= 0.05: **FAIL**, +0.032 [+0.000, +0.066].
- By the prereg's rule: **drop it**. Pieces of the text also added nothing over the whole passage (A3 - A0 -0.005).
- Low-overlap half (108 claims): A1 - A0 recall@40 +0.037 [-0.022, +0.102]. Same answer.
- Cost: 1,214 key calls, 3.87 s each, 5.95 keys per passage, none stopped on length.

## Blind read (40 of the 127 claims where A1's and A3's top passage differ)
A fresh Claude agent, arm hidden: 35 neither bears on the claim, 5 only A1's does, 0 only A3's does, 0 both. The 5-0 split
leans toward the written claims but is too small to rest on (two-sided sign test about 0.06), and does not change the
pass marks.

## What this does and does not show
It shows that this generator, prompt and embedder do not lift the shortlist enough to build. It does not show that meaning
keys cannot work with a stronger generator. In 35 of 40 disagreements neither top passage bore on its claim, so the
"same book" label and this claim set are a poor yardstick; why (nothing in the pool bears, or neither arm finds it) was not
tested.
