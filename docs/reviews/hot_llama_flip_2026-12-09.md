# Hot lane served by llama-server: flipped 2026-12-09 (D-1422, J-5682 lineage)

Founder (Travis, 12-09 chat) ruled D-1422: serve :11433 (the same qwen3.5:9b) from llama.cpp's llama-server instead of
ollama, from the next Du start. Claude prepared and flipped it. Control vectors / mood steering are NOT part of this
change (D-0862 part 2 stays the founder's).

## What changed
- ONE switch: `data/hot_lane_engine.txt`, first word `llama` = llama-server; absent / empty / any other word = ollama.
  Read by `core/hot_lane_engine.py`, which is used by `core/model_client.py` (request shape), `scripts/supervisor.py` (which
  server it starts and watches) and `scripts/launch_servers.ps1` (Control Panel [1]/[2]/Full Start; reads the file by hand).
  Each process latches the answer at its first read, so editing the file under a running Du or supervisor changes nothing
  until both restart. The old env `NASCENCE_HOT_LLAMA` still overrides when set (tests, labs); no launcher sets it.
- Supervisor: `hot_ollama` spec is replaced (not joined) by `hot_llama`: `llama-server.exe` from ollama's `lib\ollama`,
  cwd `cuda_v12`, `GGML_BACKEND_PATH` set, `-m <qwen3.5:9b blob via resolve_blob.py> -ngl 99 -c 24576 -np 1 --jinja
  --flash-attn auto --no-webui --port 11433`, health `/health`, proc_match `llama-server`, warm = one tiny `/v1/chat/completions`.
  Window 24576 is unchanged (the founder's dial); no KV quantisation. CPU hubs untouched.
- Self-check: the supervisor logs "hot lane engine ok: llama" (or an ERROR on mismatch) after its first sweep; model_client
  runs the same check once per process on the first hot-lane call and prints `[hot-lane] ...`. llama-server answers `/health`
  and not `/api/tags`; ollama the reverse.
- The switch file is in `data/` (not in git). Nothing else in git needs reverting for ollama to be what starts.

## Measured (1080 Ti, -c 24576 -np 1, Du down)
See startup_flips_2026-12-09.md section F for the numbers.

## REVERT (one line, then restart)
```
del C:\Nascence\data\hot_lane_engine.txt
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Nascence\scripts\start_supervisor_detached.ps1
```
Before the second line stop the running supervisor and llama-server (Control Panel Stop, or kill the supervisor python
first, then `llama-server.exe` on :11433), so the new supervisor starts ollama on :11433. Then start Du. Du must be
restarted too (his model_client latched the old answer). Mismatch symptom: `HOT LANE ENGINE MISMATCH` in the supervisor
log / Du's console, every hot-lane call failing.
