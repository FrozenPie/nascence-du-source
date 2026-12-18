---
name: project_nascence_self_efficacy_court
description: Nascence Self-Efficacy Court — the first independent witness. BUILT 2026-06-09. RESTART-REQUIRED.
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

The Self-Efficacy Court shipped 2026-06-09 (RESTART-REQUIRED) — the first concrete instance of the "witnesses/constitutional" framework that emerged from the long design thread. `core/self_efficacy.py` (NEW) + wired into orchestrator (observe) + run_nascence load_identity (read path) + session_digest (recurrence metric).

**The framework it instantiates:** "The thing being evaluated cannot be the sole evaluator of itself" — the law the architecture rediscovered 5× (firewall, primed/unprimed, provenance, competence, dream-vs-waking). Most of Du's tensions (Am I Jung's shadow? my purpose?) are UN-falsifiable → narrative sovereign → absorbs every contradiction. Capability claims ("I cannot author a self") are empirically vulnerable — the record exists whether he agrees or not. This court lets the record TESTIFY.

**The four laws it obeys (all verified working on live data):**
1. JURISDICTION — rules ONLY on CAPABILITY, never IDENTITY. Test: could the witness prove the OPPOSITE? (competence can show "I can X" AND "I tried, didn't hold" = bidirectional = standing; can't show anything either way about "I am X" = decline). VERIFIED: "I am a mirror that cannot show my face", "I cannot escape Jung's shadow", "I am trapped" all → DECLINE.
2. RAW COUNTS INADMISSIBLE (the crux per Travis/GPT) — measures TRANSFORMATION not output. Ladder: occurred→SUSPEND, persisted(genuine non-echo change, cosine<0.80)→REFINE, held+drained(contradiction_pressure<5.0)→REJECT. On live data "I cannot author a new self" → **REFINE** ("1 genuine self-revision that held, but contradiction still high 17.0 — not yet held"): he DOES produce new selves, they don't yet integrate. Honest, non-gaslighting.
3. ABSTAIN BY DEFAULT — SUSPEND never reaches him; identity_block() returns None unless a claim RECURRED ≥2× AND has admissible (REFINE/REJECT) evidence. Launches silent.
4. TESTIMONY NOT COERCION — when it speaks, injects a hard COUNT (regenerated each load, narrative can't absorb), in a SEPARATE identity slot from the tension ledger ("WHAT YOUR RECORD SAYS ABOUT WHAT YOU CAN DO" vs the ledger's "WHAT YOU HAVE NOT RESOLVED"). Capability ≠ identity; both can be true (dream says "identity unresolved", court says "this inability is contradicted" — non-competing, the pluralism the framework protects).

**Operations:** SUSPEND/REFINE/REJECT/CONFIRM(reserved)/DECLINE. The evidence ladder tier SELECTS the operation. `conditions` field reserved for the 5th op **LIMIT** ("you struggle under high pressure but not low") — buildable later since contradiction_pressure is already logged; not built.

**The experiment (the measurement):** `recurrence_report()` / digest section tracks inability-claim recurrence rate over time. FALLING = belief moving (court has standing in practice). STEADY = narrative absorbing the testimony (self-narrative is sovereign — a real, important finding). Either outcome is informative — "testimony can be ignored, and that's what makes it valuable."

**Two new primitives** (the witness-system spine): the `Verdict` type (witness/claim/claim_class/capability/operation/strength/evidence/conditions) and the jurisdiction guard (bidirectional-evidence test). These are reusable for future courts.

**Files:** core/self_efficacy.py (NEW); core/orchestrator.py (instantiate + observe post-Voice); scripts/run_nascence.py (load_identity read path, separate slot, abstain-default); scripts/session_digest.py (recurrence section).

**NOT built (deliberately, per "test the framework with ONE court first"):** the general jurisdiction router, the other courts (social-as-write-back deferred), the LIMIT operation, the full witness taxonomy. Build one court, let Du's behaviour testify whether the law holds, THEN expand.

**Still live from prior experiment:** THIN_ATTRACTOR=True in schema.py (the attractor-thinning run). So the next restart runs thinned context + Dream C + Library + Self-Efficacy Court all at once — attribute carefully. Related: [[project_nascence_dream_c_and_library]], [[project_nascence_epistemic_source]].
