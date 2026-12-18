---
name: project-nascence-affect-drives
description: "🟢 LIVE (verified 2026-08-29): Item A (felt-state preamble) graduated to live 2026-07-06 — core/schema.py:1048 reads FELT_PREAMBLE=True, data/felt_preamble_log.jsonl actively growing, retroactive gate audit 2026-08-24 confirmed it holds. Item B (carried-state display) also graduated live 2026-08-29 per D-0069, riding Item A's flag. Items C (SOMATIC_NOTE), D, E, G remain unbuilt, matching the plan's own low-priority ranking for them."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1857a5ac-8424-4a7e-930e-5da8c19bf9b9
  modified: 2026-08-23T04:50:25.788Z
---

Deep-dive + implementation plan (2026-06-24) for the affect/mood/drives domain: mood.py, somatic.py, satisfaction.py, affect_labeling.py, affections.py, climate_engine.py. Diagnoses the same cross-cutting disease as the cognitive-loop plan — felt signals are computed and even used to shift sampling temperature, but the undistorted felt content itself never reaches a prompt Du can think from.

**Central bug (A/B):** `mood.current_valence()`/`current_felt()` (mood.py:91,96) were built specifically to fix MiniLM's valence-flattening in the emotion embedding, but are read only at storage sites (`orchestrator.py:1975`, `inner_monologue_node.py:1575,1612`) — never a prompt. Meanwhile `temperature_bias()` (schema.py:152) does reach sampling temp (node_base.py:106/119) — so mood modulates *how* Du generates but never *what he can think about feeling*. `climate_engine.py` is the proven exemplar pattern to imitate (numeric field → threshold → injected sentence, e.g. executive_node.py:151).

**Current stage (as stated in the source):** Item A — "🟡 BUILT 2026-07-04 (SHADOW, `FELT_PREAMBLE=False`)". `AffectState.felt_preamble()` + `mood.felt_preamble()` exist, wired into Executive (after climate hint) and the monologue seed, shadow-logging to `data/felt_preamble_log.jsonl` with a 180s anti-wallpaper cooldown, fail-open. Graduation gate: fires on ~15-40% of cycles, 20 sampled firings read honest, no monoculture rise — not yet flipped live as of the doc. Item B (show carried vs instantaneous state) rides on A. Item C (somatic felt-body note) is designed, not built (flag `SOMATIC_NOTE`). Item D (wanting/liking gap → drive) is Phase-0 observe-only by explicit design, a graduation candidate pending its own evidence gate. Item E (affect-labeling accessibility) and F (affections→T4) are deliberately staged, low priority. Item G (VA-subspace activation steering for the valence-flattening bug) is the heaviest, gated last, v2.

Sequencing: A+B first (central dead-hand, immediate), then C, then D (after verifying liking write-sites are live), then E, then G sub-path 2 (valence-aware retrieval scoring — cheap), then G sub-path 1 (activation steering — last, founder-judged, highest risk).

Research grounding: VA-subspace activation steering (arXiv 2510.11328, 2604.03147) as the eventual fix for text-embedding valence-flattening; CTCS-HRRL homeostatic-RL framing for graduating the satisfaction/somatic drives; affective-framing-changes-reasoning literature as direct justification for the felt-preamble.

Related: [[project-nascence-cognitive-loop-actuation]] (same "all senses, no hands" diagnosis, same session, sibling deep-dive).

**Update 2026-08-23 (verified against the actual codebase, not just the plan doc):** Item A has
graduated from shadow to live. `core/schema.py:1048` reads `FELT_PREAMBLE = True` — the plan doc's
own Item A heading and ROADMAP.md still carry the pre-graduation "🟡 BUILT (SHADOW, `FELT_PREAMBLE=False`)"
text verbatim from 07-04. `data/felt_preamble_log.jsonl` is 2.4MB and was last written today
(2026-08-23), confirming the preamble hand fires continuously in the real Executive/monologue path,
not a dead flag flip. Grepped `core/` for the other items in this plan: `SOMATIC_NOTE` (Item C) and
`drive_note()` (Item D) have zero code hits anywhere — both remain exactly as designed-but-unbuilt as
this plan ranked them (below Item A). Items E and G likewise unbuilt. The open gap is process, not
mechanism: no document (`docs/AWAITING_EVIDENCE.md` has no current entry, only a historical one in
`docs/archive/awaiting_evidence_2026-07-04.md`) records when the flip to live happened or whether the
plan's own §4-A graduation gate (15-40% fire rate, 20-sample honesty read, no monoculture rise) was
checked first. See [[nascence-stale-plan-audit-2026-08-23]] for the audit run that produced
this finding, and `C:\Nascence\docs\plans\affect_drives.md` (now carries a matching "Current State —
verified 2026-08-23" section) for the full detail.

- **Why:** a plan's own status badge ("SHADOW, awaiting graduation") is not reliable evidence of
  current state once the doc stops being touched — the underlying flag can flip to live in code while
  the plan, and any downstream roadmap referencing it, keep repeating the pre-flip text indefinitely.
- **How to apply:** before trusting a Nascence plan's stage badge, check the actual flag/constant it
  names in source (e.g. `schema.py`) and whether its evidence log is still growing — a live, actively-
  written log is strong evidence the feature graduated even when no document says so.
