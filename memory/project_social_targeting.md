---
name: project_social_targeting
description: "Social system targeting fixes shipped 2026-05-29 — ghost targets, cross-location misses, and deferred mutual pairing via notification vestiges."
metadata: 
  node_type: memory
  type: project
  originSessionId: 15e5ca36-7b6d-43ff-b89e-f62923443f9e
---

First real social interactions: R96 produced 2 REFUSAL mini-dialogues (Nellie Bly/Pepys, von Neumann/Murrow). Zero MUTUAL full dialogues by R97.

**Why:** (1) ~21% ghost targets ("Stranger", "None", "The Social Pulse") when spirit is alone. (2) ~21% cross-location misses — spirits naming valid spirits who aren't in their building. (3) Mathematically near-impossible mutual rate with ~4% SOCIAL per round — requires A→B AND B→A same round.

**Three fixes shipped 2026-05-29 to `parallel_dispatcher.py`:**
- Fix A: Remove `SOCIAL` from `allowed_actions` when no nearby spirits are present. Ghost targets eliminated.
- Fix B: `target_person` JSON field instruction changed to "EXACT name from NEARBY SPIRITS list above — must match exactly as listed". Reduces cross-location hallucination.
- Fix C: UNREQUITED outcomes now write a `social_notification` vestige (importance=1.8) into the TARGET's memory: "[SOCIAL: APPROACH] {actor} sought you out at {loc}…". This surfaces next round via L3 memory and nudges the target to respond with SOCIAL → actor in a future round, enabling deferred mutual pairing without same-round coincidence.

**How to apply:** After next restart, watch for `social_notification` vestiges appearing in dispatcher log, and for MUTUAL pairs forming in rounds following an UNREQUITED approach. First full dialogue expected within 5–10 rounds.

**Why:** [[feedback_memory_is_emergence_path]] — notification vestiges use the memory system itself as the social signal carrier, which is architecturally consistent with the sim's philosophy.
