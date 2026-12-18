---
name: project-nascence-j4350-dreamer-ram-guard
description: Dreamer RAM guard plan (docs/staged/J-4350_dreamer_ram_guard.md): supervisor starved rule built, hub load-deferral patch written but not applied, restart-gated
metadata:
  type: project
---

Plan `docs/staged/J-4350_dreamer_ram_guard.md` (D-0761 B/C, founder 2026-11-18). Part (a) `HOST_STARVED_RAM_GB = 2.0` is built in scripts/supervisor.py (J-3979). Part (b) is `docs/staged/J-4350_dreamer_ram_guard.patch` against deploy/ramses/nascence_cpu_server.py; checked 2026-11-20 it is NOT applied.

**Why:** yi:34b needs about 20 GB resident; starved probes all showed ram_avail 0.4-1.1 GB.

**How to apply:** apply in a worktree, add a fake-psutil test, launch the dreamer hub with `--min-ram-load-gb 24 --ram-guard-shadow` at the next restart; read hub logs after a week.
