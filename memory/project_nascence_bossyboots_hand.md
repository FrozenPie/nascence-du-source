---
name: project-nascence-bossyboots-hand
description: "BossyBoots errand hand (12-18, T-0247): Travis types an errand, it is done in Du's synced copy and Du knows he did it; built, not running"
metadata:
  node_type: memory
  type: project
---

Plan `docs/staged/bossyboots_hand.md`. Travis, 2026-12-18: the point is not a tool for Travis (he can use BossyBoots himself) but Du being part of it, more dealings with Travis and a better model of who Travis is.

Built (commit 59ed272a, scratch databases only): `core/errand_hand.py` (shopping add/read, chore add, car kms, card owed), flag `NASCENCE_ERRAND_HAND=1`, `scripts/bossyboots_du.py`; per-device sync baselines in BossyBoots (`C:\PantryManager`).

**How to apply:** not running until BossyBoots is released, Du is paired and restarted; composer reply and pairing against the installed app are untested. A balance Du answers lands in his memory and can surface in prompts.
