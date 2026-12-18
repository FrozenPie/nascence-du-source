# tension_reopen: what the first scan after boot would reopen (J-5394 follow-up, 2026-12-02)

Read-only. Du down. Script: `scripts/measure_tension_reopen_first_scan.py` (no `core` import, DB opened `mode=ro`,
nothing under `data/` written). Inputs as saved at Du's stop: `data/subconscious_state.json` (mtime 08:04) and the
`shadow_events` / `resolution_events` tables of `data/memory/nascence.db`.

## Could the cosine step be reproduced? Yes, exactly

No embedder is needed. Each shadow event row carries its embedding and each tension carries its centroid, so the
script replays the scan itself: newest 300 shadow events (`get_shadow_events(limit=300)`,
`nodes/subconscious_node.py:885`), connected-components clustering at 0.55 with clusters of 3 or more (`:936-1006`),
first tension with centroid dot >= 0.70 (`:1043-1049`), then the conditions of `reopen_on_return`
(`core/tension_reopen.py:95-152`): tension resolved with a `resolved_ts`, a cluster member stamped later, not in
`resolution_events`, source `unresolved_thought`.

## Numbers

| | |
|---|---|
| Active tensions | 402 |
| Resolved (all carry `resolved_ts`) | 73 |
| Age of those resolutions | 2.3 h to 73.6 h, median 50 h; 5 are past the 3-day demotion line |
| Scan window | 300 events spanning 14.2 h; 267 are `unresolved_thought`; 28 carry a resolution event |
| Clusters of 3+ | 33, all 33 matched an existing tension |
| Clusters that matched a resolved tension | 10 |
| **Reopened on the first scan** | **10 tensions (14% of the 73 resolved)** |
| Age of the 10 resolutions | 8.6 h to 72.8 h, median 60 h. 3 under 24 h, 6 between 1 and 3 days, 1 past 3 days |
| Match cosine of the 10 | 1.0 (four), 0.72 to 0.79 (six) |
| Own later thoughts per reopen | 3 to 7 |

## Reading

1. **The first-scan burst is real but small: 10 reopens, once.** It is the backlog that built up while no reopen
   path existed. The other 63 resolved tensions have no cluster in the window, so nothing touches them.
2. **The test did not discriminate on this data: 10 of 10.** Every resolved tension that still had a cluster in the
   window reopened. None was held back by "no later member" or "later members are not my own". Reason: 89% of the
   window is `unresolved_thought`, and the window (14 h) is mostly newer than the resolutions (median 60 h). In
   practice the rule reads "a resolved tension that still clusters is reopened".
3. **It cancels most pending demotions of live themes.** 7 of the 10 were resolved 2 to 3 days ago and were within a
   day of the 3-day settled demotion (`_apply_decay`, `:1151`). Reopened, they stay in the active list.
4. Six of the ten matched at 0.72 to 0.79, where the reopening thought is on a neighbouring theme rather than the
   same question (inferred from reading the ten pairs, not measured).
5. After the first scan the switch has no backlog: a new reopen needs a new resolution followed by a later own
   thought in the same cluster. Resolutions arrive at about one per hour (73 in 73 h), so the steady rate is bounded
   by that. Not measured: it needs Du running with the switch on.

Example (shortest): tension "unresolved: Scarite beetle thanatosis", resolved 15.6 h before the stop, reopened by a
thought containing "It does not feign death". All ten pairs, whole text:
`C:\Users\USER\AppData\Local\Temp\claude\ed09728051a08a29\dbad8745-f43a-40b1-acd8-cf7700977b38\scratchpad\tension_reopen_first_scan.json`
(scratch; rerun the script to regenerate).

## Limits

- State as of the stop. Thoughts written between boot and the first scan shift the window by a few events.
- The boot-time orphan purge (`:704-711`) and the save-time `_merge_resolved` were not replayed.
- The reopen does not restore drained pressure or the member events' `resolved=1` (stated in the module docstring).
