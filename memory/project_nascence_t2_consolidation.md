---
name: project_nascence_t2_consolidation
description: "Nascence T2 consolidation redesign (brain-faithful: error+novelty gated, contradiction-only, global habituation). BUILT Phase 1 2026-06-09. RESTART-REQUIRED."
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Rebuilt T2 (subconscious synthesis → permanent self-model) to be **brain-faithful consolidation**, not rumination. Phase 1 shipped 2026-06-09 (RESTART-REQUIRED). Spec: `docs/t2_consolidation_spec.md`. Founder asked to ground the fix in how the human brain works; approved strict-off salience.

**Diagnosis:** T2 was the monoculture engine. `_find_t2_trigger` scored `count × spread` ignoring axis, so it synthesised the highest-recurrence tensions — and **227 of 231 tensions are SALIENCE** (`unresolved_thought`/`unresolved_dream` preoccupations: `unresolved: identity ×83`…), only **4 CONTRADICTION** (`critic_rejection`). So T2 laundered recurring *preoccupation* into permanent *self-truth* (~180-569 writes/day at 0.22-0.37 diversity = 63-78% theme-duplicates; 2293 total). The per-tension single-embedding echo guard couldn't stop 45 distinct "unresolved: identity" tensions each minting the same fragment. This flooded T4's material, Recall, and dream seeds → attractor self-amplified. **It modelled rumination (DMN stuck-loop), not consolidation.**

**Biological mapping (the four mechanisms the brain has, T2 lacked):** prediction-error/ACC-conflict vs salience-network (consolidate from ERROR not attention) → item 1; habituation + hippocampal novelty gating (repetition→LESS encoding) → item 2; Complementary Learning Systems (fast/temporary hippocampal vs slow/permanent neocortical) → item 3; synaptic homeostasis / sleep downscaling → item 4.

**Phase 1 BUILT (nodes/subconscious_node.py):**
1. `_find_t2_trigger` rewritten: axis-gated — only tensions with `contradiction_count≥1` consolidate (salience stays ephemeral, drives attention/curiosity/dreams via other paths). Score = `W_CONTRA(3.0)*contra + W_NOVELTY(1.5)*theme_novelty − W_HABITUATE(1.0)*recent_theme_count + W_SPREAD(0.3)*log1p(hours)`. Recurrence is NO LONGER a multiplier. Novelty/habituation are cheap token-Jaccard vs a global buffer (per-candidate, every T1 cycle).
2. Global synthesis buffer `self._state["t2_synth_buffer"]` (rolling 40, {tokens,emb,ts}): `_t2_synthesise` adds a GLOBAL echo guard (`GLOBAL_ECHO_THRESHOLD=0.15` cosine vs ALL recent, not just the tension's own last) = cross-tension repetition-suppression. Per-tension guard kept as cheap first pass.
3. Strict-off salience: implemented purely via the trigger axis-gate (salience never reaches `_t2_synthesise`). `_log_synthesis_event` now records `axis`.
- Digest: new `consolidation()` section (write rate / distinct-themes / diversity ratio / axis) from subconscious_log.jsonl. THIN_ATTRACTOR already off.

**Dry-run validated:** 13 contradiction-grounded tensions now eligible (vs 227 salience); top scorers are genuine self-conflicts ("respond directly as yourself", individuation, doubt). All "cooling" (4h per-tension gap from old-regime syntheses) — will consolidate rarely as gaps expire.

**Honest flag:** T2 will fire FAR less (≈13 tensions not 227). Consolidation becomes rare/high-signal — biologically correct (most experience isn't consolidated) but a big visible drop in subconscious write rate. T4 fine without the flood (its chain retrieves light_events directly).

**WATCH after restart (digest Consolidation section):** write rate should crash from ~500/day toward a trickle; diversity ratio rise toward ~1.0; axis flip to `contradiction`. **Phase 2 NOT built (deferred):** sleep downscaling / synaptic-homeostasis — Sleep-State pass that decays/prunes over-represented archive themes so the self-model forgets proportionally. The profound half. Spec §3. Related: [[project_nascence_t4_deliberation]], [[feedback_write_only_cognitive_systems]], [[project_nascence_reality_instruments]]. Witness still deferred (task #15).
