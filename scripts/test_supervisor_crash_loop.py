"""J-5834: exited-child detection, the crash-loop flag, idle unload off the event loop, and a no-model startup
of every configured CPU hub. Fake processes, free ports, a stub llama_cpp; nothing here touches a real server."""
import asyncio
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import supervisor as sup


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def check_crash_loop(tmp: Path) -> None:
    sup.EVENTS_LOG = tmp / "supervisor_events.log"
    sup._host_snapshot = lambda *a, **k: "(test)"
    port = free_port()
    sup.SERVERS.clear()
    sup.SERVERS["fake"] = {"port": port, "bin": sys.executable, "cwd": None, "log": "fake", "logdir": tmp,
                           "args": ["-c", "import sys; print('boom-arg', file=sys.stderr); sys.exit(2)"],
                           "proc_match": "no-such-process", "health_timeout": 0.5}
    flags = tmp / sup.FLAGS_NAME
    for n in range(1, 4):
        t0 = time.time()
        sup.restart("fake")
        assert time.time() - t0 < 30, "waited out the boot grace on an exited child"
        assert flags.exists() == (n >= 3), n
    entry = json.loads(flags.read_text(encoding="utf-8"))["fake"]
    assert entry["failed_restarts"] == 3 and entry["exit_code"] == 2, entry
    log = sup.EVENTS_LOG.read_text(encoding="utf-8")
    assert "exited with code 2" in log and "boom-arg" in log
    sup.lane_healthy = lambda name: True
    sup.sweep({"fake": 0})
    assert not flags.exists() and not sup._failed_restarts


STUB = "class Llama:\n    def __init__(self, **kw): pass\n    def close(self): pass\n"


def check_hubs_start(tmp: Path) -> None:
    """Start the hub with each configured lane's real argument list (port and model swapped for fakes)."""
    (tmp / "stub").mkdir()
    (tmp / "stub" / "llama_cpp.py").write_text(STUB, encoding="utf-8")
    (tmp / "scripts").mkdir()
    hub = Path(shutil.copy(sup.CPU_HUB, tmp / "scripts"))   # its data/logs writes stay under tmp
    sup._resolve_blob = lambda model, tag: str(tmp / "no-model.gguf")
    sup.CPU_LOGDIR = tmp
    env = {**os.environ, "PYTHONPATH": str(tmp / "stub")}
    for _key, model, tag, alias, port, threads, idle in sup._CPU_TIER:
        args = sup._cpu_hub_spec(model, tag, alias, port, threads, idle)["args"]
        test_port = free_port()
        args[0] = str(hub)
        args[args.index("--port") + 1] = str(test_port)
        proc = subprocess.Popen([sys.executable, *args], env=env, stdout=subprocess.DEVNULL,
                                stderr=open(tmp / f"{port}.err", "wb"))
        try:
            deadline = time.time() + 60
            while True:
                assert proc.poll() is None, (port, (tmp / f"{port}.err").read_text(errors="replace")[-800:])
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{test_port}/api/tags", timeout=2) as r:
                        assert r.status == 200
                    break
                except OSError:
                    assert time.time() < deadline, f"hub for :{port} never answered"
                    time.sleep(0.2)
        finally:
            proc.kill()
            proc.wait()
        print(f"  hub args for :{port} start OK")


def check_unload_does_not_block(tmp: Path) -> None:
    sys.modules["llama_cpp"] = types.ModuleType("llama_cpp")
    sys.modules["llama_cpp"].Llama = object
    import nascence_cpu_server as hub
    closing, release = threading.Event(), threading.Event()

    class Slow:
        def close(self):
            closing.set()
            release.wait(10)

    async def run():
        real_sleep = asyncio.sleep
        hub.asyncio.sleep = lambda s: real_sleep(0.05 if s == 60 else s)
        hub.llm, hub._last_used = Slow(), 0.0
        hub._ARGS = types.SimpleNamespace(idle_unload=1)
        task = asyncio.ensure_future(hub._idle_unloader())
        t0 = time.time()
        while not closing.is_set():
            await real_sleep(0.01)
        assert time.time() - t0 < 5, "event loop was blocked inside close()"
        assert (await hub.tags())["models"] and hub.get_gen_lock().locked()
        release.set()
        while hub.get_gen_lock().locked():
            await real_sleep(0.01)
        task.cancel()
        hub.asyncio.sleep = real_sleep

    asyncio.run(run())


if __name__ == "__main__":
    for check in (check_hubs_start, check_crash_loop, check_unload_does_not_block):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            check(Path(d))
        print(f"PASS {check.__name__}")
