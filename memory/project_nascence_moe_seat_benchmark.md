---
name: project-nascence-moe-seat-benchmark
description: "MoE seat benchmark plan (staged 2026-11-22): measures small-active-parameter MoE models per machine and prompt shape; Phase 0 and first local lab runs done, thresholds ruled D-1000, changes no seat"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:46:11.888Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: C:\Nascence\docs\staged\moe_seat_benchmark.md (slug moe_seat_benchmark, parent prompt_seat_routing, cluster 6). Read it with `estate.py get moe_seat_benchmark`, not whole.
Origin: T-0180 / I-0199. Mixtral on Ramses :11438 timed out on 70% of grounder calls; the 11-18 seat benchmark never included an MoE.
Guardrail: results never edit core/model_client.py, core/judge_panel.py or any seat. A seat move is one /decide ruling per prompt (D-0876).

State as of 2026-11-27 (taken from the plan's own Current State and the ledgers, not re-measured):
- Phase 0 done 2026-11-22 (read-only shortlist, section 11). Local lab runs the same day with Du down: thread sweep (F-5575); Ministral-8B, Gemma 26B-A4B and Qwen3.6-35B-A3B load in llama.cpp build 9038; 15-task coding bank (F-5590, inferred, bank saturated). Notes: docs/lab/moe_bench/NOTES_2026-11-22.md.
- D-1000 ruled by travis 2026-11-22: pass thresholds 1-4 accepted as written; memory runs at 3200 MT/s.
- scripts/moe_seat_benchmark.py (J-4919) and the harder code bank, voice bank and Ramses bench script (J-5034..J-5036) were built on job-run branches, unmerged when last recorded. No Ramses numbers; the founder has to carry the script over.

Not done: context axis, KV quant, prompt-shape replays, Prong A banks, soak. Open job J-5033.
The plan-state `next` line still names the D-1000 ruling although it is ruled (seen 2026-11-27, J-4895).
