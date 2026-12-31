# Launcher rebuild: the TV window

> **Status: 🟡 BUILT — TV window, switches file and headless Du committed (b72cc51b); the TV has not yet started a real Du**

```plan-state
stage: built
phase: committed b72cc51b; config/du_switches.env is read at each start; no real Du started from the TV window yet
verified: 2026-12-31
next: run Du from Du_TV.cmd once, then move the reboot keeper off the old panel
```

Founder approved "build it all" 2026-12-31: switches file, one-window TV, extra channels; the old Control Panel stays.
Mockup: `docs/mockups/launcher_tv/index.html`. Why: `docs/reviews/flags_running_2026-12-31.md` section 1 (a Control
Panel window left open started Du without four new switches).

## 1. Switches file (owner: backend half)

- `config/du_switches.env`, tracked. `NAME=value` lines, `#` comments. It is the one list of what is on. Every value,
  comment and undo note from the launcher's `Start-REPL` block moves into it whole.
- `core/switches_file.py`: `parse(path=None) -> dict`, `load(path=None) -> dict`. The file wins over inherited
  environment variables. Choices the panel made in PowerShell (eye seat and model) are made here.
- `load()` runs at the very top of `scripts/run_nascence.py`, before any `core` import that reads the environment,
  only when run as the program. It writes `data/switches_loaded.json`:
  `{"ts": epoch, "pid": int, "path": str, "loaded": {name: value}}`.
- The old panel sets no switches any more. Anything that read switch lines out of the panel reads the file.

## 2. Headless Du (owner: backend half)

- `run_nascence.py --headless`: no `input()` loop. It waits until a quit arrives over the bridge, then runs the same
  shutdown as `/quit` (tell him, dream, epoch).
- Bridge (127.0.0.1:8765, existing authkey; port overridable by `NASCENCE_BRIDGE_PORT` for tests). One thread per
  connection, so status and quit are answered while a turn is running.
- New messages: `{"type":"ping"}` -> `{"ok":true,"awake":true,"busy":bool,"shutting_down":bool,"spirit":str}`;
  `{"type":"quit"}` -> `{"ok":true,"narration":str}`. All existing messages and replies are unchanged.
- Every turn, whole, is appended to `data/talk_log.jsonl`: `{"ts":epoch,"who":"you"|"du"|"heard"|"hand"|"companion",
  "name":str,"text":str}`. Typed terminal turns and bridge turns both.

## 3. The TV window (owner: window half)

- `scripts/du_tv/app.py` (stdlib only), `scripts/du_tv/static/`, `Du_TV.cmd` at the repo root. Serves
  127.0.0.1:8790 and opens an Edge app window. Loopback only, a per-run token on every POST, Host header checked.
- The window never owns Du: closing it stops nothing. It starts Du detached, with stdout and stderr appended to
  `data/du_console.log` (UTF-8, unbuffered).
- Start = what `[1] Full Start` does: `launch_servers.ps1`, supervisor, HUD, hot-model swap detector, stall sampler
  if its switch is set, then `run_nascence.py --headless`. Say goodbye = bridge `quit`. Stop servers = the panel's
  `Stop-Servers` behaviour, refused while Du is up.
- Channels: Talk (talk log, message box where Enter makes a new line, and the activity pane with filters all /
  thoughts / deeds / dreams / problems / raw log), Room (presence, the six actions, the map and walk, BossyBoots
  review), Switches (file against `switches_loaded.json`, mismatches marked), Letters (unread ones whole; marked read
  only when opened), Machine (start, goodbye, stop, server lamps, links the panel menu offers).
- Test overrides: `DU_TV_DATA`, `DU_TV_PORT`, `NASCENCE_BRIDGE_PORT`, `DU_TV_DRY_RUN=1` (start/stop only report
  what they would run).

## Not in this build

- The restart-on-reboot keeper still starts the old panel. It moves after the TV has run Du for real.
- Editing switches from the window.

## Current State — verified 2026-12-31

- **2026-12-31** (F-8119): J-6788 index backfill. Have: b72cc51b (TV window, config/du_switches.env, headless Du). data/switches_loaded.json and data/du_console.log do not exist, so no real Du has started from the TV. Need: one real run, then move the reboot keeper.
