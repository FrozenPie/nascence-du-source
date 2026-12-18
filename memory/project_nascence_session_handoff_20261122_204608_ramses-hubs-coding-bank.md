---
name: project_nascence_session_handoff_20261122_204608_ramses-hubs-coding-bank
description: 11-22 the 15-task coding bank run on all five Ramses hubs (command-r7b 6/15 best, deepseek-r1 0/15 from a hub token cap); F-5590, screening only.
metadata:
  type: project
  originSessionId: 9997f518-f427-4937-8916-38ad8fa4a95c
  sessionStarted: 2026-11-22 09:34:40 UTC
  modified: 2026-11-22T20:46:25.269Z
---

The Ramses hubs were run through `scripts/code_bench_hub.py` (a wrapper over `code_bench.py`): command-r7b 6/15, mixtral 4/15, falcon3 3/15, granite3.1-moe 1/15, deepseek-r1 0/15, no transport failures. deepseek-r1's zero comes from the hub stopping near 1075 tokens, so it is not a capability measure. Detail is in `docs/session_handoffs/HANDOFF_20261122_204608_ramses-hubs-coding-bank.md`; finding F-5590; results in `docs/lab/moe_bench/ramses/`. Related: [[project_nascence_session_handoff_20261122_053411_moe-seat-benchmark-thread-tuning-latency-read]].
