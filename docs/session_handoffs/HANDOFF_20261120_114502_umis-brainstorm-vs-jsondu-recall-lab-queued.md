# UMIS "living substrate" brainstorm read against the .jsondu plan; recall-routes lab test queued

## Session timing
- **Session started:** 2026-11-20 11:36:49 UTC
- **Last message before wrap:** 2026-11-20 11:45:01 UTC
- **Wrapped:** 2026-11-20 11:45:02 UTC

## Summary
The founder shared a 197 KB brainstorm thread (GPT plus a second model) proposing "UMIS", a multidimensional information substrate and a "living filesystem" for Du, and said he liked the implications. It was read against the staged `.jsondu` plan: most of the data model is already in that plan, the new parts are script-side recall operators and a few volume-level ideas, and a lab test of the recall operators was queued as J-4566. Nothing was built.

## Findings
- The thread's data model (stable identity, first-class relations, spaces and mappings, many rebuildable views of one record, append-only history with epochs, modular files, one writer) is already carried by `docs/staged/jsondu.md` sec 3.5 to 3.7 and 6b and by the amendments doc sec 5b to 5e. The thread also recommends no binary format first, which matches D-0905. Its whole "binary format specification, architecture draft 0.1" half (lines 3004 to 4379) therefore stays parked under D-0905.
- New and worth taking (logged as I-0186): script-side recall (spreading activation over relations, a shortest-path bridge between two records, a weight vector over routes); an owning view per coordinate domain with all other views read-only and derived; bulk fields for audio and embeddings with slices promoted to records only when pointed at; mount flags on volumes (read-only identity volumes, throwaway overlay volumes for trying a hypothesis); a small header per volume stating its dimensions and ranges.
- Conflicts with standing rulings (Claude's reading, not rulings): "the file is the message bus" contradicts the founder rule that the writers do not change; surprise as an attention trigger and unasked links placed in working memory sit close to D-0434 and to the thread's own "hidden authority" warning; stored spaces do not make distances meaningful, and the cognitive geometry tests were inconclusive on that; any live use is behind the Phase 3 ruling.
- Coverage of the source: lines 1 to 120, 735 to 1654 and 2060 to 2360 were read directly; lines 2360 to 4379 through a subagent digest; lines 121 to 734 and 1655 to 2059 only by their headings.

## Open
1. J-4566 (ready, urgency 3, isolation required, category lab_experiment, plan jsondu, source idea:I-0186): build temporal, diffusion, bridge and weighted-mix routes over the Phase 0 lab volumes and compare them with Du's existing recall, chronological order and word match. The answer key is the dandelion case of F-5294 plus at least four more cases, written before any route runs. Next action: run it in a throwaway worktree with a hash canary on `data/`.
2. I-0186 was added without `--session`, so it does not appear in this session's rollup. It is a real entry from this session; nothing else is needed.
3. [OPEN] `/plan-maintain` failed on its first run with `PermissionError: [WinError 5] Access is denied` replacing `_memory_edges.jsonl` in the memory folder (probably another window holding the file). A second run was started and had not finished at wrap time. A resuming session should run `plan_maintain.py` again if the index looks stale.

## Warnings
- T-0165, I-0186, J-4566 and the plan-state note on `docs/staged/jsondu.md` are this session's only changes. The ledger files they live in also held other sessions' uncommitted rows when this session started.
- The source thread is outside the repo at `C:\AISaves\# The proposed file format a multid.txt`; it is not copied into `docs/`.

## Pointers
- `docs/staged/jsondu.md` (Current State note of 2026-11-21; sec 3.8 cautions)
- `docs/reviews/jsondu_engineering_amendments_2026-11-20.md` (sec 5b to 5f, sec 6 declined items)
- `docs/lab/jsondu_phase0/` and `scripts/jsondu/door.py` (the query door J-4566 builds on)
- Ledger ids: T-0165, I-0186, J-4566; related F-5294, F-5304, D-0905, D-0434
