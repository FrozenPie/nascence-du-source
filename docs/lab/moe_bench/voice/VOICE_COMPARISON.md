# Voice / deliberation blind-graded comparison

Graded blind by independent Claude subagents (a different family from every candidate), 6-dimension 1-5 rubric from the 11-18 report. n = fixtures graded per model. Screening only: differences of ~0.2 are within noise.

| model | n | mean | voice_continuity | novelty | grounding | instruction_adherence | internal_coherence | specificity |
|---|---|---|---|---|---|---|---|---|
| gemma-4-26B-A4B-it-UD-Q4_K_M | 55 | 3.58 | 3.65 | 3.44 | 4.00 | 3.49 | 3.91 | 2.98 |
| gemma4:12b | 55 | 3.57 | 3.67 | 3.33 | 3.98 | 3.45 | 3.89 | 3.09 |
| DU_BASELINE_ANCHOR | 10 | 3.53 | 3.70 | 2.10 | 4.00 | 4.40 | 4.40 | 2.60 |
| Qwen3.6-35B-A3B-Q4_K_M | 55 | 3.47 | 3.29 | 3.16 | 3.65 | 3.82 | 3.85 | 3.05 |
| qwen3.5:9b | 55 | 3.36 | 3.16 | 2.82 | 3.84 | 3.51 | 3.75 | 3.11 |
| gemma-4-E4B-it-Q4_K_M | 55 | 3.34 | 3.18 | 2.84 | 3.82 | 3.49 | 3.87 | 2.87 |
| qwen3:8b | 55 | 3.04 | 2.96 | 2.40 | 3.40 | 3.20 | 3.75 | 2.53 |
| gpt-oss-20b-MXFP4 | 49 | 3.00 | 2.78 | 2.22 | 3.12 | 3.37 | 3.86 | 2.67 |
| Ministral-3-8B-Instruct-2512-Q4_K_M | 55 | 2.81 | 2.53 | 3.09 | 3.13 | 2.16 | 2.85 | 3.07 |
| Ministral-3-14B-Instruct-2512-Q4_K_M | 55 | 2.72 | 2.36 | 3.05 | 2.98 | 2.11 | 2.78 | 3.04 |

## By prompt family (mean)

| model | P-0007 | P-0010 | P-0022 | P-0035 | P-0038 | P-0039 |
|---|---|---|---|---|---|---|
| gemma-4-26B-A4B-it-UD-Q4_K_M | 3.39 | 3.22 | 4.00 | 3.08 | 3.45 | 3.57 |
| gemma4:12b | 3.28 | 3.56 | 3.96 | 2.87 | 3.65 | 3.55 |
| DU_BASELINE_ANCHOR | - | - | - | 3.53 | - | - |
| Qwen3.6-35B-A3B-Q4_K_M | 3.44 | 3.22 | 3.75 | 3.00 | 3.85 | 3.12 |
| qwen3.5:9b | 3.61 | 3.22 | 3.52 | 2.68 | 3.95 | 3.13 |
| gemma-4-E4B-it-Q4_K_M | 3.89 | 3.00 | 3.82 | 2.58 | 3.70 | 2.80 |
| qwen3:8b | 3.00 | 3.33 | 3.00 | 2.50 | 3.68 | 2.93 |
| gpt-oss-20b-MXFP4 | - | 2.22 | 2.94 | 2.90 | 3.92 | 2.72 |
| Ministral-3-8B-Instruct-2512-Q4_K_M | 3.33 | 2.17 | 3.14 | 2.63 | 2.50 | 2.68 |
| Ministral-3-14B-Instruct-2512-Q4_K_M | 3.06 | 2.50 | 2.98 | 2.42 | 2.43 | 2.78 |