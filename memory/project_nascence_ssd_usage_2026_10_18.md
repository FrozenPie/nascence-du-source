---
name: nascence-ssd-usage-2026-10-18
description: "Why Du looks like an SSD hog (cached re-reads of 17 MB state JSON, ~65 MB/s) vs the real write load (~50 GB/day of whole-file state rewrites), plus the C:/D: storage map and the junction option for cold archives"
metadata:
  node_type: memory
  type: project
  originSessionId: 6122b1b3-1d83-4c03-9561-a5c3037791f2
  modified: 2026-10-18T07:02:56.165Z
---

**2026-10-18 SSD investigation (T-0098; F-3116..F-3119; report `docs/reviews/ssd_usage_2026-10-18.md`).**

- The physical NVMe is near idle (5% busy, 2 MB/s write) while Du's main python shows ~65 MB/s of reads.
  Those are page-cache hits: `subconscious_state.json` (17.5 MB, 15.7 MB of it `integration_patterns`)
  is `json.loads`-ed by sleep_pressure, pulse_shadow (x2) and idle_allocator every monologue think;
  frontier/spring_ledger/opponent_process/transport_lines/provisions are re-read per call too. Only
  watershed.py and pursuits.py cache. Task Manager counts cached reads, hence "high disk usage".
- Real writes ≈ 0.6 MB/s ≈ 50 GB/day: subconscious_state rewritten whole every ~33 s, spring_ledger
  (11 MB) + opponent_process (8.4 MB) rewritten on every co-recall. nascence.log is ~2 MB/day.
- Storage: C: 215 GB free (.ollama 194, FreshStart 108, Nascence data 91 of which 87 is cold archive:
  _lab 55 / backups 19 / _trash 9 / _snapshots 4; live stores ~5). D: 60 GB free, games only. All
  data paths hardcode `C:\Nascence\data` (profile.py `_CANONICAL_DATA`, `relative_to` not `resolve`),
  so a junction of the cold dirs to D: is transparent; live stores cannot move by config.
- Jobs: reader cache (F-3117), write coalescing + split integration_patterns (F-3118), founder call on
  C:/D: split (F-3119, needs_input), Temp\jr1018 orphan worktree cleanup (F-3119).

**Why:** the founder asked twice-seen "high SSD usage"; the sustained number is a page-cache artefact, but the
intermittent 100% is real (F-3123) and comes from Du re-parsing whole ledgers per thought-step; a
reader cache (J-2417) fixes both, the drives themselves are fine.

**How to apply:** measure per-process I/O with `Win32_PerfRawData_PerfProc_Process` deltas (not
`Get-Process`), and compare against `PhysicalDisk` counters before calling anything "disk-bound".
`py-spy` is installed in the user site (`...\Roaming\Python\Python314\Scripts\py-spy.exe`) for
attributing Du's hot paths; `--nonblocking` works on the live process. See
[[feedback-my-failure-modes]] (verify before asserting) and [[nascence-du-hardware]].

**Addendum (F-3123, caught live 20:12):** the 100% is real but lasts seconds: a monologue thought-step
completing triples the re-parse load to ~190 MB/s (inner_monologue_node whole-file reads of five
20-40 MB ledgers) while the state rewrites flush; the DRAM-less TEAM TM8FFD001T pins `% Disk Time` at
only ~50 MB/s. HUD open doubles it (160 GB/h). Du read 356 GB in its first hour. J-2417 must also cover
the monologue per-step readers and hud/server.py `load_health`/`_llm_rates`.
