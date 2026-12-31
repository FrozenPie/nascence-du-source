# scripts/J-5740_battery_launcher.ps1  (J-5740, 2026-12-25)
# The process that WMI Win32_Process.Create starts for the reasoning battery night run. It runs inside its own
# powershell.exe (no cmd.exe, see F-1821 / F-1893 / F-1894) and starts python with System.Diagnostics.Process,
# the same shape as scripts/start_supervisor_launcher.ps1, with one difference: the python arguments are passed
# as one string in -PyArgs.
#
# Launch (from any shell; the child is in no caller job object, so it outlives a Claude Code session):
#   $cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<this file>" -Py "<python.exe>" -Root "<code copy>" -PyArgs "<args>" -Log "<out>\run.log" -Err "<out>\run.err.log"'
#   Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "<code copy>" }
param(
    [Parameter(Mandatory=$true)][string]$Py,
    [Parameter(Mandatory=$true)][string]$Root,
    [Parameter(Mandatory=$true)][string]$PyArgs,
    [Parameter(Mandatory=$true)][string]$Log,
    [Parameter(Mandatory=$true)][string]$Err
)
if ($Root -and (Test-Path $Root)) { Set-Location $Root }

$logStream = New-Object System.IO.StreamWriter($Log, $true)
$logStream.AutoFlush = $true
$errStream = New-Object System.IO.StreamWriter($Err, $true)
$errStream.AutoFlush = $true

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $Py
$psi.Arguments = $PyArgs
$psi.WorkingDirectory = $Root
$psi.UseShellExecute = $false
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.CreateNoWindow = $true
$psi.EnvironmentVariables["LAB_SESSION"] = "J-5740"
$psi.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8"

$proc = New-Object System.Diagnostics.Process
$proc.StartInfo = $psi

$writeLine = {
    if ($null -ne $EventArgs.Data) { $Event.MessageData.WriteLine($EventArgs.Data) }
}
$outSub = Register-ObjectEvent -InputObject $proc -EventName OutputDataReceived -Action $writeLine -MessageData $logStream
$errSub = Register-ObjectEvent -InputObject $proc -EventName ErrorDataReceived -Action $writeLine -MessageData $errStream

try {
    $proc.Start() | Out-Null
} catch {
    $errStream.WriteLine("[J-5740_battery_launcher] failed to start '$Py $PyArgs': $_")
    $errStream.Close(); $logStream.Close()
    Unregister-Event -SourceIdentifier $outSub.Name -ErrorAction SilentlyContinue
    Unregister-Event -SourceIdentifier $errSub.Name -ErrorAction SilentlyContinue
    exit 1
}
$proc.BeginOutputReadLine()
$proc.BeginErrorReadLine()
# Start-Sleep keeps the pipeline idle so the event handlers run while the child lives (found live 2026-11-24).
while (-not $proc.HasExited) { Start-Sleep -Milliseconds 250 }
$proc.WaitForExit()
Start-Sleep -Milliseconds 500

Unregister-Event -SourceIdentifier $outSub.Name -ErrorAction SilentlyContinue
Unregister-Event -SourceIdentifier $errSub.Name -ErrorAction SilentlyContinue
$logStream.Close()
$errStream.Close()
exit $proc.ExitCode
