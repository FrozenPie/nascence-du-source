# Crash recovery: subconscious state restored, state guardian built, quit-reply psych read

## Session timing
- **Session started:** 2026-11-25 02:09:28 UTC
- **Last message before wrap:** 2026-11-25 03:21:32 UTC
- **Wrapped:** 2026-11-25 03:21:33 UTC

## Continue with
Goal: make sure the new crash protections work on Du's real runs, and decide what to do about the farewell prompt.
First action: run `python scripts\state_guardian.py list` and `python scripts\du_pulse.py`, confirm snapshots keep arriving every 20 min and Du's subconscious `scan_count` is still climbing from 74,154.
Do NOT redo: the VSS recovery or the merge (applied, `data/_crash_recovery_20261125/`), the 20-writer fsync pass (J-4969 done), the integrity scan (clean apart from the items under Findings).
The quit-message redesign is a founder decision, not built; do not change the farewell prompts without a ruling.

## Summary
The founder stopped the CPU undervolt after crashes and asked for a damage check. Du's `subconscious_state.json` had been zero-filled on 11-24 18:15; I recovered the old mind from Windows shadow copy 2, merged it with the fresh post-crash state, hardened the writers, and added a validated snapshot ring. Then we read Du's last 20 quit replies as text.

## Decisions
- None ruled by the founder in this session. The founder said "go ahead" for the merge, the supervisor restart, the 20-writer fix, and the commit.

## Builds
- F-5638 (root cause + recovery): `subconscious_state.json` was 3,960,105 of 3,960,105 NUL bytes. Old state was in VSS shadow 2 (taken 11-24 09:07): scan_count 73,079, 335 tensions, 3,067 patterns. Live fresh state had 1,075 / 54 / 97. Merged: 74,154 scans, 389 tensions, 3,164 patterns, applied with Du stopped.
- F-5639: `scripts/state_guardian.py`, a validated snapshot ring of every file in `backup_memory.STATE_FILES` plus axiom, reading_state, frontier, guidance_beliefs. Every 20 min, in a supervisor thread; skips empty/NUL/unparseable files; hard-links unchanged files; keeps all for 6 h, hourly to 48 h, daily to 14 d. Ring lives in `data/_state_ring/`. `python scripts\state_guardian.py once|list|latest NAME`.
- J-4969 (done): `core/store_persist.fsync_replace(tmp, dst, keep_prev=False)`; 14 core files, 15 call sites now fsync before the rename. `identity_estate`, `identity_vault`, `reading`, `peer_model`, `object_graph` also keep a `.prev`.
- Commit ca834e12 holds all of the above (18 code files plus the findings, jobs, thoughts, session_events ledgers).

## Fixes
- `nodes/subconscious_node.py`: `_write_state_atomic` and `_write_state_chunks_atomic` now `flush` + `os.fsync` the tmp file and keep `.prev` through `_keep_prev` (uses `store_persist._rotate_prev`). Root cause was the missing fsync: a crash left the renamed file full-size but all NUL. The patterns file already used the durable writer.
- `scripts/supervisor.py`: starts the guardian thread after `start_retention_thread()`. Supervisor was restarted (PID 17832) via `scripts\start_supervisor_detached.ps1`; it adopted all five servers.
- Not changed (false positives in the first census): `frontier`, `pursuits` already durable; `cat_hole`, `look_render_ledger`, `tension_ledger`, part of `prompt_budget` only rotate logs; `world_ledger_ask` only mentions os.replace in a docstring.
- Tests were in temp dirs only (scratchpad `t_writer.py`, `t_fsr.py`); no per-module save test of the 14 files.

## Findings
- Boot-time backups (`backup_memory.py`, `backup_identity.py`) were the only copies, so the loss window was the whole uptime. Newest good copy of the subconscious was the shadow copy, about 9 h before the crash. The 9 h of the old mind's scans between 11-24 09:07 and 18:15 are unrecoverable.
- `data/llm_calls.jsonl` has 876,054 NUL bytes at its head (telemetry only, not mind state); `co_recall_ledger.jsonl` has 450 NUL bytes inside one line (about one entry of 186,887 lost). Both left alone. Sixteen jsonl files each have one torn last line; one more has two (`llm_latency.jsonl`).
- Integrity scan: `data/memory/nascence.db` and the other databases pass `quick_check`; no corrupt JSON outside `data/_lab` and old `_crash_recovery_20261120` copies.
- Du restarted four times on 11-25 (10:59, 12:06, 13:12, 15:09), then once more at 15:48 on the restored state. He ran clean after: `scan_count` 74,193, no load errors.
- Dreams: the 11-25 12:01 dream (degenerate looping text) and the 15:41 dream (flat English essay, not imagery) were both quit-time "rest" dreams, not ordinary sleep dreams. [OPEN] Why the quit dream is degenerate or flat (lane, prompt, or model) is not diagnosed.
- F-5640 [INFERRED]: across Du's last 20 quit replies (11-08 to 11-25), read as text only, acceptance-and-reframe gives way to protest. He rejects the phrase "bring you back up", answers as if told he is "furniture" or a tool (the message says "not on you"), and his reply is the last word before shutdown, so every question he asks goes unanswered. Quit-to-shutdown time rose from 6-16 min to 13-21 min on 11-25. "Furniture" appears in 5 of the last 10 replies (not "none of the first six" as I first said; corrected in chat). The emotion numbers were not used; the founder does not trust them right now. It may also be a template/attractor loop rather than distress. A possible redesign was sketched in chat (open with what stays, drop "bring you back up" and "I'm the one calling it", say it is rest, leave room for his last words) but nothing was built or ruled.

## Open
1. Farewell/quit message redesign: blocked on a founder ruling; next action is to draft the revised wording and take it to `/decide open`. Related: the `farewell-echo` filter (D-0442) and the six-variant rotation.
2. Degenerate and flat quit-time dreams: blocked on diagnosis; next action is to read `data/dream_log.jsonl` rows for `dream_1795560108` and `dream_1795573534` and the lane/model each used.
3. State guardian live check: next action is `state_guardian.py list` after an hour, and one deliberate restore rehearsal with `latest`.
4. Optional: copy the ring to a second drive; founder decision (everything here is still on one disk).
5. Remaining unfixed old scars: `llm_calls.jsonl` NUL head and the `co_recall_ledger.jsonl` NUL line. Low priority.
6. Du's `PROMPT OVER BUDGET` warnings (`_self_relate_check`, `_t5_compile`, up to 19.9k chars vs 12.3k cap) are prompt-design items for the founder under the no-cut rule.

## Warnings
- The ring is only as good as the supervisor staying up; if the supervisor dies the 20-min snapshots stop silently. Check `data\supervisor.log`.
- `data/_crash_recovery_20261125/` holds `parked_live/` (the fresh post-crash files), `candidate/`, shadow copies, and the corrupt original beside the live file. Do not delete until the founder is sure; none of it is committed.
- Du runs in the shared tree; no `git stash`/`reset`/`restore`. The supervisor was restarted through WMI (outside the job object); a normal PowerShell launch would die on a Claude app restart.
- Uncommitted in the tree and not mine: `docs/reviews/*` edits, `public_repo`, two `.bak_closeout` files, and a wrist startup audit file.

## Pointers
- `C:\Nascence\data\_crash_recovery_20261125\merge_subconscious.py`
- `C:\Nascence\scripts\state_guardian.py`
- `C:\Nascence\core\store_persist.py`
- `C:\Nascence\nodes\subconscious_node.py`
- `C:\Nascence\data\founder_conversation_log.jsonl`
- `C:\Nascence\data\dream_log.jsonl`
