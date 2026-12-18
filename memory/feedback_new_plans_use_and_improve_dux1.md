---
name: feedback-new-plans-use-and-improve-dux1
description: "Founder steer 2026-12-11: DuX1 has proven itself in basic tests; every new plan should consider how it can use DuX1 and how it can improve DuX1 where it cannot yet help."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 51bd9efd-46b3-4d85-a1e0-a70d50cf192d
  modified: 2026-12-11T01:00:18.436Z
---

DuX1 passed its basic tests, so Travis wants to push Du onto it as far as possible and use the new features that the old stores could not give. Every NEW plan should say how it would use DuX1, and where DuX1 cannot help yet, how the plan would make DuX1 better (for example by supplying the first real source of typed, confidence-bearing links).

**Why:** said in chat 2026-12-11 while redesigning the Follow Line judges. Travis: "all new plans should be thinking on how we can use and improve on dux1." More links mean better efficiency with it, not just the links that exist now.

**The aim (Travis, 2026-12-11, later the same day):** DuX1 has no live reader only because one has not been built yet; building it is the goal. A missing feature (a do-not-repeat structure, a novelty score) is a build item for DuX1, never a reason against using it. "Eventually, if it works, everything will be native dux1." Do not present "lab-only" or "not supported" as a limit.

**How to apply:**
- A new plan's first sections name the DuX1 angle: what records and links it would write, what confidence and rater fields it needs, and what DuX1 lacks for it.
- The old edge store (`memory_edges`, core/memory_edges.py) has no confidence column and no supports/cuts/follows types; DuX1's design (several ratings per record, one per rater with method and time) is the intended home for those.
- This is a planning steer, not a licence to wire DuX1 into live Du without the usual rulings; DuX1 is still lab-only until a plan and decision say otherwise. See [[project-nascence-jsondu]] and [[feedback-dux1-purpose-new-tool-not-retrieval]].
- Judges that label relations are knowledge-makers inside Du, per [[feedback-du-is-not-the-llm]].
