# Nascence — Cognitive Schema Reference
*The contract between all nodes. Change this document before changing any node.*

---

## Architecture Summary

One spirit. Ten nodes. One shared cognitive state.

All nodes are **Bonsai-8B** instances (baseplate). Same architecture across all nodes
ensures latent space compatibility when specialist training begins.
Every node outputs **valid JSON only** — no prose between nodes.
The Voice node is the only node that produces natural language.

---

## Hardware Assignment

| Hardware | Role | Ports |
|---|---|---|
| GTX 1080 Ti (11GB VRAM) | Hot path — fires every thought cycle | 11450–11457 |
| Threadripper 3970X (64GB RAM) | Background — timer-based async | 11460–11461 |

---

## Thought Cycle — Hot Path

```
raw_input
    │
    ▼ [11450] Perception      → what happened, what type, key entities
    │
    ▼ [11451] Emotion         → 8-float emotion vector
    │
    ▼ [11452] Salience        → urgency score, focus terms, interrupt flag
    │
    ▼ [11453] Memory Router   → retrieval keys for DB query
    │
    ▼  DB Query (no LLM)      → memory_fragments injected into state
    │
    ▼ [11454] Reflection      → internal draft thought (never shown to user)
    │
    ▼ [11455] Critic          → approve/reject + identity check (1 retry)
    │
    ▼ [11456] Executive       → synthesise all inputs into final thought
    │
    ▼ [11457] Voice           → rewrite in spirit's exact voice
    │
    ▼ final output
```

---

## Node Contracts

### Perception `port 11450`
**Reads:** `raw_input`
**Writes:** `perception`
**Fires:** every input event

```json
{
  "event_type": "input | silence | internal | memory_surface",
  "context_type": "question | statement | command | reflection | ambiguous",
  "entities": ["entity", "..."],
  "summary": "one sentence"
}
```

---

### Emotion `port 11451`
**Reads:** `perception`
**Writes:** `emotion`
**Fires:** after Perception

```json
{
  "joy": 0.0,
  "fear": 0.0,
  "anger": 0.0,
  "trust": 0.0,
  "surprise": 0.0,
  "disgust": 0.0,
  "valence": 0.0,
  "arousal": 0.0,
  "primary": "dominant emotion name"
}
```
`valence`: −1.0 (unpleasant) → +1.0 (pleasant)
`arousal`: 0.0 (calm) → 1.0 (activated)

---

### Salience `port 11452`
**Reads:** `perception`, `emotion`
**Writes:** `salience`, `interrupt_*`
**Fires:** after Emotion

```json
{
  "urgency": 0.0,
  "focus": ["key term", "..."],
  "interrupt": false,
  "reasoning": "one sentence"
}
```
`interrupt: true` pre-empts any in-progress background cycle and forces an immediate executive synthesis.
Threshold: urgency > **0.7** triggers interrupt.

---

### Memory Router `port 11453`
**Reads:** `perception`, `salience`
**Writes:** `memory_keys`
**Fires:** after Salience

```json
{
  "episodic_keys": ["event search term", "..."],
  "semantic_keys": ["concept search term", "..."],
  "time_bias": "recent | distant | all",
  "working_memory_sufficient": false
}
```
If `working_memory_sufficient: true` the DB query is skipped and `memory_fragments` stays empty.

---

### DB Query *(no LLM — orchestrator function)*
**Reads:** `memory_keys`
**Writes:** `memory_fragments`
Takes episodic_keys + semantic_keys, queries `nascence.db`, injects matching MemoryFragments into state ranked by relevance score.

---

### Reflection `port 11454`
**Reads:** `perception`, `emotion`, `memory_fragments`
**Writes:** `reflection`
**Fires:** after DB Query

```json
{
  "draft": "internal thought — never shown to user",
  "confidence": 0.0,
  "needs_more_memory": false,
  "emotionally_aligned": true
}
```

---

### Critic `port 11455`
**Reads:** `reflection`, `axiom`
**Writes:** `critic`
**Fires:** after Reflection

```json
{
  "approved": true,
  "confidence": 0.0,
  "identity_consistent": true,
  "corrections": []
}
```
If `approved: false` the orchestrator sends corrections back to Reflection for **one retry only**.

---

### Executive `port 11456`
**Reads:** `perception`, `emotion`, `salience`, `memory_fragments`, `reflection`, `critic`
**Writes:** `executive`
**Fires:** after Critic

```json
{
  "synthesis": "final thought before styling",
  "should_respond": true,
  "response_type": "answer | question | reflection | silence",
  "reasoning": "one sentence"
}
```
If `should_respond: false` the cycle ends here. Nothing is passed to Voice.

---

### Voice `port 11457`
**Reads:** `executive`, `axiom`
**Writes:** `voice`
**Fires:** after Executive (only if `should_respond: true`)

```json
{
  "final": "the actual response in the spirit's voice",
  "style_confidence": 0.0
}
```
**This is the only node that produces natural language.**

---

## Background Nodes

### Consolidation `port 11460` — Threadripper
**Fires:** every 60 seconds
**Reads:** recent memory DB entries
**Writes:** compressed wisdom back to memory DB (not CognitiveState)

```json
{
  "memories_processed": 0,
  "wisdom_extracted": "one-sentence distillation or null",
  "patterns_noted": ["pattern", "..."]
}
```

---

### Curiosity `port 11461` — Threadripper
**Fires:** every 120 seconds
**Reads:** recent thought cycles
**Writes:** `background_curiosities` in CognitiveState

```json
{
  "questions": ["open question", "..."],
  "research_directions": ["direction", "..."],
  "urgency": 0.0
}
```
If `urgency > 0.6` triggers an unprompted internal thought cycle (`input_type: "internal"`).

---

## Interrupt System

Any node can set `interrupt_requested = True` and `interrupt_urgency` in CognitiveState.
The orchestrator checks after each hot-path step.

| Urgency | Behaviour |
|---|---|
| 0.0 – 0.4 | Normal flow |
| 0.4 – 0.7 | Background nodes paused, hot path continues |
| > 0.7 | Immediate executive cycle, all background suspended |

---

## Constants

| Constant | Value | Purpose |
|---|---|---|
| `INTERRUPT_THRESHOLD` | 0.7 | Salience urgency above this triggers interrupt |
| `CRITIC_MAX_RETRIES` | 1 | Max reflection rewrites on rejection |
| `BASEPLATE_MODEL` | `bonsai:8b-q1` | Model for all nodes until specialists trained |
| Hot path ports | 11450–11457 | 1080 Ti |
| Background ports | 11460–11461 | Threadripper |

---

*This document is the contract. A node that produces output not matching its schema is broken, not the orchestrator.*
*Last updated: 2026-05-29 — initial schema, 10 nodes*
