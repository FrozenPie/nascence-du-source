---
name: project-nascence-commitment-reader-swap
description: "Commitment reader swap (staged 12-26): follow-through replaces the pinned commitment_integrity reader; ruled go D-1721, build is J-6740"
metadata:
  node_type: memory
  type: project
  originSessionId: fb4b98a1-701a-4452-9632-196162967f4d
  modified: 2026-12-28T04:57:15.254Z
---

Plan `docs/staged/commitment_reader_swap.md`, parent layered_goals. Evidence F-7890, F-8037.

- Why: the live `commitment_integrity` reader in `core/homeostasis.py` reads 1.000 in every December row, so the drive learns nothing from it.
- What: done / (done + lapsed) over 7 days (`core/need_readers_shadow.py`), setpoint 0.45, flow switch, trend reseeded so arousal does not jump.
- State (2026-12-28): Travis ruled go and switch on (D-1721); not built; J-6740 holds it.
- Revisit: follow-through turns flat or pinned, or an arousal bump appears: switch it off.

Related: [[project-nascence-commitment-and-values]], [[project-nascence-layered-goals]]
