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