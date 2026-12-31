# Hot llama-server stalls at request boundaries: observe-only probe (J-6532, 2026-12-25)

Source: F-7760 (J-6494). Scope here was limited by the coordinator to OBSERVE ONLY: no server was started, stopped
or reconfigured, no thread count was changed. The fewer-threads arm is not run; the command for it is at the end.

## What was run

`scripts/J-6532_hot_stall_probe.py run --blocks idle,busy,idle,busy --block-min 6.5` with Du down, lab claim held.

- Hot server as it stood: pid 43036, started 12-23 13:05:46, `-ngl 99 -c 24576 -np 1 --cache-ram 2048`, no `-t`.
- Load: 24 fixed synthetic prompts (400 to 28,000 characters of repo doc text, a shared system line, 40/120/250
  token answers), seeded order, sent one at a time to `/v1/chat/completions` with the same payload shape Du uses.
- judge2 (:11440, falcon3:7b, 14 threads): idle in blocks 0 and 2, answering back-to-back 200-token calls in blocks
  1 and 3 (63 calls, all ok, median 12.2 s each).
- Sampler: once a second, psutil on the llama-server process (cpu time, per-thread cpu, io, page faults, threads,
  memory), judge2 cpu, machine cpu, ram, disk; GPU from nvidia-smi.
- Data: `docs/lab/J-6532_data/` (client_calls.jsonl, sampler.jsonl, gpu.csv, llm_latency.jsonl, the server log slice,
  meta.json). `scripts/hot_server_stall_report.py docs/lab/J-6532_data` reads it and gives the same gap numbers.

## Result: the stalls did not reproduce

312 hot calls in 26.5 minutes, 0 failed. Server tasks joined to client calls one to one (every token-count pair matched).

| gap | judge2 idle (151 calls) | judge2 busy (161 calls) |
|---|---|---|
| pick (post to get_available) | p50 0.014, p99 0.114, max 0.114 s | p50 0.019, p99 0.129, max 0.141 s |
| cache (get_available to launch) | p50 0.074, p99 0.144, max 0.181 s | p50 0.122, p99 0.294, max 0.327 s |
| release (total-time to release) | max 0.006 s | max 0.001 s |
| answer return to client | max 0.085 s | max 0.101 s |

No boundary gap over 0.5 s in either arm. A busy judge2 adds about 0.05 s to the cache step and nothing else.

How much this rules out: at F-7760's live rates (pick gap over 5 s in 0.40% of joined tasks, release gap over 5 s in
0.03%), 312 calls would be expected to show about 1.2 pick gaps and 0.09 release gaps. Seeing none has a chance of
roughly 29% even if the live rate held here. So this is a weak negative on its own.

## What the sampler shows (the stronger result)

- During a call the llama-server process uses one core: cpu 0.99 s/s (p95 1.02, max 1.06), and exactly one thread is
  ever active (max 1 of 101 to 102 threads) in all 1,575 in-call samples. The 32-thread pool F-7760 pointed at is idle.
- With judge2 busy (13.9 cpu-seconds per second) the machine sits at 32% cpu (p95 37.6%) of 64 logical cores, and the
  hot process still gets its one core (0.95 s/s). There is no cpu contention between the two servers in this setup.
- Page-fault bursts of 110,000 to 170,000 a second happen in both arms (prompt-cache save and restore); they do not
  line up with any gap. Ram available never fell under 31 GB. Process file io was nil.

Reading (inferred): two servers alone do not produce the stall, and lowering the hot server's thread count is
unlikely to be the lever, because those threads are not running. Whatever holds the server for 5 to 40 s live needs
something this lab did not have: Du's own process and its bursts, the dreamer or :11445 working, the hour after a
server start, or image calls through the vision projector (which runs on the CPU, `--no-mmproj-offload`, and is the
one path where the thread pool would be used). None of these is shown.

## Not done, left for the founder

The fewer-threads arm needs a server restart. In a standalone PowerShell window (not from Claude Code), with Du down
and the supervisor stopped from the Control Panel so it does not bring the old spec back:

```
Stop-Process -Id (Get-NetTCPConnection -LocalPort 11433 -State Listen).OwningProcess
& "C:\Users\USER\AppData\Local\Programs\Ollama\lib\ollama\llama-server.exe" -m C:\Users\USER\.ollama\models\blobs\sha256-dec52a44569a2a25341c4e4d3fee25846eed4f6f0b936278e3a3c900bb99d37c -ngl 99 -c 24576 -np 1 --jinja --flash-attn auto --no-webui --port 11433 --host 127.0.0.1 --cache-ram 2048 --mmproj C:\llama_models\qwen35_9b_mmproj\mmproj-BF16.gguf --no-mmproj-offload -t 4 --threads-http 4 2> C:\Nascence\data\server_hot_llama.err.log
```

then in a second window `python scripts\J-6532_hot_stall_probe.py run` and `python scripts\J-6532_hot_stall_probe.py analyze`
(the run overwrites `docs/lab/J-6532_data/`; copy the folder first to keep this baseline). Given the sampler result,
a better next step than that arm is the same sampler left running beside Du while he is up, so a real stall is caught
with the process state around it (J-6532's follow-up job).

Rough edge: `scripts/hot_server_stall_report.py` ends with a ValueError (max of an empty list, line 148) when a data
dir has no call that was waiting at release; the gap tables print before it.
