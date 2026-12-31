"""Lab-only falcon3 hub on :11447 (J-4705, founder ruling D-0925 c part 1).

A second resident falcon3:7b server that only lab and agent jobs call, so they never queue behind (or delay)
Du's own judge traffic on :11440. Du never routes here and scripts/supervisor.py neither starts nor watches it:
a job starts it when it needs it and stops it when done (leave it up if `start` said "already up": another job's).

    python scripts/lab_hub.py start     # RAM guard, then a detached CPU-only server (outside any Job object, F-0704)
    python scripts/lab_hub.py status
    python scripts/lab_hub.py stop      # stops only the server this file starts

In a lab process (after core is imported):

    import lab_hub
    lab_hub.use_for_judges()            # judge_panel asks :11447 instead of :11440, in this process only

use_for_judges() covers core/judge_panel.py. Other modules carry their own :11440 constant; pass lab_hub.URL to
those, or set the module's constant in the lab process.

The RAM guard is D-0925's own defeater: it refuses when loading would leave under 10 GB free.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

if sys.stdout is not None:
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
HUB = ROOT / "scripts" / "nascence_cpu_server.py"
PORT = 11447
URL = f"http://127.0.0.1:{PORT}"
MODEL, TAG = "falcon3", "7b"
ALIAS = f"{MODEL}:{TAG}"
THREADS = 14
CTX = 8192
MIN_HEADROOM_GB = 10.0
LOAD_OVERHEAD_GB = 3.6      # resident size above the GGUF file at ctx 8192: measured J-4705 (7.9 GB working set)


def free_ram_gb() -> float:
    class _Mem(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    m = _Mem(dwLength=ctypes.sizeof(_Mem))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 1024 ** 3


def _powershell(script: str) -> str:
    r = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"powershell failed: {r.stderr.strip()}")
    return r.stdout.strip()


def pids() -> list[int]:
    """PIDs of the server this file starts: the CPU hub script on this port, nothing else."""
    out = _powershell("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { "
                      f"$_.CommandLine -match 'nascence_cpu_server\\.py' -and $_.CommandLine -match '--port {PORT}(\\s|$)' "
                      "} | ForEach-Object { $_.ProcessId }")
    return [int(x) for x in out.split()]


def _get(path: str, timeout: float = 5.0):
    with urllib.request.urlopen(URL + path, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def answering() -> bool:
    try:
        _get("/api/tags")
        return True
    except Exception:
        return False


def ask(prompt: str, timeout: float = 300.0) -> dict:
    body = json.dumps({"model": ALIAS, "messages": [{"role": "user", "content": prompt}], "stream": False,
                       "options": {"temperature": 0.0, "num_predict": 8}}).encode("utf-8")
    req = urllib.request.Request(URL + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def start(min_free_gb: float = MIN_HEADROOM_GB, log_dir: Path | None = None, wait_s: float = 300.0) -> bool:
    if answering():
        if not pids():
            print(f"[lab_hub] :{PORT} answers but is not this hub; nothing started")
            return False
        print(f"[lab_hub] already up on {URL}")
        return True
    blob = subprocess.run([sys.executable, str(ROOT / "scripts" / "resolve_blob.py"), MODEL, TAG],
                          capture_output=True, text=True, timeout=30).stdout.strip()
    if not blob:
        print(f"[lab_hub] no blob for {ALIAS}; is it pulled in ollama?")
        return False
    need = os.path.getsize(blob) / 1024 ** 3 + LOAD_OVERHEAD_GB
    free = free_ram_gb()
    if free - need < min_free_gb:
        print(f"[lab_hub] REFUSED: {free:.1f} GB free, {ALIAS} needs about {need:.1f} GB, leaving {free - need:.1f} GB "
              f"(floor {min_free_gb:g} GB, D-0925)")
        return False
    log_dir = Path(log_dir or ROOT / "data" / "logs").resolve()
    log_dir.mkdir(parents=True, exist_ok=True)
    log = log_dir / f"cpu_tier_{PORT}.log"
    cmd = (f'"{sys.executable}" "{HUB}" --model "{blob}" --alias {ALIAS} --port {PORT} --threads {THREADS} '
           f'--ctx {CTX} --cuda-device -1 --log "{log}"')
    # WMI Win32_Process.Create: the child belongs to no caller's Job object (F-0704). python.exe directly, no
    # cmd.exe wrapper (F-1821). The command goes through a single-quoted literal.
    quoted = cmd.replace("'", "''")
    cwd = str(ROOT).replace("'", "''")
    out = _powershell("$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments "
                      f"@{{ CommandLine = '{quoted}'; CurrentDirectory = '{cwd}' }}; "
                      "\"$($r.ReturnValue) $($r.ProcessId)\"")
    code, pid = (out.split() + ["", ""])[:2]
    if code != "0":
        print(f"[lab_hub] WMI create failed (code {code})")
        return False
    print(f"[lab_hub] launched pid {pid}, log {log}")
    deadline = time.time() + wait_s
    while time.time() < deadline:
        if answering():
            break
        if int(pid) not in pids():
            print(f"[lab_hub] the server exited before answering; read {log}")
            return False
        time.sleep(2)
    else:
        print(f"[lab_hub] no answer within {wait_s:g}s; read {log}")
        return False
    t0 = time.time()
    ask("Reply with the word ok.")          # waits for the background model load
    print(f"[lab_hub] ready on {URL} (first reply after {time.time() - t0:.0f}s)")
    return True


def stop() -> int:
    found = pids()
    for pid in found:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, text=True, timeout=30)
    print(f"[lab_hub] stopped {found}" if found else "[lab_hub] nothing running")
    return len(found)


def use_for_judges() -> str:
    """Point this process's judge_panel at the lab hub. Refuses when the hub is not answering, so a lab never
    falls through to fail-open verdicts or back onto Du's :11440."""
    if not answering():
        raise RuntimeError(f"lab hub not answering on {URL}: run `python scripts/lab_hub.py start`")
    from core import judge_panel, model_client
    model_client._MODEL_BY_BASE[str(PORT)] = ALIAS       # telemetry label and window for this lab process
    model_client._NUM_CTX_BY_BASE[str(PORT)] = CTX
    judge_panel.JUDGE_1 = judge_panel.JUDGE_2 = judge_panel.CURIOSITY_PREFIRE_URL = URL
    return URL


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("start", "stop", "status"))
    ap.add_argument("--min-free-gb", type=float, default=MIN_HEADROOM_GB, help="RAM that must stay free after loading")
    ap.add_argument("--log-dir", default=None, help="default data/logs")
    a = ap.parse_args()
    if a.action == "start":
        return 0 if start(a.min_free_gb, a.log_dir) else 1
    if a.action == "stop":
        stop()
        return 0
    up = answering()
    print(f"[lab_hub] {URL}: {'up' if up else 'down'}, pids {pids()}, {free_ram_gb():.1f} GB RAM free")
    return 0 if up else 1


if __name__ == "__main__":
    sys.exit(main())
