"""Cross-session lock for the single GTX 1080 Ti / Du-reserved Ollama during overnight benchmarks (2026-11-22).
Every GPU-using benchmark step takes this lock so concurrent sessions never overlap and timing stays clean.
    python scripts/gpu_lock.py run --owner NAME -- <command...>     (acquire, run, release; exit code passed through)
    python scripts/gpu_lock.py status
    python scripts/gpu_lock.py release                              (only to clear a lock whose owner is gone)
In Python:  from gpu_lock import hold;  with hold('name'): ...
Atomic via mkdir; a lock whose owner pid is dead is treated as stale and taken over.
"""
import os, subprocess, sys, time
LOCK = r"C:\Nascence\docs\lab\moe_bench\gpu.lock.d"


def _alive(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out
    except Exception:
        return True


def _owner():
    try:
        return open(os.path.join(LOCK, "owner")).read().strip()
    except Exception:
        return ""


def acquire(owner, poll=10):
    announced = False
    while True:
        try:
            os.makedirs(os.path.dirname(LOCK), exist_ok=True)
            os.mkdir(LOCK)
            open(os.path.join(LOCK, "owner"), "w").write(f"{owner} pid={os.getpid()} t={int(time.time())}")
            return
        except FileExistsError:
            o = _owner()
            try:
                pid = int(o.split("pid=")[1].split()[0])
                if not _alive(pid):
                    release(); continue
            except Exception:
                if not o and os.path.isdir(LOCK) and time.time() - os.path.getmtime(LOCK) > 60:
                    release(); continue
            if not announced:
                print(f"[gpu_lock] waiting; held by: {o}", flush=True); announced = True
            time.sleep(poll)


def release():
    try:
        for f in os.listdir(LOCK): os.remove(os.path.join(LOCK, f))
        os.rmdir(LOCK)
    except FileNotFoundError:
        pass


class hold:
    def __init__(self, owner): self.owner = owner
    def __enter__(self): acquire(self.owner); return self
    def __exit__(self, *a): release()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status":
        print("held by:", _owner() or "(free)")
    elif cmd == "release":
        release(); print("released")
    elif cmd == "run":
        owner = sys.argv[sys.argv.index("--owner") + 1] if "--owner" in sys.argv else "unnamed"
        argv = sys.argv[sys.argv.index("--") + 1:]
        with hold(owner):
            sys.exit(subprocess.call(argv))
