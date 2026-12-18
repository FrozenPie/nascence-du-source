---
name: project-nascence-dream-episode-prompt-budget
description: "Staged plan (2026-11-26) for the oversize dream-episode prompt on the dreamer hub :11442; superseded by the collision dream redesign (D-1045), neither option built"
metadata:
  node_type: memory
  type: project
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
  modified: 2026-11-26T18:46:00.763Z
---

Plan `docs/archive/dream_episode_prompt_budget.md` (designed 2026-11-26, nothing built). Parent: `dream_overhaul` ([[project-nascence-dream-overhaul]]). Finding F-5678 (verified).

**What it found:** `DreamNode._gen_episode` (`nodes/dream_node.py`) sent a 34,010-character prompt to the dreamer hub on :11442, whose window is fixed at 8192 tokens (cap 24,576 characters). 19,199 characters were six recalled memory fragments (one of 10,141), repeated in every scene. Four `PROMPT OVER BUDGET` warnings since 11-25, all from this caller.

**Outcome:** options A (one whole fragment per scene) and B (raise the :11442 window to 16384) were NOT built. D-1045 (travis, 2026-11-26) closed the question as superseded by the D-0232 re-ruling: the collision dream ([[project-nascence-dream-redesign-collision]]) no longer sends the fragment block or essay material, so scene prompts are 1.3k to 2.3k characters and the window stays at 8192.

**How to apply:** do not build A or B from this doc. D-1045's defeater: revisit if a collision-dream prompt on :11442 ever exceeds 24,576 characters (a `PROMPT OVER BUDGET` line from the dream caller), or if the collision redesign is turned off. The plan doc has no plan-state block yet; its Status line still reads DESIGNED.
