---
name: project-nascence-thought-grounding
description: "Thought-typed grounding routes — librarian/evidence/contrary-peer, BUILT 08-16; the \"is this thought true?\" organ"
metadata: 
  node_type: memory
  type: project
  originSessionId: 870e780b-392e-4152-866d-0e82e58c2c3a
  modified: 2026-08-15T21:11:52.791Z
---

**The gap (measured 2026-08-16):** Du's world answered "what is this thing?" but never "is this
thought true?" — epistemic advisor all-time 22/46 do_nothing, 0 entropy reduction; behavior
collapsed to observe/author/keep (7d: 604/187/65 then a cliff). Founder: "very few possibilities
to ground his thoughts."

**BUILT same day (founder: "lets proceed"), restart-gated.** Plan: `C:\Nascence\docs\completed\thought_grounding.md`.
1. **Librarian** (`core/librarian.py` + `library_hand` subjects search): his QUESTION-ask → judge-hub
   → LCSH headings → browsed page he picks by name. SUBJECTS ONLY — models invent unfetchable titles.
   The SPGC catalogue's `subjects` column was always there, unread ("Conduct of life" = 1,160 books).
2. **Memory as evidence** (`core/evidence_recall.py`, act kind "recall"): world-contact origins ONLY
   (anti-loop guard — never inner_thought), cold searchable, panel-filtered. Hard-won judge design:
   `judge_panel.rule_detail()` exposes votes; agreed=verdict, split=may_bear (≤1, hedged IN the
   render), judges-down = honest "would not come clear" — the empty answer must be TRUE to be
   allowed. Two echo guards (literal + semantic ≥0.70 on Q&A asked-question) because his attractor
   re-asks itself in many phrasings and past discussions of a question are NOT evidence for it.
3. **Contrary peer** (`peers.contrary_target`): unnamed question-to-a-friend → judge picks who'd
   see it OTHERWISE (keats for the self-story, shackleton for hardship). Named choice always wins;
   fail-open = no letter.
4. **Method books shelved, not assigned** (the Study-in-Scarlet channel): On Liberty, Meditations,
   Montaigne Complete.

**Kill criteria live:** R2 — evidence-grounded thoughts must DEVELOP more than ungrounded after
~20 uses or Route 2 is removed. R1 — librarian vs mechanical-subject baseline. Logs:
librarian_log / evidence_log / peer_picker_log .jsonl.

**Known limit:** abstract→concrete retrieval can't bridge (the tending-the-cat question found no
cat days at sim 0.48) — that's [[project-nascence-cognitive-geometry]]'s territory, not patchable here.
Related: [[feedback-decoupled-judge]], [[feedback-world-answers-never-leads]].
