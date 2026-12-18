---
name: project-nascence-idle-prompt-first-person
description: "Staged plan docs/staged/idle_prompt_first_person.md (11-29): convert idle prompt body from second to first person; scope 10,209 words / 13 files; replay built not run; nothing live"
metadata:
  node_type: memory
  type: project
---
Plan `docs/staged/idle_prompt_first_person.md` (staged 2026-11-29, J-5117, from D-1093 item 3, evidence F-5973).
The idle system text already says "I" but the body says "you" ("You are MID-THREAD", "Your current mood"). Plan converts
the body at each source. Scope measured on 467 logged prompts: 10,209 template words in 13 files.
Replay `fp_replay.py` (gen/classify/report) is built but NOT run; run it while Du is down, then founder decision.
Nothing is built in Du; live wording unchanged. Standing rule: [Du's system prompts are first person](feedback_du_systems_first_person.md).
Read it via `estate.py get idle_prompt_first_person`.
