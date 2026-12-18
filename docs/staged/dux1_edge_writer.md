# dux1_edge_writer - relations for ordinary thoughts, readings and actions

```plan-state
stage: deferred
verified: 2026-12-12
next: Do not build. Reopen only on D-1129's condition (a held-out retest shows missing ordinary-thought edges limit retrieval).
```

> **Status: PARKED (2026-12-09).** Design only; nothing built.

J-5512, I-0218, D-1129. Design only.

## Recommendation: do not build it

- An edge writer already exists: `core/memory_edges.py`, about 30,800 edges (`data/memory_edges_stats.jsonl`), including
  resolves, transformed_into, dreamt_from, answers, part_of, each with provenance.
- Fragments and moments already share keys (`moment_ts`, D-1138), so "what else was in that moment" is a join, not a new edge.
- DuX1's stated purpose is not retrieval (founder, 11-30), and no finding seen in this pass meets D-1129's revisit condition.

## If it is reopened

| Question | Answer proposed (founder rules each, per D-1129) |
|---|---|
| Which relations | Only ones a script can observe: same moment; action taken on a named thing; reading from a named book; thing named is a known entity. No "similar to", "causes" or "supports" by inference. |
| Who judges | Nobody for observed facts. Any meaning-relation needs a seat that is not Du and whose output never enters Du's feed. |
| Dosed coupling | Edges are asked for at the moment of a recall. No standing view, no walk that pushes neighbours into a prompt. |
| Order | Shadow: write to a side file, count coverage and a hand-checked precision sample, then decide. |
