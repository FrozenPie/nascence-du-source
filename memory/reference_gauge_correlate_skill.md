---
name: reference-gauge-correlate-skill
description: gauge-correlate skill (built 2026-08-30) is the tool of record for Nascence gauge co-movement questions — supersedes the manual UDMS scripts used before it existed
metadata: 
  node_type: memory
  type: reference
  originSessionId: 5806a02d-4368-4fb6-b86b-d6ade573f337
  modified: 2026-08-29T13:32:00.831Z
---

`/gauge-correlate` (`C:\Users\USER\.claude\skills\gauge-correlate\gauge_correlate.py`) is the
productized version of a one-off analysis this session first ran by hand from a `C:\UDMS` window:
copying Nascence's 46 `hud/server.py` `MONITOR_REGISTRY` logs + a `nascence.db` cadence extract into
UDMS, auto-extracting numeric series, differencing cumulative counters, and clustering the pairwise
Pearson matrix — the same "which things co-vary" question UDMS's own `core/udms/topology.py` asks of
source-file co-change, pointed at Nascence's operational logs instead. That one-off run produced
[[project-nascence-gauge-rethink]]'s F-0565 finding (a 6-subsystem "mood" cluster:
affect_divergence/affect_drives/continuous_stream.ignition/lane2_weather.commit_threshold/
opponent_process.b_after/thermal_relationship.felt_valence, |r| 0.7–0.99) and spawned J-0424.

**Use `/gauge-correlate` for this now, not the old ad-hoc UDMS scripts**
(`C:\UDMS\scripts\sync_nascence_gauge_snapshot.py` + `analyze_nascence_gauge_full_suite.py`, referenced
in J-0424's own briefing before this skill existed) — same pitfalls already handled (cumulative-counter
differencing, |r|>=0.6 clustering to avoid one meaningless blob), but it's a real skill: runnable from
any window, `sync`/`run`/`sync-and-run` subcommands, never writes to `C:\Nascence` (hard rule, all
output lives in the skill's own `snapshot\` dir). Still needs a human read for slow/positional-field
false positives (moon_illum-shaped cycles that look locally monotonic in a short window) and for
whether a survived correlation is real coupling vs a stale J-0341-shaped redundancy question — the tool
clusters, it doesn't judge.

**Text-content correlation (does an ignition co-occur with a theme, not just a number) is explicitly
NOT built yet** — flagged as a real founder ask (2026-08-30) in the skill's own "Future direction"
section, candidate sources named (`nascence.db`'s `memory_fragments.content`, `felt_preamble_log.jsonl`'s
`sentence` field, idle-thought/dream logs) but scoped as a separate pass, not an extension of the
Pearson-only numeric pipeline.
