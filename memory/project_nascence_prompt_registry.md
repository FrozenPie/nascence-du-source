---
name: project-nascence-prompt-registry
description: "Prompt registry (docs/staged/prompt_registry.md): single list of every LLM prompt Du sends, kept honest by prompt_registry.py check; built and maintained since 2026-10-31"
metadata:
  node_type: memory
  type: project
  originSessionId: 47124fb1-919b-47fd-b304-37f5d2df2977
  modified: 2026-11-20T11:49:09.374Z
---

Plan `docs/staged/prompt_registry.md` (founder ruling T-0115, 2026-10-31). `docs/prompt_registry.jsonl` lists every prompt Du sends to a model (112 rows covering 118 sites on 2026-10-31), found by `scripts/prompt_site_census.py`.
- Rule (CLAUDE.md): adding, removing, renaming or moving a prompt site registers it in the same change; `python C:/Users/USER/.claude/skills/prompt-registry/prompt_registry.py check` must exit 0 before a session ends. Never hand-edit the jsonl; use `add`, `set`, `retire`.
- Guideline: `docs/guidelines/prompt_registry.md`. First inventory: `docs/reviews/du_prompt_inventory_2026-10-31.md` (see also project_nascence_prompt_inventory_2026_10_31.md).
- Open job on the slug: J-3597 (epoch mood diversity, waits on 20 /quit epochs after a restart).
- Related plans: prompt_manager (project_nascence_prompt_manager.md), prompt seat routing.
