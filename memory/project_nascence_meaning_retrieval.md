---
name: project-nascence-meaning-retrieval
description: "Meaning retrieval (12-16/17): find what bears on a claim across all sources; embedder no longer cuts text (Phase 0 done), answer key and one-at-a-time tests next"
metadata:
  node_type: memory
  type: project
  originSessionId: J-6261
  modified: 2026-12-17T00:00:00.000Z
---
Plan `docs/staged/meaning_retrieval.md` (PARTIAL). Goal: given a claim, find what supports, explains, qualifies or challenges it in books, memories, founder talk, own thoughts or the model's built-in knowledge; "bears on" never means "true", results carry source and confidence, labels stay in the lab.

**Why:** the live 128-token embedder cut all 1,214 test passages; whole-text embedding lifted recall@10 22.8% to 36.5% (F-7331 rewrote stored vectors 12-16). Model-written "meaning keys" failed and were dropped.

**State:** Phase 0 done; thresholds re-check J-6260 open; answer key and later phases not built. Brief: `docs/reviews/gpt_brief_matching_2026-12-16.md`. Read via `estate.py get meaning_retrieval`.
