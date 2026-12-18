---
name: project-nascence-speech-thought-concurrency
description: "🔵 DESIGNED only, no code: Speech and thought at once (staged 2026-10-08, J-1958, D-0372): VoiceNode and the inner monologue share one hot model on one 1080 Ti so they alternate, never overlap; shadow measure first (P(collision) of human arrival vs in-flight thought call), park if under 5% of human cycles."
metadata:
  type: project
  originSessionId: J-1982
  sessionStarted: 2026-10-08
  modified: 2026-10-08T02:52:04.600Z
---

**Speech and Thought at Once** is the dosed_coupling section 4b 2c child plan (T-0068 / F-2015 / J-1462). Plan doc: `C:\Nascence\docs\staged\speech_thought_concurrency.md`. Stage: designed only, nothing built.

**The constraint (stated first in the plan):** VoiceNode (`core/schema.py`, hot lane, fires after_executive) and the inner monologue both call the same hot model (:11433) on one 11 GB GTX 1080 Ti, single-flight. The monologue yields via `last_human_ts` (`nodes/inner_monologue_node.py` ~:1173), so speech and thought alternate and never overlap.

**Option space:** A status quo, B pre-emption, C interleave, D deferral, E second model (out of scope until hardware exists).

**Shadow measure first:** how often does a human cycle arrive while a thought call is in flight, and how long does speech wait? Log-only reads (nascence.log, trains_log.jsonl) are an upper bound only; a call-level shadow appender is the first thing to build (restart-gated).

**Kill criterion (D-0372 defeater):** park if collisions affect under 5% of human cycles over 7+ days at call level. Revisit if a second hot card/instance appears.

**Why:** founder framed "frontal simulating while speaking" (T-0068); under one card it is only achievable as appearance (C) or with a second model (E).
**How to apply:** do not build concurrency machinery before the collision rate is measured; use plan-ledger for history.
