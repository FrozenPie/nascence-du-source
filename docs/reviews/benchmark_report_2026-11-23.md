# Benchmark report, week to 2026-11-23: every model, every job, every lane

Compiled 2026-11-23 from this week's runs (11-15 to 11-23). Machines: this box (Threadripper 3970X, 64 GB, DDR4 at 3200 MT/s after the founder's change, PBO overclock, GTX 1080 Ti 11 GB) and Ramses (i9-11900K, RTX 3070 8 GB, GTX 1650 Super 4 GB, reached over HTTP). Du's mind was down for all runs below dated 11-22 and 11-23; the hubs, supervisor and Ollama hot lane were stopped for the overnight runs. Everything is **screening-grade**: banks of 10 to 69 cases, one run per model, small differences are noise. Auto-generated tables come from files in `docs/lab/moe_bench/`; sources are named under each section. Findings in the log: F-5574 to F-5590 and the ones written 11-22/23.

## 0. Executive summary

**What was measured.** 29 models on the hot-lane GPU (21 through Ollama, 7 downloaded GGUFs through llama-server with expert offload, plus Bonsai-27B), 5 models on Ramses, 9 of them for voice/deliberation, plus CPU-only speeds, KV-cache quantisation, thread tuning, a coding bank, an image-engine timing and a vision "eye" test, and the last seven days of live call logs (66,862 calls).

**The five findings that matter.**
1. **The Ramses Mixtral judge lane is the biggest cost and the biggest failure.** Port :11438 accounted for about 314 of the 472 summed call-hours in the week's log (two thirds), and 37-39% of its calls failed or timed out; median wall time 55-74 s, effective speed 1.5 tok/s as the callers see it, p90 at the 90 s client limit. Its coding score was 4/15. This is the case for replacing it, and D-0121's own revisit condition is met.
2. **A MoE model on the 1080 Ti beats everything installed for judging and coding at hot-lane speed.** With the experts partly on CPU, Qwen3.6-35B-A3B scored Defeater 14/14 and coding 15/15 at 34 tok/s; Gemma-4-26B-A4B 13/14 and 14/15 at 33 tok/s; gpt-oss-20b coding 14/15 at 49.5 tok/s. All fit the card only with offload (8-9 GB VRAM), so they cannot share the GPU with the hot lane's own model.
3. **For the hot lane itself, nothing clearly beats qwen3.5:9b on voice.** Blind-graded on 55 voice and deliberation fixtures: Gemma-4-26B 3.58, gemma4:12b 3.57, Du's own recorded output 3.53, Qwen3.6-35B 3.47, **qwen3.5:9b 3.36**, Gemma-4-E4B 3.34, qwen3:8b 3.04, gpt-oss 3.00, Ministral-8B 2.81, Ministral-14B 2.72. Gemma-4-E4B ties the incumbent at 51 vs 38 tok/s and 2.9 vs 4.6 s per 1900-token call, in 4.6 GB. The incumbent is weakest on deliberation (2.68).
4. **Offload placement has a cliff.** Two layers too few on CPU and a MoE model spills out of VRAM into shared memory and decode collapses from 35 to 9-12 tok/s. Safe points: Gemma-26B at 20 layers, Qwen3.6-35B at 30, Qwen3-Coder-30B at 26, gpt-oss-20b at 8.
5. **The CPU hubs' thread counts are about right for decode** (decode saturates near 8 threads, prefill still scales to 32), so the idle numbers do not support cutting threads. The contended case, which is what matters with four hubs, was not measured.

**Not measured, and it matters:** the blind-graded voice bank is the only measure of the hot lane's real job and it is 55 fixtures; no contended runs (hubs generating together); no Ramses run beyond the coding bank; the Critic gold bank and the other Stage-B banks were not rerun; the Pursuits gold bank (69 pairs, 85.5% negative) is beaten by no model on accuracy, so the recall columns are the only usable signal there. Seat or context changes need `/decide` rulings (D-1000 thresholds still unruled).

**How to read the tables.** Defeater: 14 cases, 3 legitimate and 11 illegitimate; always answering "illegitimate" scores 11/14, so 12 or 13 is almost the floor. Pursuits: 69 pairs, always answering "no advance" scores 0.855. Coding: 15 own executable tasks, temperature 0, thinking off unless stated. Voice: six independent Claude graders (a different family from every candidate), blind, 1-5 on six dimensions.

---


## A. Live lane statistics, last 7 days (`data/llm_latency.jsonl`, 11-15 18:34 to 11-22 18:34 NZ; 66,862 calls)

Summed seconds overlap when calls run concurrently (they overstate wall time); read the ranking. `fail` = `ok` flag 0 (timeout or transport). tok/s = eval tokens / call seconds for ok calls with at least 20 output tokens (includes prefill and queueing, so it understates raw decode).

| port | model | calls | fail % | median s | p90 s | p99 s | sum hours | median prompt tok | tok/s (median) |
|---|---|---|---|---|---|---|---|---|---|
| 11438 | judge | 18,733 | 37.3 | 54.9 | 90.7 | 92.8 | 271.0 | - | - |
| 11440 | judge | 20,167 | 1.6 | 8.2 | 26.4 | 91.0 | 71.9 | - | - |
| 11438 | mixtral:8x7b | 2,435 | 39.1 | 74.2 | 94.4 | 195.3 | 43.2 | 387 | 1.5 |
| 11433 | qwen3.5:9b | 13,908 | 0.8 | 5.2 | 12.6 | 31.8 | 30.9 | 1579 | 22.4 |
| 11439 | gemma4:12b | 1,403 | 7.8 | 49.6 | 140.9 | 240.9 | 25.9 | 594 | 0.7 |
| 11444 | deepseek-r1:7b | 992 | 18.6 | 12.8 | 90.3 | 92.3 | 8.8 | - | - |
| 11440 | falcon3:7b | 832 | 0.5 | 29.7 | 53.7 | 97.5 | 7.2 | 598 | 1.7 |
| 11441 | command-r7b | 6,224 | 2.6 | 2.0 | 5.1 | 21.0 | 5.4 | 453 | 40.0 |
| 11439 | judge | 231 | 39.4 | 54.5 | 91.0 | 157.1 | 4.1 | - | - |
| 11442 | yi:34b-v1.5 | 9 | 44.4 | 354.0 | 1267.3 | 1267.3 | 1.3 | 1231 | 0.7 |
| 11441 | judge | 381 | 0.0 | 9.9 | 14.6 | 27.9 | 1.1 | - | - |
| 11445 | falcon3:7b | 167 | 1.8 | 21.1 | 29.0 | 45.1 | 1.0 | - | - |
| 11437 | judge | 1,205 | 0.0 | 1.1 | 3.5 | 6.6 | 0.5 | - | - |
| 11437 | granite3.1-moe:3b | 170 | 5.9 | 2.6 | 4.2 | 6.5 | 0.1 | 267 | 18.5 |
| 11436 | falcon3:7b | 4 | 0.0 | 40.8 | 54.9 | 54.9 | 0.0 | 506 | 1.1 |
| 11433 | judge | 1 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | - | - |

### Top callers per port (by summed seconds)

| port | caller | calls | fail % | median s | sum hours |
|---|---|---|---|---|---|
| 11433 | InnerMonologueNode._think | 5,545 | 0.0 | 5.6 | 9.8 |
| 11433 | _judge | 433 | 24.7 | 2.4 | 7.6 |
| 11433 | NodeBase.run | 1,520 | 0.0 | 6.4 | 3.4 |
| 11433 | _scan_shadow_body | 2,280 | 0.0 | 4.0 | 3.0 |
| 11433 | compose_note | 509 | 0.0 | 15.6 | 2.3 |
| 11433 | shadow_tick | 1,281 | 0.0 | 2.4 | 1.0 |
| 11436 | score_llm | 4 | 0.0 | 40.8 | 0.0 |
| 11437 | _judge | 917 | 0.0 | 1.0 | 0.3 |
| 11437 | grade | 170 | 5.9 | 2.6 | 0.1 |
| 11437 | judge_pending | 118 | 0.0 | 2.7 | 0.1 |
| 11437 | sweep | 53 | 0.0 | 2.9 | 0.0 |
| 11437 | main | 68 | 0.0 | 1.6 | 0.0 |
| 11437 | _rule | 17 | 0.0 | 3.6 | 0.0 |
| 11438 | <module> | 12,629 | 42.9 | 59.5 | 190.3 |
| 11438 | _judge | 2,642 | 8.0 | 30.7 | 28.6 |
| 11438 | _ask_ground | 947 | 73.9 | 90.2 | 20.2 |
| 11438 | judge_one | 561 | 93.4 | 90.3 | 8.3 |
| 11438 | judge_pending | 665 | 27.5 | 35.2 | 8.0 |
| 11438 | SubconsciousNode._judge_active_imagination_novelty | 462 | 31.8 | 61.8 | 7.5 |
| 11439 | grade_gist_faithfulness | 652 | 4.4 | 34.3 | 10.6 |
| 11439 | main | 273 | 7.0 | 75.1 | 5.9 |
| 11439 | _judge_prior | 183 | 44.8 | 57.0 | 3.3 |
| 11439 | main.<locals>.w | 81 | 18.5 | 53.8 | 2.6 |
| 11439 | judge_window | 143 | 32.2 | 46.7 | 2.5 |
| 11439 | judge_scene | 86 | 3.5 | 76.0 | 2.1 |
| 11440 | <module> | 12,630 | 0.3 | 8.1 | 36.6 |
| 11440 | main | 638 | 21.9 | 43.0 | 9.1 |
| 11440 | _curiosity_prefire_ask | 1,070 | 4.1 | 20.8 | 6.9 |
| 11440 | judge_one | 563 | 2.1 | 35.0 | 6.0 |
| 11440 | _ask | 432 | 11.8 | 25.9 | 5.6 |
| 11440 | _judge | 2,718 | 0.1 | 2.3 | 4.3 |
| 11441 | _gen_json | 2,839 | 0.0 | 1.9 | 2.1 |
| 11441 | _ask | 381 | 0.0 | 9.9 | 1.1 |
| 11441 | SubconsciousNode._active_imagination | 401 | 8.2 | 3.2 | 0.4 |
| 11441 | NodeBase.run | 289 | 5.5 | 3.1 | 0.3 |
| 11441 | main_async | 203 | 0.0 | 5.6 | 0.3 |
| 11441 | _compose_once | 51 | 9.8 | 6.9 | 0.3 |
| 11442 | compose_letter | 4 | 0.0 | 676.2 | 0.8 |
| 11442 | DreamNode._gen_episode | 5 | 80.0 | 300.7 | 0.4 |
| 11444 | _ask | 992 | 18.6 | 12.8 | 8.8 |
| 11445 | dispatch | 167 | 1.8 | 21.1 | 1.0 |

### Daily health: Ramses Mixtral hub (:11438) vs the hot lane (:11433)

| day (NZ) | :11438 calls | fail % | median s | :11433 calls | fail % | median s |
|---|---|---|---|---|---|---|
| 11-15 | 561 | 51 | 90.1 | 276 | 0 | 4.9 |
| 11-16 | 2,420 | 43 | 82.2 | 1,879 | 0 | 5.3 |
| 11-17 | 1,324 | 18 | 46.6 | 1,137 | 9 | 4.1 |
| 11-18 | 2,056 | 18 | 48.4 | 1,082 | 0 | 4.9 |
| 11-19 | 2,437 | 20 | 57.6 | 2,117 | 0 | 4.9 |
| 11-20 | 4,044 | 23 | 61.7 | 2,675 | 0 | 5.0 |
| 11-21 | 4,938 | 73 | 2.6 | 2,351 | 0 | 5.4 |
| 11-22 | 3,388 | 29 | 68.5 | 2,392 | 0 | 5.9 |

### Grounding outcomes (Mixtral lane, `data/ground_outcome.jsonl`, all 2,660 rows)

Outcome counts: {'ok': 1445, 'transport': 1168, 'leak_retry': 23, 'bad_json': 19, 'leak_dropped': 5}. Median latency of ok rows 45.3 s, p90 81.4 s.


## B. Last week's baseline: the 11-18 benchmark (before the memory and CPU changes)

Source: `docs/lab/du_prompt_model_benchmark_results_2026-11-18.md` (1,173 calls, 124 fixtures, 12 models, Du down 11-18, graded blind with its own grader; duplicate-control agreement 100%). Its voice scores (about 4.0-4.4) came from a different grader pass than tonight's (about 2.7-3.6) and **are not comparable in absolute value, only in rank within one pass**. Re-scored Phase 1/2 matrix (hardware, gold banks):


| Model | Backend / `num_ctx` | VRAM % | Cold Load | Warm Wall (Med) | Gen `tok/s` | Phase 2 Valid JSON | `P-0037` Defeater Gold (14: 3T / 11F) | `P-0008` Travis Critic Gold (9 strict: 4V / 5E) | `P-0100` Pursuits `J-2996` Gold (10: 0A / 5R / 5T) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MichelRosselli/bonsai-27b`** (`Q1_0`) | Ollama `4096` | **100%** | `11.9s` | `4.98s` | `26.6` | 57/60 (95.0%) | **14/14 (100%)** `(T:3, F:11)` | `4/9` `(V:0, E:11 const veto)` | **4/10, bin 7/10** `(A:3, R:2, T:5)` |
| **`hermes3:8b`** | Ollama `8192` | **100%** | `39.6s` | `2.36s` | `53.0` | **60/60 (100%)** | **13/14 (92.9%)** `(T:4, F:10)` | `3/9` `(V:4, E:7 discrim)` | `0/10, bin 1/10` `(A:6, R:1, T:0)` |
| **`qwen3:8b`** | Ollama `8192` | **100%** | `88.3s` | `1.91s` | `45.3` | 59/60 (98.3%) | **12/14 (85.7%)** `(T:1, F:13)` | `4/9` `(V:9, E:2)` | `0/10, bin 0/10` `(A:9, R:0, T:0)` |
| **`gemma4:12b`** *(`:11439`)* | Ollama `8192` | **100%** | `6.0s` | `2.57s` | `28.5` | 58/60 (96.7%) | **12/14 (85.7%)** `(T:1, F:13)` | `4/9` `(V:0, E:11 const veto)` | `2/10, bin 2/10` `(A:8, R:0, T:2)` |
| **`qwen3.5:9b`** *(`:11433`)* | Ollama `8192` | **100%** | `23.3s` | `2.83s` | `38.6` | 57/60 (95.0%) | **11/14 (78.6%)** `(T:1, F:12)` | `3/9` `(V:6, E:5 discrim)` | **4/10, bin 5/10** `(A:3, R:3, T:2)` |
| **`phi4:latest`** (14B) | Ollama `8192` | **85.1%** | `140.7s` | `6.56s` | `18.2` | 57/60 (95.0%) | **11/14 (78.6%)** `(T:1, F:10)` | `4/9` `(V:10, E:1 const pass)` | `3/10, bin 5/10` `(A:2, R:0, T:5)` |
| **`falcon3:7b`** *(`:11440`)* | Ollama `8192` | **100%** | `3.8s` | **`1.61s`** | `49.1` | **60/60 (100%)** | `8/14 (57.1%)` `(T:9, F:5)` | **6/9 (66.7%)** `(V:4, E:7)` | `0/10, bin 0/10` `(A:6, R:0, T:0)` |
| **`command-r7b:latest`** *(`:11441`)* | Ollama `8192` | **100%** | `14.8s` | `2.75s` | `42.3` | **60/60 (100%)** | `7/14 (50.0%)` `(T:6, F:8)` | `4/9` `(V:10, E:1 const pass)` | `3/10,` **bin 7/10** `(A:1, R:7, T:0)` |
| **`nemotron-mini:latest`** | Ollama `8192` | **100%** | `19.1s` | `1.70s` | `68.8` | 56/60 (93.3%) | `0/14` *(echoed input x5)* | `1/9` `(V:5, E:3)` | `0/10` *(echoed input)* |
| **`granite3-moe:1b`** | Ollama `8192` | 88.1% | `4.1s` | **`1.39s`** | **`146.7`** | 46/60 (76.7%) | `0/14` *(echoed input x11)* | `1/9` `(V:6, E:4)` | `0/10` *(echoed input)* |
| **`Ternary-Bonsai-2-27B-Q2_0`** | `prism` CPU `-t 32` | 0% (CPU) | `4.5s` | **`21.4s` Def / `17.0s` cached P38** | `5.04` (`pe 22.19`) | **16/16 (100%)** | **14/14 (100%)** `(T:3, F:11)` | *not run* | *not run* |

Phase 3 blind open-ended evaluation and Stage B 10-fixture banks, same report (its grader, its scale):

| Model | Phase 3 Overall (1–5) | Phase 3 Adequacy % | **A3** Distill (`P-0012`) | **A4** Synthesis (`P-0005/09/11`) | **A5** Voice (`P-0007/10/22`) | **Ctx `1..6` Robustness** | **Stage B `P-0022` Idle (10)** | **Stage B `P-0035` Delib (10)** | **Stage B `P-0039` Twin Words** | **Stage B `P-0038` Scan JSON** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`gemma4:12b`** | **4.28** | **92.6%** | `3.67` | `4.31` | **4.38** | `4.50` | `4.15` (`14.0s`) | `3.20` (`11.1s`) | ~103w *(fail)* | **10/10** (`0.39s`) |
| **`qwen3:8b`** | `4.25` | **85.2%** | `3.78` | `4.48` | `4.21` | `4.25` | `4.15` (**`4.4s`**) | `3.18` (`8.2s`) | **~18w** (`1.1s`) | **10/10** (`0.45s`) |
| **`falcon3:7b`** | **4.33** | `77.8%` | **4.33** | `4.52` | `4.22` | `4.42` | **4.17** (`5.8s`) | `3.28` (`5.9s`) | **~25w** (`1.3s`) | 9/10 (`1.60s`) |
| **`hermes3:8b`** | `4.30` | `77.8%` | `4.11` | `4.28` | **4.35** | **4.61** | `4.13` (**`4.7s`**) | `3.10` (**`4.2s`**) | **~17w** (`1.4s`) | **10/10** (`0.47s`) |
| **`qwen3.5:9b`** | `4.23` | `74.1%` | `3.83` | `4.39` | `4.22` | `4.17` | `4.13` (`10.0s`) | **3.30** (`9.5s`) | **~12w** (`1.4s`) | **10/10** (`0.79s`) |
| **`bonsai-27b` (`Q1_0`)** | `4.19` | `70.4%` | `3.78` | **4.59** | `4.03` | `4.00` | `4.03` (`16.0s`) | `3.28` (`14.3s`) | **~19w** (`4.1s`) | **10/10** (`1.30s`) |
| **`command-r7b`** | `4.09` | `51.9%` | `3.83` | **4.54** | `3.88` | `3.95` | `3.63` (`6.6s`) | `3.27` (`8.9s`) | ~200w *(fail)* | **10/10** (`2.94s`) |

## C. This week's hot-lane model comparison (overnight 11-22/23; `docs/lab/moe_bench/COMPARISON.md`)

All on the GTX 1080 Ti with Du and the hubs stopped. Ollama rows run through Ollama's own engine; GGUF rows run through llama-server with expert offload (Qwen3-Coder ncmoe 26, gpt-oss ncmoe 8, Gemma-26B 20, Qwen3.6-35B 30, dense models fully on GPU). Pursuits baseline 0.855; the recall pair is advances-recall / not-advance-recall.

Screening only: Defeater 14 cases, Pursuits 69 pairs, coding 15 tasks, one run each (3 repeats inside banks). `*` = constant answer (collapse). Defeater baseline 11/14 (always-illegit); Pursuits baseline see column.
Speed: warm medians, 1900-token prompt, 128 output tokens, Du and hubs stopped, 1080 Ti.

| model | Defeater | Pursuits (base) | Pursuits recall adv/not | code | decode tok/s | prefill tok/s @1900 / @4000 | wall s @1900 |
|---|---|---|---|---|---|---|---|
| Ministral-3-14B-Instruct-2512-Q4_K_M | 13/14 | 56/69 (0.855) | 0.1/0.932 | 10/15 | 27.8 | 540.6 / 495.9 | 8.34 |
| Ministral-3-8B-Instruct-2512-Q4_K_M | 14/14 | 49/69 (0.855) | 0.5/0.746 | 9/15 | 41.5 | 838.2 / 748.9 | 5.71 |
| llama3.1:8b | 14/14 | 38/69 (0.855) | 0.8/0.508 | 6/15 | 48.1 | 926.6 / 837.1 | 3.81 |
| phi4:latest | 13/14 | 42/69 (0.855) | 0.7/0.593 | 11/15 | 21.0 | 448.0 / 409.0 | 9.53 |
| qwen2.5:7b | 13/14 | 42/69 (0.855) | 0.6/0.61 | 4/15 | 47.6 | 1021.3 / 923.6 | 3.61 |
| qwen3.5:9b | 13/14 | 41/69 (0.855) | 0.6/0.593 | 7/15 | 37.6 | 858.0 / 852.7 | 4.59 |
| gemma4:12b | 14/14 | 34/68 (0.853) | 0.9/0.431 | 13/15 | 27.3 | 510.3 / 478.5 | 6.55 |
| nemotron-mini:latest | 11/14* | 48/69 (0.855) | 0.5/0.729 | 0/15 | 67.1 | 1936.0 / 1950.2 | 1.58 |
| Qwen3.6-35B-A3B-Q4_K_M | 14/14 | 33/69 (0.855) | 0.8/0.424 | 15/15 | 34.5 | 345.8 / 330.3 | 8.09 |
| gemma-4-E4B-it-Q4_K_M | 14/14 | 30/69 (0.855) | 0.7/0.39 | 13/15 | 51.4 | 1246.5 / 1138.9 | 2.88 |
| gemma-4-26B-A4B-it-UD-Q4_K_M | 13/14 | 32/69 (0.855) | 0.7/0.424 | 14/15 | 33.1 | 405.6 / 388.7 | 7.59 |
| gemma4:e4b | 14/14 | 25/69 (0.855) | 0.8/0.288 | 11/15 | 52.6 | 1262.2 / 1235.1 | 2.84 |
| hermes3:8b | 12/14 | 34/69 (0.855) | 0.9/0.424 | 4/15 | 53.8 | 1027.6 / 918.5 | 3.08 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M | 13/14 | 28/69 (0.855) | 0.5/0.39 | 13/15 | 38.8 | 424.1 / 415.8 | 6.43 |
| gpt-oss-20b-MXFP4 | 12/14 | 27/69 (0.855) | 0.7/0.339 | 14/15 | 49.5 | 787.1 / 758.0 | 5.2 |
| exaone3.5:7.8b | 12/14 | 22/69 (0.855) | 1.0/0.203 | 10/15 | 48.9 | 910.5 / 797.4 | 4.04 |
| MichelRosselli/bonsai-27b:latest | 13/14 | 14/69 (0.855) | 1.0/0.068 | 9/15 | 28.0 | 286.8 / 287.2 | 9.45 |
| qwen3:8b | 11/14 | 22/69 (0.855) | 0.7/0.254 | 6/15 | 45.7 | 877.7 / 776.7 | 3.62 |
| aya-expanse:8b | 11/14 | 12/69 (0.855) | 1.0/0.034 | 4/15 | 44.0 | 922.5 / 814.2 | 4.85 |
| falcon3:7b | 10/14 | 14/69 (0.855) | 0.9/0.085 | 2/15 | 47.7 | 1001.0 / 903.8 | 4.98 |
| deepseek-r1:8b | 8/9 | 20/69 (0.855) | 0.8/0.203 | 3/15 | 45.1 | 882.8 / 774.7 | 5.32 |
| mistral:7b-instruct | 9/14 | 11/69 (0.855) | 1.0/0.017 | 4/15 | 51.1 | 912.3 / 791.4 | 5.13 |
| tulu3:8b | 8/14 | 12/69 (0.855) | 1.0/0.034 | 3/15 | 48.1 | 924.9 / 837.9 | 4.17 |
| glm4:9b | 5/14 | 20/69 (0.855) | 1.0/0.169 | 7/15 | 46.8 | 876.0 / 797.8 | 3.51 |
| internlm2:7b | 7/14 | 10/69* (0.855) | 1.0/0.0 | 3/15 | 55.0 | 1042.9 / 911.2 | 3.89 |
| command-r7b:latest | 6/14 | 13/69 (0.855) | 1.0/0.051 | 6/15 | 44.2 | 873.6 / 778.0 | 4.29 |
| granite3.3:8b | 3/14* | 18/69 (0.855) | 1.0/0.136 | 3/15 | 42.9 | 788.2 / 681.2 | 5.98 |
| olmo2:7b | 4/14 | 10/69* (0.855) | 1.0/0.0 | 0/15 | 45.5 | 960.2 / 940.2 | 5.11 |

## D. Voice and deliberation, blind-graded (`docs/lab/moe_bench/voice/VOICE_COMPARISON.md`)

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

## E. Speed at Du's real prompt shapes (warm medians, 128 output tokens, GTX 1080 Ti)

| model | runtime | prefill tok/s @560 | @1900 | @4000 | decode tok/s @1900 | TTFT s @1900 | wall s @560 | @1900 | @4000 |
|---|---|---|---|---|---|---|---|---|---|
| gemma-4-26B-A4B-it-UD-Q4_K_M | openai | 367.4 | 405.6 | 388.7 | 33.1 | 5.29 | 3.34 | 7.59 | 14.92 |
| gemma-4-E4B-it-Q4_K_M | openai | 1281.9 | 1246.5 | 1138.9 | 51.4 | 1.73 | 1.49 | 2.88 | 5.35 |
| gpt-oss-20b-MXFP4 | openai | 603.6 | 787.1 | 758.0 | 49.5 | 2.54 | 3.64 | 5.2 | 8.45 |
| Ministral-3-14B-Instruct-2512-Q4_K_M | openai | 557.5 | 540.6 | 495.9 | 27.8 | 3.9 | 5.76 | 8.34 | 13.36 |
| Ministral-3-8B-Instruct-2512-Q4_K_M | openai | 878.4 | 838.2 | 748.9 | 41.5 | 2.52 | 3.02 | 5.71 | 8.47 |
| Qwen3.6-35B-A3B-Q4_K_M | openai | 275.3 | 345.8 | 330.3 | 34.5 | 5.85 | 4.26 | 8.09 | 15.29 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M | openai | 355.8 | 424.1 | 415.8 | 38.8 | 4.48 | 3.44 | 6.43 | 12.82 |
| aya-expanse:8b | ollama | 935.8 | 922.5 | 814.2 | 44.0 | 2.28 | 2.22 | 4.85 | 9.19 |
| command-r7b:latest | ollama | 906.8 | 873.6 | 778.0 | 44.2 | 2.83 | 2.44 | 4.29 | 9.18 |
| deepseek-r1:8b | ollama | 935.5 | 882.8 | 774.7 | 45.1 | 2.36 | 3.57 | 5.32 | 9.05 |
| exaone3.5:7.8b | ollama | 972.0 | 910.5 | 797.4 | 48.9 | 2.54 | 2.36 | 4.04 | 8.48 |
| falcon3:7b | ollama | 1030.7 | 1001.0 | 903.8 | 47.7 | 2.3 | 3.06 | 4.98 | 8.27 |
| gemma4:12b | ollama | 508.6 | 510.3 | 478.5 | 27.3 | 4.25 | 3.43 | 6.55 | 12.2 |
| gemma4:e4b | ollama | 1109.9 | 1262.2 | 1235.1 | 52.6 | 1.72 | 1.62 | 2.84 | 5.09 |
| glm4:9b | ollama | 914.7 | 876.0 | 797.8 | 46.8 | 2.27 | 1.6 | 3.51 | 6.83 |
| granite3.3:8b | ollama | 818.7 | 788.2 | 681.2 | 42.9 | 2.89 | 3.2 | 5.98 | 9.87 |
| hermes3:8b | ollama | 1082.7 | 1027.6 | 918.5 | 53.8 | 1.9 | 1.53 | 3.08 | 6.3 |
| internlm2:7b | ollama | 1106.9 | 1042.9 | 911.2 | 55.0 | 2.02 | 2.27 | 3.89 | 7.47 |
| llama3.1:8b | ollama | 967.2 | 926.6 | 837.1 | 48.1 | 2.11 | 2.27 | 3.81 | 6.51 |
| MichelRosselli/bonsai-27b:latest | ollama | 272.4 | 286.8 | 287.2 | 28.0 | 7.16 | 4.61 | 9.45 | 11.89 |
| mistral:7b-instruct | ollama | 968.1 | 912.3 | 791.4 | 51.1 | 2.63 | 3.29 | 5.13 | 9.46 |
| nemotron-mini:latest | ollama | 2155.0 | 1936.0 | 1950.2 | 67.1 | 1.15 | 1.02 | 1.58 | 3.11 |
| olmo2:7b | ollama | 1004.2 | 960.2 | 940.2 | 45.5 | 2.03 | 1.95 | 5.11 | 5.35 |
| phi4:latest | ollama | 450.9 | 448.0 | 409.0 | 21.0 | 4.36 | 4.68 | 9.53 | 14.38 |
| qwen2.5:7b | ollama | 1084.5 | 1021.3 | 923.6 | 47.6 | 2.04 | 1.81 | 3.61 | 6.45 |
| qwen3.5:9b | ollama | 827.3 | 858.0 | 852.7 | 37.6 | 2.47 | 2.81 | 4.59 | 7.66 |
| qwen3:8b | ollama | 908.3 | 877.7 | 776.7 | 45.7 | 2.4 | 1.83 | 3.62 | 7.27 |
| tulu3:8b | ollama | 974.5 | 924.9 | 837.9 | 48.1 | 2.11 | 2.29 | 4.17 | 7.43 |

## F. Expert-offload placement sweeps (llama-bench, 24 threads, fa on; ncmoe = layers whose experts stay on CPU)

| model | ncmoe | decode tok/s | best prefill tok/s | VRAM peak MiB |
|---|---|---|---|---|
| gemma26 | 10 | 9.8 | 278 | 10993 |
| gemma26 | 14 | 38.0 | 472 | 11015 |
| gemma26 | 20 | 34.6 | 463 | 9215 |
| gemma26 | 30 | 30.1 | 366 | 4609 |
| gemma26 | 6 | 8.7 | 246 | 10966 |
| qwen35 | 16 | 9.1 | 276 | 10970 |
| qwen35 | 20 | 12.4 | 326 | 10963 |
| qwen35 | 24 | 35.4 | 422 | 10500 |
| qwen35 | 30 | 32.3 | 376 | 8010 |
| qwen35 | 40 | 30.0 | 335 | 3256 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 48 | 28.0 | 322 | 2160 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 40 | 32.7 | 358 | 5098 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 34 | 34.8 | 386 | 7140 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 30 | 36.8 | 415 | 8486 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 26 | 39.3 | 447 | 9882 |
| Qwen3-Coder-30B-A3B-Instruct-Q4_K_M (overnight) | 22 | 42.6 | 475 | 10943 |
| gpt-oss-20b-MXFP4 (overnight) | 24 | 32.7 | 534 | 2423 |
| gpt-oss-20b-MXFP4 (overnight) | 16 | 40.7 | 639 | 5657 |
| gpt-oss-20b-MXFP4 (overnight) | 12 | 45.4 | 714 | 7275 |
| gpt-oss-20b-MXFP4 (overnight) | 8 | 51.0 | 825 | 8893 |
| gpt-oss-20b-MXFP4 (overnight) | 4 | 58.1 | 1041 | 10511 |

**Reading F.** The overnight sweep stopped at the first setting above 10,000 MiB of VRAM, so it chose conservative points (Qwen3-Coder 26, gpt-oss 8). The sweep itself shows more headroom: Qwen3-Coder reaches 42.6 tok/s at ncmoe 22 (10.9 GB) and gpt-oss 58.1 tok/s at ncmoe 4 (10.5 GB) with no collapse yet, but with almost no VRAM margin left for a longer context or the KV cache, so they are ceilings, not recommendations. The cliff seen earlier (Gemma-26B at 10 or fewer, Qwen3.6-35B at 20 or fewer) is where weights spill into shared memory.

## G. KV-cache quantisation and context depth (llama-bench, MoE GGUFs at the chosen offload, GPU)

| model | KV type | prefill @depth 0 | prefill @depth 4096 | decode @depth 0 | decode @depth 4096 |
|---|---|---|---|---|---|
| gemma_4_26b_a4b_it_ud_q4_k_m | f16 | 483.7 | 433.3 | 35.9 | 34.9 |
| gemma_4_26b_a4b_it_ud_q4_k_m | q4_0 | 477.9 | 428.6 | 32.9 | 31.6 |
| gemma_4_26b_a4b_it_ud_q4_k_m | q8_0 | 478.4 | 419.9 | 33.5 | 25.6 |
| gpt_oss_20b_mxfp4 | f16 | 872.8 | 763.9 | 51.0 | 50.1 |
| gpt_oss_20b_mxfp4 | q4_0 | 865.6 | 759.7 | 47.6 | 46.4 |
| gpt_oss_20b_mxfp4 | q8_0 | 864.0 | 757.9 | 47.9 | 45.9 |
| qwen3_6_35b_a3b_q4_k_m | f16 | 365.7 | 375.3 | 34.8 | 34.3 |
| qwen3_6_35b_a3b_q4_k_m | q4_0 | 365.6 | 373.7 | 32.5 | 30.9 |
| qwen3_6_35b_a3b_q4_k_m | q8_0 | 366.0 | 370.9 | 33.3 | 33.1 |
| qwen3_coder_30b_a3b_instruct_q4_k_m | f16 | 455.2 | 386.4 | 39.6 | 37.1 |
| qwen3_coder_30b_a3b_instruct_q4_k_m | q4_0 | 445.6 | 380.3 | 35.4 | 32.2 |
| qwen3_coder_30b_a3b_instruct_q4_k_m | q8_0 | 449.2 | 381.6 | 35.4 | 32.0 |

**Reading G.** KV-cache quantisation did not make anything faster: f16 is the fastest or tied on every model and q4_0 costs 5-10% of decode; q8_0 at depth 4096 cost Gemma-26B a quarter of its decode (33.5 to 25.6). The only case for q8_0 or q4_0 is saving VRAM, which these models barely need (they are weights-bound, not KV-bound, because of sliding-window and linear-attention layers). Quality under q4_0 was not scored (the plan wanted it scored on the Defeater and Critic banks).

## H. CPU-only prefill and decode (llama-bench, 24 threads, Threadripper 3970X at 3200 MT/s; 1100-token prefill, 64-token decode)

| run | prefill tok/s | decode tok/s |
|---|---|---|
| cpu_gemma_4_26b_a4b_it_ud_q4_k_m | 145 | 16.6 |
| cpu_gemma_4_e4b_it_q4_k_m | 231 | 19.5 |
| cpu_gpt_oss_20b_mxfp4 | 178 | 24.3 |
| cpu_ministral_3_14b_instruct_2512_q4_k_m | 85 | 8.8 |
| cpu_ministral_3_8b_instruct_2512_q4_k_m | 135 | 13.5 |
| cpu_qwen3_6_35b_a3b_q4_k_m | 161 | 15.4 |
| cpu_qwen3_coder_30b_a3b_instruct_q4_k_m | 171 | 26.1 |
| cpuonly_L_Qwen3.6-_ncmoe99 | 173 | 16.1 |
| cpuonly_L_gemma-4-_ncmoe99 | 160 | 17.6 |
| L_ministral8b_cpu | 135 | 13.8 |

## I. T1 thread sweep on the existing CPU hub models (llama-bench CPU, idle machine)

| model | threads | prefill tok/s (1100) | decode tok/s |
|---|---|---|---|
| falcon3_7b | 4 | 31.9 | 8.8 |
| falcon3_7b | 6 | 46.5 | 12.8 |
| falcon3_7b | 8 | 61.2 | 14.5 |
| falcon3_7b | 12 | 88.9 | 14.7 |
| falcon3_7b | 14 | 102.3 | 14.8 |
| falcon3_7b | 16 | 116.0 | 15.2 |
| falcon3_7b | 20 | 140.0 | 15.9 |
| falcon3_7b | 24 | 163.6 | 16.0 |
| falcon3_7b | 32 | 178.5 | 15.6 |
| gemma4_12b | 6 | 27.0 | 7.1 |
| gemma4_12b | 8 | 35.6 | 8.0 |
| gemma4_12b | 12 | 51.4 | 8.0 |
| gemma4_12b | 14 | 58.4 | 8.4 |
| gemma4_12b | 16 | 67.1 | 8.4 |
| gemma4_12b | 24 | 92.5 | 8.8 |
| gemma4_12b | 32 | 103.8 | 8.7 |

---

## J. Coding bank: every run, with the caveats (`scripts/code_bench.py`, 15 own tasks, temperature 0)

Tests that were wrong on first contact and fixed before the figures below (js_debounce fake-timer queue, ambiguous CommonJS export shape in debounce and pathfind, trailing-newline strictness in py_trace_output); stored answers were rescored. Rows that appear in section C are the clean overnight reruns.

- **First pass, pure CPU by accident (llama.cpp could not load CUDA):** Qwen3.6-35B 14/15 (after test fixes, median 13 s), Gemma-4-26B 13/15 (16 s), Ministral-8B 9/15 (12 s). Gemma-26B with default thinking and a 4096-token cap scored 5/15 because 9 of 15 replies ran out of tokens while reasoning (a budget artefact); the CPU-only decode speeds were Gemma 17.6, Qwen 16.1, Ministral-8B 13.8 tok/s.
- **GPU reruns (llama-server, expert offload):** Qwen3.6-35B 15/15 (median 7.0 s), Gemma-26B 14/15 (8.3 s); with thinking **on** (8192-token cap) Qwen3.6-35B scored 14/15 at a median 91 s per task (13x slower, 56k tokens), so thinking buys nothing on this bank.
- **Ollama on the 1080 Ti (thinking off):** gemma4:12b 13/15, phi4 11/15 (it spilled 15% to CPU at 8192 context), Bonsai-27B 9/15, qwen3.5:9b 7/15. qwen2.5-coder:32b was dropped (does not fit the card).
- **Ramses hubs (one request at a time, section K):** command-r7b 6/15, Mixtral 4/15, falcon3 3/15, granite3.1-moe 1/15, deepseek-r1 0/15 (the hub stops generating near 1,075 tokens).
- The bank is saturated at the top (Qwen 15/15), so it cannot rank a code seat; a harder bank (multi-file, edits to existing code, long context) is the next step.

## K. Ramses hubs, coding bank (`docs/lab/moe_bench/ramses/SUMMARY_2026-11-22.md`)

| model | hub | passed | median s | max s | transport fails | tok/s |
|---|---|---|---|---|---|---|
| granite3.1-moe:3b | :11437 (1650 Super) | 1/15 | 1.49 | 2.55 | 0 | 103 |
| falcon3:7b | :11436 (i9 CPU) | 3/15 | 33.4 | 74.4 | 0 | 7.0 |
| command-r7b | :11441 (3070) | 6/15 | 2.97 | 5.39 | 0 | 65 |
| mixtral:8x7b | :11438 (i9 CPU) | 4/15 | 37.6 | 75.2 | 0 | 5.4 |
| deepseek-r1:7b | :11444 (i9 CPU) | 0/15 | 150.0 | 156.7 | 0 | 7.1 |

Du-down, one request at a time: no transport failures. The 33-39% live failure rate on :11438 therefore comes from contention and the 90 s client limit under real load, not from the hub being unreachable. Hubs speak only `/api/chat`. Mixtral on the i9 CPU runs at about 5 tok/s; the local MoE models on the GPU run at 33-50.

## L. Drawing engine and the eye test

- **Image engine (FLUX.2 Klein 4B, CPU only, 4 steps; `scripts/drawing_bench.py`):** text encode 45 s cold then about 20 s per prompt; one 512x384 image at 32 threads takes 242 s cold and 147 s warm, 16 threads 243 s (about 1.65x slower than 32 warm), 384x384 at 32 threads 126 s; peak RAM about 9.5 GB; the three test drawings were coherent. Contention with the hubs was not measured.
- **Eye test (vision models describe the four drawings, keyword hits against what each was prompted to show, `docs/lab/moe_bench/eye_bench.json`):** qwen3.5:9b hit 2/2, 2/3, 2/3, 2/2 (best); gemma4:12b 2/2, 1/3, 2/3, 2/2; **Ollama's gemma4:e4b 0 of everything and described an abstract pattern that is not in the images, so its vision does not work through Ollama here.** Descriptions are kept for a human read; this is a keyword check only.

## M. Trust levels, gaps and open decisions

- **Everything is `inferred`:** the gold banks (14, 10 and 69 cases), the 55-fixture voice bank, the 15-task coding bank and every speed number are one run each. The voice graders gave identical scores to identical outputs (19 duplicate controls, mean difference 0.0), which shows consistency, not mutual calibration.
- **Setup traps found this week (all logged):** llama.cpp's CUDA backend needs Ollama's `cuda_v12` folder on PATH (otherwise runs are silently CPU-only: a flat ~1 GB VRAM peak is the tell); the CPU backend loaded is the `haswell` build; Ollama and llama-server numbers are not directly comparable; thinking-capable models need their own token budgets.
- **Not measured:** voice quality beyond the 55 fixtures; contended runs; hubs running while benchmarking (the :11438 failure rate is live-only); Critic and Stage-B banks other than the voice ones; Ramses at all except the coding bank; llama-server's behaviour with the CPU hubs' `llama-cpp-python` code path; CPU temperature and package power; the soak of the memory/PBO settings.
- **Open founder calls:** D-1000 (pass thresholds and the XMP answer, which the memory change effectively answered); whether the hot lane moves to llama.cpp; whether to replace the Mixtral judge lane; whether to run a larger voice bank before any hot-lane swap.
- **Raw material:** `docs/lab/moe_bench/` (every result file, `NOTES_2026-11-22.md`, `COMPARISON.md`, `voice/VOICE_COMPARISON.md`, `ramses/`, `prong_a/`, `shape/`, `kv/`, `cpu_bench/`, `overnight/PROGRESS.txt`); scripts `code_bench.py`, `prong_a_runner.py`, `shape_bench.py`, `voice_gen.py`, `voice_packets.py`, `voice_score.py`, `drawing_bench.py`, `eye_bench.py`, `overnight_queue.py`, `bench_compare.py`, `bench_report.py`.
