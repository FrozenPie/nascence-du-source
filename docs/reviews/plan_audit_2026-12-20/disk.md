# Disk, measured 2026-12-20 (nothing deleted or moved)

C: has 105 GB free of 953 GB (11.0%). D-0156 says revisit below 15%: that needs about 38 GB more free, 143 GB in all.

## Largest
| GB | Where |
|---|---|
| 194.1 | `%USERPROFILE%\.ollama\models` |
| 130.2 | `C:\Nascence\data` |
| 113.1 | `%LOCALAPPDATA%` (Temp 48.1, Docker 17.3, Claude-Data 9.2, Programs 8, wsl 6.4, pip 6.2) |
| 33 / 30 / 25.6 | `C:\Windows` / `pagefile.sys` / `hiberfil.sys` |
| 27.5 / 19.5 | `Program Files` / `Program Files (x86)` |
| 17.7 | `C:\FreshStart` |

Inside `data`: `_state_ring` 34.7 (73 snapshots, about 0.5 each), `_lab` 32.7 (1606 entries), `backups` 31.5 (165 entries), `_trash` 12.3, `memory` 8.4 (`memory\backups` 4.8), `_snapshots` 2.7.

## What could go
Likely safe, founder's call:
- `_trash` 12.3 GB: already quarantined; the 7-day purge takes it by about 12-27.
- pip cache, up to 6.2 GB: re-downloads when needed.
- `Temp\hermetic_data_*`: 181 test copies, 6.4 GB. `Temp\pytest-of-USER` 4.2 GB. Skip any made by a running test.
- `Temp\claude` 23.3 GB: session scratch and outputs. Only folders of closed sessions; not checked which are open.
- `data\memory\nascence_pre_wholeembed_20261216.db` 1.5 GB, and older copies in `memory\backups` 4.8 GB, once nobody needs the rollback.

Needs a look first:
- Ollama models. Big ones with no obvious current seat (not checked against code or lab plans): gemma4:31b 18.5, qwen2.5-coder:32b 18.5, mistral-small3.1 14.4, gemma4:e4b 8.9, phi4 8.4. yi:34b 18.1 is the dreamer's revert path. Blobs can be shared, so the sum may free less.
- `data\_lab`: the D-0156 age rule finds nothing to move today (756 cited and 849 uncited kept). Freeing this means changing the rule.
- `data\backups`: the rule finds 2.0 GB (the 12-06 boot backup and its state folder). 137 "special" backups are kept.
- `hiberfil.sys` 25.6 GB: goes if hibernation is turned off (a system setting).
- Docker 17.3 and wsl 6.4: only you know if they are used.

The likely-safe list is about 30 GB without `Temp\claude`, so it does not alone reach 15%. Adding unused models or hibernation would.

Do not remove: `data\_state_ring` (crash recovery, prunes itself), `data\_hold`, the live `nascence.db`.
