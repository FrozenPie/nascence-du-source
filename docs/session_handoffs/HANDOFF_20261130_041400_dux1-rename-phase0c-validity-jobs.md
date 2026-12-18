# DuX1 (formerly .jsondu): rename, Phase 0c, moments fold dry run, retrieval and validity experiments

## Session timing
- **Session started:** 2026-11-29 20:55:52 UTC
- **Last message before wrap:** 2026-11-30 04:13:59 UTC
- **Wrapped:** 2026-11-30 04:14:00 UTC

## Continue with
Goal: make DuX1 (the format formerly called `.jsondu`) trustworthy as a data pipeline before judging its relational retrieval. First action: run J-5197 (conversion completeness report, read-only, Du stopped) with `python C:/Users/USER/.claude/skills/estate/estate.py brief J-5197`, then bring the five proposed fixes to the founder for approval, in order. Do NOT re-argue format vs model, do NOT apply any fix before the founder approves it, and do NOT treat GPT's labels as the founder's own. Read `docs/reviews/dux1_briefing_for_gpt_2026-11-30.md` for a self-contained summary.

## Summary
The founder ruled DuX1 as the new name and the six memory-tier questions, then a chain of lab jobs ran: rename to `scripts/dux1` (committed `729450e1`), Phase 0c (cold archive PASS), a moments fold dry run (byte-identical), two held-out retrieval tests, a synthetic test, an end-to-end trace and an edge-coverage study. The relational layer's advantage on real data is still unproven, and the investigation traced the main cause to missing or lost edges and identities in the converter, not to the retrieval routes.

## Decisions
All by travis in chat unless noted. Ledger is authoritative (`python C:/Users/USER/.claude/skills/decide/decide.py show D-NNNN`).
- D-1022 (overturned from "not yet" on 11-30): fold `moments.jsonl` into the memory record; backup first, retire only after a checked backfill. D-1023 (overturned): cold archive becomes the first authoritative volume only after Phase 0c passes, verified backup, and round trip on all cold rows.
- Standing from 11-25: D-1024 per vector kind; D-1025 keep `light_events`/`shadow_events` hot; D-1026 full precision only; D-1027 cold is forever.
- D-1115 name DuX1. D-1116 keep slug `jsondu` as stable id. D-1117 extension `.dux1`, column file `.dux1col`. D-1118 write new header keys, read both. D-1119 rename and rebuild the lab now. D-1120 old dated records untouched. D-1121 memory file names kept.
- D-1122 prefix-matched moments are candidates only (unique, length floor, prefix equals cut length, validated on a held-out sample first). D-1123 the 302 ambiguous duplicate-text moments stay standalone. D-1124 the fold carries the moment only at first.
- D-1109..D-1114 are WITHDRAWN duplicates I opened by mistake (I did not check the ledger first; the questions were already ruled as D-1022..D-1027). Do not read them as rulings.
- The founder accepted GPT's labels (not his own, not Claude's) as ground truth for the J-5183 test. No ruling has approved any fix to the converter.

## Builds
- J-5173 done: `data/backups/moments_20261130.jsonl.gz` (750,059,432 bytes, hash-verified). J-5177 done: `data/backups/moments_20261130_j5177.jsonl.gz` (750,308,475 bytes, sha256 `7433a799...f086e`). `moments.jsonl` keeps growing, so take a fresh tail before any real fold. `data/` is gitignored, so backups are not in git.
- J-5175 done: `scripts/jsondu` to `scripts/dux1`; `.dux1`/`.dux1col`; old names still read; `f[:-7]` replaced by `len(EXT)`; 65 of 65 tests (I re-ran them). Rebuilt volumes in `docs/lab/dux1_phase0/` (volumes gitignored). Quiet re-measure: 0 of 24 cells over 250 ms, worst p99 130 ms (241 ms with interpreter start); the loaded first run is kept as `measurements_loaded_run.json`.
- J-4905 done: Phase 0c, `docs/lab/dux1_phase0c_REPORT.md`, F-6021. Embeddings bit-identical where text matches; 89,010 cold rows round trip 0 mismatches; archive 478 MB vs 350 MB now (1.36x larger); array scan p99 4.8 ms warm, 48 ms fresh process. Live DB is `data/memory/nascence.db` (`data/nascence.db` is a 0-byte stub).
- J-5177 done: moments fold dry run, `docs/lab/dux1_J-5177_REPORT.md`, F-6022. All 82,630 moment lines rebuild byte- and sha256-identical; text join matches only 34.4% (28,464) one-to-one because a moment stores a cut copy of the thought; 49,325 of the 53,864 unmatched are an exact leading prefix. The 105 MB volume and 121 MB array are gitignored.
- J-5178 and J-5183 done (F-6025, F-6036): relational routes did not beat word match on word-answerable questions; the real gain in hypothesis families equals the time window. J-5182 (labelling sheet) done. J-5179 done: `docs/reviews/dux1_format_comparison.md`, five additive spec changes. J-5174 done: `docs/reviews/duX1_rename_scope_J-5174.md`.
- J-5194 done (F-6037): synthetic known-structure test; routes retrieve links wherever a path survives (hypothesis-version 1.00 vs word match .29), fail only where no path was built. J-5193 done (F-6042): edges convert and project cleanly; failures are lost entity identity and retrieval. J-5195 done (F-6040): edge coverage causes.
- Code commit: `729450e1`.

## Fixes
- `scripts/dux1/` (renamed and edited), `scripts/dux1/tests/test_oldname.py` (new), `.gitignore` (dux1 lab paths and the two large J-5177 files), `docs/ROADMAP.md` lines about DuX1, `docs/plans/memory_knowledge.md`, `docs/lab/battery/README.md`, `docs/lab/jsondu_recall_routes/run_routes.py`, plan title in `docs/staged/jsondu.md`, memory note body and MEMORY.md line text. Plan-state notes were added several times; one cited wrong ruling ids (D-1128..D-1130), corrected by a later note.

## Findings
- F-6021 Phase 0c; F-6022 moments join; F-6025 first held-out result; F-6036 GPT-labelled result; F-6037 synthetic; F-6039 and F-6041 are corrections of mine (I wrote "I re-checked" notes before my checks had run; both checks held up); F-6040 edge coverage; F-6042 trace.
- Edge coverage (F-6040, subagent numbers, not reproduced by me): only 24.0% of 200,715 fragments have any edge; no writer links ordinary thoughts or readings; the converter reads `memory_edges` only and drops 42,685 `memory_links` rows; 992 of 2,982 dream scenes lack `part_of` (hook shipped 2026-08-15); dream bodies convert to id-only `EXTERNAL/1` stubs; correspondence has no exchange id in the source, only a link to `person:travis`.
- Caveats on all experiment results: agent-run and not independently reproduced; n small per family (5 to 12; fully-edged subsets 7 to 23); labels in J-5183 are GPT's text-only labels with 138 of 697 unsure and all 10 controls contain yes-labelled candidates (controls unreliable); synthetic data is one seed and the generator shapes the result; Du's own recall path (method C) was never run.
- GPT review pastes in this session were useful but unverified on Lance, Iceberg, XTDB and RocksDB specifics (the J-5179 agent could not confirm two of GPT's claims). GPT, not the founder, set the J-5183 labels.

## Open
1. J-5197 conversion completeness report (both edge stores, dream stubs, identity states, `part_of` rule check). Blocked on: nothing; needs Du stopped. Next: run it.
2. Five proposed fixes, none approved or applied: converter reads `memory_links` preserving its own semantics; conservative `part_of` backfill marked with origin; convert `dream_log` bodies with a round-trip test; decide edge policy for ordinary thoughts (four states: none, not recorded, in another store, undeterminable); correspondence exchange ids only where the source supports them. Blocked on: founder approval after J-5197. Next: present in that order.
3. Moments fold proper (D-1122..D-1124): validated prefix join on a held-out sample, then a fresh backup tail, then the checked backfill. Blocked on: founder go-ahead. The 302 duplicates stay standalone.
4. Five spec changes from J-5179: fsync order, `format_version` plus `requires`, embedding metadata (replace placeholder `emb384_v1`), canonical checksum rule, field ids. Blocked on: founder approval; each has a test written in the doc.
5. Hot-file shrink from tiering is unmeasured; D-1023 is conditional on it plus restore time and a crash-recovery test. Next: measure on a database copy.
6. Review the weakened test `history.record_moved_between_volumes` (tombstones now required only when a manifest has more than one run). Blocked on: founder review.
7. Optional: a larger test with the founder's own labels (J-5182 sheet exists at `docs/lab/J-5178_followup/`); plan doc is 45 KB over its 40 KB cap (J-4924).

## Warnings
- Du was stopped for the timing and retrieval runs. Restart is the founder's call; a clean re-measure needs it stopped. The old `docs/lab/jsondu_phase0` directory is kept until the founder approves dropping it.
- The shared tree has other sessions' uncommitted work (about 44 changed or untracked files, and `docs/lab/2026-11-30_J-5054_strict_tension_judge_gold_replay.md` is staged by another session). Never run `git stash`, `reset`, `checkout --` or `restore` there; commit only explicit paths.
- Ledgers are append-only; correct mistakes with a new note or finding, not edits. My earlier plan-state note with wrong ids stays; the correcting note follows it.
- GPT is not a source of record for the founder's views; labels it produced are labelled as GPT's.

## Pointers
- `docs/staged/jsondu.md` (plan; slug stays `jsondu`)
- `docs/reviews/dux1_briefing_for_gpt_2026-11-30.md`
- `docs/reviews/dux1_format_comparison.md`
- `docs/lab/dux1_phase0c_REPORT.md`
- `docs/lab/dux1_J-5183_REPORT.md`
- `docs/lab/dux1_edge_coverage_REPORT.md`
- `docs/lab/dux1_trace_REPORT.md`
- `docs/lab/dux1_synthetic_REPORT.md`
- `scripts/dux1/`
