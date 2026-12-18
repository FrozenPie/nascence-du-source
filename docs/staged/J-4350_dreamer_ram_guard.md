# J-4350 dreamer RAM guard (D-0761 B/C) - staged plan, restart-gated

Status: 🟡 BUILT, default OFF (supervisor starved rule built; hub load-deferral guard applied to deploy/ramses/nascence_cpu_server.py and tested 2026-11-23; shadow launch and the week of hub logs are restart-gated, J-4937 / J-4938). Founder 2026-11-18 (chat, on J-3961): (a) supervisor treats read timeout under ~2 GB ram_avail as starved not wedged; (b) dreamer hub defers a yi:34b load while ram_avail is low.

```plan-state
stage: built
phase: code built + tested, default OFF; shadow launch restart-gated (J-4937), week read gated (J-4938)
verified: 2026-12-12
next: J-4937: with Du down apply docs/staged/J-4937_dreamer_shadow_launch.patch, commit with 'J-4350 shadow launch', then J-4938 reads the shadow lines after ~168 live hours
open_decisions: D-1520
```


## (a) Already built
J-3979 (commit 03d601ee): `HOST_STARVED_RAM_GB = 2.0`, `HOST_STARVED_MAX_SKIPS = 8`, `_host_starved()` in scripts/supervisor.py. No change needed here.

## (b) Patch: docs/staged/J-4350_dreamer_ram_guard.patch — APPLIED 2026-11-23 (touches deploy/ramses/nascence_cpu_server.py only; test: scripts/test_ram_guard_before_load.py, 17 checks pass)
Adds `_ram_guard_before_load()` called before `Llama(...)`; flags `--min-ram-load-gb`, `--ram-wait-s` (30), `--ram-guard-shadow`. Default off. Polls psutil every 2 s; defers by raising (caller fail-opens); fail-open on any error.

## Thresholds from data (data/supervisor.log, 25 host snapshots)
- All slow/starved probes: ram_avail 0.4-1.1 GB (hot_ollama x5, dreamer x1 at 0.8). Healthy snapshots 30-42 GB.
- yi:34b-v1.5 is ~20 GB resident; judges ~8 GB (gemma4:12b) / ~5 GB.
- Threshold: --min-ram-load-gb 24 for dreamer only (load size + ~4 GB headroom); gap between starved (<1.5) and healthy (>29) means exact value is not sensitive.
- Idle-unload: dreamer 60 s already; judges 300 s -> proposed 120 s (supervisor.py SERVERS tuple, third-from-last field). Separate small change.

## Rollout
1. DONE 2026-11-23 (Du and hubs were down): patch applied; scripts/test_ram_guard_before_load.py (fake psutil + fake clock, hub module not imported): 0.5 GB -> RuntimeError after --ram-wait-s; 40 GB -> loads; flag off -> never interferes; shadow -> log only; fail-open.
2. (J-4937) Step 1 launch with `--min-ram-load-gb 24 --ram-guard-shadow` on dreamer_hub (supervisor.py `_launch` args, near the `--idle-unload` line ~604): log-only.
3. (J-4938, gated on the J-4937 commit + 168 live hours) After a week read hub logs for `RAM-GUARD(shadow)` lines vs hot_ollama slow probes; if they coincide, drop `--ram-guard-shadow`.
4. Judge idle-unload 300 -> 120 last, independently.
Defeater: D-0761's (restart seen with box under 2 GB, or two weeks with no starved cluster).

## Current State — verified 2026-12-12
- **2026-12-12** (F-7037): Shadow launch not applied: :11442 runs the 26B llama-server, so the yi-hub guard flags would reach nothing. D-1520 decides retire, apply for a yi revert, or port.

- **2026-12-08**: J-4937: the guard was only in the Ramses copy; now also in scripts/nascence_cpu_server.py, which both launchers run (2e5dd3eb, default off). Launch flags are staged as docs/staged/J-4937_dreamer_shadow_launch.patch, not applied (Du live).
### What we have
- Part (a) built: `HOST_STARVED_RAM_GB = 2.0` in scripts/supervisor.py (J-3979).
- Part (b) applied 2026-11-23 to deploy/ramses/nascence_cpu_server.py (`_ram_guard_before_load`, flags `--min-ram-load-gb` default 0.0 = OFF, `--ram-wait-s`, `--ram-guard-shadow`). Test scripts/test_ram_guard_before_load.py passes. Uncommitted at time of writing; the guard is inert until a launch passes `--min-ram-load-gb`.
### What we need
- J-4937: pass `--min-ram-load-gb 24 --ram-guard-shadow` to the dreamer hub only (supervisor.py `_launch` + launch_servers.ps1), effective at the next Ramses hub launch.
- J-4938: after ~168 live hours, read `RAM-GUARD(shadow)` hub log lines against hot_ollama slow probes; this is the D-0761 defeater check, and cannot happen before that launch.
### What we're doing next
- Nothing until the next planned hub launch; the judge idle-unload change (300 -> 120 s) is separate and last.
