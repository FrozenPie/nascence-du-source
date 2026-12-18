---
name: project-nascence-p0042-system-rewrite-draft-j-3488
description: "Draft wording options (A/B/C) for rewriting the P-0042 self_interrogation _SYSTEM prompt so it no longer names comfort/safe/flattering and requires a topical link. Wording only, Travis edits, J-3449 stays his. DOUBT_SEED stays off (D-0613)."
metadata:
  type: project
---

**Doc:** `C:\Nascence\docs\staged\p0042_system_rewrite_draft_J-3488.md` (staged 2026-11-06, J-3488, serves J-3449 / D-0613). Plan: `docs/plans/self_interrogation.md`.

**What it is.** A wording-only draft: the old `_SYSTEM` text in `core/self_interrogation.py` quoted beside three candidate rewrites (A, B, C; author's pick B, A as fallback). No code and no prompt-registry row has been changed. Du stays down, restart-gated, additive.

**Why (measured, read-only, on `data/self_interrogation_shadow.jsonl`, 1040 interrogate rows).** The old sentence "...because it's comfortable, safe, or flattering to hold?" is answered in its own words: comfort/safe appears in 51% of reflections (55% of the last 120) against 4 of 120 source thoughts (F-3643); 0 of the last 120 reflections contain a question; 23-25% are stored cut at the 300-char cap (F-3644, J-2949, not a wording issue). The planted motive reaches the Executive as "a doubt you raised about your own thinking", the world-answers-never-leads strain.

**Open / who owns it.** Travis picks or splices the wording (J-3449, D-0613). After that: edit `_SYSTEM`, re-register P-0042 as stale in the prompt registry, run `prompt_registry.py check` from the worktree that carries the edit. D-0613 has two more legs before DOUBT_SEED returns: the D-0598 control-set bar on the repaired genuine judge, and the J-2163 engaged-share data. The existing genuine grade (`_GRADE_SYSTEM`, 99.76% True, F-3642) must not be the pass criterion.

**Not tested.** No variant was run against a model (Du down, hot lane unavailable); a replay is a lab job.
