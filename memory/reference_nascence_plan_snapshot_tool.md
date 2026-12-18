---
name: reference-nascence-plan-snapshot-tool
description: /plan-snapshot (built 08-23) appends a dated per-plan row to docs/plan_snapshots.jsonl and reports stall/progress (progressing/slow/stalled/insufficient_history) by diffing history — the axis none of the other 4 index skills track since they only ever overwrite a fresh snapshot.
metadata: 
  node_type: memory
  type: reference
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T06:12:16.023Z
---

Built 2026-08-23 answering Travis's direct ask: "did it stall, when, and for how long" / "is it an
old plan slowly progressing or has it stalled." Script: `C:\Users\USER\.claude\skills\plan-snapshot\
plan_snapshot.py`. Store: `C:\Nascence\docs\plan_snapshots.jsonl`, append-only (never wholesale
rewritten — same-day reruns replace only that day's rows).

Reuses `plan_index.collect_rows()` and `plan_liveness.collect_findings()` — both refactored out of
their scripts' `main()` this session specifically so this tool wouldn't re-implement or shell-parse
them. See [[reference-nascence-liveness-decide-tools]] and [[reference-nascence-plan-index-tool]].

**Why:** every other index tool computes a fresh snapshot and overwrites the last one — no memory of
yesterday to diff against, so "stalled since when, for how long" was structurally unanswerable
before this. Day 1 (2026-08-23, 56 plans snapshotted) has zero real history by construction —
everything reads `insufficient_history` until a second distinct snapshot day exists; this is the
correct honest default, not a bug.

**How to apply:** run `snapshot` at the start/end of any session touching Nascence plans (idempotent
per day). Use `report --plan SLUG` before asserting a plan "stalled" — don't infer stall duration
from `plan-index`'s mtime column, which the audit found gets reset by every verification pass.

**Backfill added same day** (`plan_snapshot.py backfill`): mines dated stage claims from plan docs +
ROADMAP.md text (full YYYY-MM-DD near a stage emoji), giving 24 of 56 plans a real second historical
point immediately instead of waiting for day 2. Found and fixed 2 false positives from ✅ used as a
generic checkmark (sub-item done, not the plan shipping) — required tightening ✅/⛔ specifically to
co-occur with "status" text. Rebuilds all backfilled rows from scratch every run (same pattern as
build_edges.py) so a bad row from a buggier scanner version can't outlive the fix. Real live-computed
rows always win over backfilled ones for the same day. First real finding: 5 plans (idle_executive_plan,
cognitive_geometry, peer_correspondence_plan, spatial_perception, investigation_deepening) show
genuinely unchanged stage since ~07-05, i.e. real 47-54 day stalls, not mtime artifacts.
