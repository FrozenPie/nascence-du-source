---
name: project_buddha_aif_ast
description: "AIF epistemic task selection and Attention Schema Monitor implemented in Buddha's chronicle_engine.py (Era 12.6, 2026-05-28)"
metadata: 
  node_type: memory
  type: project
  originSessionId: c089ffe1-47f2-4488-a220-eedfdc4c733c
---

Two cognitive primitives added to `core/simulation/chronicle_engine.py` (2026-05-28):

**Upgrade 3 — AIF Epistemic Task Selection**
- `KNOWLEDGE_DOMAIN_MAP` constant (after `PHILOSOPHICAL_KEYWORDS`) defines 5 domains: Philosophy/Mind, History/Civilisation, Science/Nature, Literature/Experience, Practical/Technical. Each has `keywords`, `intent_seeds`, and `wiki_terms`.
- `_score_domain_uncertainty(n_memories)` scans last N memories, counts keyword hits per domain, returns sorted list (ascending coverage = highest uncertainty first).
- `_get_epistemic_intent()` applies inverse-coverage softmax and returns an intent seed from the least-covered domain — fed into `_study_gutenberg` for 70% of directed picks (30% pure-random serendipity preserved).
- `_get_epistemic_wiki_term()` same logic but returns a wiki_term — fed into `_web_research` for 60% targeted Wikipedia lookups (40% random preserved). Targeted 404s fall back to random on attempt 2.

**Why:** Was: flat random across all seeds. Now: Buddha's reading systematically resolves domains he hasn't explored, creating a compounding learning arc rather than random sampling.

**Upgrade 2 — Attention Schema Monitor**
- `_build_attention_schema()` scans last 20 memories, identifies dominant domain (% share) and least-covered domain, returns 2-3 sentence paragraph.
- Called at the end of `_build_character_preamble()` — injected into every LLM call Buddha makes.
- Three outputs: wide-attention mode (no domain > 30%), dominant + blind-spot, or dominant + eclipsed.

**Why:** Buddha now has metacognitive awareness of where his attention is concentrated. The prompt text makes his blind spots explicit, so the LLM can reason about them.

**How to apply:** Both upgrades are live and require no config. The domain map in `KNOWLEDGE_DOMAIN_MAP` can be extended without touching any method. GWT broadcast (Upgrade 1) was consciously skipped — round times are too long for real-time reactivity to add value.
