"""J-6588 (F-7838): read-only 1 s sampler beside Du while he is up, for the hot llama-server stalls of F-7760.

Watches the llama-server processes on :11433 (hot), :11442 and :11445, Du's own python process and the GPU
(nvidia-smi). No model call, nothing restarted or reconfigured, nothing written under data/. Rows go to
docs/lab/J-6588_data/sampler-YYYYMMDD-HH.jsonl (hourly files, the newest 72 kept). Started by the Control Panel
when NASCENCE_HOT_STALL_SAMPLER=1; exits when Du has been gone for 10 minutes (30 at start). One instance only.

    python scripts/hot_stall_sampler.py [--out DIR] [--max-seconds N]

Read the result with: python scripts/hot_server_stall_report.py --sampler docs/lab/J-6588_data"""
import argparse, glob, json, os, subprocess, sys, threading, time
import psutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "lab", "J-6588_data")
PORTS = {"hot": 11433, "dreamer": 11442, "p11445": 11445}
KEEP_FILES, GONE_S, START_S = 72, 600, 1800


def listeners():
    got = {}
    for c in psutil.net_connections(kind="tcp"):
        if c.status == psutil.CONN_LISTEN and c.laddr:
            for name, port in PORTS.items():
                if c.laddr.port == port:
                    got[name] = c.pid
    return got


def du_pid():
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            if "python" in (p.info["name"] or "").lower() and any("run_nascence.py" in a for a in (p.info["cmdline"] or [])):
                return p.pid
        except Exception:
            pass
    return None


class Gpu:
    """One long-running `nvidia-smi -l 1`; .last is the newest line per card."""
    def __init__(self):
        self.last, self.proc = {}, None
        try:
            self.proc = subprocess.Popen(
                ["nvidia-smi", "--query-gpu=index,utilization.gpu,utilization.memory,memory.used,power.draw,clocks.sm",
                 "--format=csv,noheader,nounits", "-l", "1"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            threading.Thread(target=self._read, daemon=True).start()
        except Exception as exc:
            self.last = {"err": repr(exc)}

    def _read(self):
        for line in self.proc.stdout:
            parts = [x.strip() for x in line.split(",")]
            if len(parts) > 1:
                self.last[parts[0]] = parts[1:]

    def close(self):
        if self.proc:
            self.proc.kill()


def sample(proc, prev_thr, threads=False):
    with proc.oneshot():
        ct, io, mi = proc.cpu_times(), proc.io_counters(), proc.memory_info()
        row = {"pid": proc.pid, "cpu": round(ct.user + ct.system, 3), "threads": proc.num_threads(),
               "faults": getattr(mi, "num_page_faults", None), "rss": mi.rss, "io_rb": io.read_bytes,
               "io_wb": io.write_bytes, "io_ob": io.other_bytes, "status": proc.status()}
    if threads:
        thr = {t.id: t.user_time + t.system_time for t in proc.threads()}
        d = sorted((round(v - prev_thr.get(k, v), 3) for k, v in thr.items()), reverse=True)
        row["thr_active"], row["thr_top"] = sum(1 for x in d if x > 0.05), d[:4]
        prev_thr.clear(); prev_thr.update(thr)
    return row


def lock(out):
    """False when another sampler is alive."""
    path = os.path.join(out, "sampler.pid")
    try:
        with open(path) as f:
            pid = int(f.read())
        if pid != os.getpid() and any("hot_stall_sampler" in a for a in psutil.Process(pid).cmdline()):
            return False
    except Exception:
        pass
    with open(path, "w") as f:
        f.write(str(os.getpid()))
    return True


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--max-seconds", type=float, default=0)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    if not lock(a.out):
        return 0
    gpu = Gpu()
    procs, prev_thr, du_seen, last_scan = {}, {}, None, 0.0
    start = nxt = time.time()
    f, hour = None, None
    try:
        while True:
            nxt = max(nxt + 1.0, time.time())
            time.sleep(max(0.0, nxt - time.time()))
            now = time.time()
            if a.max_seconds and now - start > a.max_seconds:
                return 0
            if now - last_scan >= 15:               # the process scan is the dear part
                last_scan = now
                pids = listeners()
                pids["du"] = du_pid()
                if pids["du"]:
                    du_seen = now
                for name, pid in pids.items():
                    try:
                        if pid and (name not in procs or procs[name].pid != pid):
                            procs[name] = psutil.Process(pid)
                    except Exception:
                        pass
                if not a.max_seconds and now - (du_seen or start) > (GONE_S if du_seen else START_S):
                    return 0
            if du_seen is None and not a.max_seconds:
                continue
            row = {"t": round(now, 3)}
            for name, proc in list(procs.items()):
                try:
                    row[name] = sample(proc, prev_thr, threads=(name == "hot"))
                except Exception as exc:
                    row[name] = {"err": repr(exc)}
                    procs.pop(name, None)
            dk = psutil.disk_io_counters()
            row.update(sys_cpu=psutil.cpu_percent(None), ram_avail_mb=psutil.virtual_memory().available >> 20,
                       disk_rb=dk.read_bytes, disk_wb=dk.write_bytes, gpu=dict(gpu.last))
            h = time.strftime("%Y%m%d-%H", time.localtime(now))
            if h != hour:
                if f:
                    f.close()
                hour, f = h, open(os.path.join(a.out, f"sampler-{h}.jsonl"), "a", encoding="utf-8")
                for old in sorted(glob.glob(os.path.join(a.out, "sampler-*.jsonl")))[:-KEEP_FILES]:
                    os.remove(old)
            f.write(json.dumps(row) + "\n"); f.flush()
    finally:
        gpu.close()
        if f:
            f.close()


if __name__ == "__main__":
    sys.exit(main())
