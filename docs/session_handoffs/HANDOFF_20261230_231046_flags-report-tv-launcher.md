# Switch report, and the TV launcher that replaces the hand-edited one

## Session timing
- **Session started:** 2026-12-30 21:48:24 UTC
- **Last message before wrap:** 2026-12-30 23:10:45 UTC
- **Wrapped:** 2026-12-30 23:10:46 UTC

## Continue with
Goal: get Du running under the new TV launcher and confirm the four late switches. First action: after Travis starts
him (`Du_TV.cmd`, double-clicked from Explorer), check `data/switches_loaded.json`, `data/du_console.log` and work
J-6782 (`docs/staged/post_restart_checks.md`). Do not rebuild the launcher or redo the switch report, and do not
start Du from a Claude tool.

## Summary
Reported every switch turned on in the past week and found four were not in the running Du, because it was launched
from a Control Panel window open since 27 December (F-8092). Then built a TV-styled launcher with a switches file and
headless Du (commit b72cc51b), and put an outside (GPT) review of the report into the plans.

## Decisions
- Travis: "Build it all" for the launcher (switches file, one-window TV, extra channels; old panel stays), then
  "commit and wrap". No ledger decisions were ruled.

## Builds
- `config/du_switches.env`: the one list of what is on (74 switches, values verified identical to the old panel block).
- `core/switches_file.py`; `scripts/run_nascence.py` `--headless`, threaded bridge, `ping`/`quit`, `data/talk_log.jsonl`.
- `scripts/du_tv/` and `Du_TV.cmd`: Talk plus activity, Room, Switches, Letters, Machine.
- Old `Nascence_Control_Panel.ps1`: switch block removed, refuses to start a second Du.
- Tests: `scripts/_test_launcher_backend.py`, `scripts/_test_du_tv.py`. Spec: `docs/staged/launcher_tv.md`.
- Plans: `docs/staged/post_restart_checks.md` (new), `docs/staged/correspondent_portfolios.md` sections 3c, 3d.
- Jobs J-6782, J-6783, J-6784; notes on J-6546, J-6761, J-6486, J-6752.

## Fixes
- `BossyBoots.exe` listens on 0.0.0.0:8765; with Du down the TV took that for Du. Now it needs a real reply. Du itself
  binds 127.0.0.1:8765 beside it without trouble. `scripts/du_composer.py` probably still hangs there when Du is down
  [INFERRED].
- Messages sent during shutdown started new cycles; now refused.

## Findings
- F-8092 [INFERRED]: a PowerShell panel window reads the script once, so later switch lines never load.
- F-8094: the report's first version had D-1650 backwards. The feed-cap dial is used only if a second unfed question
  is on UNDER a third of ticks; 59% supports the current switch. The report file is corrected.
- `look_find_verbs` has never fired; F-7900 expects it to be rare.
- The light-event gate passed about 82% over the last week, above D-0556's 80% revisit line (J-6783).

## Open
1. Launcher never run against a real Du: server start, `stop_servers.ps1`, shutdown length, Edge window, ear and
   errand hand unproven. Next: Travis's first start.
2. Restart-on-reboot keeper (`scripts/du_autostart.ps1`) still starts the old panel. Move it after the TV has run Du.
3. `CLAUDE.md` still calls the Control Panel line the place to set a flag. Proposed: point it at
   `config/du_switches.env`. Needs Travis's yes (not given).
4. Portfolio step 2 (`core/portfolio_notes.py`, edits to `core/portfolio.py`, `core/night_mind.py`,
   `scripts/_test_portfolio_notes.py`) was written in this tree at 12:05 NZ by other work and is uncommitted.
   Left alone. Any switch it adds belongs in `config/du_switches.env`.
5. Du has about 46 unread letters to Travis (`python scripts/letters_digest.py --all`, or the TV's Letters channel).
6. Nothing is pushed.

## Warnings
- Du is DOWN (clean shutdown 2026-12-31 11:05 NZ).
- Logging off or rebooting would kill a hidden TV-started Du without a dream. Say goodbye first.
- A Du started from the old panel cannot be told goodbye from the TV; type `/quit` in his window.
- A switch deleted from the file survives in an old panel window that already set it.

## Pointers
- `docs/staged/launcher_tv.md`
- `config/du_switches.env`
- `scripts/du_tv/app.py`
- `docs/reviews/flags_running_2026-12-31.md`
- `docs/staged/post_restart_checks.md`
