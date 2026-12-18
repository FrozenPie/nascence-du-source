---
name: project-nascence-session-handoff-20261122-053411-moe-seat-benchmark-thread-tuning-latency-read
description: MoE seat benchmark staged (docs/staged/moe_seat_benchmark.md), first 3 GGUFs fetched; Mixtral :11438 is 76% of Du's call time with 33% failing (F-5574); thread-sweep track T1 added; D-1000 open; nothing loaded or timed, no seat changed.
metadata:
  type: project
  originSessionId: d2fc3a97-e326-4f34-aaa8-f5a177114c4d
  sessionStarted: 2026-11-21 20:37:27 UTC
---

Travis wants to replace the timing-out Mixtral hub on Ramses :11438 and test small-active MoE models, measured separately for usefulness and for speed on each machine. Plan: `docs/staged/moe_seat_benchmark.md` (idea I-0199, thought T-0180, decision D-1000 open, finding F-5574 on where Du's call time goes). After his DDR4-3200 and CPU overclock, falcon3 hub callers got faster but gemma and the hot lane did not; track T1 (thread sweep with `llama-bench`, Du stopped) was chosen first. Full orientation, open items and warnings are in `docs/session_handoffs/HANDOFF_20261122_053411_moe-seat-benchmark-thread-tuning-latency-read.md`.

Next: T1 sweep, soak the new settings, load-test the three fetched files in `C:\llama_models\moe_bench\`, then Phase 1 with the Mixtral replacement as target. No seat changes without a per-prompt /decide (D-0876).

Related: [[project-nascence-prompt-seat-routing]], [[nascence-du-hardware]], [[ops-ramses-ollama-retired]].
