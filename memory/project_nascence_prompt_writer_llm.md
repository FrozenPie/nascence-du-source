---
name: project-nascence-prompt-writer-llm
description: "Staged plan docs/staged/prompt_writer_llm.md (11-22): offline test arms for a prompt-writing/selecting LLM inside the MoE seat benchmark; D-1012 open; nothing built"
metadata:
  node_type: memory
  type: project
  originSessionId: 9fee5e9c-277a-414f-a6c7-07b172465283
  modified: 2026-11-22T09:10:20.534Z
---

Staged 2026-11-22 from the founder chat (T-0182 -> I-0203/I-0204). Test-only: arms are control, scripted ablation, selector only, and a writer x reader matrix (same model as reader, and a different family), judged by a third family. A writer must beat the scripted selector or it is not built. Fidelity check: a rewrite may not add any named entity or number absent from its input parts; above 10 percent failures the writer arms are dropped.

**Why:** the idle assembly is gated by dice rolls and timers, not relevance (non-thread ticks: up to 15 parts, 14.4k chars, fresh system prompt almost every tick, F-5579/F-5583); the founder wants to know if a model can assemble it better, including the same model it writes for.

**How to apply:** the runtime half stays ON HOLD (founder 11-14, prompt_manager); D-0774 hold lifted only if the founder rules D-1012 yes. Results never move a seat or edit a prompt (D-0876). Writer is stateless (one call per proposal), reading to confirm with the founder. Fits as Prong C of [[project-nascence-prompt-manager]]'s sibling plan moe_seat_benchmark; needs Du stopped for hot-lane runs. Uptake numbers are F-5585 (lexical, association only).
