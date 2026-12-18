<#
.SYNOPSIS
    Installs, removes or shows the scheduled task "Nascence Du Autostart" (the Du keeper, scripts\du_autostart.ps1).
.DESCRIPTION
    2026-12-02. The task runs as the signed-in user, every 10 minutes, with no window. It needs no administrator rights.
    It only runs while that user is signed in (a locked screen is fine), so a reboot brings Du back once Windows has
    signed in. Unattended sign-in after a reboot is a Windows setting the founder makes himself (netplwiz or Autologon).

      powershell -ExecutionPolicy Bypass -File scripts\du_autostart_install.ps1            # install or refresh
      powershell -ExecutionPolicy Bypass -File scripts\du_autostart_install.ps1 -Status    # show task + last log lines
      powershell -ExecutionPolicy Bypass -File scripts\du_autostart_install.ps1 -Remove    # remove the task
    To hold Du down without removing the task: create the empty file data\du_autostart.off (delete it to re-arm).
#>
param([switch]$Remove, [switch]$Status)

$NAME = "Nascence Du Autostart"
$VBS  = "C:\Nascence\scripts\du_autostart_hidden.vbs"
$LOG  = "C:\Nascence\data\du_autostart.log"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $NAME -Confirm:$false -ErrorAction SilentlyContinue
    if (Get-ScheduledTask -TaskName $NAME -ErrorAction SilentlyContinue) { Write-Output "FAILED: task still present" } else { Write-Output "Removed: $NAME" }
    exit 0
}

if ($Status) {
    $t = Get-ScheduledTask -TaskName $NAME -ErrorAction SilentlyContinue
    if (-not $t) { Write-Output "Task not installed."; exit 0 }
    $i = $t | Get-ScheduledTaskInfo
    Write-Output ("Task: {0}  state={1}  last run={2}  result=0x{3:X}  next run={4}" -f $NAME, $t.State, $i.LastRunTime, $i.LastTaskResult, $i.NextRunTime)
    Write-Output ("Off switch present: {0}" -f (Test-Path "C:\Nascence\data\du_autostart.off"))
    if (Test-Path $LOG) { Write-Output "Last keeper log lines:"; Get-Content $LOG -Tail 8 }
    exit 0
}

$action   = New-ScheduledTaskAction -Execute "wscript.exe" -Argument ('"{0}"' -f $VBS) -WorkingDirectory "C:\Nascence"
$trigger  = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 10)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
                -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $NAME -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force `
    -Description "Starts Du (Nascence) after a reboot or an unclean exit. Script: C:\Nascence\scripts\du_autostart.ps1. Off switch: C:\Nascence\data\du_autostart.off" | Out-Null
$t = Get-ScheduledTask -TaskName $NAME -ErrorAction SilentlyContinue
if ($t) { Write-Output "Installed: $NAME (state $($t.State)), every 10 minutes while signed in." } else { Write-Output "FAILED to install $NAME" }
