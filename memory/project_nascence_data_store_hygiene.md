---
name: project-nascence-data-store-hygiene
description: "🟢 LIVE — Data Store Hygiene (2026-09-05, docs/plans/data_store_hygiene.md): climate re-parsed the 60 MB subconscious_state.json every 5 s (~1 s, ~20% of wall-clock) and frontier.json every 5 s for a count; Part A (D-0154 GO, light sidecars) flipped LIVE 2026-09-09 (commit 63c24f2, 19:01 restart, J-0621/F-1212), post-flip read F-1238 2026-09-11 confirms the heavy parse is gone from the climate tick (~1.27s/tick residual overrun unattributed); Part B (D-0155→D-0156 RULED) archive retention + scripts/retention.py built (quarantine, boot scripts no longer hard-delete), first apply DONE 09-05 (7 items / 1.54 GB in data/_trash/20260905, boot rotation ON), first purge J-0623 ~09-12."
metadata: 
  node_type: memory
  type: project
  originSessionId: 380986ba-f52f-4431-a26f-f3cd0435d18e
  modified: 2026-09-11T21:24:51.635Z
---

**The problem (F-0853/F-0854/F-0857):** `ClimateEngine._compute_field` json.loads the whole
`data/subconscious_state.json` (60.4 MB, 78% centroid + 16% last_synthesis_emb bytes) on every 5 s tick,
~1 s each, synchronously in the asyncio loop; `frontier.open_count()` does the same to `frontier.json`
(4.2 MB, 94% faded records) for a count of 343. Not hot despite size: `moments.jsonl` 202 MB,
`idle_shadow.jsonl` 97 MB, `geometry_tuples.jsonl` 51 MB (F-0856). Archives: `_lab` 26.5 GB, `backups`
8.9 GB, `_snapshots` 6.6 GB (F-0858).

**Part A (D-0154, GO, shadow-first, built 09-05 — flipped LIVE 09-09):** `core/light_sidecar.py` helpers; the
subconscious node and frontier also write `*.light.json` companions (no vectors: 2.1 MB / 16 ms and 157 KB) and
write the heavy files compact. `SUBC_LIGHT_READ` / `FRONTIER_LIGHT_READ` flipped `True` 2026-09-09 (commit
63c24f2) after J-0621's 4-day shadow read (F-1212: 8158 rows, every disagreement explained); live from that
day's 19:01 restart (F-1215). Post-flip read F-1238 (2026-09-11, 36.9 h uptime): heavy parse gone from the
climate tick, light path ~61 ms/tick, ~1.27 s/tick of residual overrun unattributed; light→heavy fallback rate
is unobservable (instrumentation job spawned). The shadow instrument's 20 foreign-polluted rows are annotated
and its writer now gated (F-1253/F-1254, J-0875). Climate's only consumer of the file
(`tension_ledger.contradiction_pressure_for`) reads labels and member_event_ids, never a vector.

**Part B (D-0155 → D-0156, ruled 09-05):** boot backups newest 5 + last-of-day 14 d + first-of-month; specials 60 d;
snapshots 14 daily / Sundays 12 w / monthly; labs 14 d uncited / 60 d cited; `scripts/retention.py` dry-run by default,
`--apply --cutoff` quarantines to `data/_trash/<date>/`, `--purge-trash` after 7 d. `backup_memory.rotate()` and
`backup_identity` now call `retention.boot_rotate` (no-op until `RETENTION_BOOT_ROTATE=True`) — the boot path never
hard-deletes again. Live dry run 09-05: 7 candidates / 1.54 GB. First apply done 09-05 (F-0862): 7 items / 1.54 GB quarantined, `RETENTION_BOOT_ROTATE=True`. First purge J-0623 ~09-12, founder present.

**How to apply:** never add a hot-loop full parse of a rewritten store; if a reader needs a slice, give the
owner a light companion. Related: [[project-nascence-dosed-coupling]] (Phase 1 collector reads these files on a
thread), [[feedback-erosion-of-foundations]] (heavy file untouched in content).
