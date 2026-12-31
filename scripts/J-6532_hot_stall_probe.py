"""J-6532 (F-7760): observe-only lab probe of the hot llama-server (:11433) at request boundaries.

It starts, stops and reconfigures nothing. It sends a fixed, seeded replay load to the hot server one call at a
time (the lane has one slot), samples the llama-server process once a second with psutil, and runs the load in
blocks with judge2 (:11440, CPU) idle and with judge2 answering back-to-back calls. It then reads the part of
data/server_hot_llama.err.log the server wrote during the run (read-only, by byte offset) and writes everything to
docs/lab/J-6532_data/ in the shape scripts/hot_server_stall_report.py reads.

    python scripts/J-6532_hot_stall_probe.py run [--block-min 6.5] [--blocks idle,busy,idle,busy]
    python scripts/J-6532_hot_stall_probe.py analyze

The prompts are synthetic (whole paragraphs of repo docs, never Du's own data) and no store is touched."""
import argparse, json, os, random, re, subprocess, sys, threading, time, urllib.request
from statistics import median
import psutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "lab", "J-6532_data")
HOT_LOG = os.path.join(ROOT, "data", "server_hot_llama.err.log")
HOT, J2 = "http://127.0.0.1:11433", "http://127.0.0.1:11440"
SYSTEM = ("You are a careful reader helping with a lab timing run. Read the passage the user gives you and answer "
          "in plain prose. Do not use lists. Keep to what the passage says.")
ASKS = ["Say in two sentences what this passage is mainly about.",
        "Name the one rule in this passage that seems most important and say why in a short paragraph.",
        "Write a short paragraph on what a newcomer would find hardest to follow here."]
SIZES = [400, 800, 1500, 1500, 3000, 3000, 5000, 7000, 7000, 10000, 16000, 28000]     # target characters of passage
MAXTOK = [40, 120, 250]


def pid_on(port):
    for c in psutil.net_connections(kind="tcp"):
        if c.status == psutil.CONN_LISTEN and c.laddr and c.laddr.port == port:
            return c.pid
    return None


def build_prompts():
    paras = []
    for rel in ("docs/guidelines/estate_method.md", "CLAUDE.md", "docs/guidelines/prompt_registry.md"):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                paras += [x.strip() for x in f.read().split("\n\n") if len(x.strip()) > 80]
    rng = random.Random(6532)
    out = []
    for v in range(2):                       # two variants per size, different passages, so prefixes differ
        for i, size in enumerate(SIZES):
            start = rng.randrange(len(paras))
            got, n, k = [], 0, start
            while n < size:                  # whole paragraphs only
                got.append(paras[k % len(paras)]); n += len(paras[k % len(paras)]); k += 1
            out.append({"id": f"p{v}_{i:02d}", "chars": n, "user": "\n\n".join(got) + "\n\n" + ASKS[(i + v) % 3],
                        "max_tokens": MAXTOK[(i + v) % 3]})
    order = list(range(len(out))) * 40
    rng.shuffle(order)
    return out, order


def post(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


class Sampler(threading.Thread):
    def __init__(self, hot_pid, j2_pid, path, state):
        super().__init__(daemon=True)
        self.hp, self.jp, self.path, self.state, self.stop = psutil.Process(hot_pid), psutil.Process(j2_pid) if j2_pid else None, path, state, threading.Event()

    def run(self):
        prev_thr, prev_disk = {}, psutil.disk_io_counters()
        psutil.cpu_percent(None)
        nxt = time.time()
        with open(self.path, "a", encoding="utf-8") as f:
            while not self.stop.is_set():
                nxt += 1.0
                self.stop.wait(max(0.0, nxt - time.time()))
                row = {"t": round(time.time(), 3), "block": self.state.get("block"), "hot_busy": self.state.get("hot_busy"), "j2_busy": self.state.get("j2_busy")}
                try:
                    with self.hp.oneshot():
                        ct, io, mi, cs = self.hp.cpu_times(), self.hp.io_counters(), self.hp.memory_info(), self.hp.num_ctx_switches()
                        row.update(cpu_user=round(ct.user, 3), cpu_sys=round(ct.system, 3), threads=self.hp.num_threads(), handles=self.hp.num_handles(),
                                   io_rc=io.read_count, io_wc=io.write_count, io_rb=io.read_bytes, io_wb=io.write_bytes, io_ob=io.other_bytes,
                                   rss=mi.rss, pagefile=mi.pagefile, faults=mi.num_page_faults, ctxsw=cs.voluntary)
                    thr = {t.id: t.user_time + t.system_time for t in self.hp.threads()}
                    d = sorted((round(v - prev_thr.get(k, v), 3) for k, v in thr.items()), reverse=True)
                    row["thr_active"] = sum(1 for x in d if x > 0.05)
                    row["thr_top"] = d[:4]
                    prev_thr = thr
                except Exception as exc:
                    row["hot_err"] = repr(exc)
                try:
                    if self.jp is not None:
                        jc = self.jp.cpu_times()
                        row.update(j2_cpu=round(jc.user + jc.system, 3), j2_rss=self.jp.memory_info().rss)
                except Exception as exc:
                    row["j2_err"] = repr(exc)
                dk = psutil.disk_io_counters()
                row.update(sys_cpu=psutil.cpu_percent(None), ram_avail_mb=psutil.virtual_memory().available >> 20,
                           disk_rb=dk.read_bytes - prev_disk.read_bytes, disk_wb=dk.write_bytes - prev_disk.write_bytes)
                prev_disk = dk
                f.write(json.dumps(row) + "\n"); f.flush()


def judge2_loop(state, stop, path, passage):
    with open(path, "a", encoding="utf-8") as f:
        while not stop.is_set():
            t0 = time.time(); state["j2_busy"] = True; ok, err, n = True, None, 0
            try:
                r = post(J2 + "/api/chat", {"model": "falcon3:7b", "stream": False, "options": {"num_predict": 200, "temperature": 0.4},
                                            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": passage}]}, 300)
                n = r.get("eval_count", 0)
            except Exception as exc:
                ok, err = False, repr(exc)
            t1 = time.time(); state["j2_busy"] = False
            f.write(json.dumps({"ts": round(t1, 3), "s": round(t1 - t0, 3), "node": "11440", "model": "falcon3:7b", "ok": ok, "ec": n, "err": err}) + "\n"); f.flush()
            if not ok: stop.wait(5)


def run(a):
    os.makedirs(OUT, exist_ok=True)
    hot_pid, j2_pid = pid_on(11433), pid_on(11440)
    if not hot_pid or not j2_pid:
        sys.exit(f"a server is down (hot pid {hot_pid}, judge2 pid {j2_pid}); nothing started, stopping")
    hp = psutil.Process(hot_pid)
    prompts, order = build_prompts()
    off0 = os.path.getsize(HOT_LOG)
    meta = {"started": time.time(), "hot_pid": hot_pid, "hot_create": hp.create_time(), "hot_cmd": hp.cmdline(), "j2_pid": j2_pid,
            "j2_cmd": psutil.Process(j2_pid).cmdline(), "log_offset": off0, "blocks": a.blocks, "block_min": a.block_min,
            "cpu_logical": psutil.cpu_count(), "cpu_physical": psutil.cpu_count(logical=False),
            "prompts": [{k: p[k] for k in ("id", "chars", "max_tokens")} for p in prompts]}
    state = {"block": None, "hot_busy": False, "j2_busy": False}
    lat, cli = os.path.join(OUT, "llm_latency.jsonl"), os.path.join(OUT, "client_calls.jsonl")
    for p in (lat, cli, os.path.join(OUT, "sampler.jsonl"), os.path.join(OUT, "gpu.csv")):
        if os.path.exists(p): os.remove(p)
    open(os.path.join(OUT, "nascence.log"), "w").close()          # the report reads machine ticks from here; there are none in a lab
    smp = Sampler(hot_pid, j2_pid, os.path.join(OUT, "sampler.jsonl"), state); smp.start()
    gpu = None
    try:
        gpu = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used,power.draw", "--format=csv,noheader", "-l", "1"],
                               stdout=open(os.path.join(OUT, "gpu.csv"), "w"), stderr=subprocess.DEVNULL)
    except Exception:
        pass
    k, hard_end = 0, time.time() + a.max_min * 60
    try:
        for bi, kind in enumerate(a.blocks.split(",")):
            state["block"] = f"{bi}:{kind}"
            jstop, jt = threading.Event(), None
            if kind == "busy":
                jt = threading.Thread(target=judge2_loop, args=(state, jstop, lat, prompts[4]["user"]), daemon=True); jt.start()
            end = min(time.time() + a.block_min * 60, hard_end)
            while time.time() < end:
                p = prompts[order[k % len(order)]]; k += 1
                payload = {"model": "qwen3.5:9b", "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": p["user"]}],
                           "max_tokens": p["max_tokens"], "temperature": 0.4, "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
                t0 = time.time(); state["hot_busy"] = True; ok, err, tm, us = True, None, {}, {}
                try:
                    r = post(HOT + "/v1/chat/completions", payload, 300)
                    tm, us = r.get("timings") or {}, r.get("usage") or {}
                except Exception as exc:
                    ok, err = False, repr(exc)
                t1 = time.time(); state["hot_busy"] = False
                row = {"seq": k, "block": state["block"], "prompt": p["id"], "chars": p["chars"], "t_post": round(t0, 4), "t_end": round(t1, 4),
                       "s": round(t1 - t0, 4), "ok": ok, "err": err, "j2_busy_at_post": bool(jt), "timings": tm, "usage": us}
                with open(cli, "a", encoding="utf-8") as f: f.write(json.dumps(row) + "\n")
                if ok and tm:
                    with open(lat, "a", encoding="utf-8") as f:
                        f.write(json.dumps({"ts": round(t1, 3), "s": round(t1 - t0, 3), "wq": 0, "node": "11433", "pe": tm.get("prompt_n"), "ec": tm.get("predicted_n"),
                                            "pe_s": round(tm.get("prompt_ms", 0) / 1e3, 6), "ec_s": round(tm.get("predicted_ms", 0) / 1e3, 6),
                                            "by": f"J-6532:{state['block']}:{p['id']}", "ok": True}) + "\n")
                if not ok: time.sleep(3)
            if jt:
                jstop.set(); jt.join(310)
            if time.time() >= hard_end: break
    finally:
        time.sleep(3)
        smp.stop.set(); smp.join(5)
        if gpu: gpu.terminate()
        with open(HOT_LOG, "rb") as f:
            f.seek(off0); blob = f.read()
        with open(os.path.join(OUT, "server_hot_llama.err.log"), "wb") as f: f.write(blob)
        meta.update(ended=time.time(), calls=k, log_bytes=len(blob))
        with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f: json.dump(meta, f, indent=1)
    print(f"done: {k} hot calls, {len(blob)} log bytes, out {OUT}")


TS = re.compile(r"^(\d+)\.(\d\d)\.(\d\d\d)\.(\d\d\d) (\w) (\w+)\s+(\S+?):? (.*)$")


def analyze(a):
    def rel(m): return int(m[1]) * 60 + int(m[2]) + int(m[3]) / 1e3 + int(m[4]) / 1e6
    tasks, cur = [], None
    with open(os.path.join(OUT, "server_hot_llama.err.log"), encoding="utf-8", errors="replace") as f:
        for line in f:
            m = TS.match(line)
            if not m: continue
            x, kind, rest = rel(m), m[7], m[8]
            if kind.startswith("get_availabl"): cur = {"ga": x}
            elif kind.startswith("launch_slot") and cur is not None: cur["la"] = x
            elif kind == "print_timing" and cur is not None:
                g = re.search(r"=\s+([\d.]+) ms /\s+(\d+) tokens", rest)
                if "prompt eval time" in rest: cur["pe_ms"], cur["pe"] = float(g[1]), int(g[2])
                elif "total time" in rest: cur["tt"] = x
                elif "eval time" in rest: cur["ec_ms"], cur["ec"] = float(g[1]), int(g[2])
            elif kind == "release" and cur is not None and "la" in cur:
                cur["rl"] = x; tasks.append(cur); cur = None
    calls = [json.loads(x) for x in open(os.path.join(OUT, "client_calls.jsonl"), encoding="utf-8")]
    okc = [c for c in calls if c["ok"] and c["timings"]]
    samp = [json.loads(x) for x in open(os.path.join(OUT, "sampler.jsonl"), encoding="utf-8")]
    full = [t for t in tasks if "tt" in t and "ec" in t]
    print(f"client calls {len(calls)} (ok {len(okc)}, failed {len(calls) - len(okc)}); server tasks in the log slice {len(tasks)} (with timing lines {len(full)}); sampler rows {len(samp)}")
    paired = len(full) == len(okc) and all(t["ec"] == c["timings"].get("predicted_n") and t["pe"] == c["timings"].get("prompt_n") for t, c in zip(full, okc))
    print("order join of server tasks to client calls:", "exact (every pe/ec pair matches)" if paired else "NOT exact, server-side gaps reported without the pick gap")
    def pct(xs, q): xs = sorted(xs); return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")
    def line(name, xs):
        print(f"    {name}: n {len(xs)}, p50 {pct(xs, .5):.3f}, p95 {pct(xs, .95):.3f}, p99 {pct(xs, .99):.3f}, max {max(xs) if xs else 0:.3f} s; over 1 s {sum(x > 1 for x in xs)}, over 5 s {sum(x > 5 for x in xs)}")
    if paired:
        off = median(sorted(c["t_end"] - t["tt"] for t, c in zip(full, okc))[: max(3, len(full) // 10)])     # the fastest returns set the clock offset
        for t, c in zip(full, okc):
            t.update(block=c["block"], pick=(t["ga"] + off) - c["t_post"], cache=t["la"] - t["ga"], rel=t["rl"] - t["tt"], ret=c["t_end"] - (t["tt"] + off),
                     over=c["s"] - (c["timings"].get("prompt_ms", 0) + c["timings"].get("predicted_ms", 0)) / 1e3, wall_ga=t["ga"] + off, wall_tt=t["tt"] + off,
                     wall_rl=t["rl"] + off, t_post=c["t_post"], prompt=c["prompt"], seq=c["seq"])
        print(f"log clock offset {off:.3f} (server start by this clock {time.strftime('%m-%d %H:%M:%S', time.localtime(off))})")
        for arm in ("idle", "busy"):
            ts = [t for t in full if t["block"].endswith(arm)]
            dur = sum(1 for s in samp if (s.get("block") or "").endswith(arm))
            print(f"  judge2 {arm}: {len(ts)} hot calls in about {dur} s")
            if not ts: continue
            line("pick gap (post -> get_available)", [t["pick"] for t in ts])
            line("cache gap (get_available -> launch)", [t["cache"] for t in ts])
            line("release gap (total-time -> release)", [t["rel"] for t in ts])
            line("answer return (total-time -> client has it)", [t["ret"] for t in ts])
            line("client time not in prompt or generation", [t["over"] for t in ts])
        # process profile by state
        def prof(name, rows):
            if len(rows) < 2: return
            d = lambda k: [b[k] - a_[k] for a_, b in zip(rows, rows[1:]) if k in a_ and k in b and b["t"] - a_["t"] < 1.6]
            cu = [u + s for u, s in zip(d("cpu_user"), d("cpu_sys"))]
            print(f"    {name}: n {len(rows)}, hot cpu s/s p50 {pct(cu, .5):.2f} p95 {pct(cu, .95):.2f} max {max(cu) if cu else 0:.2f}; active threads p50 {pct([r.get('thr_active', 0) for r in rows], .5)} max {max(r.get('thr_active', 0) for r in rows)}; "
                  f"threads {min(r.get('threads', 0) for r in rows)}-{max(r.get('threads', 0) for r in rows)}; faults/s p50 {pct(d('faults'), .5)} p95 {pct(d('faults'), .95)} max {max(d('faults')) if d('faults') else 0}; "
                  f"io other MB/s p95 {pct(d('io_ob'), .95) / 1e6:.2f}, read MB/s p95 {pct(d('io_rb'), .95) / 1e6:.2f}; machine cpu % p50 {pct([r['sys_cpu'] for r in rows], .5)} p95 {pct([r['sys_cpu'] for r in rows], .95)}; judge2 cpu s/s p50 {pct(d('j2_cpu'), .5):.1f}; ram avail MB min {min(r['ram_avail_mb'] for r in rows)}")
        print("  sampler, by state:")
        for arm in ("idle", "busy"):
            for hb in (True, False):
                prof(f"judge2 {arm}, hot {'in a call' if hb else 'between calls'}", [s for s in samp if (s.get("block") or "").endswith(arm) and s.get("hot_busy") is hb])
        big = sorted([t for t in full if max(t["pick"], t["cache"], t["rel"], t["ret"]) > a.show], key=lambda t: t["wall_ga"])
        print(f"  calls with any boundary gap over {a.show:g} s: {len(big)}")
        for t in big[:25]:
            w0, w1 = min(t["t_post"], t["wall_ga"]) - 1, max(t["wall_rl"], t["wall_tt"]) + 1
            lo, hi = (t["t_post"] - 0.5, t["wall_ga"] + t["cache"] + 0.5) if max(t["pick"], t["cache"]) >= max(t["rel"], t["ret"]) else (t["wall_tt"] - 0.5, max(t["wall_rl"], t["wall_tt"] + t["ret"]) + 0.5)
            rows = [s for s in samp if lo <= s["t"] <= hi]
            print(f"    seq {t['seq']} {t['block']} {t['prompt']} at {time.strftime('%H:%M:%S', time.localtime(t['t_post']))}: pick {t['pick']:.2f} cache {t['cache']:.2f} release {t['rel']:.2f} return {t['ret']:.2f} (pe {t['pe']} ec {t['ec']})")
            for a_, b in zip(rows, rows[1:]):
                print(f"      {time.strftime('%H:%M:%S', time.localtime(b['t']))} hot cpu {b['cpu_user'] + b['cpu_sys'] - a_['cpu_user'] - a_['cpu_sys']:.2f} s (sys {b['cpu_sys'] - a_['cpu_sys']:.2f}), active thr {b.get('thr_active')}, top {b.get('thr_top')}, faults {b['faults'] - a_['faults']}, "
                      f"rss MB {b['rss'] >> 20} ({(b['rss'] - a_['rss']) / 1e6:+.0f}), io other {(b['io_ob'] - a_['io_ob']) / 1e6:.2f} MB, machine cpu {b['sys_cpu']}%, j2 cpu {b.get('j2_cpu', 0) - a_.get('j2_cpu', 0):.1f} s, disk r/w MB {b['disk_rb'] / 1e6:.1f}/{b['disk_wb'] / 1e6:.1f}")
    else:
        line("cache gap", [t["la"] - t["ga"] for t in tasks]); line("release gap", [t["rl"] - t["tt"] for t in full])


if __name__ == "__main__":
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "analyze"])
    ap.add_argument("--blocks", default="idle,busy,idle,busy")
    ap.add_argument("--block-min", type=float, default=6.5)
    ap.add_argument("--max-min", type=float, default=28.0)
    ap.add_argument("--show", type=float, default=1.0)
    a = ap.parse_args()
    run(a) if a.mode == "run" else analyze(a)
