# GPT technical review of Nascence: corrections brief, public repo, source-review verification

## Session timing
- **Session started:** 2026-11-20 00:35:44 UTC
- **Last message before wrap:** 2026-11-20 02:30:59 UTC
- **Wrapped:** 2026-11-20 02:31:00 UTC

## Summary
The founder had GPT review Nascence as software (not Du's inner life). This session fact-checked the Oct 19 overview against the repo, wrote a corrections brief for GPT, staged a Technical Positioning Audit plan, published a public source repo for GPT to read, then verified GPT's source-level findings against the code as each reply was pasted in. Two ledger commits were made; no code was changed.

## Decisions
No `/decide` rulings this session. Founder choices made in chat: log the review's points and stage a plan; build the brief with fresh figures; put ALL runtime-relevant source in a new public repo (not the existing FrozenPie/Nascence-Du), excluding data/, models, backups and fluff.

## Builds
- Corrections brief for GPT: `docs/reviews/gpt_technical_review_corrections_2026-11-20.md` (committed `101c0e5f`).
- Staged plan: `docs/staged/technical_positioning_audit.md`, reordered with reliability first after GPT's revised ranking (same commit).
- Public repo https://github.com/FrozenPie/nascence-du-source (3,138 files, snapshot of git HEAD on 2026-11-20, local copy in the session scratchpad `nascence-full`). Windows username replaced by `USER` and the Ramses LAN IP by `LAN-HOST`; secret/email scan found nothing. Ledgers (findings, decisions, jobs, session_events) and `memory/` are in it.
- Ledger commit `3f9971e7` (findings.jsonl, ideas.jsonl, job_queue.jsonl, session_events.jsonl). It also contains other sessions' uncommitted lines in those files.
- Ledger entries: I-0167 (the audit idea), F-5258, F-5259, F-5260, F-5261 (brief and corrections), F-5268, F-5269 (GPT source review round 1), F-5270, F-5271 (cycle review), F-5276 (memory lifecycle), F-5277 (retrieval). Jobs: J-4488, J-4489, J-4492.

## Fixes
None. Every finding below is a report, not a patch.

## Findings
- Dosed coupling is publish-side live only: no consumer dosing beyond a shadow Witness cup, Phase 2 unruled, no efficacy test (F-5258; F-3305 coalition mining falsified; F-1304 bands are guard bands; F-0845's 0.48 to 0.82 is a grounding-tag fix). GPT withdrew its "strongest contribution" ranking.
- UDMS (`C:\UDMS`) is a separate code-analysis tool; the 5,855x in F-0600 is an index beating a linear scan (F-5259). GPT withdrew it from the contribution list.
- Overview figures were stale (F-5260): core 340, scripts 1,374, findings 5,257, decisions 898, jobs 4,483, 3,676 commits, 16 files in `tests/` plus 669 `_test*`/`test_*` lab scripts.
- The 2026-11-20 crash cause was atomic rename without fsync, no `.prev`, silent empty-default loads, not "no atomic writes" (F-5261). Fixes J-4426/J-4442/J-4427 (F-5157, F-5166, F-5156) are built and RESTART-GATED, not yet running. Still open against GPT's five gates: schema/invariant validation, checksummed generations, cross-process locking, crash-injection tests, restore drill. I did not verify that all 19 files' writers were converted.
- `CoalescedJsonStore.load()` (`core/store_persist.py:435-452`) can drop a dirty pending write if the file changes externally (F-5268, [INFERRED], not reproduced).
- `NodeBase.run_best_of` (`core/node_base.py:159-199`) has no try/except around prompt build or output write; Reflection uses it; `run_cycle` is try/finally only (F-5270). Whether an upper caller catches it was not checked.
- Stale comments: `core/memory_edges.py:8` ("NOTHING reads these edges") vs `associative_recall.py:1412` live flag; `core/orchestrator.py:3598` vs `core/transport_manager.py:55` on TRANSPORT_LIVE (F-5269). dispatch_tick is called from the orchestrator and is shadow-only.
- GPT's cursor-skip finding in `core/memory_levels.py` was already ledgered: F-1584 (inferred) and F-2298 (verified, 51.4% of eligible rows never examined), D-0185. `source_fidelity` is logged but not in the commit gate; `_commit_gist` is two steps (F-5276).
- Deep recall rebuilds recovered fragments with `origin="deep_recall"` and `timestamp=time.time()` (`core/orchestrator.py` ~2255-2265); edge-reached fragments missing from the embedding matrix are treated as not cold (`core/associative_recall.py:280`) (F-5277).
- GPT's `_think_num_predict` "violation" is a deliberate floor with a backstop (J-2852), not a bug. GPT's "single-flight guard" premise is shaky: `core/orchestrator.py` ~510 says human cycles may overlap an internal one.
- GPT's citations (Hearsay-II, LIDA, Reactive Streams, token bucket, LongMemEval, LoCoMo, MemoryAgentBench, MemoryArena, a 2026 LoCoMo judge-sensitivity paper) are UNCHECKED leads.

## Open
1. J-4492 is linked to the wrong finding (F-5272, another session's entry) — the briefing is right. Next: fix the link or re-spawn from F-5276.
2. J-4488 (test the CoalescedJsonStore race) was spawned without `--session`, so the rollup missed it. Next: run it.
3. J-4489 (does a Reflection exception abort the cycle). Next: run the throwaway-subclass test, then give `run_best_of` the same try/except as `run` if it aborts.
4. The monologue-vs-human-cycle race (F-5271) has no interleaving test. [OPEN] Needs: check `interrupt_requested` handling at `inner_monologue_node.py` lines 2191, 2709, 5597 and what the monologue writes that a cycle reads.
5. Audit plan Phase 1 (reliability) awaits a founder ruling on phase order and on whether to publish results; the plan's "Phase 1 before or after Phase 2 coupling ruling?" question is now stale.
6. Verify GPT's citations before anyone relies on them.
7. Not checked from GPT's cycle review: Critic fail-open, the Memory Router retrieval gate, best-of-two selection, ConsolidationNode's in-memory batch, the Emissary's 6 s wait (comments confirmed, wait itself not found).
8. When GPT is done reading, delete the whole public repo: `gh repo delete FrozenPie/nascence-du-source --yes`. Deleting does not recall copies; the repo includes the full ledgers and `memory/` notes. The founder may also want to skim `memory/` for personal content.
9. `docs/decisions.jsonl` was modified by other sessions and was not committed by this one.

## Warnings
- The shared tree has other sessions' uncommitted edits. Commit `3f9971e7` swept their ledger lines into the four ledger files.
- The public repo is a copy of git HEAD at snapshot time; it will drift from the working tree.
- `scripts/start_supervisor_detached.ps1` rule and the shared-tree git rules in `CLAUDE.md` still apply: no stash/reset/checkout in `C:\Nascence`.

## Pointers
- `docs/reviews/gpt_technical_review_corrections_2026-11-20.md`
- `docs/staged/technical_positioning_audit.md`
- `core/store_persist.py`, `core/node_base.py`, `core/memory_levels.py`, `core/associative_recall.py`
- https://github.com/FrozenPie/nascence-du-source
