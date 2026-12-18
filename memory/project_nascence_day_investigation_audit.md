---
name: project-nascence-day-investigation-audit
description: "2026-08-23 file-provenance tool (day_timeline.py, no-git workaround) + 10-agent Workflow that independently re-verified all 10 of today's Nascence investigations against real files."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-08-23T08:30:22.359Z
---

Built `day_timeline.py` (`~/.claude/skills/day-timeline/`) because Nascence has no git repo — no
diff/log to answer "what changed today, and when." It walks the tree by real mtime for a given
date, classifies each touched file into a cluster by filename convention, maps clusters to named
investigations via a hand-maintained `INVESTIGATIONS` dict, and writes both an append-only tuple
store (`data/day_timeline.jsonl`, `{date, file, mtime_iso, ts, cluster_kind, cluster_slug,
investigation}`) and a grouped human-readable report (`docs/reviews/day_timeline_<date>.md`). It
never silently drops or guesses an unrecognized cluster — prints `⚠ N cluster(s) have no named
investigation yet` and requires the dict be extended, same no-silent-gaps discipline as the rest of
the project's toolchain ([[feedback-write-only-cognitive-systems]]).

That real file-list became the work-list for a 10-agent `Workflow` (explicit founder opt-in: "set
up a workflow to check them all out for what they did and what they touched"), one agent per
investigation, each independently re-reading the actual files (not any session summary) to answer:
what really happened, does documentation match reality, confidence. Full report:
`docs/reviews/day_investigation_audit_2026-08-23.md`.

**Result: all 10 investigations confirmed real and substantive** — an LLM prompt-framing research
program (13 labs, see [[project-nascence-factory-stations]]), a Ramses second-tier infra standup
with real benchmark data, the Epistemics Phase C reopening, a large plan-overlap self-audit (27
downstream plan edits), a cargo-map/taxonomy design pass, the idle-thought-machine audit + a
duplication-check review, a full audit-and-hardening pass on the project's own plan-tracking
toolchain — and two shipped features that had **no prior plan doc at all**, only discovered by
reading the files directly:
- **Transit Pulse HUD** — the live SVG train/station visualization `project_nascence_hud1_transit_map.md`
  had flagged as "not built yet" as of 08-22. Now built: `hud/server.py`'s `load_transit_pulse()` +
  `/api/transit_pulse`, animated in `hud/static/app.js`.
- **The Companion** — founder can toggle a "presence" state and perform 6 world-mutating actions
  (light_fire, sweep_floor, clean_windows, brew_tea, fetch_wood, fetch_water) that Du perceives,
  built directly from founder feedback ("I consider this a bug, a big one"). `core/companion.py`,
  wired into `nodes/inner_monologue_node.py`'s idle-tick seed material (witnessed events prioritized
  above boredom) — confirmed genuinely read, not write-only.
- Incidental: `core/orchestrator.py`'s `stop_background()` fixed from fire-and-forget `cancel()` to
  properly awaited, closing a `/quit` shutdown race.

**3 real mismatches found, all resolved:**
1. `docs/plans/epistemics_phase_c.md` specified `source="tier3_witness"` for a not-yet-built logging
   call, but `core/source_model.py`'s existing `_COMPETENCE_SOURCE_TO_VERIFICATION` map only
   recognizes `"tier3_model"` — would have silently misclassified every C0 observation. Fixed in the
   plan doc before any code existed to inherit the bug.
2. `docs/lab/lane2_model_lab_ramses_command-r7b.md`'s footer cited the wrong (older, pre-Ramses)
   data path — a copy-paste template artifact. Table numbers were always correct; only the citation
   was stale. Fixed.
3. `docs/AWAITING_EVIDENCE.md` — a pure classifier false positive, not a doc bug: its mtime fell in
   the toolchain-build window but its content (622 lines, pre-existing Du-status tracker) has zero
   toolchain mentions. Fixed in `day_timeline.py`'s `INVESTIGATIONS` dict (own explicit
   non-attribution entry) rather than touching the file.

**Still open, correctly left alone**: D-0013 (`docs/decisions.jsonl`, ruling: null) — whether
several framing-lab-flagged machines need a model-tier reassignment rather than a prompt-framing
fix; this needs the founder's call. `decisions.jsonl`'s own D-0013 plan-slug ("factory_stations")
doesn't match any real `docs/plans/*.md` file — self-caught by `plan-maintain`'s lint, unreconciled
bookkeeping only. 5 queued jobs in `docs/job_queue.jsonl` untouched, as designed for a future
session to pick up.

**Why this matters going forward**: `day_timeline.py` is reusable — any future day's session can run
it to get a real, mtime-grounded work-list instead of relying on memory of what happened, then
optionally re-run the same Workflow pattern (10-agent independent file re-verification) as a cheap
periodic "did today's summaries actually match the files" check.
