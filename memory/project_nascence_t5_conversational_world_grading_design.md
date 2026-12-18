---
name: project-nascence-t5-conversational-world-grading-design
description: "🔵 DESIGNED only — T5 conversational skills redesigned so only a world answer (a hand deed graded ok/refused) earns a rung; Travis's correction is veto-only, use count credits nothing (J-3832, D-0676, F-4448); phase 0 read-only volume measure J-3862, phase 1 shadow J-3863, founder call D-0741 on the 22 existing talk rows."
metadata:
  node_type: memory
  type: project
---

**For:** Plan `docs/staged/t5_conversational_world_grading_design.md` (child of `docs/plans/t5_procedural.md`). Today every conversational (`talk:`) skill is born `persisted` (22 of 22) because cluster members credit themselves, and 62 of 77 clusters had no human member (J-3179). D-0676 (travis, 2026-11-04) ruled: redesign around world grading.

**Design:** only a deed-bound posture (a Travis-authored trigger followed by a hand firing or world state change that the world answers ok/refused) can earn a rung; Travis's next turn can dock a rung but never grant one; Du's own use count credits nothing. Nothing is added to any prompt or readout Du sees.

**Volume read (F-4448, inferred):** of 61 farewell-worded human turns only 9 had a hand within 30 min; 33 human turns since about 10-26. Expected outcome: conversational half near-empty for months, which is a correct result.

**Phasing:** phase 0 read-only replay with placebo (J-3862); phase 1 shadow log, restart-gated (J-3863); phase 2 live ladder only on founder go-ahead if at least 3 qualifying clusters per month, else retire per D-0676's defeater.

**Open:** D-0741 (cap and archive the 22 existing `talk:` rows vs grandfather; collides with D-0723); whether G2 (sleep onset) is an admitted deed type; whether to widen to peer replies.

**Why:** records that T5's conversational slot should fill only when the world has actually answered.
**How to apply:** do not build phase 1 or change the ladder before phase 0 reports volume and the founder rules D-0741.
