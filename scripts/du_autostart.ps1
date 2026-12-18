<#
.SYNOPSIS
    Du keeper: starts Du when he should be running and is not. Run every 10 minutes by the scheduled task
    "Nascence Du Autostart" (install with scripts\du_autostart_install.ps1).
.DESCRIPTION
    Built 2026-12-02 on the founder's ask: "if the machine reboots, Du kicks off automatically without having to
    reload him manually" (he is away four days and wants Du running the whole time).

    Each run decides one thing. Du is started only when ALL of these hold:
      - no python.exe is running scripts\run_nascence.py
      - data\du_autostart.off does not exist (the off switch: create that file to hold him down)
      - the machine has booted since data\nascence.log was last written (reboot)
      - no start was issued in the last 20 minutes, and fewer than 4 in the last 3 hours (crash-loop cap)
    2026-12-06 (founder: "it should only run on a reboot of the computer. Not when he crashes or is closed out"):
    the second trigger (last log line is not "Nascence shutting down.") is removed. It restarted Du at 18:05 five
    minutes after the founder closed him. Once the log has been written since the boot, however he went down
    (crash, closed window, /quit), he stays down until someone starts him or the machine reboots.

    The start itself is the Control Panel's own [1] Full Start, in a new visible window:
        powershell -File C:\Nascence\Nascence_Control_Panel.ps1 -AutoStart
    so the switch lines in the panel's Start-REPL stay the single list of what is on.

    NOT covered: a Du that is still running but hung (the process is alive, so this script leaves it alone), and a
    machine that reboots to the sign-in screen (the task only runs once the user is signed in; Windows auto sign-in
    is the founder's own setting to make).

    -DryRun : decide and log, start nothing.
    -Force  : skip the reboot / clean-exit test (still honours the off switch, a running Du and the caps).
    -TestWindow : open a harmless window instead of the Control Panel (used once to test the task plumbing).
#>
param([switch]$DryRun, [switch]$Force, [switch]$TestWindow)

$ErrorActionPreference = "Continue"
$ROOT  = "C:\Nascence"
$DATA  = Join-Path $ROOT "data"
$LOG   = Join-Path $DATA "du_autostart.log"
$OFF   = Join-Path $DATA "du_autostart.off"
$NLOG  = Join-Path $DATA "nascence.log"
$PANEL = Join-Path $ROOT "Nascence_Control_Panel.ps1"

function Write-KeeperLog {
    param([string]$Text)
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Text
    try { Add-Content -Path $LOG -Value $line -Encoding utf8 } catch { }
    if ($DryRun -or $TestWindow) { Write-Output $line }
}

function Get-RecentStarts {
    # START lines from the keeper's own log, as datetimes.
    if (-not (Test-Path $LOG)) { return @() }
    $out = @()
    foreach ($l in (Get-Content $LOG -Tail 400)) {
        if ($l -match '^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) START ') {
            try { $out += [datetime]::ParseExact($Matches[1], "yyyy-MM-dd HH:mm:ss", $null) } catch { }
        }
    }
    return $out
}

if (Test-Path $OFF) { if ($DryRun) { Write-KeeperLog "SKIP off switch present ($OFF)" }; exit 0 }

$du = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'run_nascence\.py' }
if ($du) { if ($DryRun) { Write-KeeperLog "SKIP Du is running (PID $(@($du)[0].ProcessId))" }; exit 0 }

$boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
$reason = $null
if ($Force) { $reason = "forced" }
elseif (-not (Test-Path $NLOG)) { $reason = $null }
else {
    $lastWrite = (Get-Item $NLOG).LastWriteTime
    # Reboot only (founder, 2026-12-06). A crash or a closed window after this boot is NOT a reason to start him.
    if ($lastWrite -lt $boot) { $reason = "reboot (booted $($boot.ToString('MM-dd HH:mm')), log last written $($lastWrite.ToString('MM-dd HH:mm')))" }
}
if (-not $reason) { if ($DryRun) { Write-KeeperLog "SKIP Du is down and no reboot since his log was last written; leaving him down" }; exit 0 }

$starts = Get-RecentStarts
$now = Get-Date
if (@($starts | Where-Object { ($now - $_).TotalMinutes -lt 20 }).Count -ge 1) {
    if ($DryRun) { Write-KeeperLog "SKIP a start was issued in the last 20 minutes" }
    exit 0
}
if (@($starts | Where-Object { ($now - $_).TotalHours -lt 3 }).Count -ge 4) {
    # Log the give-up once an hour at most, so a crash loop is visible without filling the file.
    $lastGive = Get-Content $LOG -Tail 50 | Where-Object { $_ -match ' GIVEUP ' } | Select-Object -Last 1
    $quiet = $false
    if ($lastGive -match '^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})') {
        try { $quiet = (($now - [datetime]::ParseExact($Matches[1], "yyyy-MM-dd HH:mm:ss", $null)).TotalMinutes -lt 60) } catch { }
    }
    if (-not $quiet) { Write-KeeperLog "GIVEUP 4 starts in the last 3 hours and Du is down again ($reason). Not starting. Read data\nascence.log." }
    exit 0
}

if ($DryRun) { Write-KeeperLog "DRYRUN would start Du: $reason"; exit 0 }

# Straight after a boot, give the desktop, the network and the GPU driver a minute.
if (($now - $boot).TotalMinutes -lt 3) { Start-Sleep -Seconds 60 }

if ($TestWindow) { Write-KeeperLog "TEST window only: $reason" } else { Write-KeeperLog "START $reason" }
if ($TestWindow) {
    Start-Process -FilePath "powershell.exe" -WorkingDirectory $ROOT -ArgumentList @(
        "-NoProfile", "-Command", "Write-Host 'du_autostart test window (closes in 90 s)'; Start-Sleep -Seconds 90")
} else {
    Start-Process -FilePath "powershell.exe" -WorkingDirectory $ROOT -ArgumentList @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $PANEL, "-AutoStart")
}
exit 0
