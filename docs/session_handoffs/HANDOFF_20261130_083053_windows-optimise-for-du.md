# Windows optimisation for Du (safe tier applied)

## Session timing
- **Session started:** 2026-11-30 08:23:04 UTC
- **Last message before wrap:** 2026-11-30 08:30:52 UTC
- **Wrapped:** 2026-11-30 08:30:53 UTC

## Continue with
Goal: finish trimming Windows for Du without touching fan control or Claude. First action: ask the founder whether to remove Phone Link (the classifier blocked the uninstall once, so it needs an explicit yes) and switch off the NVIDIA Overlay in the NVIDIA App (Settings, Overlay). Do not redo the service and task changes below, and do not add Defender exclusions: the founder runs with Defender real-time protection off by choice.

## Summary
Surveyed running processes, services, startup items and power settings (read-only), then applied the agreed safe tier. Raised as thought T-0205. No code or repo files were changed by this work; the changes are Windows settings only.

## Decisions
- Founder approved the safe tier, then extended it to the ASUS extras, update tasks and Phone Link, with one exception: keep whatever the fans need.
- Founder states Defender is off, all options (real-time protection too), accepted risk. Exclusions skipped as pointless; WinDefend left alone.

## Fixes
Applied (no reboot):
- Startup entries turned off via StartupApproved (reversible in Task Manager, Startup tab): Steam, qBittorrent, Docker Desktop. OneDrive left on.
- Power plan set to AMD Ryzen High Performance (9935e61f-1661-40c5-ae2f-8495027d5d5d). Previous: AMD Ryzen Balanced 9897998c-92de-4669-853f-b7cd3ecb2790.
- Services stopped and Disabled: Spooler, DiagTrack, lfsvc, MapsBroker, logi_lamparray_service, WSearch, SysMain, Aura Wallpaper Service, LightingService, ROG Live Service, NahimicService, GameSDK Service. Original start types logged in `C:\Nascence\scratch\service_changes_2026-11-30.txt` (scratch is git-ignored). Undo: `Set-Service NAME -StartupType Automatic` in an admin shell.
- Scheduled tasks disabled: Google PlatformExperienceHelper daily and metrics, SoftLanding tasks, ActionCenterRefresh, NVIDIA App SelfUpdate. [INFERRED] these took effect: the script ran elevated but I did not read the task states back afterwards.
- RtkAudUService HKLM startup entry switch-off was attempted in the same script. [OPEN] not verified.

## Open
1. Phone Link (Microsoft.YourPhone) removal: blocked by the permission classifier. Next: get an explicit yes from the founder, then remove the package and stop PhoneExperienceHost / CrossDeviceService.
2. NVIDIA Overlay: manual toggle in the NVIDIA App, no clean script.
3. Verify task states and the Realtek startup entry with `Get-ScheduledTask` and the HKLM StartupApproved key.

## Warnings
- Kept on purpose for fan control: AsusFanControlService, ArmouryCrateService, asComSvc, AsusCertService, ArmourySocketServer task.
- Not touched: Ollama / llama-server (9.3 GB, whether it is Du's hot lane is unconfirmed), PostgreSQL 18 and pgagent, `BossyBoots` (unknown), OneDrive.
- Windows Search is off, so Start menu and Explorer search will be slower.
- Windows or Tamper Protection may switch Defender real-time protection back on after an update or reboot.

## Pointers
- `C:\Nascence\scratch\service_changes_2026-11-30.txt`
- `C:\Nascence\docs\thoughts.jsonl` (T-0205)
