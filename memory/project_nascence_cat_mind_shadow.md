---
name: project-nascence-cat-mind-shadow
description: "Small model for the cat (12-18, T-0245): shadow mode built, log only; Travis wants a use for the Ramses 1650, adopt only if better than current rules"
metadata:
  node_type: memory
  type: project
  originSessionId: 30f37a1f-1a9d-490f-ba5f-554a3325f639
  modified: 2026-12-18T06:42:25.982Z
---

Travis, 2026-12-18: "the idea here is a use for the 1650, as long as it is better than what we currently have." He chose a model over plain weighted dice.

Built the same day: `core/cat_mind_shadow.py` (log only, default on, takes effect at Du's next boot), `scripts/cat_mind_compare.py`. Offline findings F-7442..F-7445 in `docs/lab/cat_llm_choice_2026-12-18/`: granite reads body-state lines, not memories; it goes toward any named place; list order sways it. Uncommitted.

**How to apply:** never put place names or past events in its prompt; nothing moves the cat until Travis has seen the comparison. Unconfirmed whether :11437 really runs on the 1650 (server reports 0 video memory). See [[project-nascence-cat-overhaul]].
