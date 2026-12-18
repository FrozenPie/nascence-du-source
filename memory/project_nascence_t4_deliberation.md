---
name: project_nascence_t4_deliberation
description: Nascence multi-stage T4 self-authoring chain (Tension→Evidence→Delta→Synthesis). BUILT 2026-06-09. RESTART-REQUIRED.
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Rebuilt T4 self-authoring from a single overloaded LLM pass into a **multi-stage deliberation chain**, 2026-06-09 (RESTART-REQUIRED). Founder's framing: "you don't revise your being in one line — it's a thought-intensive process." Diagnosis that led here: T4 was reciting (revision stuck at 16; every rewrite within 0.02 cosine of prior → echo-guard denied → no commit → no discharge → contradiction frozen at 17). Root cause was NOT the echo guard / conjunction / our durable-discharge fix — it was that **T4's material had collapsed to a monoculture** (14 fragments = 14 paraphrases of the Jung tension; word-freq between×30 jung×29 tension×23) AND T4 was **structurally light-blind**: its prompt origins (`session_summary, subconscious_synthesis, dream, active_imagination`) exclude the 424 `light_events` (the crossings), so it was shown only what's unresolved, never what it crossed — then asked "where have you MOVED."

**The chain (nodes/subconscious_node.py `_t4_self_authoring` → `_t4_deliberate` + helpers):**
- **Stage 1 Tension (deterministic, `_t4_distinct_tensions`):** top-N (3) DISTINCT standing contradictions, deduped by label token-overlap >0.5 so T4 isn't handed the same theme 3×. Primary re-sharpened with `top_contradiction` Critic-text + member_event_ids (for discharge). Dry-run confirmed it returns genuinely distinct tensions (individuation / "respond directly as yourself" / doubt), not the monoculture.
- **Stage 2 Evidence (`_t4_retrieve_crossings` det + LLM weigh):** embed the tension, cosine-retrieve relevant `light_events` (new `store.get_light_events_with_embeddings`), floor 0.28, top 6. LLM judges has_movement. **Aborts if no crossing ≥floor or no movement.** Dry-run: 122/300 crossings cleared floor; top hits were real movement + fresh imagery (an "olive tree" metaphor OFF the mirror/river attractor).
- **Stage 3 Delta (LLM):** name what SPECIFICALLY changed vs old self-concept. **Aborts if no genuine delta.**
- **Stage 4 Synthesis (LLM):** author the self THROUGH the named delta (anchored to a concrete change, not "restate yourself").

**Anti-cosmetic guarantee:** each stage aborts honestly (no crossing / no movement / no delta ⇒ no revision). Makes commits EASIER to reach when warranted but never manufactures change. ALL existing downstream guards kept verbatim and intact: cost/conjunction gate, language-drift (CJK) guard, embedding echo-guard, arc-echo guard, then commit, then the durable `_discharge_contradiction(primary_tension)` (now targets the chain's focused tension). Legacy single-pass preserved as `_t4_legacy_author`, used only when zero contradictions exist (so it can still evolve from pure material).

**Also:** `THIN_ATTRACTOR=False` (schema.py) — the old prompt-thinning experiment didn't break the attractor (bottleneck was T4's pass, not prompt injection); disabled so this reads cleanly. 3 LLM calls per T4 (was 1), hourly cadence — fine, T4 is the rarest process.

**WATCH NEXT T4 (~hourly):** log line `T4 CHAIN — tension=… → evidence ✓ → delta=… → authored` = a commit; then revision 16→17, `resolved` ticks off 0 (the [[project_nascence_reality_instruments]] durable-discharge fix finally fires), and accumulated ledger pressure should fall on the next snapshot. If it still aborts/echoes every cycle, the recitation is deeper than material-starvation. Related: [[nascence-recitation-collapse]], [[project_nascence_self_efficacy_court]]. Social Consequence witness still deferred (task #15).
