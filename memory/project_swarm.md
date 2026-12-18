---
name: project-swarm
description: "Bonsai 8B swarm integration — architecture, tuning history, current production state"
metadata: 
  node_type: memory
  type: project
  originSessionId: d8a2b590-6ae4-4c95-a3ff-a880b5fce62d
---

Bonsai 8B (1-bit Q1_0, 1.07 GiB) running on Threadripper 3970X via PrismML's llama.cpp fork (llama-server). Fully integrated into main sim as of 2026-05-27.

**Why:** RTX 3070 with deepseek-r1:8b was the dominant scaling constraint — one spirit at a time, ~170s per spirit, rounds taking overnight. Bonsai on Threadripper gives parallel slots at ~241s average = ~5.5 hour rounds (vs 15+ hours serial deepseek).

**Production config (settled 2026-05-27):**
- 4 parallel slots (not 8 — real spirit prompts are 4000-10000 tokens, 8 slots caused 600s timeouts)
- 32 threads (physical cores only)
- `--ctx-size 131072` = 32768 tokens/slot
- `--n-gpu-layers 0` — CPU-only, keeps 1080 Ti free for Buddha
- Port 11440, OpenAI API format (`/v1/chat/completions`)
- Prompt truncation at 16000 chars (≈4000 tokens) in facade — preserves head+tail, drops middle

**Per-spirit timing (production, post-truncation):**
- Range: 191–353s
- Median: ~241s
- 4 concurrent → estimated round time ~5.5 hours (vs 15+ hours deepseek serial)

**Bugs fixed during integration (2026-05-27):**
1. `KeyError: 'threadripper_swarm'` — `self.slots[node_id]` → `self.slots.get(node_id)` in dispatcher:437
2. `400 Bad Request` — ctx-size 65536/8=8192 per slot, prompts up to 10K tokens → bumped to 131072/4=32768
3. `Could not acquire locks` — file locks serialized 8 concurrent slots back to 1 → skipped for OpenAI-format nodes
4. `timed out after 300s` — dispatcher fast_task timeout 300→600s
5. Two llama-server instances on port 11440 (old not killed) — must `taskkill /F /IM llama-server.exe` explicitly
6. Spirit prompts 8000-10000 tokens → 560s per spirit → added 16000-char truncation in facade OpenAI path

**Key architectural constraint:**
Real spirit prompts are 4000-10000 tokens (memory context, job boards, vestiges, Era99 enhancement). The isolated benchmark used short prompts and showed 8s/batch — NOT representative of production. Prefill dominates CPU time at Q1_0.

**Benchmark results (isolated short prompts, 2026-05-27):**
- 8 concurrent spirits per wave: ~8s wall time (warm)
- Aggregate throughput: ~63 t/s
- JSON pass rate: 100% (24/24)
- NOT representative of production (short prompts only)

**Files:**
- `C:\FreshStart\swarm\` — standalone swarm project
- `C:\FreshStart\swarm\models\Bonsai-8B-Q1_0.gguf` — model (1.07 GiB)
- `C:\FreshStart\swarm\bin\llama-server.exe` — PrismML fork binary
- `C:\FreshStart\swarm\launch_server.ps1` — launch script (4 slots, 131072 ctx)

**Registry changes:**
- `threadripper_swarm` node added (port 11440, API_FORMAT="openai")
- `bonsai-8b` model added, mapped to threadripper_swarm
- Capabilities routing: reasoning, reasoning_tactical, fast, judge, god_tier → bonsai-8b
- chronicle stays on deepseek-r1:8b/ramses_3070 (Buddha overrides anyway)
- Dispatcher semaphore: threadripper_swarm = Semaphore(4)

**Facade changes:**
- OpenAI branch in `run_task_monitored_async` — SSE streaming, `/no_think` prefix
- File locks skipped for OpenAI-format nodes (lock serializes parallel slots)
- Prompt truncated to 16000 chars max (head 10000 + tail 6000)

**Starting the swarm server:**
```powershell
cd C:\FreshStart\swarm
.\launch_server.ps1
# Wait for "server is listening" in logs\swarm_server_err.log before starting sim
```

**Upgrade path — Ternary Bonsai 8B Q2_0 (prism-ml/Ternary-Bonsai-8B-gguf):**
- 2.03 GiB vs 1.07 GiB
- Benchmark avg: 75.5 vs 70.5 (+5 pts)
- BFCL (JSON/structured output): 73.9 vs 65.7 (+8.2) — directly relevant to spirit JSON pass rate
- Same PrismML fork, same API format, same launch flags
- Download `Ternary-Bonsai-8B-Q2_0.gguf` and change --model path in launch_server.ps1
- Expected: ~2x slower decode (2-bit vs 1-bit) but better quality → trade ~241s for ~350-400s but fewer retries

**Fallback:** ramses_3070/deepseek-r1:8b still available — change CAPABILITY_MAP reasoning/fast/judge back to deepseek-r1:8b if swarm fails.
