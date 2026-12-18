---
name: project-nascence-estate-method
description: "Estate method (11-26) — the front-door tool, cards and generated map for reading plans/jobs/ideas/thoughts at four depths; what is built, what waits on Travis"
metadata:
  node_type: memory
  type: project
  originSessionId: e014ac52-41bd-42d0-9fef-2fc701df5957
  modified: 2026-11-26T10:18:50.842Z
---

Built 2026-11-26 overnight at Travis's request (T-0194): an organisation method for the planning estate, read only by AI.

- Tool: `python C:/Users/USER/.claude/skills/estate/estate.py` (`find`, `get REF`, `get SLUG --section N`, `brief J-NNNN`, `list`, `triage`, `map --write`, `cards`, `check`). Read-only on every ledger.
- Front door: `C:\Nascence\docs\map\MAP.md` (generated, 3 KB). Rules: `C:\Nascence\docs\guidelines\estate_method.md`. Plan: `C:\Nascence\docs\completed\estate_method.md`.
- Cards (`docs/estate_cards.jsonl`) say what a thing is, never its status; state is joined live from the plan-state block or ledger row.
- Timers nominate, never close. Nothing was closed, moved or edited in any plan or ledger.

**Why:** measured over 4,907 transcripts, estate text was 37.2% of all tool-result characters and subagents made 91% of plan reads (F-5785).

**How to apply:** start planning questions at the map or `estate.py find`, go down one depth at a time, hand subagents `estate.py brief J-NNNN` instead of a plan. D-1068..D-1071 were ruled by Travis on 2026-11-27 and phases 2 to 5 are built: done jobs older than 30 days live in `docs/archive/ledgers/` (`job_queue.py archive`), finished plans move with `estate.py move` (no stub; old paths resolve by slug), and a kept idea is marked with `estate.py cards look`. Open: J-5064 (10 held plans), J-5059 (big maps), J-5044 (Phase 6). Travis declined merging the plan folders on 2026-09-27: do not re-propose it. Handoff: `docs/session_handoffs/HANDOFF_20261126_101820_estate-method-front-door-cards-map.md`. Related: [[reference_nascence_plan_index_tool]], [[project_nascence_index_skills_audit]].
