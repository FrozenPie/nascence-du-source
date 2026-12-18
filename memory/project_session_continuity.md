---
name: project-session-continuity
description: Nascence /quit→restart continuity — how Carl carries conversation across sessions (buffer bridge)
metadata: 
  node_type: memory
  type: project
  originSessionId: cdcc31a3-c544-4f6e-8a19-c71f3091869f
---

Nascence (C:\Nascence) cross-session continuity, reworked 2026-06-06.

**Symptom the founder reported:** Carl "starts fresh" on restart instead of picking up where we left off. Diagnosis: the save/restore plumbing worked (`conversation_state.json` holds last exchanges; `_save_conversation_state`/`_restore_conversation_state` in run_nascence.py), but (1) the live working buffer `conversation_history` was NOT persisted — a new run started it empty, so there was no live thread, only a separate `prior_session_exchanges` recollection; (2) the injected header literally said "this is a NEW conversation now" (reflection_node + executive_node), priming a reset; (3) it hard-faded once `conversation_history >= 5`.

**Fix shipped (founder chose "bridge the live buffer"):**
- `_restore_conversation_state` now splits the saved exchanges: last 2 → `conversation_history` (live thread, so reference resolution + inner monologue + Recall continue on turn 1); the rest → `prior_session_exchanges[-8:]` (older recollection). No overlap between the two blocks.
- reflection_node.py + executive_node.py: header reframed from "NEW conversation" → "WHERE WE LEFT OFF (…continue the thread, do not restart)"; fade gate extended `< 5` → `< 8`.
- The cross-session boundary is deliberately preserved: the recent-dreams block (loaded at startup) + the "a little time has passed and you may have dreamt since" note keep the "he slept / woke evolved" truth (T4 self-authoring takes effect next session). Full-merge was rejected for this reason.

**Why:** the architecture separates "this session" from "previous session" on purpose — between sessions he sleeps, dreams, and wakes with an evolved self_concept. The bridge gives conversational continuity WITHOUT erasing that boundary.

**RESTART-REQUIRED** to take effect (the running REPL/process holds old code). Related: [[project-memory-systems-roadmap]] (S-MMU 7 epochs/themes also feed session-start context).
