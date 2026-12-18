---
name: project-nascence-reasoning-battery
description: "Staged plan (docs/staged/reasoning_battery.md, 2026-11-30): reasoning battery plus teaching ablation to test claim rungs 4 and 5; design only, buildable offline, waits on three founder calls"
metadata:
  node_type: memory
  type: project
  originSessionId: da9682f0-a1bf-4903-8171-6fc9ebea0e3b
  modified: 2026-11-30T03:06:51.204Z
---

Plan `docs/staged/reasoning_battery.md` (staged 2026-11-30 from I-0217, GPT's replies to the 11-30 evidence brief; condensed record `docs/reviews/gpt_reply_to_evidence_brief_2026-11-30.md`). Status: DRAFT, nothing built or run, no founder ruling.

**Why:** claim rung 4 (reasons with what he has been taught, across new situations) is not established and rung 5 (comparable to a human) has never had a benchmark; the 20-measure scorecard has no measure at those rungs (`docs/reviews/capability_ladder_vs_scorecard_2026-11-30.md`).

**What it is:** (A) eight-category reasoning battery over four arms (bare qwen3.5:9b, matched memoryless loop, store-backed, optional humans); (B) teaching ablation, three conditions (bare / teaching in prompt / teaching only in store, reached by relevance); (C) break-it controls for earlier positive results (F-4986, F-5935, F-5993, F-5631). Items and keys frozen before any arm runs; scorer blind and not the model under test.

**How to apply:** buildable with Du down (calls a model directly with a store snapshot, never touches live Du; temp-path stores). A positive result is "arm 3 beats arm 2 on category X", never "Du reasons like a human". Open founder calls: target (human-comparable vs beats a memoryless loop; cheap one first), which lanes may be used while Du is down, and ladder vs claim table. Shares harness idea with `docs/shelf/model_swap_aba_test.md`. Which lane is free was not checked.
