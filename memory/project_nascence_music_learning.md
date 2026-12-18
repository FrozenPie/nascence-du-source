---
name: project-nascence-music-learning
description: "🟢 LIVE — Music domain BUILT+WIRED+LIVE (Tiers 1+2, 07-03/04) — the 08-23 stall finding below was investigated and RESOLVED by D-0010 (ruled 2026-08-23): sections_heard=0 traced to 5 of 6 catalog pieces carrying incompatible features.json (fixed 08-21, residual cap = no raw audio for those 5, not a code bug); drill-log level-1 plateau is legitimately short of the 30-sample promotion window, not stuck; composition hand fired at its expected rate given opportunities so far. See ROADMAP.md's music_learning entry and D-0010 for the full resolution — this file's body is kept as the original stall investigation that D-0010 answered."
metadata:
  node_type: memory
  type: project
  originSessionId: cf5c5881-fbf5-44b4-a46d-f0d3be741b08
  modified: 2026-08-23T11:06:51.305Z
---

**The gap (verified 2026-08-23):** Music was staged 2026-07-02 and BUILT in tiers by 07-03/04 —
`core/listening.py`, `core/music_drill.py`, `scripts/play_the_record.py`, `core/audio_features.py`,
`scripts/test_audio_features.py`, genuinely wired into `inner_monologue_node.py`, `competence.py`,
`school.py`, `soundscape.py`, `geometry_census.py`, `object_graph.py`. This is confirmed independently
by ROADMAP.md ("Music domain COMPLETE" 07-04; later SHADOW cross-check "BOTH TIERS BUILT 07-03/04")
and by the plan file itself (`docs/plans/music_learning.md`, misfiled outside `docs/plans/` — a build
log, not a design doc awaiting a build decision). BUT the domain is not actually being exercised: (1)
listening — `data/listening_wake.jsonl` shows the first piece ("Heavyweight", Infected Mushroom, 07-04)
completed 21/21 sections, but all 4 listening attempts since (Corner_of_the_Earth,
You_Give_Me_Something, Dreaming_My_Dreams, Miss_Clare_Remembers) show `sections_heard: 0` — a
reproducible bug in the section-per-cycle unfolding, not a design gap; (2) drill progression —
`data/music_drill_log.jsonl` has 12 graded events, all level 1, no promotion, across ~7 weeks; (3)
composition — `grade_abc`/`save_composition` in `music_drill.py` are wired but have never fired,
`data/compositions/` and `data/compositions_log.jsonl` do not exist on disk at all.

**Why:** This is the [[feedback_write_only_cognitive_systems]] pattern in a new guise — not "instantiated
but never called" (the wiring genuinely fires), but "fires once then silently regresses" and "wired but
unreached." A plan can be BUILT, independently confirmed BUILT by two sources, and still be functionally
dead on two of its three fronts because nobody traced a single episode end-to-end after the initial
proof run. The plan-index tool was previously pairing this plan's row with an unrelated memory file
([[project_nascence_guidance_learning]]) by mistake — this file corrects that mispairing.

**How to apply:** Before trusting any plan's own BUILT/SHADOW/LIVE badge (including ROADMAP.md
corroboration), check the actual evidence logs for *continued* firing, not just first-fire proof —
`sections_heard: 0` after one working episode is exactly the kind of regression a "BUILT + WIRED"
badge will never surface on its own. Next concrete step: read `core/listening.py` end-to-end and trace
one listening episode after Heavyweight (piece-selection → section-unfolding → wake-log write) to find
why `sections_heard` collapsed to 0 — likely shares a root cause with the composition hand never firing
(act-field routing or session-state regression introduced after the 07-04 build). See
[[nascence-stale-plan-audit-2026-08-23]] for the audit run that found this, and the updated
plan itself at `C:\Nascence\docs\plans\music_learning.md` (section "Current State — verified
2026-08-23") for the full task breakdown.

**2026-09-05 update:** the composition hand had NEVER fired (F-0870: the shared solver's digit check only looked at
working/answer; compose replies use thinking/abc) — fixed J-0625, D-0010 reopened and re-ruled "fix now"; theory ladder
at L5 key signatures (130 drills, 96%); DAILY_TARGET lowered to 16 (a period holds 4x4); listening lane stale since 08-10.
See [[project-nascence-session-handoff-20260905-025128-du-review-phase1-preregistration]] Addendum 6.

