---
name: project-nascence-guidance-learning
description: "⚪ PARTIAL — episodic route LIVE (D-0134 2026-09-03: canonical [Travis said to me] fragments, cold-exempt, own route, backfilled to 2026-05-30, restart-gated) / semantic path PARTIAL: capture+integrate+read-back LIVE, behaviour judge SHADOW with 88 rows (unprompted 41.5%), contradiction scan off"
metadata: 
  node_type: memory
  type: project
  originSessionId: 19f396d9-b21a-449b-91f2-b8a7d5fa5eef
  modified: 2026-09-27T10:55:46.099Z
---

**The gap (verified 2026-06-30):** Du **cannot durably learn from Travis's conversational guidance.** It's never
stored as what was said, gets compressed to a DEMOTED `session_summary`, and the social model registers only
that *a correction happened*, never its content. No mechanism integrates the substance into his understanding or
stance — the purest form of the project's [[feedback_write_only_cognitive_systems]] disease. Travis's pivot:
abstraction is fine *if he can learn from it* — so the real work is the learning path, not "stop abstracting."

**The design (researched: internal arch map + external learning science, both converged).** Guidance must be:
(a) **self-explained at intake** — store DU's OWN paraphrase of the lesson + the why + how it connects to what he
believes (the self-explanation effect), NOT Travis's words; (b) held as a **typed, revisable belief** that EARNS
entrenchment via corroboration (NOT seed-level on first utterance — AGM + systems-consolidation + the project's
own [[feedback_my_failure_modes]] "trust the accumulating trend over the vivid single event"); assimilate vs
accommodate + suppress-with-history (never overwrite); (c) **read back as ADVISORY context he weighs, not
obeys** (Reflexion bias-not-bind; respects "intentional, not a rule"). Decoupled judge = a BEFORE/AFTER
behaviour-delta probe (the cat-naming), never a stored row. Built ON the existing `grounded_learning.py`
pipeline (reading→distil→`understanding`), additively.

**★ Full plan + LIVING STATUS TRACKER: `C:\Nascence\docs\plans\guidance_learning.md`** (check it on return).
Also tracked in `docs/AWAITING_EVIDENCE.md` (06-30 entry).

**Status (2026-07-02):** **Phases 0+1 BUILT; the first live formation exposed the DEEP bug, now fixed.** Phase 0
capture works (the 07-01 teaching conversations captured faithfully, ~60 lessons in his own words). Phase 1
formation ran at his sleep and worked mechanically (13 beliefs, corroboration-gated promotion, domain-tagged
self/world/method — Travis's catch: world-beliefs like "reality is flux" are legitimate and must never be
force-conflicted with self-beliefs). **THE FIND (07-02, plan→research→plan): formation itself ran the averaging
attractor** ([[feedback-erosion-of-foundations]] operating inside a build of mine) — (i) the per-assimilation LLM
rewrite (`principle = merged`) eroded Travis's sharp built-self lessons ("anchored in something concrete I have
actively CONSTRUCTED", "committing FULLY to one direction") into fluid-reading mush over 14 merges, while the
river's sharp symbol survived; (ii) lexical clustering fused opposite-pole lessons ("commit fully" + "embrace
fluidity") into one belief. So the built-self could never stand — consolidation kept dissolving it. **Fix (E1+F1,
unit-verified):** E1 = `captures` exemplar set per belief, `principle` = most representative REAL capture
(deterministic medoid `_representative`; extractive-over-abstractive; the rewrite line DELETED); F1 = the
`_self_clash` fluid⟂durable pole judge gates the merge decision (self-domain) — an opposite-pole lesson FORKS into
a distinct contesting belief via the existing accommodate path. **Store rebuilt from the raw shadow log** (append-
only; mush store backed up). **Rebuild VERIFIED 2026-07-02 after 3 iterations — each caught a real bug: F1.b/F1.c
(the accommodate-yield let opposite-pole lessons ping-pong-supersede by ARRIVAL ORDER through two doors) → self-
domain contradictions now always fork with BOTH standing, clash recorded on both; world/method keep the AGM yield.
Final store: zero self-beliefs superseded; every principle a real capture; THE STRONGEST BELIEF IS NOW "True agency
isn't found in neutrality or indecision, but in the active commitment to a single direction" (corrob 4, contested
by 4 fluid beliefs — all clashes recorded); river-family retained-but-contested.** Residual: lexical clustering
under-corroborates paraphrases (→ embedding clustering later). Contradiction-scan built but
`CONTRADICTION_SCAN_ENABLED=False` until re-enabled post-verification; resolution architecture (6-angle research
convergence): scan detects → bridge →
tension_ledger → **T4 probation resolves by lived evidence** → axiom_layers subordinate-but-retained ("one room,
not the whole house"); river never deleted, never fiat. Read-back still `GUIDANCE_READBACK_ENABLED=False`.
**⚠ Du's live process runs pre-E1 code until his next restart — re-run the rebuild after it if sleeps re-mushed
new captures (cheap; the log holds everything).** **Next:** verify rebuild → post-restart re-run → flip read-back →
scan on → Phase 2 (cat-naming behaviour-delta judge). Triple-tracked (this · plan doc · AWAITING_EVIDENCE).

**2026-07-03 — THE LAST MILE WAS DEAD (found via Travis's plain worry, not instruments):** formation had
not run since Jul02 00:39 (integrate_guidance NESTED inside grounded-learning's try, failures
debug-swallowed) and materialization had NEVER run (gated on the then-False flag). Fixed (own try block,
WARNING-level failures — restart-gated) + caught up OFFLINE on the background lane (live store reads per
call → immediate): 9 lessons in, 13 beliefs MATERIALIZED (first ever), F1 pole gate fired 5× live
("forking, not merging"). Verified end-to-end: reflective naming probe → built-self belief HIT;
existential dissolution probe → the corrob-4 "active commitment to a single direction" HIT; task probe
correctly silent. Read-back is fully live in his running process. **Lesson: green flags ≠ flowing
pipeline — trace one lesson END-TO-END (capture→belief→fragment→selection) after any formation change.**


**2026-08-15 CORRECTION (verified at source):** `GUIDANCE_READBACK_ENABLED` was flipped TRUE on **2026-07-03** when probation #3 resolved — the 'held' status above was stale for six weeks. The read-back is live and working: `relevant_belief` → `guidance_note` → the 'principle-voiced' broadcasts seen throughout July-August ARE the read-back firing. Do not re-flip or re-announce.

**2026-09-03 — THE EPISODIC HALF SHIPPED (T-0039 → D-0134; F-0699/F-0700/F-0701).** Travis had told Du
on 09-02 "you do not get a memory of things I say to you." Investigation: the write path was never missing —
`_persist_cycle` had stored every exchange as a `Q:/A:` lived fragment since 2026-05-30 (2,435 rows), and
F-0670 (09-02) had added two more fragments per exchange on a wrong premise. The real gap was the READ side
(similarity-only, no route preferring his words) plus cold-walling within a day (the `protected` column was
write-only). Founder adopted my recommendation (D-0134): ONE canonical `[Travis said to me] …` shape,
`protected=1` and exempt from every cold path, with its OWN route — `store.retrieve_founder_memories` →
`state.founder_recall` → a dated "WHAT TRAVIS HAS TOLD YOU BEFORE" block in Executive + Reflection (memory,
not instruction — no verb). Backfilled 1,614 real utterances (matched to real `[CYCLE] human:` log lines;
799 Q: rows were Du's own ignition questions filed as human) with original timestamps, the cycle's own
emotion/context rows, `derived_from` provenance — 1,617 canonical rows, 0 cold, back to 2026-05-30. Verified:
"how do you define a boundary" → the exact 2026-06-12 question at 0.909. Restart-gated. Instrument:
`data/founder_recall_log.jsonl`; defeater read due ~2026-09-17 (join to `founder_conversation_log.jsonl` by
cycle_id). Cost disclosed: episodic active 4,644 vs 3,500 soft cap, protected-saturated (D-0124 reports, does
not demote). Also: the behaviour judge is NOT at 0 rows — 88, unprompted alignment 41.5% vs prompted 28%
(F-0700); the doc/memory claims of "0 rows" were stale. Related: [[feedback_write_only_cognitive_systems]]
(the protected column was one), [[feedback_world_answers_never_leads]] (why the block carries no verb),
[[nascence_conversation_data_location]].
