---
name: nascence-biological-grounding
description: "Nascence Build 0.3+ — three proposed biological systems: Node 0 Thalamic Gating, Somatic Engine, Node 12 Dream Synthesis. Documented in System_Overview.html 2026-05-30."
metadata: 
  node_type: memory
  type: project
  originSessionId: f91b73f8-4e4c-46b4-9ba2-7e9423379e32
---

Three biological systems identified as missing from Nascence Build 0.3, proposed for the next architectural phase. All documented in `C:\Nascence\docs\System_Overview.html` under the "Biological Grounding" section and in the Roadmap as rows B.0, B.1, B.2.

**Why:** The current architecture is a symbolic computer. Biological brains are bounded by metabolic constraints, physiological state feedback, and require periodic offline transitions. These three gaps are the most significant structural absences.

---

## Node 0: Thalamic Gating

Pre-Perception, **no LLM**. Computes cosine distance between new `raw_input` embedding and L1 working memory. Near-zero distance → Habituation Gating bypass: skips Nodes 1–8 entirely, returns cached response or silence.

- Engineering benefit: GPU protection + DB hygiene (stops repetitive spam from contaminating episodic memory)
- Psychological benefit: emulates attention, habituation, sensory filtering
- Implementation: one MiniLM embedding call (~0ms), touches only orchestrator input handling — independent, can be added any time

---

## Somatic Engine: `state.somatic`

Three tracked variables in a new `SomaticState` tensor alongside `AffectState`:

| Field | Range | Depletion | Effect |
|---|---|---|---|
| `MetabolicEnergy` | 0–1 | Every cycle (token-count scaled) | Floor → forces Sleep State |
| `NeuralFatigue` | 0–1 | Per cycle + Critic retries | High → widens temp variance in Reflection/Voice |
| `VisceralTension` | 0–1 | Derived from Salience urgency + arousal | High → restricts Executive action space |

Recovers during Sleep State. NOT the same as Affect — affect is neuromodulation (bias), somatic is a resource constraint (hard boundary).

---

## Node 12: Dream Synthesis + Sleep State (PRIORITY)

**Sleep State trigger:** After N conscious cycles OR when `MetabolicEnergy` hits floor → orchestrator blocks external input, only background nodes run.

**Dream generation:** Subconscious (Node 11) feeds highest-weighted unresolved tension cluster → Dream Node generates symbolic first-person dream fragment → stored to L3 episodic as `origin='dream'`, `layer='episodic'`.

**Psychodynamic loop:** On waking, dream fragments enter normal retrieval stream via DB Query. Reflection and Critic must contend with symbolic shadow material — confrontation is structurally enforced, not voluntary.

**Why it's the priority:** The shadow archive and Subconscious are already producing the raw material. Dream Synthesis just consumes it. Closes the Jungian active imagination loop. Also solves a real engineering problem: offline consolidation without competing with live cognition.

**Build order:** Node 12 + Sleep State → Somatic Engine (defines when sleep triggers) → Node 0 (independent, any time).

**Why:** Biological sleep decouples consolidation from active cognition. Current Consolidation/Subconscious nodes run parallel to the hot path — biologically impossible. Dream Synthesis enforces the correct separation.

**How to apply:** When implementing: start with orchestrator Sleep State transition (block REPL, set `state.sleeping=True`), then Dream Node as a simple NodeBase consuming `subconscious_state.json` tensions, then wire Somatic Engine depletion/recovery. Node 0 is fully independent.
