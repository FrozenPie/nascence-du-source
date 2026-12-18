---
name: nascence-jsondu-format
description: "DuX1 (formerly .jsondu) data format plan (staged 2026-11-20): founder rulings on what it is, how it is produced, and UDMS as its geometry engine"
metadata:
  node_type: memory
  type: project
  originSessionId: 4579926b-6ae8-4d09-b4cf-e767064ae700
  modified: 2026-11-20T18:34:00.184Z
---

DuX1 (formerly `.jsondu`; renamed 2026-11-30, D-1115..D-1121, slug and file names kept) is a Du-native data format the founder (Travis) raised with GPT on 2026-11-20. Plan:
`C:\Nascence\docs\staged\jsondu.md`. Ledger: T-0162, I-0178, I-0179, F-5294, F-5295; jobs J-4544 (Phase 0,
ready), J-4545 and J-4546 (founder questions). Nothing built as of 2026-11-20.

Founder rulings given in chat that day (his words are quoted in the plan):
- It is a REAL format with its own files. I first recommended "a record model over the existing database,
  not a new format"; he rejected that ("take the new data format more seriously").
- Writers do not change: models and existing code keep emitting JSON; scripts convert to `.jsondu`; it must
  always convert back to plain JSON; undo points on some changes.
- The 11-20 Windows crash is not this plan's problem.
- "UDMS itself" is the geometry and dynamics engine for the relational layer (concept footprints, patterns
  with named roles, per-dimension assessments). `.jsondu` is the contract between Nascence and `C:\UDMS`.

- **D-0905 (travis, 2026-11-20, "One shape, measure first"):** Phase 0 builds one text journal (one record
  per line) with SQLite projections, measured against the 250 ms recall budget; a binary journal only for a
  volume that misses. Do not build custom binary or hand-written indexes before that measurement. What is new
  about the format is the record model and question-shaped access, not the encoding.
- Phase 0 scope now lives in `docs/reviews/jsondu_engineering_amendments_2026-11-20.md` sec 5 (five-layer
  spec; history for rewritten sources starts at first conversion; uncertainty as separate fields). Later
  handoff: [[project-nascence-session-handoff-20261120-093058-jsondu-reviews-amendments-d0905]].

- **Built in the lab 2026-11-21:** Phase 0 and 0b, code `scripts/dux1/`, output `docs/lab/dux1_phase0/` (old `docs/lab/jsondu_phase0/` kept until the rebuild is signed off; extension now `.dux1`, column file `.dux1col`, old names still read)
  (SPEC.md, REPORT.md), 61/61 tests via `python scripts/dux1/run_phase0_tests.py`, all questions inside the
  budget (F-5304, F-5362). Agent-written, tests re-run by me, not line-reviewed; lab only, uncommitted at the
  time. Open founder questions: J-4554 and whether new record kinds stay lab-only. Handoff:
  [[project-nascence-session-handoff-20261120-183312-jsondu-phase0-and-0b-built]].
- When the founder brings speculative format pastes (the "Polyspace" rounds), he wants the buildable lessons
  extracted into the design, not a verdict that it is a different project. Take an idea only where real rows
  exist; say what is held back and why.

**Why:** F-5294 showed a real object hypothesis (the dandelion) is unreachable from Du's memory; JSON trees
give a record one parent, and he wants overlapping brackets and relations as first-class records.

**How to apply:** do not re-argue format versus model. Design on top of the plan. My own cautions (kept in
plan sec 3.5, my reading, not his ruling): tuple coordinates describe Du's situation, not an idea's structure;
world-side mining needs the engine-rule baseline (I-0148); script-found concepts stay lab-only under D-0434.
Related: [[udms-side-project]], [[project_nascence_geometry_tuple_index]].
