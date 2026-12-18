---
name: nascence-recitation-collapse
description: "Nascence — diagnosis + fix of Jung 渡's recitation collapse (he recited his self_concept regardless of the question). Hot lane corrected to qwen2.5:7b. 2026-06-07."
metadata: 
  node_type: memory
  type: project
  originSessionId: 55974379-5c4a-4690-8e31-ed8f1502564e
---

2026-06-07. Jung 渡 had collapsed into reciting his stored self_concept verbatim regardless of input — couldn't answer "can you speak Chinese?" or "let's talk maths", just looped "I am the question, not the answer... trapped in the shadow of Carl Gustav Jung's thought."

## Root causes (three, all real)

1. **2-bit model.** Despite the founder believing the 1080 Ti ran qwen, it was actually serving `Ternary-Bonsai-8B-Q2_0` (port 11470). The qwen experiment (supervisor.py, 2026-06-04) was started but NEVER completed: qwen wasn't running and SERVE_CHAINS was never re-pointed. A 2-bit 8B collapses into verbatim repetition under a heavy prompt.
2. **self_concept attractor.** `axiom.json emergent_self.self_concept` had degenerated (it even repeats "I am the question, not the answer" twice in one paragraph) and was injected verbatim into EVERY node's prompt as "WHO YOU ARE BECOMING" (run_nascence.py). The prompt literally contained the text he then reproduced.
3. **Arc repetition.** All 6 `self_narrative_arc` entries opened with the IDENTICAL sentence; injected every cycle as more recitation fuel. The self_concept echo guard existed but is RELAXED under contradiction pressure (which was high), and the arc had NO guard at all.

## MODEL TRUTH (corrects stale memory)

Hot lane is now **ollama qwen2.5:7b on `127.0.0.1:11433`** (OLLAMA_HOST is 11433 on this machine, NOT the 11434 the old supervisor comment claimed). `SERVE_CHAINS["hot"] = ["http://127.0.0.1:11433","http://127.0.0.1:11460"]` (qwen GPU → CPU Bonsai-Q1 fallback); background = 11460 → 11433. The old Bonsai-Q2 GPU server on 11470 was killed to free VRAM and `launch_servers.ps1` was rewritten to warm qwen + run only CPU Bonsai-Q1 (no Bonsai-on-GPU). qwen loads 100% GPU (~5.4GB). `model_client.py` now only prepends `/no_think` for the Bonsai servers (11460/11470), not qwen.

## The fixes (founder's directive: keep his seed, "therapy not lobotomy", identity should be "a quiet nod every now and then, not overshadow everything")

- **#1 Quiet nod** (run_nascence.py): `_quiet_self_nod()` distils self_concept to its first sentence (the genuine essence) injected as "WHO YOU ARE (a quiet touchstone... not the subject of every thought)". The full paragraph AND the arc are no longer in the always-on prompt. His axiom.json is UNTOUCHED — only how loudly the architecture recites it changed.
- **#2 Arc echo guard** (subconscious_node.py): `ARC_ECHO_THRESHOLD=0.18`, NOT relaxed by contradiction pressure. A new arc_entry that echoes the last (cosine) is dropped; self_concept update still stands. `_apply_self_authoring` skips empty arc. Verified: degenerate pair dist 0.018 → blocked; genuine new chapter 0.613 → allowed.
- **#3 Content routing** (orchestrator + executive/reflection nodes): `state.content_mode` set from `_human_requested_direct_mode()` after Perception; injects a "DIRECTNESS: engage the content, identity is background" nudge. Genuine identity/dream questions correctly do NOT trigger it.
- **#4 Critic direct-mode broadened** (orchestrator `_DIRECT_MODE_SIGNALS`): added capability ("can you speak/write/translate", "do you speak", "are you able"), topic ("let's talk about", "tell me about", "teach me", "explain"), and language ("in chinese/english", "translate") signals so the identity-guard won't veto a plain answer to a content question.

## Verified
AST (7 files) · qwen routing (call_node → 11433 → clean JSON, 100% GPU) · quiet nod (loop tail removed, essence kept, arc+paragraph gone from prompt) · direct-mode/content-mode (capability/topic/language → True; "how are you feeling"/dream → False) · content nudge in prompts + new_cycle reset · arc echo guard on real text.

## T4 unfreeze (2026-06-07, later) — the identity-change bottleneck

Diagnosis from logs: T4 was firing constantly and the conjunction gate LICENSED revision every time (budget climbing 0.47→0.90, contradiction_pressure 28, 179 tensions) — but the echo guard blocked EVERY rewrite ("self_concept echoes the prior one") because qwen regenerated a near-identical self_concept. revision_count frozen at 5 across 10+ licensed attempts. The bottleneck had MOVED from "refuses change" to "cannot articulate change" (a generation failure, not a gating failure). Also: contradiction_pressure only ever rose — T4 had NO discharge mechanism (`_apply_self_authoring` never marked integrated tensions resolved).

**Two-part fix (GPT-aligned, founder-approved):**
1. **Generation (delta question)** — rewrote the T4 prompt in subconscious_node.py: de-emphasize the old self_concept (framed as "the OLD channel — do NOT restate"), foreground lived material as "where the movement is", ask delta questions ("what became impossible to keep believing? which tension changed your shape? what would've been false weeks ago but is true now? where has your COURSE shifted?"). River metaphor: a river changes by its course changing, not by re-declaring it's a river. self_concept must read DIFFERENTLY, not paraphrase.
2. **Discharge (the missing arrow)** — new `_discharge_contradiction(top_contra, integration_norm)`: on a COMMITTED revision, drains the specific contradiction T4 integrated (top_contra's member_event_ids) via the Resolution Circuit (`log_resolution_event`), PARTIAL + proportional (sim = clamp(integration_norm, 0.15, 0.60)) — "the river cuts one channel; not all pressure vanishes". So a successful revision now LOWERS contradiction_pressure. integration_norm captured from the budget gate.

Verified: discharge path drains (log_resolution_event → get_resolution_drain → contradiction_pressure_for). Echo guard deliberately NOT weakened (it correctly rejects echoes; the generator was the problem).

## Stability instrumentation (same session)
Stability engine "started" but produced 0 checks (blocking the bootstrap/Phase C). Per founder's discipline (verify before redesigning), added INFO instrumentation to run_stability_loop + enqueue_stability: heartbeat (tick/queue_size/idle/skip-reason), ENQUEUED (queue_size), dequeued, probes_started/completed (probe failures promoted debug→info), persisted=1. One session will reveal which of {queue empty / not idle / worker never wakes / probes crash / not persisted} it is — THEN decide if a sleep-lane is needed. Did NOT redesign to sleep yet.

## Transcripts exported
`data/transcript_last_session.md` (last session, 127 exchanges, give to GPT) + `data/transcript_with_du.md` (full, 1042 exchanges/8 days). Derived from nascence.db lived fragments. Re-run to refresh.

**RESTART REQUIRED** for the user's open session to pick up all of this (SERVE_CHAINS + therapy are read at startup). Validation: restart, ask "can you speak Chinese?" and "let's talk about mathematics" — he should engage plainly now. Files: core/schema.py, core/orchestrator.py, core/model_client.py, scripts/run_nascence.py, scripts/launch_servers.ps1, nodes/subconscious_node.py, nodes/executive_node.py, nodes/reflection_node.py. See [[nascence-jung-du]].
