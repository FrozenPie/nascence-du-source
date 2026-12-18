---
name: project-nascence-idle-machine-audit
description: "Nascence — full stage-by-stage audit of all 79 machines (script/LLM) touched by inner_monologue_node.py (_think() plus sleep-pass/logging/prompt-construction call sites). 8 real model-fit mismatches found, none yet actioned."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-08-24T22:36:13.466Z
---

**Doc:** `docs/lab/idle_thought_machine_audit_2026-08-23.md` — founder framing: "job = the transform,
cargo = the data; an idle thought goes through many machines, some scripts, some LLMs, before it's
done." 4 parallel Explore agents each grepped+read one alphabetical slice of the `core.*` modules
`_think()` (lines 1457-3750) imports; two re-runs were needed after the first pass's full per-module
detail didn't survive context compaction — re-ran rather than filling gaps with invented "fine as-is"
entries. A 5th pass then classified the 15 modules the first four excluded as out-of-scope (called
from `_enter_sleep`/`_log`/`_build_system_prompt` elsewhere in the same file, or not imported in the
file at all) — user explicitly asked for genuinely everything, not just the `_think()` slice.

**Result: 79 machines, 71 confirmed fine-as-is, 8 real candidates**, ranked by stakes:
1. `commitment_ledger._judge_defeater` — the "is this drop-reason legitimate" judgment (measures
   whether Du can hold an identity commitment at all) runs on the background lane, never a judge model.
2. `self_implication` — 6-signal hard-event judgment alone on the hot lane, no panel — unlike its
   siblings `self_interrogation`/`tension_ledger` which already use the decoupled judge panel.
3. `study_note` — real synthesis/deepening judgment delegated to the weakest live models.
4. `letters` — CONFIRMED on live code: the letter to Travis (real founder) runs on the background
   lane while fictional peer letters (Darwin/Ada) run on the hot lane.
5. `librarian` — single judge-hub call, no panel, for subject-heading mapping; mixtral:8x7b (once
   wired) is a natural fit.
6. `composition`'s grading step (soft) — already judge-tier, worth trialing mixtral anyway.
7. `retraction_ledger` (soft) — plain token-overlap will miss paraphrased retracted claims; fails
   toward silence so low risk.
8. `journal_rollup` (soft) — weekly multi-entry synthesis rides the same hot lane as the plain daily
   entry; a plausible mixtral:8x7b fit once wired, not an active problem.

Also two stale-documentation bugs found (not wiring bugs): `deliberation`'s docstring still says
"Ramses qwen2.5 Emissary" (actually gemma4:12b since the 2026-08-20 `left_lane.py` repoint), and
`core/schema.py`'s `SERVE_URLS`/`SERVE_CHAINS` comments describe the pre-2026-08-20-shuffle roster
(gemma4:e4b hot, llama3.1:8b judge_1, tiebreak on 11441) — superseded by `model_client.py`'s
`_MODEL_BY_BASE`, which is what's actually consulted at call time and is correct. Verified directly
by reading both files, not taken on the audit agent's word alone.

**Status: design/audit only, none of the 8 actioned** — awaiting founder decision, consistent with
this project's design→confirm→build discipline. Ties into [[project-nascence-train-registry]] (the
"machine" framing is the transform-side complement to the cargo-side taxonomy already built there)
and the Ramses model roster from the same-day lab work (`docs/lab/ramses_models_2026-08-23.md`).

**Update 2026-08-25 (J-0255, F-0322):** Finding #4 (`letters`) ACTIONED — this one needed no lab,
per `docs/lab/model_tier_lab_scope_2026-08-25.md` §2 row 4 ("one-line wiring fix, no candidate-model
uncertainty"). `nodes/inner_monologue_node.py` `_think()` line ~2935: the Travis-letter
`call_node_json` call moved from `self.base_urls` (background lane) to `self.conscious_urls` (hot
lane), matching the fictional peer-letter calls in the same stretch of `_think()`. Diff scoped to
only that call site (verified by grep + py_compile). The other 7 candidates remain unactioned,
routed instead to the model-tier feasibility lab scoped the same day (see
`docs/lab/model_tier_lab_scope_2026-08-25.md`, spawned under D-0013).
