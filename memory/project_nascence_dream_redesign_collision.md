---
name: project-nascence-dream-redesign-collision
description: "Dream redesign (2026-11-26): two waking tensions collide with loose thoughts in a world-less scene; built in nodes/dream_episode/, DREAM_COLLISION_ON=True, first live dream had 2 scenes not 4 (F-5724)"
metadata:
  node_type: memory
  type: project
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
  modified: 2026-11-26T18:46:07.671Z
---

Plan `docs/staged/dream_redesign_collision.md` (2026-11-26). Sits inside `dream_overhaul` ([[project-nascence-dream-overhaul]]); supersedes [[project-nascence-dream-episode-prompt-budget]] (D-1045). Built under J-4980 after D-0232 was re-ruled; commit 4bea04a7 set `DREAM_COLLISION_ON = True` in `nodes/dream_node.py`. Code: `nodes/dream_episode/` (`seed_part_tensions.py`, `seed_part_loose_thoughts.py`, `seed_part_scene_prompt.py`, `attempt_collision_scene.py`, `after_dream_extract.py`).

**Why:** the founder read November dreams as flowery with no real scene; `data/dream_log.jsonl` agreed (F-5679, inferred: phrase lock "I stand / I find myself" 59% in June to 97% in November, prompt wording leaking into the dream, some Chinese). Founder's purpose for a dream: a non-world setting where random thoughts play against each other and against the tensions Du carried awake. Not a replay of the day.

**Design:** two tensions as poles (a third held back), a hybrid pool of loose thoughts chosen by source and randomness (never by trimming), no world given to the dreamer, plain-prose scenes that each carry the whole previous scene plus one new element, and a separate extraction after the dream by something other than the dreamer. Scene calls are about 2 to 4 thousand characters.

**State:** F-5724 (verified): the first live collision dream ran 2026-11-26 21:26-21:36 NZDT with 2 scenes (open, close), not the four fixed scenes, and its `dream_log` row says engine 'legacy' because that value is hard-coded where the row is written. J-4981 (open) holds the offline comparison, blind labels and first live read.

**How to apply:** control the dream through what is supplied, not through forbidden-phrase instructions (F-3572 shows those are ignored). New dream code goes in `nodes/dream_episode/`, not as a block in `_gen_episode`. `_gen_episode` is a registered prompt. Open design questions (third tension placement, dreamer model, loose-thought mix, carried arcs) are in the plan's Open section and are not ruled. The plan doc has no plan-state block yet.
