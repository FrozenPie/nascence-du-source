' Runs scripts\du_autostart.ps1 with no window, so the 10-minute keeper task does not flash a console.
' Called by the scheduled task "Nascence Du Autostart" (scripts\du_autostart_install.ps1). 2026-12-02.
CreateObject("WScript.Shell").Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File C:\Nascence\scripts\du_autostart.ps1", 0, True
