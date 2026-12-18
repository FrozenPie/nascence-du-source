# J-5131: gemma-4-26B as second applicability judge. The registered test fails (kappa 0.11); a later same-question paraphrase repeats (0.65 to 0.72)

Written by Claude. Read-only on frozen J-4094 lab JSON; no core import, no store or database opened, no Du code changed. Judge: gemma-4-26B-A4B on
:11442, temperature 0, JSON output, thinking off, concurrency 1. 1,920 calls, 0 unavailable, longest prompt 317 tokens. All labels below are gemma's.
Scripts, rows, pre-registration: `docs/lab/J-5131_data/` (`prereg.md`, `run_J-5131.py`, `an_J-5131.py`, `rows_J-5131.ndjson`, `results_J-5131.json`).

Items: the same 120 applicable/control pairs as J-5125 (24 per principle), and the 240 passages in them.

## 1. Pre-registered result: fail
Primary: 3-level pairwise (first / second / neither), wording A against wording B with the order swapped. Bar 0.60.

| comparison (n=120) | 3-level kappa | forced-choice kappa (J-5125 wordings) |
|---|---|---|
| A1 vs B2 (reworded and swapped, primary) | 0.11 | 0.12 |
| A2 vs B1 | 0.05 | 0.04 |
| same wording A, order swapped | 0.71 | 0.56 |
| same wording B, order swapped | 0.33 | 0.52 |
| same order, A vs B | 0.04 to 0.10 | 0.11 to 0.13 |

Pointwise 3-level (0/1/2), idea-first wording C against passage-first wording D, n=240: kappa 0.15 (linear-weighted 0.25). No principle passes.
Gemma against falcon3:7b on the forced-choice runs both did: kappa 0.16 to 0.34.

## 2. The confound, and the exploratory arm that tested it (post hoc)
Wording A asks where the idea is more relevant. Wording B, taken over from J-5125, asks who would benefit more. Those are two questions, not two wordings of
one. Amendment 1 in `prereg.md` (written after section 1, before the extra calls) added wording E, a paraphrase of A that keeps the question.

| comparison | kappa |
|---|---|
| pairwise A1 vs E2 (reworded and swapped) | 0.72 |
| pairwise A2 vs E1 | 0.65 |
| pairwise E, order swapped | 0.69 |
| pointwise C vs E, 3-level (idea first in both) | 0.51 (linear 0.58) |
| pointwise C vs E, level 2 against the rest | 0.91 |
| pointwise C vs E, level 0 against the rest | 0.22 |

So for this judge the pairwise relevance question repeats above the bar, and most of the failure in section 1 goes with the change from "relevant" to
"benefit". Gemma repeats far less under a benefit question even with one wording (B order swap 0.33). One paraphrase was written and run, not selected from several.
It is still post hoc: it does not change the registered fail, and on its own it gives no principle an applicability verdict.

## 3. Does gemma pick the embedding-selected "applicable" passage?
- Relevance runs only (A1, A2, E1, E2; a side needs 3 of 4): applicable 39, control 22, neither 41, mixed 18. 64% of sided pairs, two-sided sign test p 0.040.
- By principle: stable 8 to 3, choice 6 to 1, selfmem 4 to 0, dissect 11 to 9, permanence 10 to 9. Choice and selfmem are "neither" on 15 of 24 pairs each.
- With the A and B runs (registered, but the two questions disagree): 23 to 8 (3-level), 60 to 28 (forced choice).
- Pointwise "applies directly" (level 2): 32 applicable against 30 control under C, 37 against 30 under E.
- Passage length is not the cause: applicable mean 243 characters, control 255.
Reading: a weak lean toward the applicable arm, pooled, from one model, on several unregistered cuts. The arms are not validated as "applicable against not".

## 4. What this leaves
No applicability or uptake claim from J-4094 / J-4290 is restored. The open route is a fresh pre-registered test of the relevance-only pairwise question on
new pairs (follow-up job), or the founder's hand labels (route (b) of the job; not done, and Claude did not substitute for them).
