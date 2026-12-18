# MoE seat benchmark — usefulness, speed and measured memory, per machine and per prompt shape

> **Status: ⚪ STAGED. Harness built and merged; partial run 2026-11-22; full P1+P2 not run (J-5033). Mixtral seats have since moved (D-1038..D-1041).** Origin: founder conversation 2026-11-22
> (thought T-0180, idea I-0199). Mixtral on Ramses `:11438` times out on 70% of grounder calls; the 2026-11-18 seat benchmark ran on the
> local 1080 Ti only and never included Mixtral or any MoE; new small-active-parameter MoE releases may fit the i9 CPU and the 8 GB 3070
> far better than a 47B / 13B-active model. This plan is the measurement. It changes no seat.
> **Guardrail (same as the seat benchmark):** results never edit `core/model_client.py`, `core/judge_panel.py` or any seat. A seat move is
> a separate `/decide` ruling per prompt (D-0876) via `docs/staged/prompt_seat_routing.md`.

```plan-state
stage: designed
phase: Seats moved to the 26B and falcon3 (D-1038..D-1041, D-1462, D-1463); harness merged; remaining work is picking two different-family judge seats (D-1445) on CPU
verified: 2026-12-19
next: J-5033 (Du down): falcon3 and gpt-oss-20b on the CPU label test, fix the one-sided label sets, then a /decide for two different-family panel seats; J-5923 founder reads the dream pairs
cluster: 6
```

Related: [[prompt_seat_routing]] · [[du_prompt_model_benchmark]] · [[tiny_bonsai_tricks_benchmark]] · [[I-0199]] · `T-0180` · `I-0166` ·
`D-0121` (judge 1 moved to Ramses mixtral) · `D-0354` (`:11441` no grammar first) · `D-0873` (one resident model on the hot GPU) ·
`D-0874` (Bonsai-2 CPU seat 16 threads, background only) · `D-0876` (one ruling per promotion) · `D-0862` (no activation steering by mood) ·
`F-3064` (VRAM swap cost 8-140 s) · `F-5117` · `F-5118` · `F-2466` (CPU jobs contend) · `F-0389` (3070 lock) ·
`deploy/ramses/NASCENCE_NOTE_2026-11-22_mixtral_11438_timeouts.md` · `scripts/du_prompt_benchmark_suite.py` ·
`data/lab/du_benchmark_fixtures_p0.json` · `data/ground_outcome.jsonl` · `data/llm_calls.jsonl` · `data/llm_latency.jsonl`.

---

## 1. Why this, and why now

- **The pain.** `mixtral:8x7b` on `LAN-HOST:11438` serves the left-lane grounder, Judge 1, the commitment defeater and the dream primary.
  Since Du's 2026-11-21 16:59 NZ restart: 146 grounder calls, 103 timed out (90 s client limit), median success 82 s. The timeout share has
  climbed since 11-17 (69% to 91%). Du fails open, so the cost is lost grounding, not a crash. (From the 2026-11-22 Nascence note; counts are from
  `data/ground_outcome.jsonl`.)
- **The gap.** The 2026-11-18 benchmark (inferred, F-5117) ran every model on the local 1080 Ti. It measured quality well and speed on the wrong
  machine. Ramses is an i9-11900K (8 cores, 48 GB dual-channel) with a 3070 (8 GB) and a 1650 Super (4 GB), so its speed is a different question.
- **The idea.** A mixture-of-experts model with 3-4B active parameters reads far fewer bytes per token than Mixtral's 13B active, and
  llama.cpp can keep attention, router and KV on the GPU while the experts sit in RAM (`--n-cpu-moe`). Whether that wins on *our* prompts, on
  *each* machine, is unmeasured. All speed figures in this document before Phase 1 are estimates.
- **The context lever.** Contexts are pinned at 4096 or 8192 everywhere, yet no caller sends more than about 4k tokens (section 3). A prompt that needs
  600 tokens can run a smaller context and spend the freed VRAM on more expert layers. This plan measures what each prompt really uses.

## 2. Two prongs, run separately

### Prong A: usefulness (quality). Machine-independent, run once, on the fastest box.
Question: is the model good enough at the job? Reuses the existing instruments so numbers compare with the 11-18 results.
- Frozen fixtures and gold banks: Defeater (14), Critic (9 strict), Pursuits (10), Stage-B 10-fixture banks (P-0022 idle, P-0035 deliberation,
  P-0038 commitment scan, P-0039 condensed twin), grounder and Witness fixtures where a gold set exists, and the six idle-thought context regimes.
- **Run each bank at the context the prompt would actually get** (section 4 output), not only the default, so a model is not scored at 8192 and
  deployed at 3072.
- Report the majority-class baseline beside every score, detect constant-answer collapse (always-veto, always-pass, always-ADVANCES), and check the
  schema holds. Voice prompts get a blind judge, not an automatic score. Everything is labelled `inferred` until banks grow (F-5117).
- Mixtral is a baseline without rerunning it for grounding: use `data/ground_outcome.jsonl` outcomes since 11-17.

### Prong B: speed. Per machine, per prompt shape. Same script, separate result files.
Question: how fast is the model on *this* machine, for *this* prompt shape, with the other hubs doing what they really do?
- Prompt shapes come from section 3 (real input sizes at p50 and p90 per caller) with an output length taken from `data/llm_latency.jsonl`.
- Per run record: prefill tokens/s, time to first token, decode tokens/s, total wall seconds, tokens in and out, whether the call parsed.
- **Cold and warm:** first call after load, then repeated calls with a shared prefix (P-0038's prefix cache cut wall time a lot).
- **Idle and contended:** the model alone, then with the other resident hubs generating (F-2466: 34 s alone, 124 s with two CPU jobs at once). The
  Ramses i9 hosts several CPU hubs, so this is the number that matters there.
- **Threads:** a sweep per machine, because the i9 has 8 cores and the Threadripper 32 and the sweet spot will differ (F-5118: Bonsai-2 prefill scaled to
  32 threads here).
- On Ramses, log every request's timeout and whether the port answered. The "ports not responding properly" behaviour is data, not noise.

### Prong C: prompt-writer arms (added 2026-11-23; owned by [[prompt_writer_llm]], indexed in [[prompt_program]])
[[prompt_writer_llm]] section 7 adds this prong. Each candidate model Prong A loads is also run as a writer of prompt parts and as a reader of the
other models' writer output, on the same frozen fixtures. Cost is generation and judging only, no extra model load; Prong B is unchanged. The
guardrail stands: results move no seat and no prompt wording. Ordering: after track T1 and Phase 1, with Du stopped. Design and gates live in the
writer plan, not here.

## 3. Real prompt sizes (7 days of `data/llm_calls.jsonl`, 2026-11-22)

Tokens are estimated at about 3.7 characters per token. `llm_calls.jsonl` holds prompt and system sizes only, not output lengths, so Prong B must
measure output. The file holds about 6,100 rows, so p99 values are soft.

| Caller | Port | Calls | Chars p50 / p90 / max | ≈ Tokens p50 / max |
|---|---|---:|---|---|
| judge_panel (Judge 1, Judge 2) | :11438, :11440 | ~1,760 each | 2.1k / 2.2k / 4.1k | 560 / 1.1k |
| idle thought (`inner_monologue`) | :11433 | 575 | 6.9k / 11.5k / 14.3k | 1.9k / 3.9k |
| follow_line | :11441 | 324 | 1.9k / 2.5k / 3.3k | 500 / 900 |
| commitment scan (P-0038) | :11433 | 246 | 6.8k / 7.0k / 7.1k | 1.8k / 1.9k |
| judge_panel tiebreak | :11437 | 134 | 1.3k / 1.6k / 2.5k | 350 / 680 |
| condensed thought | :11433 | 134 | 7.9k / 12.9k / 14.9k | 2.1k / 4.0k |
| curiosity prefire | :11440 | 111 | 4.4k / 4.4k / 4.5k | 1.2k / 1.2k |
| left_lane grounder | :11438 | 108 | 6.6k / 6.7k / 6.8k | 1.8k / 1.8k |
| commitment defeater | :11438 | 101 | 1.0k / 1.0k / 1.1k | 260 / 300 |
| lane2 (the Witness) | :11444 | 77 | 5.3k / 5.4k / 5.5k | 1.4k / 1.5k |
| left_lane (gemma lane) | :11439 | 67 | 7.2k / 12.0k / 12.5k | 1.9k / 3.4k |

Reading: judges and defeaters need about 1k tokens of input and could run a 2048 context; the idle thought, condensed thought and gemma-lane left
lane need 4k to 6k. Nothing needs 8192 for input alone. Outputs and reasoning tokens still have to fit on top.

## 4. Memory: measured, not "fits"

For every model, machine and setting:
1. **At load:** capture llama-server's own buffer lines: model on GPU, model on CPU, KV cache, compute buffer.
2. **During runs:** sample `nvidia-smi` memory (peak) and process working set and commit once a second; record any swapping.
3. **Sweep:** context {2048, 3072, 4096, 6144, 8192, 16384} against `--n-cpu-moe` from all experts on CPU up to as many on GPU as fit. KV-cache quantisation
   (q8_0, q4_0) is a separate axis, tried only on the final shortlist.
4. **Output:** a per-prompt-shape table: the smallest context that holds that shape's p99 input plus its observed output, and the fastest expert split
   that fits in that context's VRAM. This table is what a later seat or context decision reads.
5. KV size differs by architecture (Gemma uses sliding-window layers; the Qwen3.5 family reportedly uses a linear-attention hybrid). Treat both as unverified
   until the load log says so.

## 5. Candidates (leads only; every row to be checked against model cards and llama.cpp support before any download)

Web results on 2026-11-22 were SEO-grade blogs with conflicting dates. Nothing below is verified.

| Candidate | Why | Open questions |
|---|---|---|
| Gemma 4 26B-A4B | about 4B active; Gemma 4 12B is already in the 11-18 benchmark, so a same-family comparison exists; non-Qwen (judge seats must not be Qwen when judging Qwen) | exact GGUF size at Q4/Q5; llama.cpp support in build 9038 (the `gemma4` arch exists); real KV size |
| Qwen3.6-35B-A3B | about 3B active, fewest bytes per token | Qwen family (cannot judge Qwen output, fine for non-judge seats); about 20 GB at Q4; arch is `qwen35moe` in build 9038 |
| a small Nemotron-H MoE | non-Qwen, non-Gemma third family | whether a suitable size exists; arch `nemotron_h_moe` is in the build |
| Gemma 4 E4B / Ministral 3 (3B, 8B, 14B) | small dense options for the 1650 Super or a fast tiebreak | only if the MoE track leaves the small seats unserved |
| Incumbents for comparison | hermes3:8b, falcon3:7b, command-r7b, gemma4:12b, granite3.1-moe:3b, mixtral:8x7b | all already in Ollama on this box except mixtral and granite (Ramses) |

## 6. Machines

| | This box | Ramses |
|---|---|---|
| CPU / RAM | Threadripper 3970X, 32 cores, 64 GB, 4 sticks quad-channel, configured **2133 MT/s** | i9-11900K, 8 cores, 48 GB (as of 2026-08-20; not re-verified) |
| GPU | GTX 1080 Ti 11 GB (Pascal, no tensor cores) | RTX 3070 8 GB, GTX 1650 Super 4 GB |
| Control | full | none from here. Boundary (CARE_PACKAGE): Ramses's Claude may stand things up and report, but may not edit `nascence_cpu_server.py` or pick a model |
| Du's hubs | `:11433` hot, `:11439`, `:11440`, `:11442` (plus one more local listener on `:11445`, not identified) | `:11436` falcon reserve, `:11437` granite, `:11438` mixtral, `:11441` command-r7b, `:11444` deepseek Witness |

- **Verified 2026-11-22 (Win32_PhysicalMemory):** the Threadripper has four G.Skill `F4-3200C14-16GTZ` sticks (16 GB each, one per channel), rated DDR4-3200 CL14,
  but running at **2133 MT/s**. The XMP profile is almost certainly off. Peak quad-channel bandwidth is about 68 GB/s at 2133 and about 102 GB/s at 3200 (3200 is within
  the 3970X's supported speed). Every CPU-side number measured before this is changed would be thrown away, so it is a **founder gate before P1** (a BIOS change I
  cannot make; stability needs a short soak). The memory configuration is recorded in every result file.
- **Update 2026-11-22 (founder changed it; re-read from Windows):** all four DIMMs now report 3200 MT/s configured (ConfiguredVoltage reads 1200 mV, which is below the 1.35 V these
  sticks normally need for XMP, so timings and voltage should be read from the BIOS, not assumed). The founder also overclocked the CPU; Windows still reports 3701 MHz max and
  cannot show the new setting, so the **exact CPU clock, voltage, and boost/PBO settings are unrecorded and must be written into the result-file header** before any baseline. Both
  changes need a stability soak before numbers count, and an overclocked local CPU is not comparable to Ramses's stock i9 without saying so. The 1080 Ti was free (553 MiB used) and no
  Du hub ports were listening at the time of the check, so Du is down.
- **CPU settings as reported by the founder, 2026-11-22 (from BIOS, not machine-verified):** PBO limits PPT 400 (W, assumed from "400"), TDC 250 (A), EDC 300 (A); Precision Boost Overdrive
  scalar 2x; max CPU boost clock override +100 MHz; core voltage offset -0.025 V; CPU load-line calibration level 2; CPU current capability 130%; Global C-state enabled; CPPC enabled;
  CPPC preferred cores enabled. Memory DDR4-3200, voltage and timings still to be read from the BIOS. Copy this block into every local result file. Note for the soak: a negative voltage offset
  tends to fail under light or bursty load, not only under full load, and inference is bursty, so the stability run must include idle-to-load transitions and a long llama-bench decode, not
  only an all-core stress. Log CPU temperature and package power during runs (PPT 400 W is above the 3970X's stock limit).
- Quality (Prong A) transfers across machines. Speed does not. Ramses speed is estimated from memory bandwidth (about 51 GB/s peak dual-channel DDR4-3200
  against about 68 GB/s here) until Ramses runs the same script.

## 7. Running Ramses without controlling it

- A self-contained script plus a short stand-up note, copied from `deploy/ramses/`. One result JSON back. It binds a spare port, never one Du uses, and
  restores nothing because it changes nothing it serves. Nascence's access to the `\\LAN-HOST` share was refused on 2026-11-22 (SMB error 5), so the
  file may have to be carried by the founder.
- A clean run needs Du down (no contention). A contended run follows, with the real hubs generating.
- Testing on the 3070 means stopping `:11441` (command-r7b, background lane) for a window. Du fails open to the hot lane when that hub is down; say so before asking.
- The 3070 had a VRAM lock when two models shared it (F-0389). No second resident model there during the test.

## 8. Phases

| Phase | What | Gate to leave |
|---|---|---|
| **P0** | Candidate check, read-only: confirm each GGUF exists, its size, its licence, and that llama.cpp build 9038 loads the architecture. Founder OK on the downloads (filename, source, size stated first). | A written shortlist of 2-3 MoE models with sizes. |
| **P1** | Local box, Du down: memory and speed sweep (section 4 and Prong B) for the shortlist, using `llama-bench` for raw numbers and a small replay script for prompt shapes. | A per-prompt-shape table of context, expert split, VRAM, RAM, tokens per second. |
| **P2** | Prong A on this box: gold banks and fixtures at the contexts P1 chose. | Scores with majority baselines and collapse checks, labelled inferred. |
| **P3** | Ramses: hand over the script, collect the result JSON, idle then contended. | Same table for the i9 and the 3070 (and 1650 for small models). |
| **P4** | Report to the founder; any seat or context change becomes its own `/decide` ruling with a defeater (D-0876). | Rulings, or a recorded "no change". |

Optional later track, not part of this plan: moving the hot 1080 Ti from Ollama to llama.cpp (sampler control, control vectors). It is a separate founder
call (D-0873 one resident model; D-0862 no mood activation steering). The 11-21 handoff lists "is the hot lane moving to llama.cpp in scope" as open. This
plan does not decide it, but P1's llama.cpp numbers on the 1080 Ti are the evidence that call would need.

## 9. Risks and what would change the plan

- **Estimates are not measurements.** The 10-18 tok/s (this box) and 8-14 tok/s (Ramses) figures in conversation are bandwidth-bound guesses. P1 replaces them.
- **Prefill may be the real cost.** Du prompts are 0.5k-4k tokens. If CPU-side prefill is slow, a fast decode will not help; the replay measures this directly.
- **Same-machine confound.** Do not run two models at once on the CPU during a speed test (F-2466) unless the run is the contended one.
- **Small banks.** 9-14 case banks cannot support "verified". Say `inferred`.
- **Hidden callers.** Any later edit to `model_client.py` needs a UDMS change dossier first (about 18 listeners).
- **Defeater:** if no MoE candidate beats the incumbent on a prompt's own bank, or none is materially faster at that prompt's p50 shape on that machine, the
  answer is "no change" and this plan closes.

## 10. Auditor review, 2026-11-22 (Gemini, GPT, Perplexity) and what it changed

Three outside reviews were pasted in. Their claims about specific models, versions and benchmarks were **not** checked (they cite trackers and blogs; one Perplexity
citation points at an unrelated model page). P0 verifies every model claim against model cards. The process and measurement points below were checked against this
box where they could be (llama-server 9038 has `-np`, `--cache-ram`, `--mlock`, `-fa`, `--reasoning`, `--reasoning-budget`; DIMM ratings above).

### 10.1 Accepted: added to this plan
1. **Pre-registered decision rule (Perplexity).** The defeater in section 9 said "beats" and "materially faster" without numbers. Proposed thresholds, to be ruled in
   `/decide` with a defeater **before P1**, not after the numbers exist:
   - *Speed:* p90 total wall time (prefill + decode) at the prompt's real p90 input and measured output is at most 0.67x the incumbent's on the same machine, and the share of runs
     that would exceed that caller's client limit (90 s for the grounder) is under 5%. For the Mixtral incident itself, the existing success test stands: over 100 new calls,
     transport share under 20% and median success under 45 s.
   - *Quality:* on the prompt's own bank, no worse than the incumbent by more than one case, no constant-answer collapse, schema-valid rate at least the incumbent's. Labelled **screening**, never `verified`.
   - *Memory:* fits the target machine with the intended context and KV type, no swapping, peak committed RAM and VRAM recorded; a `--fit` that silently cut context or layers is a fail.
   - *Promotion:* all three on that machine and that prompt shape, then a bank of 30-50 cases (real historical calls with known outcomes where possible) before any seat ruling.
   - *Tie:* quality within noise and 2x or better speed means candidate for a low-stakes background seat only, never Judge 1 or the grounder.
2. **Primary speed metric is p90 total wall time plus timeout-equivalent share, not decode tok/s** (Perplexity, Gemini). **TTFT at p90 prompt length is a hard gate.** During prefill every
   token routes to different experts, so the CPU reads most of the model; decode speed can look fine while TTFT on a 3-4k prompt is tens of seconds (Gemini; physics checked by P1).
   Each shape runs 20-30 times with p50/p90/p99/max, errors and port-nonresponse counts.
3. **Interleaved-caller replay (Gemini).** `:11438` serves four callers with different system prompts, so a single slot evicts the previous caller's KV on every call. Add Grounder, Judge 1,
   Defeater, Grounder replays at `-np 1`, `-np 2`, `-np 4` and with `--cache-ram`, and report warm-cache speed only where production would actually get it.
4. **Thinking tokens (Gemini).** Test reasoning off versus capped (`--reasoning`, `--reasoning-budget`), and log total generated tokens (reasoning + visible). A small context with a long
   reasoning block can truncate mid-JSON or pass the 90 s limit.
5. **Three contention states (Perplexity, GPT):** idle; realistic (the machine's real hub set on a fixed schedule); worst case (two CPU jobs plus the GPU hub, F-2466). Plus a 10-15 minute
   sustained soak for finalists (thermal and power throttling on the 3070 and the i9).
6. **KV cache is a P1 axis for the shortlist, not an afterthought** (Perplexity, Gemini): fp16, q8_0, q4_0, each scored on the Defeater and Critic banks, since q4_0 can damage negation logic.
   `-fa on` versus `off` is logged on **each** card (Pascal and Ampere differ).
7. **Memory measurement (Gemini):** read llama-server's own buffer and compute-buffer log lines, sample `nvidia-smi` at 200 ms (`-lms`) rather than 1 s, watch Windows page faults per second,
   and try `--mlock` where RAM allows. Windows may compress idle expert pages and turn a 5 s call into a 90 s one.
8. **Ramses memory layout is a P0 check (Gemini, plausible but unverified):** 48 GB on dual-channel may be 2x16 + 2x8 (flex mode), putting the top 16 GB at single-channel speed. Check DIMM layout
   and free physical RAM before blaming a model.
9. **Quality instrument hygiene (Perplexity, GPT):** per-case results with bootstrap intervals; paraphrase and reorder-sensitivity runs (answers must not flip when the gold cannot change);
   a quality-versus-context curve (minimum fitting context, one step above, production context); a repeat-run stability check (same prompt, several seeds); a Q4 versus Q6/Q8 comparison for the final
   one or two models; unconstrained versus GBNF-constrained output on the judge and defeater banks (small-active MoEs can loop under strict grammar; D-0354 already treats grammar as a speed cost on `:11441`).
10. **Per-case agreement matrix (GPT's "marginal contribution", scoped down).** From outputs we are already collecting, report which gold cases a candidate gets right that the incumbent misses and
    the reverse. For judge seats this is the cross-family value of a candidate and costs nothing extra.
11. **Portfolio, cold-start and recovery tests (Perplexity, GPT):** the machine's real resident set loaded together (VRAM, RAM, swap, load and unload time, whether loading one hub forces another out;
    the 3070 lock, F-0389); time from launch to first good request; behaviour when a request arrives during load; recovery after a killed or timed-out server.
12. **Exact token counts** from each candidate's own tokenizer (llama-server `/tokenize`) replace the 3.7 characters-per-token estimate in section 3.
13. **Result file schema (GPT's capability manifest, scoped down):** model name, repo, revision hash, quant, file checksum, mmproj if any, llama.cpp build, every flag, thread count, machine and memory
    configuration. A projector or encoder counts toward memory.
14. **Candidate list:** at least two dense and two MoE models, so any win is attributed to architecture or to the particular model correctly. The "small Nemotron-H MoE" row is dropped unless P0 finds a real,
    supported GGUF (Perplexity). Qwen-family models stay off judge seats that judge Qwen output.

### 10.2 One correction to what this plan assumed
- `data/llm_calls.jsonl` holds `ts, model, node, by, pc, sc` only: sizes, not prompt text. A "replay from `llm_calls.jsonl`" (Perplexity) is not possible as written. Replay shapes are built from the frozen
  fixtures and real memory text, matched to each caller's measured token length, until a capture of real prompt text is added (a separate, deliberate change to `model_client`, not part of this plan).

### 10.3 Not adopted here (separate plans or declined)
- **Vision, audio, drawing, cross-modal and longitudinal tracks** (GPT, Gemini, Perplexity). Real work, but a different benchmark with different fixtures and hardware questions, and the existing
  plans `docs/staged/real_hearing.md`, `docs/staged/drawing_hand.md` and `docs/staged/perceptual_identity.md` already own those capabilities. Folding them in would turn a Mixtral fix into an open-ended
  programme. Logged as an idea (I-0200) to be staged as its own plan; this plan only reserves 1.0-1.5 GB of VRAM headroom in the "fits" arithmetic for a later projector (Gemini).
- **A runtime-independent harness** (GPT). Not built. Every result records the runtime and build; a second engine is added if and when one is needed.
- **Needle-in-haystack and long-context memory-discrimination tests** (GPT). No caller sends more than about 4k tokens; the context-curve check covers the range we use.
- **Model disagreement, "cognitive contribution" and capability-saturation tracks.** Only the cheap per-case agreement matrix (10.1 item 10) is adopted.
- **Frontier models** (Kimi K3.1, Hy4, Mistral Large 4, MiniMax) are out of range for this hardware and are not on the list.

## 11. Phase 0 result (2026-11-22, read-only: Hugging Face API metadata and configs; nothing downloaded)

Sources: `huggingface.co/api/models/<repo>` (licence, file sizes, GGUF architecture tag) and each model's `config.json`. Checked against the local llama.cpp source
(`C:\llama.cpp`, HEAD `07eaf91`, dated 2026-05-06; `llama-server` reports build 9038), whose `src/llama-arch.h` has `GEMMA4`, `QWEN35`, `QWEN35MOE`, `NEMOTRON_H_MOE`, `MISTRAL3`.
"Loads" is **not** proven by that: it only means the architecture exists. The first real load in P1 is the test, and the build is about six months old, so a newer build may be needed.

| Candidate | Repo (GGUF) | File to fetch | Size | Licence | Arch tag | Notes from `config.json` |
|---|---|---|---:|---|---|---|
| **Gemma 4 26B-A4B-it** | `unsloth/gemma-4-26B-A4B-it-GGUF` | `UD-Q4_K_M` (alt `UD-IQ4_XS`) | 16.95 GB (13.60) | Apache-2.0 | `gemma4` | 30 layers, 128 experts, top-8; 25 sliding-window layers (1024) + 5 full-attention layers; multimodal (mmproj 0.8-1.2 GB, not needed for text). `ggml-org` repo lists only Q8_0 (26.9 GB) for this model. |
| **Qwen3.6-35B-A3B** | `ggml-org/Qwen3.6-35B-A3B-GGUF` | `Q4_K_M` | 20.54 GB | Apache-2.0 | `qwen35moe` | 40 layers, 256 experts, 8 per token; only 10 full-attention layers (every 4th), the rest linear attention. Qwen family: non-judge seats only. |
| **Nemotron-3-Nano-30B-A3B** | `unsloth/Nemotron-3-Nano-30B-A3B-GGUF` | `IQ4_XS` | 18.17 GB (Q4_K_S 22.0) | NVIDIA Open Model Licence ("other"; read the terms before download) | `nemotron_h_moe` | 52 layers, 128 routed experts, 6 per token, Mamba-hybrid, 2 KV heads. Third family for judge diversity. |
| **Ministral-3-8B-Instruct** (dense control) | `mistralai/Ministral-3-8B-Instruct-2512-GGUF` | `Q4_K_M` | 5.20 GB | Apache-2.0 | `mistral3` | Official repo. Non-Qwen, non-Gemma dense; fits the 3070 alone. |
| **Ministral-3-14B-Instruct** (dense control) | `mistralai/Ministral-3-14B-Instruct-2512-GGUF` | `Q4_K_M` | 8.24 GB | Apache-2.0 | `mistral3` | Fits the 1080 Ti (11 GB) almost entirely; 3070 would spill. |
| **Gemma 4 E4B-it** (small dense) | `unsloth/gemma-4-E4B-it-GGUF` | `Q4_K_M` | 4.98 GB | Apache-2.0 | `gemma4` | Fits the 1650 Super only barely; the 3070 comfortably. |
| Incumbents (no download) | Ollama blobs on this box | resolve with `deploy/ramses/resolve_blob.py` | n/a | n/a | n/a | qwen3.5:9b, hermes3:8b, falcon3:7b, gemma4:12b, command-r7b. Blobs are GGUFs; whether Ollama's newer-arch blobs load in stock llama.cpp must be tested. |

**Total if all fetched:** about 60 GB (Gemma 16.95 + Qwen 20.54 + Nemotron 18.17 + Ministral-8B 5.20 + E4B 4.98 = 65.8 GB, plus Ministral-14B 8.24). **D: has 57 GB free, C: 125 GB.** Fetch to C:,
or in two rounds (first round: Gemma 26B-A4B, Qwen3.6-35B-A3B, Ministral-8B = 42.7 GB).

**KV cache, first estimate (fp16, from config; P1 replaces this with measured values):** Gemma 26B-A4B about 0.25-0.3 GB at 4k context (25 windowed layers cap at 1024 tokens; 5 full layers with 2 KV heads);
Qwen3.6-35B-A3B about 0.1 GB at 4k (10 full-attention layers, 2 KV heads) plus a fixed recurrent state for the linear layers. Both are tiny, which means context is nearly free for these two and the
memory question is mostly the weights. Dense Ministral-8B will have a much larger KV (order 0.5-1 GB at 4k; unchecked). Nemotron's attention-layer count was not extracted.

**Why this matters for Ramses:** an i9 hub that retires Mixtral frees RAM. A Q4-class `mixtral:8x7b` is about 26 GB; the three MoE candidates are 17-21 GB, and the weights sit in system RAM with only the
attention/router/shared parts on the 3070. One lead, not verified: the comment in `resolve_blob.py` mentions a `mixtral 8x7b-instruct-v0.1-q2_K` manifest, so Ramses may be running a Q2_K (heavily quantised)
Mixtral, which would colour any "Mixtral quality" baseline. Ramses's actual quant is one of the things its read-only check should report.

**Claims from the reviews, checked:** Gemma 4 26B-A4B GGUFs exist with native vision (true; unsloth, ggml-org); Qwen3.6-35B-A3B GGUFs exist (true; unsloth, bartowski, ggml-org); Nemotron-3-Nano-30B-A3B GGUF
exists (true; arch `nemotron_h_moe`); Ministral 3 8B/14B official GGUFs exist (true); a "Nemotron 3.5 Lightning 30B (3B active)" and a Qwen3.8-27B were mentioned in the reviews and **not checked here**.

**Proposed first fetch (needs founder OK on each file, sources and sizes above):** Gemma 4 26B-A4B `UD-Q4_K_M` (16.95 GB), Qwen3.6-35B-A3B `Q4_K_M` (20.54 GB), Ministral-3-8B `Q4_K_M` (5.20 GB), total 42.7 GB to
`C:\` (suggest `C:\llama_models\moe_bench\`). Second round only if P1 favours it: Nemotron `IQ4_XS` (18.17 GB; read the NVIDIA licence first), Ministral-3-14B (8.24 GB), Gemma E4B (4.98 GB).

**Fetched 2026-11-22 (founder-approved), all to `C:\llama_models\moe_bench\`, size and SHA-256 checked against Hugging Face's own LFS record:**
`gemma-4-26B-A4B-it-UD-Q4_K_M.gguf` (repo revision `c099eb48`, sha256 `f2c28b3dc4776931...`), `Qwen3.6-35B-A3B-Q4_K_M.gguf` (`52f9f9b8`, `f4ffe03c9139e6a9...`),
`Ministral-3-8B-Instruct-2512-Q4_K_M.gguf` (`0102285a`, `33e7a72cf5e6e2cf...`). Not yet loaded; first load tests whether build 9038 handles them.

## 12. Evidence from Du's first 7 hours after the memory/CPU changes, and a thread-tuning track (2026-11-22, after the first handoff)

Source: `data/llm_latency.jsonl` (last 12 MB, 77,675 rows), before = 2026-11-21 16:59 to 2026-11-22 10:00 NZ (memory at 2133 MT/s), after = from the 11:30 boot (memory 3200 MT/s, PBO settings above).
Recorded as **F-5574**. Unpaired before/after comparison: caller mix, load and Ramses's state differ, so read direction and size, not exact ratios.

**Where Du's call time goes (after window, about 7 h):** `:11438` Ramses Mixtral 27.3 h of summed call seconds (76.2%), 1,465 calls, **33% failed or timed out**; `:11440` falcon3 4.1 h (11.6%, 2% failed);
`:11433` hot GPU 2.4 h (6.7%, 0%); `:11444` Ramses Witness 1.1 h (3.0%, 28% failed); `:11439` gemma4:12b 0.55 h; `:11441` 0.28 h; `:11445` 0.05 h; `:11437` 0.03 h. Summed seconds overlap when calls run concurrently, so
they overstate wall time; the ranking is what matters. This is the strongest case for making the Mixtral replacement the benchmark's first target. D-0121's own defeater (in `core/judge_panel.py`) says to revisit
Judge 1 on Ramses if `llm_latency.jsonl` shows slow or timed-out `:11438` calls; that condition is met.

**Did the changes help?** Partly. Falcon3 hub callers got faster: `:11440` `_ask` median 21.0 s to 7.7 s (n=62 vs 22), `_judge_prior` 9.4 to 5.5 s, `interrogate` 3.4 to 2.3 s, `_judge_resolution_strict` 6.5 to 5.3 s. That is the size
expected from about 1.5x memory bandwidth on a bandwidth-bound decode [INFERRED, not isolated]. Not faster: gemma4 `:11439` `grade_gist_faithfulness` 34.7 to 94.6 s (n=10 after, too few to read), hot lane `:11433` medians flat (5.7 to 6.3 s).
Ramses `judge_pending` fell 29.9 to 15.6 s but that is another machine and not attributable to these changes. Founder reports CPU temperature peaks at about 50 C and sits near 40 C under Du's load (custom water loop through two radiators of
three-fan length, the 1080 Ti shares the loop), so thermals are not the limit and a larger overclock would buy little for this workload. Founder-reported; no sensor was read from here.

**Thread budget on the local CPU hubs (read-only check, Du live, 18:30 NZ):** `launch_servers.ps1` requests 14 (Judge1 gemma4:12b, `:11439`) + 14 (Judge2 falcon3:7b, `:11440`) + 20 (dreamer yi:34b, `:11442`) + 16 (falcon3 "Take", `:11445`) = 64 threads
on a 32-core, 64-thread CPU that also runs Du and the hot-lane hub. Actual total CPU was a steady 41% (about 26 logical threads), so oversubscription was **not** biting at that moment. Process CPU time since boot: one falcon3 hub about 148,000 CPU-seconds
(about 6 cores continuously), the other falcon3 hub about 2,500, the gemma4:12b hub about 32,600. Port-to-PID mapping was not resolved (command lines truncated). The hubs run `scripts/nascence_cpu_server.py` on llama-cpp-python, not llama-server,
so `llama-bench` on this build is a proxy, not the same code path.

### Track T1: thread-count tuning for the existing CPU hubs (proposed, runs before or beside Phase 1; nothing changed so far)
- **Question:** per hub, at what thread count does decode stop improving and does prefill stop scaling? Decode is memory-bandwidth-bound; prefill is compute-bound.
- **Setup:** Du stopped (founder is stopping it for the benchmark session). Resolve the falcon3:7b and gemma4:12b GGUFs from Ollama with `deploy/ramses/resolve_blob.py`.
  `llama-bench -t 4,6,8,12,14,16,20,24,32 -p 512 -n 64 -r 3` (also a 1,100-token prefill, the real grounder/idle shape). Output: tokens/s against threads for each model.
- **Then:** confirm through a real hub on a spare port with a different `--threads` (the proxy caveat above) with a fixed ~1,100-token prompt, and a *contended* run with the other hubs generating (realistic cadence), since a lower per-hub count may matter more under contention.
- **Decision:** a change to `launch_servers.ps1` or `scripts/supervisor.py` thread values only after the table, and only with founder OK. Defeater: if no thread count improves p50 decode or p90 wall time by about 5% over the current setting, leave the values alone.
- **Hypothesis, not a finding:** fewer threads per hub could do the same decode work with less contention. Not tested.

**Reading order for the next session:** (1) D-1000 thresholds, (2) T1 thread sweep (cheap, about 20 minutes, no downloads), (3) load test of the three fetched GGUFs, (4) soak of the memory/CPU settings, (5) Phase 1 on the Mixtral-replacement candidates.

## Current State — verified 2026-12-19
- **2026-12-19** (F-7576): J-5923 blind dream pairs, labelled by Claude (D-1600), not the founder: Gemma-26B preferred 8 of 8 over yi:34b; D-1450 defeater not fired. J-5938 (RAM headroom) still open.

- **2026-12-12** (F-7093): J-6071 restatement, read from code with no model calls. Incumbents: hot :11433 qwen3.5:9b (llama-server, out of scope); :11442 Gemma-4-26B-A4B CPU (dreamer, voices, judge1 work, eye; D-1462, D-1463); :11440 falcon3:7b (both judge_panel seats, judge_mixtral lane, grounder, left_lane judge2); Ramses :11437 granite, :11441 command-r7b, :11444 deepseek; nothing routes to mixtral :11438. Sections 2 to 10 still describe the old incumbents. Still deciding: D-1445 (two different-family panel seats), needing falcon3 and gpt-oss-20b runs on the CPU label test and better balanced metaphor and set_down sets. Dropped: P1 GPU, context, contention, soak and KV arms, the Mixtral replacement and the Ramses script. J-5033 carries the arm list. (core/seat_table.py SEATS still lists judge_mixtral at :11438 while SERVE_CHAINS has :11440.)
- **2026-11-26**: J-5034/5035/5036 built in worktree jobrun/J-5034 (unmerged): code_bench_hard.py (8 tasks), voice bank2 (100 fixtures)+voice subcommand, deploy/ramses/mixtral_replacement_bench.py. Ramses run still needs founder to carry the file.

- **2026-11-26**: J-4919: scripts/moe_seat_benchmark.py built (branch jobrun/J-4919 1e062525, unmerged); P1/harder code/voice/Ramses filed J-5033..J-5036
- **2026-11-22**: 2026-11-22 run with Du down: T1 thread sweep done (F-5575); Ministral-8B, Gemma 26B-A4B and Qwen3.6-35B-A3B all load in build 9038; GPU offload sweep (ncmoe 20 Gemma / 30 Qwen safe, 35 and 32 tok/s) and a 15-task coding bank (Qwen 15/15, Gemma 14/15, Ministral 9/15; saturated) run. Early runs were CPU-only because ggml-cuda needs Ollama's cuda_v12 on PATH; corrected in the findings log. Full notes and numbers: docs/lab/moe_bench/NOTES_2026-11-22.md. Not done: D-1000 ruling, context axis, KV quant, prompt-shape replays, Ramses, Prong A banks, soak. Hubs still stopped.

### What we have
Design and real prompt-size table. llama.cpp build 9038 with CUDA, `llama-bench`, `--n-cpu-moe`, `--fit` at `C:\llama.cpp\bin`. The 11-18 benchmark runner and gold banks.

### What we need
Founder OK on the candidate list and downloads; Du down and the 1080 Ti free; the new memory/CPU settings written down and soak-tested (memory is now 3200 MT/s, verified; CPU overclock values unrecorded; D-1000 item 5 is effectively answered by the founder's change); a ruling on the decision-rule thresholds in 10.1 item 1; a way to deliver the script to Ramses; Ramses DIMM layout.
Three outside reviews are folded in (section 10); their model and benchmark claims are unverified until P0.

### What we're doing next
P0 done and the first three files are fetched and checksum-verified (section 11). Section 12 holds the 7-hour post-change latency read (F-5574) and track T1, the thread-count sweep. Next: T1 sweep with Du stopped, a load test of each file in build 9038, the soak of the memory/CPU settings with a long decode, then P1 on the local box with the Mixtral replacement as the first target.
