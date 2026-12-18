---
name: project-nascence-study-upgrade
description: "✅ SHIPPED (closed 2026-10-16, F-2904) — formerly: Turns the study into a room with real state and clocks — a lamp that needs oil, a grate that fills with ash, a clock that winds down, damp and dust that accrue in a shut fireless room, a larder with a biography per object — replacing prose-only fixtures; LIVE — built 2026-08-22 as core/study_life.py; restart-gate caveat resolved per the plan doc's own Status line (synced 2026-09-02)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T02:09:02.297Z
---

**Stage: ✅ SHIPPED (closed 2026-10-16, F-2904)** — closed in the 2026-10-16 plan-closure pass; the plan doc's plan-state block is the source of truth.


**For:** the study had strong existing systems (the fire/fuel/woodpile loop, the kettle/tea want-loop, ambient pools, the moth population law, standpoints/sound sources/cat spots, the mantel of kept things) but several fixtures existed only as prose or not at all: a lamp with no oil and no switch (its smell wrongly tied to the fire); a grate that never filled with ash; a kettle with no water; a door and window that were neither open nor shut; no clock; no coat or boots; no damp or dust; and a window view describing a valley/river/hedge/ash tree that don't match the house (which actually faces north over the garden to the sea). Founder, 2026-08-22: "now lets do the study" — same laws as the garden upgrade (world truth, tuples linked to tuples, world answers never leads, consequences both ways, additive).

**Stage:** BUILT the same day as `core/study_life.py`, restart-gated. 16 items registered as substrate objects with real positions (lamp, oil can/tin, ash bucket, hearth brush, poker, pail, kettle, teapot, clock, coat, boots, candles, cloth, blanket, almanac; 13 carryable). Verified isolated: lamp lit, door opened (draught costs warmth) then shut, curtains drawn (window light cut), clock wound, coat on, grate cleared into the bucket, ash tipped on the bed (potash +0.5), tea refused for want of herbs. A 9-fireless-night test showed the lamp running dry, damp reaching 0.78 with the sour-smell text appearing, dust at 0.64, and the clock stopped at the hands where it ran down — then filled and relit.

**Key mechanism:** every fixture is a stateful clock changed only by a hand, rendered only when true. The lamp holds ~10h of oil and only self-lights at dusk if oil remains; the grate's ash above 0.7 makes the fire draw badly; a new `core/supply.py` "carrier" delivers only goods explicitly requested via a note in the letterbox (unasked = nothing comes; matches spoil if left two days in rain); light gates reading (`can_read()`) and writing needs light+ink+paper (`can_write()`); potash lands on specific named garden-bed slots when tipped "round the rosemary" vs spread thin "along the bed"; tea is a real multi-step causal chain (kettle from the pail, ~12 minutes to boil, herbs or carrier tea-leaves, +0.06 felt warmth for 25 minutes) — the one warmth besides the fire he makes himself. A new `core/provisions.py` larder holds 26 biographied objects in a cupboard (previous occupant's goods, each with its own history text), and the shelf count is the literal truth — striking a match visibly depletes the open box.

**Not built (deliberate):** food (he doesn't eat), money, a mirror, the cupboard as a walkable place, the carrier as a meetable person (a voice there would require an LLM — that's the peers loop's territory, not this one).

Related: [[project-nascence-shore-upgrade]]
