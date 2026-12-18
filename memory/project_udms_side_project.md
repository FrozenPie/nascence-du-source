---
name: udms-side-project
description: "UDMS is Travis+Antigravity's side project at C:\\UDMS (moved out of Nascence 2026-08-27). Product since D-0195 (2026-09-09) = lineage A only: the change-impact dossier tool Claude Code calls via MCP. Lineage B (agent-telemetry math, commercial telemetry pitch, Delphi trial) is PARKED; core/math kept as a Du-data analysis library."
metadata: 
  node_type: memory
  type: project
  originSessionId: 6a38db85-1f26-4614-a6d5-34a86d21b3c9
  modified: 2026-11-05T19:53:14.366Z
---

**2026-11-06 update (two UDMS commits 8de9d8e, 4cbfecf; reviewed from Nascence the same day).** The
"heap of new things" is the Argon math audit (F-4028..F-4042: four parked lineage-B math bugs, five
data traps on geometry_tuples, six frameworks probed) and the dossier follow-through (F-4077: a
dossier's target list predicts later EDITS no better than another dossier's list under a shuffled-list
null, only better than random files, because six hub files fill 26% of target slots; small signal on
READS). Nothing in `core/udms/` or the MCP server changed; the six MCP tools and dossier output are
the same. Lasting facts for Nascence: (1) since 2026-09 every idle cycle is TWO rows in
geometry_tuples.jsonl (store.py:1080 stamp + idle row, F-4078) and `core/mapping_census.py` /
`core/object_graph.py` count both (F-4094/F-4095); J-3455 (needs_input) holds the canonical-row
ruling. (2) `udms_hygiene` leads were never fed into the queue (roadmap item 8); 30 of 63 core/nodes
"dead" functions are truly zero-referenced, eleven of them `*_status` readers = write-only instruments
(F-4098, triage job filed). (3) Judge ranker changes against the shuffled-list null, not random files;
the usage log's `ts` is NZ local time. (4) `udms_du_capability_trials` is stage shipped but keeps
collecting Du-lens jobs; a staged `du_observability_lens` plan (I-0066 + I-0146..I-0149) is the
natural home. See [[argon-parallel-audit]] (UDMS-side memory) for how to treat Argon output.

**★ PRODUCT REFRAME (2026-09-06 founder; D-0195 ruled by Travis 2026-09-09; UDMS commit 70a058e
2026-09-10, J-0837).** UDMS's product is now *lineage A only*: the change-understanding dossier
tool Claude Code sessions call through the `udms` MCP server in Nascence. The usage log
`C:\UDMS\data\mcp_usage_log.jsonl` is the KPI. Active roadmap = Tier 0/1 list in
`C:\UDMS\docs/plans/udms_status_notes_and_roadmap.md` §5 (cold-start fix, `udms_refresh`, noise
removal, diff-aware dossier; then PreToolUse hook, compact agent-shaped output, Nascence-as-trial,
wire doc-audit/hygiene into skills, README). *Lineage B* — the agent-telemetry manifold engine
`core/math/*`, sidecar, conformal, the `docs/commercial/` telemetry white papers, killer-test
ledger, v0.2 hysteresis roadmap, and the Delphi field trial that the 08-27 doc called P0 — is
**PARKED** (§6 of that doc), NOT the product. `core/math` stays as an analysis library for Du data
(gauge-correlate, geometry_tuples F-0932..F-0934, the capability-trials scripts). Defeater: a real
external telemetry customer, or a Du-side use needing lineage B wired live rather than scripted.
The paragraph below is the pre-reframe 08-27 picture — read it as history.

**UDMS now lives at `C:\UDMS`, not `C:\Nascence`.** Moved 2026-08-27 (F-0373 in Nascence's
findings-log) — it was always a side project, never imported by Du's own code (`nodes/`,
`core/*.py`). Two lineages, same package: `core/udms/` (AST+git-history change-impact
dossier tool, MCP server `udms_get_change_dossier`/`udms_get_impact_radius`/etc.) and
`core/udms/diagnosis_engine.py` + `core/math/*.py` (SVD/spectral agent-telemetry
anomaly-detection sibling — the system the `docs/commercial/` white papers pitched before D-0195 parked it).
GPT (not Antigravity) wrote a retrospective history-synthesis narrative of how it evolved
from a 335-line v0.1 residual scanner; mostly checks out against real files, but its
headline "M0/M1/M2 documentation improves prediction" claim was a scripted test where the
answer was baked into the test data (`q_m2 = true_downstream + [...]`) — rewritten into a
real temporal-holdout measurement, real result was a null (M0=M1=M2) because DocAligner's
entity-extraction regex was too narrow for prose docs (since fixed).

**Real bugs found+fixed this session** (audit → fix → verify cycle, matching
[[feedback-decoupled-judge]]): MCP server had no `initialize` handshake (wouldn't connect
to any real client); `ranker.py` had an undefined-variable crash on the common path (any
Delphi/cross-file target); the CLI/MCP paths never actually ingested git history (silent
static-only degrade); `scan_codebase` had no vendor-dir exclusion (matched `node_modules`
files by filename coincidence); Python's dotted-import resolution was stem-only, missing
~95% of real internal package imports; a Delphi `uses`-clause with an inline comment
containing a semicolon silently truncated the whole clause (high-severity given the live
Delphi trial); the regime classifier's fallback branch mislabeled weak/ambiguous signal as
its *most* confident archetype, which matters because the trial protocol freezes evidence
weights off that one classification; the trial ledger did a non-atomic truncating rewrite
on every outcome (real data-loss risk over a multi-week trial); "search space reduction %"
(the trial's headline metric) was computed from git-history-limited file counts, not the
real total file count.

**Real capability added**: `DocAligner`'s validated-documentation output used to be
computed and discarded — now wired into `engine.analyze_change()` as a real `DOCUMENTED`
evidence layer, so a change dossier's recommendations genuinely incorporate accuracy-
checked docs, not just code+git evidence.

**Open/known, not fixed**: bare-filename stem-collision remains a real noise source when
a scan scope includes multiple unrelated codebases (e.g. Grasp's own `cli.py` got matched
into a Nascence-scoped dossier's citations); no caching layer (every CLI invocation does a
full fresh scan); the SHA-256 "sealed/immutable" trial hash isn't actually tamper-evident
without an external anchor (e.g. git-committing the ledger).

A live prospective field trial on a real, actively-developed Delphi codebase is imminent —
this is why the pre-flight pass happened now rather than later.


**UDMS is now WIRED INTO NASCENCE as an MCP server (2026-08-28, a separate window's session,
verified by this one).** `C:/Nascence/.mcp.json` registers server `udms` -> `python C:/UDMS/udms.py
mcp --repo C:/Nascence` (the explicit `--repo` flag was added that session — the old subprocess-cwd
dependency bug class again), with the 30-70s repo scan (509 files measured) pre-warmed on a
background thread at server start. 5 tools: `udms_get_change_dossier` (the main one),
`udms_get_impact_radius`, `udms_query_pmi`, `udms_classify_regime`, `udms_doc_audit`. Nascence's
own CLAUDE.md section "Before editing a file with real architectural weight" carries the usage +
trust guidance (STATE/CONTRACT hits = certain evidence; TEMPORAL/STATIC ranked hits = hint only —
cites the ranker's honest 1-of-6 regression result). Loads only for sessions opened IN C:/Nascence
(one-time trust prompt at first use); a FreshStart-rooted session does not get it. As of 08-28
evening both `.mcp.json` and the CLAUDE.md section sit UNCOMMITTED in Nascence's git, deliberately
kept separate from the same-day D-0056/D-0057 fabric-rewire changes.
