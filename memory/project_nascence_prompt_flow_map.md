---
name: project-nascence-prompt-flow-map
description: "Prompt flow map (12-01): all 148 registered prompts by line, role, real inputs and outputs, and fit with judges-never-feed-world; a map, no code"
metadata:
  node_type: memory
  type: project
  originSessionId: b847efdb-3f55-4550-bdf0-2d870ff69150
  modified: 2026-12-02T00:00:00.000Z
---

Document `C:/Nascence/docs/completed/prompt_flow_map.md` (staged 2026-12-01, second pass applied; 138 KB, never read it whole). Founder reframe: an LLM is a stateless reasoning tool; the nodes are the prompts.

It maps every row of `docs/prompt_registry.jsonl` (148) by line, role, real inputs, real output destination and fit with the principle that world information reaches Du only through his own acts. Counts in the doc: 104 ok, 17 leak, 21 n/a, 6 unclear (P-0062, P-0093, P-0099, P-0100, P-0103, P-0108).

Full fields are in `docs/staged/prompt_flow_map.jsonl`. It feeds `factory_flow_plan.md`. It has no plan-state block.

Read it with `estate.py get prompt_flow_map --section N`.
