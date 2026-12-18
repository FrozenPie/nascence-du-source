---
name: project-nascence-prompt-program
description: "Prompt program (staged 2026-11-23): the index over the plans about Du's prompts, saying which plan owns which decision and in what order they depend; owns no design, nothing built"
metadata:
  node_type: memory
  type: project
  modified: 2026-11-26T18:46:52.417Z
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
---

Plan: C:\Nascence\docs\staged\prompt_program.md (slug prompt_program, cluster 6). Small (6 KB); read it with `estate.py get prompt_program --section N`.
Why it exists: six plans about Du's prompts grew up separately (founder 2026-11-23: "Du's prompts are integral to who he is, we want to make sure we have them set up properly"). It does not merge them; jobs, findings and decisions still key on each plan's own slug.
Plans it links: prompt_registry, prompt_manager, prompt_seat_routing, du_prompt_model_benchmark, moe_seat_benchmark, prompt_writer_llm, judge_seat_reliability, tiny_bonsai_tricks_benchmark.
Sections: 1 why a prompt change is not an ordinary code change; 2 who owns which decision; 3 dependency order; 4 open blockers.

The two blockers its plan-state `next` line names are both ruled by travis 2026-11-22: D-1000 (MoE pass thresholds accepted) and D-1013 (prompt_manager owns the join of data/prompt_provenance.jsonl, data/llm_calls.jsonl and the seat-routing shadow-runner log). The `next` line had not been updated when seen 2026-11-27 (J-4918).

Start here before any prompt wording, registry, seat routing, benchmark or prompt-writer work, to find the owning plan.
