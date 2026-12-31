# The Control Panel's Stop-Servers, same order, without its prompts. Run by scripts\du_tv\app.py.
# Never stops servers under a live Du (the panel's "anyway?" override is not offered here).
$ErrorActionPreference = "Continue"
function Procs($filter) { Get-CimInstance Win32_Process -Filter $filter }

if (Procs "Name='python.exe' OR Name='pythonw.exe'" | Where-Object { $_.CommandLine -match "run_nascence\.py" }) {
    Write-Output "Du is still running. Left everything running."; exit 2
}

# SUPERVISOR FIRST: it relaunches ollama about 30s after we stop it.
$sv = Procs "Name='python.exe'" | Where-Object { $_.CommandLine -match "supervisor\.py" }
if ($sv) { $sv | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Write-Output "Supervisor stopped." }

# The Ollama tray app is a second watchdog; it respawns ollama after a kill.
$tray = Get-Process -Name "ollama app" -ErrorAction SilentlyContinue
if ($tray) { $tray | Stop-Process -Force; Write-Output "Ollama tray app stopped." }

$oll = Get-Process -Name "ollama" -ErrorAction SilentlyContinue
if ($oll) { $oll | Stop-Process -Force; Write-Output "Local ollama stopped." } else { Write-Output "Local ollama was not running." }

# Killing ollama orphans its model runners, which keep the model in VRAM.
Start-Sleep -Seconds 1
$orphans = Procs "Name='llama-server.exe'" | Where-Object { $_.ExecutablePath -match 'Ollama' }
if ($orphans) {
    $orphans | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Write-Output "Swept $(@($orphans).Count) ollama model runner(s)."
}

$hubs = Procs "Name='python.exe'" | Where-Object { $_.CommandLine -match "nascence_cpu_server" }
if ($hubs) {
    $hubs | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Write-Output "CPU tier stopped ($(@($hubs).Count) hub server(s))."
} else { Write-Output "CPU tier was not running." }

# The Gemma dreamer on 11442 (outside the Ollama dir) and any leftover Bonsai on 11460.
foreach ($port in 11442, 11460) {
    $srv = Procs "Name='llama-server.exe'" | Where-Object { $_.CommandLine -match "--port $port" }
    if ($srv) { $srv | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Write-Output "llama-server on $port stopped." }
}

$hud = Procs "Name='python.exe' OR Name='pythonw.exe'" | Where-Object { $_.CommandLine -match "hud.server\.py" -or $_.CommandLine -match "du_composer" }
if ($hud) {
    $hud | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Write-Output "HUD / Composer stopped."
}

Start-Sleep -Seconds 2
$still = @(11433, 11439, 11440, 11442, 11445, 11446, 8080) | Where-Object {
    $c = New-Object System.Net.Sockets.TcpClient
    try { $c.BeginConnect("127.0.0.1", $_, $null, $null).AsyncWaitHandle.WaitOne(1000, $false) -and $c.Connected }
    catch { $false } finally { $c.Close() }
}
if ($still) { Write-Output "WARNING: still listening on port(s): $($still -join ', ')."; exit 1 }
Write-Output "Verified: nothing is listening on the local server ports."
