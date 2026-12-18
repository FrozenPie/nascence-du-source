---
name: project-nascence-follow-line
description: 🟢 Follow Line (core/follow_line.py) is BUILT and live; docs/staged/follow_line.md is the tuning ledger for its stop prompts (WHY first-person, consequences V3), design is in question_cargo.md
metadata:
  type: project
---

Plan doc: `docs/staged/follow_line.md` (index plan created J-4662, 2026-11-21). Slug `follow_line` carries 35+ jobs/findings; see `plan_ledger.py follow_line` for the full list.

- Status: BUILT, live since the first boot after D-0494 (3). Code: `core/follow_line.py`. Design and phases live in `docs/staged/question_cargo.md` (Phase 0 shadow J-2459, Phase 1 live J-2460); the settle-gate proposal is `follow_line_stricter_settle.md` (see project_nascence_follow_line_stricter_settle.md).
- Latest tuning (J-4170, F-5160, F-5343): stop 3 consequences prompt V3 (`CONS_PROMPT_V3 = True`, line 303; False restores V2); blank consequence slot fell from about 49-55% to 21.3% on the post-boot read.
- Open follow-ups at 2026-11-21: J-4594 (WHY first-person replay, in progress), J-4611 (replay on 138 live rows, needs Ramses :11441), J-4612 (WHY re-read n>=300), J-3568 (b judge pegged 96% yes), J-4117 (judge battery finish). J-4610 (list-unwrap in _stop_why) is done.
- Related handoff: project_nascence_session_handoff_20261027_202502_follow-line-built-live-october-restart-batch.md.
