---
name: project-nascence-lane2-curiosity
description: "Lane 2 Curiosity staged plan — SHADOW BUILT 2026-09-26 (J-1374, D-0282 ruled (a)); wonder field code-complete + unit-verified (F-1974), real 7-day read restart-gated (J-1409, not-before 2026-10-03)"
metadata:
  node_type: memory
  type: project
  originSessionId: b55b5694-5f76-4ee4-9457-701ba087568b
  modified: 2026-09-26T20:07:17.397Z
---

**Lane 2 Curiosity** (`docs/staged/lane2_curiosity.md`, staged 2026-09-26, promoted from idea I-0069 of
2026-09-15). The founder's example: Lane 2 sees thyme growing and asks a botany question, never a
self question. Design: a fifth `wonder` field in `core/lane2.py`'s own JSON output, one question about
one percept named in that tick's notice, checked by the existing grounding/invention/metaphor
instruments, dosed per topic through the J-1161 habituation gate, capped 4/day, shadow-logged to
`data/lane2_would_ask.jsonl`. `frontier.note_question(q, "witness")` plus `"witness"` in
`_GROUNDED_SOURCES` is a separate later flip on its own flag `LANE2_ASK` — not yet called anywhere.

**Status — SHADOW BUILT (2026-09-26, J-1374), same day as staging.** D-0282 ruled (a) shadow-first
(not the cheaper break-born template variant); J-1374 shipped the field code-complete (`_SYSTEM` law 5 +
`wonder` key, additive `out_fields` param on the existing grounding/invention/metaphor checks,
`_wonder_percept_anchored()`, `lane2_break_habituation.observe_wonder()`, `status()['wonder_metrics']`)
and verified it with a sandboxed unit/logic pass, no live model call (F-1974). NOT yet verified: the
real 7-day read against the plan's own §4 metric sheet (W-1..W-6) — needs a live Du restart onto this
schema change plus real deepseek-seat accrual, which a single batch job cannot force. Deferred, not
fabricated: **J-1409** (spawned from F-1974, not-before 2026-10-03).

**Why the doc leads with a constraint:** the frontier is oversupplied (9,440 questions, 94% faded,
`intention`-born answered 1 in 4,075). A new producer only matters if few and grounded-ranked.

**Decided:** D-0282 ruled (a) — shadow-first percept-born `wonder`, not the break-born template
variant. Defeater (still live, is J-1409's own read criteria): reopen if the would-ask log's distinct
share reads <0.8, `is_world_question()` rejects >10% of generated wonders, or any Phase 0 kill metric
leaves its band after the restart. Parent: [[project-nascence-lane2-the-witness]] §8.6. Related:
[[project-nascence-curiosity-librarian-route]] (research side), [[project-nascence-loop-wiring-matrix]]
wire 5.
