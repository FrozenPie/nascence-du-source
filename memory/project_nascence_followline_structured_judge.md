---
name: project-nascence-followline-structured-judge
description: "Staged plan docs/staged/followline_structured_judge.md (12-11): Follow Line judges return per-item readings (bears/kind, real/vague, scope/issue) instead of one boolean; D-1502 ruled 12-12; nothing built"
metadata:
  node_type: memory
  type: project
  originSessionId: cc814b98-5c91-496a-99ce-2107d29d62fc
  modified: 2026-12-12T08:08:11.035Z
---

Plan doc: `docs/staged/followline_structured_judge.md` (J-5905, from F-6893). Design only, no code, no switch. Parent plan: follow_line (see project_nascence_follow_line.md).

Idea: the three judges in `core/follow_line.py` (grounds and why, consequences, objection) each return one boolean and the reason is thrown away. The judge returns a small per-item reading, stored in a DuX1 side file with rater, method, time and confidence; display is decided from the details.

D-1502 (Travis, 2026-12-12): a model inside Du may judge, labelled and fallible; readings go to a DuX1 side file only (no memory_edges type), sharing the knowledge plan K1 record format; at least 80 percent different-family agreement on `bears`; "partly" is shown in plain words; per-ground `bears` stays separate from D-1393 option b until Phase 1 gives a rate.

**Why:** a yes/no on "is there support" never says which item bears. **How to apply:** next is Phase 0 (J-5998, hand-label the 12 recorded-vs-structured disagreements, no model call), then Phase 1 after J-5033 picks judge seats. The pair-reading record is built once with sleep_as_a_mode 3.8. The plan doc is authoritative; its plan-state "next" line still asks for the section 7 answers that D-1502 already gave.
