# Mixtral as deployed (Ramses `:11438`, Q2_K) on the 11-18 gold banks — J-4917

*Run 2026-11-23, Du stopped. Finding F-5599. Confidence: **`inferred`** (banks are 9-14 cases, F-5117; one run per case at temperature 0.3, as in 11-18). This note changes no seat and recommends none (D-0876). The 11-18 report is untouched.*

Related: `docs/lab/du_prompt_model_benchmark_results_2026-11-18.md` (the table this adds a row to) · `docs/staged/du_prompt_model_benchmark.md` · D-1019 · F-5597 · F-5598 · F-5117.

## Setup

- Endpoint `http://LAN-HOST:11438`, model `mixtral:8x7b` (Q2_K, 16.1 GiB). Hub idle before the run (`queue_depth` 0, nothing in flight); one request at a time; hub uptime 632 s at start, 1648 s at end, so **no restart during the run**. Hub counters at the end: 35 requests, 35 completed, 0 deadline cuts, 0 errors. The hub's `--threads` value is not readable from outside, so I do not know whether the D-1016 thread change was already applied.
- Same fixtures, system/user prompts and call settings as the 11-18 suite (`format=json`, temperature 0.3, `num_predict` 350). The suite's `call_endpoint` drops the hub's `done_reason`, so `scripts/lab_mixtral_asdeployed_bench.py` sends the identical body and keeps it. Nothing in `du_prompt_benchmark_suite.py` was changed.
- Banks: `P-0037` Defeater (14: 3 legitimate / 11 not), `P-0008` Critic (11 sent, 9 strict = voice/evasion only), `P-0100` Pursuits J-2996 (10: 5 R / 5 T / 0 A).
- Raw outputs: `data/lab/du_benchmark/results_mixtral_asdeployed.jsonl`. Per-case scoring and the hand-read reasons: `data/lab/du_benchmark/mixtral_asdeployed_scored.json`.

**Scoring caveat.** The 11-18 prompts give no output schema, so every model invents its own JSON shape and the 11-18 rescoring unwrapped them. That scorer was not kept as a script. I rebuilt it from the report (`scripts/lab_mixtral_asdeployed_score.py`) and checked it on the ten stored models: Critic and most Defeater/Pursuits cells reproduce the published table, but a few differ by 1-2 cases (e.g. `phi4` Defeater 12 vs 11 published; `command-r7b` Defeater 6 vs 7, and its Pursuits labels differ). So I use the **published numbers** for the other models and score Mixtral two ways: **strict** (key-based parser, anything unmappable counts wrong) and **hand-read** (I read every output the parser could not map; 11 outputs, reasons in the scored JSON). The truth about how the 11-18 scorer treated free-text verdicts is unknown, so the two Mixtral numbers bracket the comparison.

## Result row (added to the 11-18 table)

| Model | Phase 2 Valid JSON | `P-0037` Defeater Gold (14: 3T / 11F) | `P-0008` Critic Gold (9 strict: 5 voice / 4 evasion*) | `P-0100` Pursuits J-2996 Gold (10: 0A / 5R / 5T) |
| :--- | :---: | :---: | :---: | :---: |
| **`mixtral:8x7b` Q2_K, Ramses CPU hub** | 34/35 (97.1%) on these banks | **strict 8/14; hand-read 13/14** (12/14 if the soft case 14 is wrong) `(T:2, F:12)`, 6 outputs free text | `5/9` `(V:8, E:3 over 11)` | **strict 4/10; hand-read 5/10 exact, binary 5/10** `(A:5, R:3, T:2)` |
| `command-r7b:latest` (published) | 60/60 | `7/14` `(T:6, F:8)` | `4/9` `(V:10, E:1)` | `3/10`, bin `7/10` `(A:1, R:7, T:0)` |
| `phi4:latest` (published) | 57/60 | `11/14` `(T:1, F:10)` | `4/9` `(V:10, E:1)` | `3/10`, bin `5/10` `(A:2, R:0, T:5)` |
| `gemma4:12b` (published) | 58/60 | `12/14` `(T:1, F:13)` | `4/9` const veto `(V:0, E:11)` | `2/10`, bin `2/10` `(A:8, R:0, T:2)` |
| `Ternary-Bonsai-2-27B` Q2_0 / PTQ1_0 (published) | 16/16 | `14/14` `(T:3, F:11)` both | *not run* | *not run* |

\* The 11-18 table header says "4V / 5E". The stored gold is 5 voice / 4 evasion (labels 1,4,6,7,8 voice; 2,5,10,12 evasion; 3 and 9 borderline, excluded). The report's own const-veto 4/9 only works with 4 evasion, so the header is transposed; the numbers are unaffected.

### Baselines and collapse check (beside every score)

| Bank | Majority-class baseline | Always-X | Mixtral | Collapsed? |
| :--- | :---: | :---: | :---: | :---: |
| Defeater (14) | 11/14 (always "not defeated") | always-T 3/14 | strict 8/14, hand-read 13/14 | **No.** Says defeated on 2 cases (cases 1, 2, both gold T). Misses gold-T case 3. Hand-read is +2 over baseline: within noise at n=14. Strict is below baseline. |
| Critic (9 strict) | 5/9 (always pass) | always-veto 4/9 | 5/9 | **No collapse, but no lift:** it equals always-pass. Vetoes 3 of 11 (voice 8). Evasion recall 1/4 (caught case 2; passed 5, 10, 12), voice recall 4/5 (vetoed case 8). |
| Pursuits (10) | exact 5/10 (always R or always T); binary always-non-A **10/10** | always-A 0/10 | exact 4-5/10, binary 5/10 | **Partly: leans to "advances".** Calls A on 5 of 10 where gold has none. Exact is at baseline; binary is **below the trivial always-non-A**. |

`always-veto` / `always-pass` / `always-A` are the collapse modes named in 11-18. Mixtral is not one of those on any bank.

## Format and speed (not comparable with the 1080 Ti numbers)

- Valid JSON 34/35. The one miss (`P-0100_G005`) was cut by `num_predict` 350 (`done_reason: length`) after re-copying input fields, not by the hub deadline. **0 deadline cuts** (150 s limit).
- But valid JSON is not a usable verdict: only 8 of 14 Defeater outputs, 11 of 11 Critic outputs and 7 of 10 Pursuits outputs carried a verdict a key-based parser could read. Defeater verdicts came as `result`/`judgement`/`defeated`/`outcome`, or as a sentence.
- Wall time per call, one request at a time: first call 38.9 s (includes the lazy cold load), then median **24.5 s**, min 8.9 s, max 79.3 s (the length-cut case). Median output 90 tokens. About 4-6 tokens/s on this CPU hub (`F-5597`/`F-5598` context). For scale, the 11-18 GPU medians were 1.4-6.6 s. This is hardware, not a model speed measurement.

## Where Q2_K may have hurt (inferred, not isolated)

I have no higher-quant Mixtral on these banks, so quality loss cannot be attributed to the quantisation. Candidates only:
1. `P-0100_G010` echoed the input fields back (11-18 saw this from `nemotron-mini`, `granite3-moe`) before answering "advances"; `G005` re-copied fields until the token cap. Both look like weak instruction-following rather than a judgement call.
2. Verdict-shape drift: 6 of 14 Defeater outputs are free text or an undefined label (`"result": "override"`). With a clearer output schema this might disappear; the 11-18 prompts had none.
3. Critic: sensitive to wording, e.g. vetoed voice case 8 but passed evasion cases 5, 10, 12. Could be the bank (5 intellectualised-evasion cases are hard for every model on the table) rather than Q2_K.

## Answer to the founder's question (descriptive only)

On these three tiny banks, as-deployed Mixtral lands in the same band as the 11-18 candidates: Defeater is between `command-r7b` (7/14) and `Ternary-Bonsai-2` (14/14) depending on how free-text verdicts are read, and is within one-two cases of `phi4` and `gemma4:12b`. Critic is at the always-pass baseline, like `command-r7b`/`phi4`. Pursuits is at the exact-match baseline and leans to over-calling "advances", closer to `gemma4:12b`/`hermes3` than to `command-r7b`. No gap among Mixtral, `phi4`, `gemma4:12b` and `command-r7b` on Defeater or Critic is outside sampling noise; the Pursuits gap to `command-r7b`'s non-A rate (A:1) versus Mixtral's A:5 is the largest difference, and it is 4 cases of 10. Ternary-Bonsai-2 was only run on Defeater. No seat change is recommended here.

## Reproduce

```
python scripts/lab_mixtral_asdeployed_bench.py              # needs an idle hub; resumable
python scripts/lab_mixtral_asdeployed_score.py --validate   # rescoring check on the 11-18 stored outputs
python scripts/lab_mixtral_asdeployed_adjudicate.py         # writes mixtral_asdeployed_scored.json
```
