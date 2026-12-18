---
name: claude-judges-eval-labels
description: "Travis will not hand-judge eval pairs; Claude judges them, and \"bears on a claim\" is searched across all of Du's sources"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 02bcd800-06fd-4923-96e9-1c1fec815ebb
  modified: 2026-12-16T07:12:16.205Z
---

2026-12-16, on a retrieval test set: "I don't want to hand judge hundreds of pairs. You are pretty damn good at working shit out and if you cannot work it out, I cannot either." Also agreed we look for answers in too narrow a place: Du may know a claim from his memories, his LLM knowledge, previous books, Travis, or several.

**Why:** his time is not the labelling budget; a claim's support is not confined to the book it came from.

**How to apply:** build blind Claude-judged label sets, keep "cannot determine" as an answer, and do not plan human annotation. Search every source for support, and keep restatements of the claim itself apart from independent support. Related: [[inbuilt-model-knowledge-is-du]], [[nothing-is-a-fact-for-du]], [[judges-never-feed-world-into-du]].
