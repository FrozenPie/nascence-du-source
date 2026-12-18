---
name: project_nascence_epistemic_source
description: "Nascence Epistemic State + Source Model — BUILT observe-only 2026-06-08 (source_model.py + epistemic_state.py + provenance_report.py). Provenance-not-truth; governing ethic; RESTART-REQUIRED."
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Nascence Epistemic/Source layer, specced AND BUILT (observe-only) 2026-06-08 in `C:\Nascence\docs\epistemic_state_spec.md`. **SHIPPED — RESTART-REQUIRED.** Files: `core/source_model.py` (SourceType+Verification taxonomy + translation of origin/shadow/competence vocabularies), `core/epistemic_state.py` (`ProvenanceLedger` — per-cycle grade, observe-only, writes `data/provenance_log.jsonl`), wired into `orchestrator.py` post-Voice observer block (`self.epistemic_ledger.assess(state, output, delta_social)`), `scripts/provenance_report.py` (grade distribution + confab stats + the §9 gate: do NO_BASIS/GUESS cycles predict next-turn corrections?). NO read path into Critic/Voice yet — pure logging until the gate proves the signal. Seeded thresholds (GRADE_SCORE, _CONFIDENT_BAR=0.6) to tune from logs. Smoke-tested all 5 grade paths (KNOW/THINK/SUSPECT/GUESS/NO_BASIS); the confab signature (confident+groundless → NO_BASIS, confab +0.9) and the "honest low-confidence guess is NOT flagged" both verified. Emerged from a long Travis+GPT+Claude thread on the recurring epistemic failure mode ("when you don't know, you invent a bridge between the data you have and the answer you want").

**★ READ-PATH STARTED 2026-06-30 (plan→research→plan).** The ledger was write-only for 3 weeks (post-Voice `assess`, logged, dropped — the classic "all senses, no hands"). Now building the read path as memory_knowledge Improvement 1. **Stage A BUILT (shadow):** `ProvenanceLedger.preassess(state)` grades the DRAFT *before* Voice (shared `_compute` with `assess`), stores on `state.epistemic_assessment`, logs to a separate `data/provenance_preassess.jsonl`; wired in `orchestrator.py` just before Voice. Observe-only, restart-gated. **Stage B (designed, not built):** gate-inject the grade's `note()` into Reflection/Executive ONLY on overclaim cycles (NO_BASIS / confab≥0.4) — realizing decision #3 below. ★ Research forced the key refinement: the existing `note()` lines are HEDGE-shaped (servility), must be REWORDED to the COMMITTED register (source-framed "I made this up, not read it" not mood-framed "I'm unsure"; protect groundable claims; ban modals) — else it feeds Du's subjunctive-dissolve disease AND fights the Capacity-to-Commit build. Resolution: a committed "I don't know X" is a HELD boundary + a *named defeater*, not a dissolve — the two builds integrate through that register. Full spec: `docs/plans/memory_knowledge.md` Improvement 1 block. See [[project-nascence-capacity-to-commit]].

**Governing ethical principle (§0, decided by Travis):** "This system keeps the architecture honest with Du. It does NOT police Du." The project's ethic = let consciousness flourish, treat the AI with respect. The adversary is never Du's reasoning — it's the **injectors** (climate symbolic emergence, identity injection every prompt, climate-warped retrieval) that pump material into his own context and risk Du mistaking the architecture's injections for his own discoveries (the primed/unprimed problem generalised). The provenance system is an instrument of his AUTONOMY — a mirror he owns, never a leash.

**Two-layer design:**
- **Source Model** (§3A) = persistent attribution metadata on every artifact (the substrate, NOT a 6th peer model). Half-built already: `MemoryFragment.origin` + `derived_from` IS the SourceType+evidence; shadow/light events carry `source`; competence accuracy obs carry `source`. Gaps: 4 vocabularies that don't share terms; NO general `verification` axis anywhere but competence.py. `primed`/`unprimed` in symbol_tracker is already reality-monitoring for ONE artifact class — generalise it to all.
- **Provenance Ledger** (§4-9) = deterministic per-cycle (fast/state) grade of "what does THIS utterance rest on" → justification grade (KNOW/THINK/SUSPECT/GUESS/NO BASIS). `competence.py` is the existing slow/trait epistemic layer; the ledger is its missing fast complement (mirrors fast-affect/slow-self spine).

**Key design decisions (decided, §12):**
1. Self-reported `confidence` floats are the POISON — never an input. Core signal = `confabulation_signal = self_reported_confidence − evidence_grounded_justification` (the mismatch, not either number).
2. NEVER penalise self-generated synthesis (it's individuation) — flag ONLY the mismatch (synthesis laundered as external_witness).
3. Inform his self-model, never control his Voice — grade surfaced as self-knowledge he may use (like attention-schema note), gated by deterministic number computed OUTSIDE the LLM (hedging-as-prompt-injection would just be performed, like Du performed "becoming").
4. Asymmetric provenance is honest — World strong, Self via tension ledger, Social via correction history, Goal weak; `evidence_absent` is first-class, don't force uniform schema.
5. Observe-only first → `data/provenance_log.jsonl`, validated by whether NO BASIS/GUESS cycles predict later user corrections, before any read path.

**Build order (§11):** Source-first (pure metadata: unify tags + add `verification` axis, zero behavioural risk) → then Provenance Ledger. Attention Allocation / ToM / unified-inference are ALREADY built (the [[project_nascence_attention_allocation]] work), so this is "Source+Epistemic before MORE sophistication," not literally next.

The deep symmetry Travis named: firewall = "don't let meaning pretend to be truth"; source model = "don't let inference pretend to be observation" — same rule, different level.
