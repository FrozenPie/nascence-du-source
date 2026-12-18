---
name: project-nascence-ambiguity-window
description: "Ambiguity Window (I-0099, 2026-10-19) — a short deterministic lookback (last sentences, Du's recent actions, Travis's last message) that settles anaphora like 'I plant them now'; DESIGNED, nothing coded"
metadata:
  node_type: memory
  type: project
---

Staged plan `docs/staged/ambiguity_window.md` (ROADMAP-linked). Born 2026-10-19 when Du told Travis "I plant them now" and no deed fired: "them" had no antecedent for the deed classifier, and "I step out into the damp air" can't be told literal from figurative without scene context.

- Design: new pure, zero-LLM, fail-open `core/ambiguity_window.py` building a read-only snapshot per reply (last ~4 sentences, previous 1-2 Du turns, location/held items/last ~5 actions from `data/hands_trace.jsonl`, Travis's last message). First caller `core/conversational_action.py`, which absorbs the crude `resolve_pronoun_objects`.
- Founder ruling (2026-10-19, chat): Travis's last message belongs in the window, as context only (plan section 4 law).
- Why not a better judge: `literal_will` gray-zone judge sits ~66% vs an 80% gate (D-0021 NO-GO); a cheap local window is the lever.
- Status: DESIGNED, nothing coded. Gate: Stage A replay shows more answered willed deeds than the guard alone with false fires no higher than the 12% autonomous baseline (F-2303). Reuse the J-1689 / F-2380 cross-sentence corpus.
