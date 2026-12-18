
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

- **Image engine (FLUX.2 Klein 4B, CPU only, 4 steps; `scripts/drawing_bench.py`, F-5578-ish):** text encode 45 s cold then about 20 s per prompt; one 512x384 image at 32 threads takes 242 s cold and 147 s warm, 16 threads 243 s (about 1.65x slower than 32 warm), 384x384 at 32 threads 126 s; peak RAM about 9.5 GB; the three test drawings were coherent. Contention with the hubs was not measured.
- **Eye test (vision models describe the four drawings, keyword hits against what each was prompted to show, `docs/lab/moe_bench/eye_bench.json`):** qwen3.5:9b hit 2/2, 2/3, 2/3, 2/2 (best); gemma4:12b 2/2, 1/3, 2/3, 2/2; **Ollama's gemma4:e4b 0 of everything and described an abstract pattern that is not in the images, so its vision does not work through Ollama here.** Descriptions are kept for a human read; this is a keyword check only.

## M. Trust levels, gaps and open decisions

- **Everything is `inferred`:** the gold banks (14, 10 and 69 cases), the 55-fixture voice bank, the 15-task coding bank and every speed number are one run each. The voice graders gave identical scores to identical outputs (19 duplicate controls, mean difference 0.0), which shows consistency, not mutual calibration.
- **Setup traps found this week (all logged):** llama.cpp's CUDA backend needs Ollama's `cuda_v12` folder on PATH (otherwise runs are silently CPU-only: a flat ~1 GB VRAM peak is the tell); the CPU backend loaded is the `haswell` build; Ollama and llama-server numbers are not directly comparable; thinking-capable models need their own token budgets.
- **Not measured:** voice quality beyond the 55 fixtures; contended runs; hubs running while benchmarking (the :11438 failure rate is live-only); Critic and Stage-B banks other than the voice ones; Ramses at all except the coding bank; llama-server's behaviour with the CPU hubs' `llama-cpp-python` code path; CPU temperature and package power; the soak of the memory/PBO settings.
- **Open founder calls:** D-1000 (pass thresholds and the XMP answer, which the memory change effectively answered); whether the hot lane moves to llama.cpp; whether to replace the Mixtral judge lane; whether to run a larger voice bank before any hot-lane swap.
- **Raw material:** `docs/lab/moe_bench/` (every result file, `NOTES_2026-11-22.md`, `COMPARISON.md`, `voice/VOICE_COMPARISON.md`, `ramses/`, `prong_a/`, `shape/`, `kv/`, `cpu_bench/`, `overnight/PROGRESS.txt`); scripts `code_bench.py`, `prong_a_runner.py`, `shape_bench.py`, `voice_gen.py`, `voice_packets.py`, `voice_score.py`, `drawing_bench.py`, `eye_bench.py`, `overnight_queue.py`, `bench_compare.py`, `bench_report.py`.
