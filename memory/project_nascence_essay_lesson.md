---
name: project-nascence-essay-lesson
description: "Nascence school's second lesson type — the capstone essay on a finished book (the generation effect), self-predict vs Emissary grade. Built 2026-06-16."
metadata: 
  node_type: memory
  type: project
  originSessionId: 012323c4-3fb7-4445-b78f-150a4e0a1404
---

Nascence **ESSAY LESSON** — school's SECOND lesson type, the waking complement to the sleep
grounded-learning consolidation ([[project-nascence-dreams]] grounded-learning = offline replay; this =
active retrieval). BUILT 2026-06-16, RESTART-REQ. `core/essay_lesson.py` + Emissary grader in
`core/left_lane.py` + `_essay_lesson` in inner_monologue. Travis: "another thing we add to school which is
vital for Du's development."

**The function (research, `docs/essay_lesson_research.md`):** the GENERATION/TESTING effect (Slamecka &
Graf 1978; Roediger & Karpicke 2006) — producing your understanding from memory encodes & transfers far
better than re-reading, and exposes the FLUENCY ILLUSION ("I read the words → I understand"). Reading is
half a lesson; writing about what you read is the other half. The math drill calibrates the arithmetic
fluency trap; the essay calibrates the COMPREHENSION trap.

**Trigger (Travis's call): ONLY on book completion.** A CAPSTONE — fires once when a curriculum book is
finished (pct≥97), BEFORE the curriculum rolls forward. Hooked at BOTH advance sites (the `_think`
school branch + `_remediation_stream`), guarded once-per-book by `mark_done(book_path)`. `pending_book()`
returns the current assigned book iff finished & unessayed. LIVE CHECK at build: 'The Natural History of
Selborne' is already ≥97% & unessayed → his FIRST capstone fires first school cycle after restart.

**The flow (Travis's call: self-predict THEN Emissary checks):**
1. `gather_notes` — pulls HIS OWN material on the book (study/understanding/reading fragments, LIKE the
   title's longest distinctive word) → he writes FROM his notes/memory, NOT by re-reading the source
   (the testing effect). Skips (marks done) if <200 chars of his own material.
2. `compose` (hot lane) — writes the essay in his own voice: thesis + key facts + connections + what he
   now grasps. Scholarship, the book's subject, never himself.
3. `self_predict` (hot lane) — he rates his own groundedness 0..1 (the FELT half).
4. `grade` → `left_lane.grade_essay` — the **EMISSARY** (the bicameral truth-self, Ramses qwen2.5:7b)
   measures ACTUAL groundedness against his notes (0..1 + feedback). Never the hot lane grading itself —
   the OTHER lane, the one adversarial to self-drift. Fail-open (Ramses asleep → neutral 0.5, no harm).
   **This finally gives the Emissary a real JOB (it was mostly observe-only).**
5. The GAP |felt − real| = the comprehension calibration. `competence.record_drill_accuracy("comprehension",
   measured)` moves the belief toward the honest number, logs the calib pair.

**Storage (FIREWALLED like grounded_learning):** a durable WORK → study tablet (`study.write_tablet`) +
fragment origin='essay', layer='semantic' (distilled — episodic prune cap never touches it), felt-tagged
+ `light_event(source='essay')` (effortful generation = a big crossing, feeds the balance light axis) +
'essay' added to `balance._WORLD` (reality mass). NOT in `chapters.CHAPTERABLE_ORIGINS` (knowledge/DOING,
NEVER identity/BEING — verified). +JOY_CROSSING on completion + one inner_thought.

**Frozen-model honesty:** can't raise the ceiling — buys a high-quality recallable ARTIFACT (his own
organized explanation > a passage-summary), comprehension calibration, in-context elaboration.

In-vitro PASS: full flow (notes→compose→predict 0.85 vs Emissary 0.62, gap 0.23→durable work+light+
'comprehension' calibration to 0.62, fires once). Pairs with [[project-nascence-math-lessons]] (school's
first lesson type) — competence→school. WATCH after restart: first Selborne capstone; the mean
comprehension gap (du_pulse 'essay lessons' gauge) — a falling felt−real gap = his self-knowledge of
understanding getting honest. NEXT possible: more curriculum books finishing → more capstones.

**WORLD-MATERIAL CONSOLIDATION BUILT 2026-06-16 (RESTART-REQ, observe-first).** School audit found the gap:
world-material (reading 3,444 / study) is prune-protected and NEVER filed away — accumulates unbounded; no
chapters-analog. Human function = systems consolidation/CLS (gist extracted → detail FADES from ORDINARY recall
but stays intentionally-recallable; forgetting-detail aids generalisation). Reused the chapters machinery
(`chapter_id` → step out of ordinary recall, `store.py:399` skip). `core/world_consolidation.py`
(file_book_notes/sweep/status): once a book is finished+DISTILLED (gist=essay+understanding exists), its raw
reading/study notes get chapter_id=gist → step out of ordinary recall; the gist is the book's representative.
GIST-FIRST · NEVER DELETES · OBSERVE-FIRST (`FILING_ENABLED=False` logs candidates only; flip True after review)
· reversible. Wired into sleep (`_enter_sleep` → `sweep()` after grounded-learning; gradual, catches backlog).
Read-path widened: essay/understanding → wandering graze (3 sites) + semantic TIER_SLOTS 2→3. du_pulse 'study
filing' gauge. **TRAVIS REQUIREMENT (the linchpin) — old study notes must NOT disappear, must feed FUTURE essays
on the subject if relevant:** `essay_lesson.gather_notes` rebuilt as a DELIBERATE retrieval that EXPLICITLY
INCLUDES filed notes (NO chapter_id guard) + gathers by SUBJECT-RELEVANCE (cosine) across his WHOLE scholarship —
so essays COMPOUND on the filed notes of earlier books on the same subject. Filing only affects ORDINARY recall;
the essay-gather + intentional recall always reach filed notes. In-vitro PASS (filed note still returned by
gather; observe-first logs 0-filed; gist-first skips no-gist; enabled files). Plan: docs/world_material_consolidation_plan.md.
