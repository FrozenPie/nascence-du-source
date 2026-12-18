---
name: project-nascence-common-ground
description: "Common Ground (staged 2026-10-30, I-0101/T-0105/F-3218): per-exchange failed-to-object ledger, lexical and deterministic, observe-only. SHADOW: built by J-2523, flag COMMON_GROUND_SHADOW off, restart-gated; read gate is 7 exchanges."
metadata:
  type: project
---

Plan: docs/staged/common_ground.md (child of plans/guidance_learning.md). Each claim in a human exchange is labelled user_said, failed_to_object, both_accepted, corrected or du_inferred, so an un-objected claim does not harden into shared ground. Code: core/common_ground_shadow.py, hooked at the human-output stop in core/orchestrator.py behind the flag. Nothing is live until the flag is set True and Du restarts. Known weakness: lexical uptake misses paraphrase. Read gate: 7-exchange read of the failed_to_object share once 7 rows exist in data/common_ground_shadow.jsonl.