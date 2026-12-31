# Hot lane llama-server branch: design and comparison protocol (J-4373, from J-4352 / D-0529 a / F-5104)

Status: flag-gated code BUILT, default OFF, nothing switched. Quality comparison NOT run (this job could not start servers
or call hubs while Du is up). Go/no-go on the serving change is the founder's (D-0056/D-0057 territory).

## 1. What was built
`core/model_client.py`: `_hot_llama_on(base_url)` (true only for a `:11433` URL AND env `NASCENCE_HOT_LLAMA` in 1/true/on/yes),
`_hot_llama_payload(...)`, `_call_hot_llama(...)`, one 3-line hook inside `call_node`'s ollama branch (after the think-budget block).
Body: `/v1/chat/completions`, `response_format json_object` when JSON mode is on (honours D-0354 `grammar=False`),
`chat_template_kwargs.enable_thinking = bool(think)` on EVERY call, no `think` / `options` / `keep_alive` / `format`, no `/no_think`
prefix. Same `_lane_slot`, speech-timing shadow and latency telemetry as the ollama branch (no eval-count fields: llama-server
reports `usage`/`timings`, not ollama's `eval_count`, so prefill visibility columns are empty under the flag; add a mapper if kept).
Tests: `tests/test_hot_llama_branch_J4373.py` (4 pass; flag default off, hub ports untouched, payload shape, routing).
Only `:11433` is affected; all hubs (11436-11444) keep `/api/chat`.

## 2. Launch recipe (the lab's, J-2676)
PowerShell start, cwd = ollama's `cuda_v12` dir, env `GGML_BACKEND_PATH=<...>\cuda_v12\ggml-cuda.dll` (PATH alone leaves "no usable GPU
found"), `llama-server.exe -m <qwen3.5:9b blob> -ngl 99 -c 8192 -np 1 --jinja --flash-attn auto --port 11433 --host 127.0.0.1`.
Ownership: a new `SERVERS["hot_llama"]` entry in `scripts/supervisor.py` replacing `hot_ollama` (not alongside it: both cannot hold
:11433 or the 1080 Ti), launched only through `scripts/start_supervisor_detached.ps1` (WMI, outside the Claude job object, F-0704).

## 3. What else touches :11433 / what breaks (found by reading code, not run)
- Supervisor `hot_ollama` health check is `/api/tags` and warm-up uses `warm_model`/ollama endpoints. llama-server has `/health` and
  `/v1/models` but no `/api/tags`, so the new spec needs `health_path: "/health"` and a `/v1` warm call, else the watchdog kills it in a loop.
  `proc_match` must become `llama-server` (the existing kill logic also matches "llama-server" for old forks).
- `OLLAMA_MAX_LOADED_MODELS` / keep-alive 2h are moot: llama-server holds the model resident for its lifetime. Crash = model gone until
  the supervisor relaunches (cold load plus empty prefix cache), same as an ollama crash but with no auto model reload by name.
- Other `/api/*` users of the hot lane: grep found none outside `model_client` (lane2/left_lane/peers use hub ports). Embeddings do not
  use :11433 (no `/api/embed` caller in core). Scripts (`model_eval.py`, `dreamer_eval.py`, benchmark suite) use `/api/*` and would
  fail against llama-server on :11433; they are lab-only.
- Single model only: `_model_for(:11433)` = qwen3.5:9b; llama-server ignores the `model` field, so any caller sending `model_override`
  for a different model on this lane would silently get qwen. `call_node` hook ignores `model_override` and `num_gpu` on purpose; callers that
  use them on the hot lane (grep before switching) must be audited.
- MAX_CONCURRENT=3 (`core/lane_scheduler.py`) against `-np 1`: llama-server queues the extra requests (no error), so wall per call includes
  waiting; ollama did the same internally with its own slot, so expected parity, but NOT tested (lab caveat 4). Interleaved prefix
  eviction is the real cost: only one cached prefix. Option to test: `-np 2` with `-c 16384` (still 8192 per slot) trading VRAM for fewer evictions.
- Failover: breaker/`lane_is_tripped` logic is URL-based and unchanged; a dead llama-server raises connection errors exactly as ollama does.

## 4. Quality comparison protocol (to run in a Du-down window; not run)
1. Du verified down; no other GPU lab; Ramses is free. Start llama-server by the recipe on a spare port (not 11433) from PowerShell.
2. Corpus: 100 real idle user prompts (`data/idle_prompt_samples.jsonl`, copy first) with a spread of the live system-prompt variants
   (`data/prompt_provenance.jsonl`, 256 hashes; sample proportional to frequency, include the top-37% hash and the tail), same payloads to
   both arms, both replay orders, per the pre-registration style of the 11-18 lab.
3. Content judge: pair each ollama/llama thought, blind and order-randomised, through the existing judge panel (`core/judge_panel.py`,
   Ramses hubs; do not use :11433 as a judge). Pre-register: NO-GO if llama thought quality (panel win-rate) is below 45% or JSON/key parse
   or think-leak rate is worse; KEEP-GOING if equal within noise. Also report prefix reuse (`cache_n`) per system-hash variant to bound
   the 0.24 s prefill part of the saving; the 0.65 s decode-speed part (29.9 vs 37.2 tok/s) is hash-independent.
4. Re-measure the idle drop on the varied-system-prompt corpus; D-0529's bar is >= 0.5 s per idle call.

## 5. Go/no-go for the founder (not decided here)
Evidence for: 0.84 s median idle drop (>= 0.5 s bar), 100% JSON parse both arms, 11 s per human chain, GPU offload proven.
Against / unknowns: pre-registered P1 (1.0 s) missed by 0.16 s; live system-prompt variability untested; no judge-panel content check;
supervisor spec, health path and concurrency untested; reverts need a supervisor edit plus restart. Recommendation: run step 4
before deciding; switching is `NASCENCE_HOT_LLAMA=1` plus the supervisor spec change, reversible by removing both.
