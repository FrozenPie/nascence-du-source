---
name: project-nascence-session-handoff-20261031-095324-hot-lane-prefill-bottleneck-measured
description: 2026-10-31 session — Du profiled live; verified the hot lane (ollama :11433, qwen3.5:9b) re-prefills every prompt because ollama never reuses the KV prefix while a plain llama-server does (F-3426); jobs J-2675/J-2676/J-2677 and decision D-0529 filed; Elite-as-model thread (T-0112..T-0114, F-3424, F-3425).
metadata:
  type: project
  originSessionId: 12b1fc18-462e-44b2-8bd1-d4eff1927e3c
  sessionStarted: 2026-10-31 08:57:16 UTC
---

Full handoff: `C:\Nascence\docs\session_handoffs\HANDOFF_20261031_095324_hot-lane-prefill-bottleneck-measured.md`.
Report with every number: `C:\Nascence\docs\lab\du_live_profile_2026-10-31.md`.

The one durable fact: ~2,900 hot-lane calls/day each pay full prefill (~3 s of a 5.5 s idle thought; human turn 11 sequential calls / 75 s), lane queueing is zero, RAM/disk are not bottlenecks. The remedy (serve the Self seat through a prefix-reusing llama-server) is a serving-layout call, D-0529, gated on J-2675 (free instrument) and J-2676 (Du-down lab). Related: [[project-nascence-hot-lane-no-prefix-cache]], [[ops-ramses-ollama-retired]], [[project-nascence-continuous-stream]].
