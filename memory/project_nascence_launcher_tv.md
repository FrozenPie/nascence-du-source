---
name: project-nascence-launcher-tv
description: "TV-window launcher, switches file config/du_switches.env, headless Du; committed b72cc51b, TV never started a real Du as of 12-31"
metadata:
  type: project
---

`C:\Nascence\docs\staged\launcher_tv.md`. `Du_TV.cmd`, `scripts/du_tv/`, `core/switches_file.py`, `run_nascence.py --headless`. The old Control Panel stays and sets no switches; the reboot keeper still starts the old panel until the TV has run Du for real.

**How to apply:** switches go in `config/du_switches.env`, never in the panel. Check `data/switches_loaded.json` for what a boot actually read.
