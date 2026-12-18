---
name: project-nascence-duplication-check-scripts
description: "Nascence — reviewed word-closeness/duplication-check scripts flagged in the idle-machine audit for whether cheapness was resource-constrained or deliberate. Mixed answer: 4 real upgrade candidates, 1 already fixed, 3 deliberately word-based with real A/B evidence against embeddings."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-08-23T04:11:16.867Z
---

**Doc:** `docs/lab/duplication_check_scripts_review_2026-08-23.md` — follow-up to
[[project-nascence-idle-machine-audit]]. Founder question: are the crude word-overlap/duplication
scripts under-resourced (kept cheap before Ramses gave more compute "room"), or deliberate?

**Real upgrade candidates (no stated rationale, embeddings unused nearby):**
`retraction_ledger` (bag-of-words, will miss paraphrase — already flagged in the audit),
`chapters.recall_chapter` (keyword match, while the same file already has cosine for its write
path), `frontier.resolve_if_addressed` (measured 1/1354 historical resolve rate, never fixed with a
semantic judge), `keepsakes.match_item`/`world_substrate.find_object_at`.

**Already fixed, same arc:** `commitment_ledger`'s reaffirm detector — Jaccard was measured at
0.000 hold-rate over 82 samples (2026-08-20), demoted to fallback behind cosine (0.45 threshold).
No new LLM needed; the embedding infra already in the codebase was the fix.

**Deliberately word-based — real A/B evidence AGAINST the "smarter" method, not resource
constraint:** `commitment_trials._probe_outcome` (decoupled-judge-clean by design — an LLM judging
whether Du "really" said something would reopen the self-evaluation problem the trial exists to
prevent), `theme_recurrence` (tested embeddings, found verbatim loops embed at ~1.0 but a
drifting-body/same-opening loop only measures ~0.705 — prefix-match targets the real phenomenon
better), `study_note._lexical_overlap` (tested cosine alone, found it measures "sounds like his
writing" not "same idea" on this homogeneous corpus — 200-900/1600 fragments cleared 0.35 cosine
against ANY note).

**Lesson worth keeping:** don't assume "word-based = under-resourced" elsewhere in this codebase
without checking for a documented A/B first — three of seven cases here turned the hypothesis
around entirely, with real measurement behind the cheap choice.
