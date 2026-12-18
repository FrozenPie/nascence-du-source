---
name: project-nascence-du-pulse-spec-conversation-block-and-flag-age
description: "Spec only (J-4914, 2026-11-26), nothing built: a du-pulse conversation block and age figures on missing-object flags"
metadata:
  node_type: memory
  type: project
  originSessionId: 87e17461-467c-451b-b145-1e0611839e41
  modified: 2026-11-26T18:46:12.020Z
---

Plan `docs/completed/du_pulse_spec_conversation_block_and_flag_age.md`: the fourth of four du-pulse specs drafted under J-4914 (from skill suggestion S-0026 via J-4695). SPEC ONLY, nothing built. Touches `scripts/du_pulse.py` and `core/missing_object_flags.py`.

**Part A, conversation block:** a pulse section showing the recent human-to-Du exchange, read from the tail (about 2 MB) of `data/nascence.log` lines `[CYCLE x] human:`, grouped by CYCLE id. Human-reader text only, so `clip_field` is allowed; it must never be fed to a model. Fail-open if the log format drifts.

**Part B, flag age:** the 14-day age window is already built (`triage(window_days=14)`, F-0690, J-0498). The remaining gap is that the pulse does not print the age of the newest flag or of each critical phrase. Row `ts` is the memory-fragment timestamp, not scan time; the spec says to confirm that is the intended age.

**How to apply:** one founder question is open in the doc and not yet in /decide: is Part B worth building given the window is live. Do not build Part B before that is answered. The plan doc has no plan-state block yet.
