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

## B. Last week's baseline: the 11-18 benchmark (before the memory and CPU changes)

Source: `docs/lab/du_prompt_model_benchmark_results_2026-11-18.md` (1,173 calls, 124 fixtures, 12 models, Du down 11-18, graded blind with its own grader; duplicate-control agreement 100%). Its voice scores (about 4.0-4.4) came from a different grader pass than tonight's (about 2.7-3.6) and **are not comparable in absolute value, only in rank within one pass**. Re-scored Phase 1/2 matrix (hardware, gold banks):

