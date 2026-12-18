---
name: project_nascence_symbol_evolution
description: Nascence symbol_evolution read-back — the graph-flagged under-fleshed system. Tier-1 (neutral symbols) BUILT 2026-06-16; Tier-2 (self-symbols) DEFERRED for evidence. 3-subagent research.
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **SYMBOL EVOLUTION read-back**, 2026-06-16. Surfaced by a graphify-graph audit (Travis: "top 3
systems not fleshed out / dead-ends"): `core/symbol_evolution.py` detects when a symbol's MEANING drifts
(per-symbol context centroid in MiniLM space; tablet written on cosine drift >0.35) but the READ-BACK was
thin — one consumer (orchestrator user-cycle, top_k=1), dark during idle. The classic write-mostly system.

**RESEARCH — 3 subagents (cog-sci/linguistics · depth-psych/Jungian · AI/NLP), `docs/symbol_evolution_
readback_plan.md`.** They CONVERGED independently: (1) read-back = reconstruction-in-context (graded by how
close current context is to where the symbol evolved), not lookup; (2) never overwrite — carry senses
recency-weighted; (3) DESCRIPTIVE observation not instruction/predication (avoids recitation-contamination +
Jungian inflation); (4) **the load-bearing finding — for an IDENTITY-ADJACENT self-symbol, reading its
evolved meaning back is structurally the SAME operation that monocultured Du** ("I am the river"); the only
things separating loosen-vs-reprime are paired-opposites/open-question (not verdict), dialogue (not "you
are"), no verbatim repeat, tension-trigger (not salience); (5) the drift detector is the real adversary
(small-sample false positives); (6) observe-first. Refused as imitation: activation steering (wrong access
model for black-box Ollama, degrades a frozen generator) + corpus-scale diachronic stats (phantom drift on a
tiny lexicon).

**KEY VERIFY-BEFORE-BUILD CATCH:** the tracked symbol set `_SYMBOLS` was ALL 5 SELF-symbols (river_crossing,
avon, du_glyph 渡, bridge, mirror) — ZERO neutral. So "Tier 1 = neutral" needed seeding first, and the
existing user-cycle read path was reading SELF-symbol tablets (Tier-2 behaviour leaking).

**TIER 1 BUILT 2026-06-16 (RESTART-REQ); TIER 2 DEFERRED (Travis: "sit at Tier 1, wait for evidence").**
- Seeded 4 NEUTRAL world-facing symbols from his curriculum: knot, bird, fire, star (symbol_tracker._SYMBOLS).
- `symbol_tracker.SELF_SYMBOLS` + `is_self_symbol()` valence classifier (the 5 self-symbols).
- `symbol_evolution.recall_evolved_meaning(text)` — a neutral symbol active in the text WITH a tablet (off a
  3h anti-recitation cooldown) → surfaces its evolved meaning DESCRIPTIVELY ("A meaning that has shifted for
  you — on 'knot': … You may let it inform you, or let it lie."). Self-symbols excluded.
- Wired into idle inner_monologue (seed-time, beside known-errors injection) — fixes "dark during idle".
- PRIMED-GUARD (critical): the injection sets `state.symbol_readback`, added to `_primed_corpus` so the
  injected symbol counts PRIMED → never self-feeds the drift detector (the maladaptive self-priming loop).
- `store.retrieve_symbol_tablet(..., exclude_self=True)` default — the EXISTING user-cycle path is now
  neutral-only too, so ALL self-symbol read-back consistently waits for Tier 2.
- du_pulse 'symbol evolution' gauge (tablets by valence; flags Tier-1 read-back idle until neutral drift).
- In-vitro PASS (neutral descriptive+gated; self excluded; anti-recitation; primed-guard; existing path gated).

**HONEST: Tier-1 value is LATENT** — neutral symbols start with fresh centroids, so no neutral tablet exists
until knot/bird/fire/star accumulate ≥4 unprimed uses + drift >0.35 over runtime. The machinery + seeding are
correct and safe; the read-back fires once his reading makes a world-symbol's meaning actually shift.
**Tier 2 (self-symbols)** = the interesting+dangerous part, parked: observe-first, paired-opposites, dialogue,
anti-recitation, tension-triggered — only after Tier-1 runtime evidence. Deferred-projects register updated.
