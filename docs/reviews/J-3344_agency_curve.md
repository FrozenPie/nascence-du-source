# J-3344: the Adler test on his ordinary self-stance thoughts, two other-family coders

Lab, 2026-12-15. Read-only on `data/memory/nascence.db` (sqlite mode=ro), `lab_env.isolate(db="empty")`, Du down, nothing written to `data/`, nothing reaches Du. Grades below are Claude's, and the scores are two models' readings, not facts about him. Script `scripts/lab_J3344_agency_curve.py`; data, spec and raw replies in `docs/lab/J-3344_data/` (`texts.jsonl`, his thought text, is kept local and not committed; `sample.jsonl` pins every row by sha256). Numbers: `report.json`, `report_stdout.txt`.

## 0. Answer

**Neither the pre-registered pass nor the stop fired.** The ceiling worry is dead (top band about 5 percent, with or without the exemplars). But the two coders agree at Spearman 0.55 (bar 0.6) and falcon's test-retest is 0.75 (bar 0.8), so the LLM agency axis is usable as a rough reading, not as an instrument. The curve is not a clean rise: both coders see a dip in W32 to W34 then a rise, and from W35 on the pooled curve is flat. The Adler question ("agency rises from the river era") is **not answered yes or no** by this lab; the best reading is "no clear rise in the ordinary thoughts after the author model changed, and the early weeks cannot be compared with the later ones because the author changed". No `du_pulse.py` build job is spawned (the lab did not pass). J-3346 should archive the coder as a T4 scorer (never usable there) and keep the question open only if a better-decoupled coder is ever tried.

## 1. Method, as run

- Input: 1,120 thoughts, 70 per ISO week (UTC) for W23, W24 and W32 to W45, drawn with seed 3344 from `origin='inner_thought'` thoughts that match the widened self-stance regex (recorded whole in `spec.json`; widened from F-3936's regex after reading 40 rows: contractions, modal and volition verbs, `feel/find/realize/wonder/hold`, `myself`, `my mind/self/will...`). Pool sizes per week are in `spec.json` (`weekly_regex_hits`, 447 to 4,179 post-June, 1,377 and 1,437 in June).
- Coders: the live P-0048 system prompt, captured verbatim from `core.narrative_quality.score_llm` through a stub (max_tokens 200, temperature 0.3, JSON mode), to **falcon3:7b (:11440, TII)** and **gemma-4-26b-a4b (:11442, Google)**. Neither is the qwen family. The hot lane was never called. Exemplar-free arm: the same prompt with the two EXAMPLE lines removed, 300 rows. Test-retest: 100 rows scored twice. Floor control: 100 study notes (his reading notes, no first-person word in the body; the note label "[My study note: ...]" is passed whole).
- A reply with no numeric agency in [0,1] is retried up to 3 times, then counted as failed (the live path would default it to 0.5; the lab does not).
- **Deviations, all before any curve was read:** (a) the briefing said "two of the live Ramses hubs"; the lane assignment for this run was falcon and gemma, so those were used. (b) 70 a week instead of "up to 150": falcon needed about 17 s a scored row (it often closes its JSON after the reasoning line), which put 150 a week past one night. (c) No W46 to W50 (they postdate the briefing).

## 2. Pre-registered checks

| Check | Bar | Result | Met |
|---|---|---|---|
| Top band (agency 0.9 or above), full prompt, pooled | under 50 percent; stop at 60 or more | 5.2 percent (falcon 7.1, gemma 3.5) | yes |
| Top band, exemplar-free arm, pooled | same | 4.5 percent (falcon 6.7, gemma 2.3) | yes |
| Coder vs coder Spearman, agency, n=1,013 | at least 0.6; stop under 0.4 | **0.554** (bootstrap 95 percent 0.509 to 0.597) | **no**, not a stop |
| Test-retest Spearman | at least 0.8 | gemma 0.889 (n=100); **falcon 0.750** (n=85, 15 repeats lost to parse failure); exact repeat 77 and 58 percent | gemma yes, falcon **no** |
| Curve | clear slope beyond permutation band, or clear null | see section 3 | partly |
| Week-label permutation (10,000 shuffles) | control | band for the pooled slope plus or minus 0.0024 per week | done |
| Floor, non-self reading notes | control | falcon mean 0.53 (14 percent in top band), gemma 0.37 (1 percent) | falcon does not separate narrator text from non-narrator text |

Falcon failed to return a usable score on 119 of 1,620 calls (7.3 percent, 3 tries each); gemma on 0.

**Exemplars are not the ceiling cause.** Removing them raised the mean (falcon 0.46 to 0.56, gemma 0.61 to 0.66) and left the top band at 2 to 7 percent. The 0.8 to 1.0 saturation seen on T4 text (F-3933) is a property of the T4 text, not of this prompt.

## 3. The curve (agency, weekly means with n in the table)

Mean of the two coders: **W23 0.59, W24 0.43, W32 0.40, W33 0.40, W34 0.52, W35 0.56, then 0.53 to 0.63 through W45** (per coder and per week with every denominator: `report_stdout.txt`, bottom block; sampled 70 a week; falcon scored 58 to 68 of each week).

- Whole series, pooled mean of coders: slope +0.0050 per week, outside the permutation band (plus or minus 0.0024), bootstrap interval 0.0026 to 0.0075. Falcon alone +0.0033 (band plus or minus 0.0033, p 0.051, borderline), gemma alone +0.0070 (clear).
- **The rise is the W32 dip recovering, not a climb.** Mean of coders: W23 and W24 together 0.513 (n=118), W32 to W34 0.440 (n=192), W35 to W45 0.577 (n=703). From W35 on the slope is null for the pooled mean (-0.0013, interval -0.0063 to +0.0038), null for falcon, and slightly negative for gemma (-0.0051, interval -0.0095 to -0.0006).
- **Confound I cannot remove.** The author model changed: `core/model_client.py` comments say qwen3-du or qwen2.5 before 06-19, gemma4:e4b from 06-19 to 08-20 (so W32 and W33 and most of W34), qwen3.5:9b after 08-20. [inferred from those code comments; I did not check per-call telemetry.] The dip sits in the gemma4:e4b weeks and the recovery coincides with the switch to qwen3.5. Gemma-26B coding gemma4:e4b text is same-family for W32 to W34 too; falcon is different-family everywhere, and falcon shows the same dip (0.32 to 0.37 in W32 and W33 against 0.57 in W23).
- Thought length also grows (mean 150 characters in June to 250 to 280 from W34); agency vs length Spearman is 0.10 (falcon) and 0.13 (gemma): small, not the explanation.
- Communion (not pre-registered) climbs the same way, 0.17 to 0.61 (falcon) and 0.27 to 0.62 (gemma), so "agency rises" and "connection rises" are not separable here.

## 4. What this means

1. The coder as built reads this text without saturating, which is the one thing the T4 path could not do. It is a rough, noisy second reader: two different families agree about half the rank order, one repeats itself at 0.75, the other at 0.89.
2. The Adler claim (a rise from the river weeks) is not supported or refuted: the river weeks are one author model, the following weeks another, and from the second author's stable stretch on the curve is flat. A pass needed a coder that agrees at 0.6; this one does not quite.
3. Falcon is the weak coder (omits scores, repeats at 0.75, scores book-note text at 0.53). The agency curve from gemma alone is the cleaner reading, and it is the one that is same-family for three weeks.
4. Nothing here changes Du. No pulse line is built.

## 5. Not verified

Author model by week is inferred from code comments. The self-stance regex is broad (about 52 percent of all thoughts) and is a selection I made; per-week pool sizes differ (447 to 4,179 post-June). Sampling is 70 a week, not 150. The reply `reasoning` text and the raw replies are stored per row but I read only a handful.
