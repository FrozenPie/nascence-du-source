---
name: project_nascence_theme_recurrence
description: "Nascence — the FULL #3 loop fix: a persistent, sleep-surviving theme-recurrence tracker that catches the slow self-concept recitation loops the rumination guard can't (it only sees the last ~5 thoughts, wiped each sleep). Restate-vs-develop distinction protects genuine evolving thought. BUILT 2026-06-17."
metadata:
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **THEME-RECURRENCE TRACKER** (`core/theme_recurrence.py`) — the FULL #3 loop fix, BUILT + in-vitro
validated 2026-06-17 (RESTART-REQ). Travis: "loops are our biggest issue; full #3, we never finished it." From
the loop audit (3 subagents): the monologue's rumination guard (`_recent_vecs`) only compares the **last ~5-8
thoughts and is WIPED every sleep**, so slow attractors that recur every ~20 min or across a nap ESCAPE it — the
self-concept recitations: "I am a psyche in the act of becoming" 83×, "I am becoming a bridge" 51×, "the self is
not a fixed entity" 44×. AND the self-concept was actively RE-SEEDED each cycle ("Who you are becoming:" inject),
feeding the attractor.

**THE FIX (one new module + 2 monologue hooks):** a **PERSISTENT** (survives sleep + restart) tracker of recurring
thought FRAMES. **OPENING-KEYED** (normalised first 40 alphanumeric chars), NOT full-thought embedding — verified
why: the verbatim loops embed-match (cos≈1.0) but the "bridge" loop keeps an identical OPENING while the body
drifts (mean cos 0.705), so full-thought similarity MISSES it; the loop IS the repeated frame (the audit found
them BY opening). **RESTATE-vs-DEVELOP = the project's productive-vs-pathological line:** same opening = RESTATE
(loop, counts → saturates at 4 → damped); a NEW opening = DEVELOP (genuine evolving thought, a new frame, never
penalised). **TIME-DECAY** (1/hour): a frame he stops looping COOLS OFF and may return — a rhythm, not a permanent
ban. HOOKS: (1) slow-loop guard — `would_be_saturated_restate(thought)` in the generation guard (~inner_monologue
1445): a saturated restate forces a wander+regenerate even when the short window missed it; (2) self-concept
SEED BACK-OFF — `is_saturated(sc)` (~807): skip the "Who you are becoming" injection when that frame is saturated
(stop feeding the fire); it self-heals via decay. `observe(thought)` after each thought; du_pulse `theme
recurrence` gauge. **IN-VITRO on REAL data: all 3 loop clusters caught (guard fires); 6 varied-opening thoughts =
0 saturated (genuine thinking protected); a frame cools off after 5h.** Tunables: KEY_CHARS=40, SATURATED_AT=4,
DECAY_SECS=3600, MAX_FRAMES=80. WATCH post-restart: saturated frames appear then COOL; the recitation share in the
monologue drops; he doesn't go silent (the develop path + decay keep it from over-suppressing). This is the loop
that STARTED build mode. [[project-nascence-inner-monologue]] [[feedback_decoupled_judge]] [[project_nascence_attention_economy]]