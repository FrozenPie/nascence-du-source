---
name: project-nascence-session-handoff-20261122-204106-moe-hotlane-shakeup-benchmarks
description: 11-22/23 MoE seat benchmark + hot-lane shakeup (29 models, blind voice bank, Ramses coding run); nothing beats qwen3.5:9b on voice, MoE on the 1080 Ti wins judging/coding, Mixtral hub is the main failure; hubs still stopped
metadata:
  type: project
  originSessionId: bfced50e-2978-46e8-abd6-edcddacb100d
  sessionStarted: 2026-11-22 05:38:38 UTC
  modified: 2026-11-22T20:41:38.793Z
---

Full detail in `C:\Nascence\docs\session_handoffs\HANDOFF_20261122_204106_moe-hotlane-shakeup-benchmarks.md` and the report `docs/reviews/benchmark_report_2026-11-23.md`. Findings F-5575..F-5578, F-5586, F-5587, F-5589..F-5592; D-1000 still open; hubs/supervisor still stopped (founder), restart via `scripts/start_supervisor_detached.ps1`. GPU llama.cpp runs need Ollama's `cuda_v12` on PATH. See [[project-nascence-prompt-seat-routing]] and [[project-nascence-session-handoff-20261120-183312-jsondu-phase0-and-0b-built]] for the plans this feeds.
