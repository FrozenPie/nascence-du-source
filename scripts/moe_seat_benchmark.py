"""MoE seat benchmark driver (D-1019 first step, J-4919). Plan: docs/staged/moe_seat_benchmark.md.

One entry point over the existing pieces, so every result carries the same header and the D-1000 thresholds are applied by code, not by eye.
It does NOT move a seat: any seat change is its own /decide per prompt (D-0876). Results are labelled `inferred` / screening.

Subcommands (one model per invocation, results under --out-dir, default docs/lab/moe_bench/seat):
  preflight          Du-down check: ports 11433/11439/11440/11442/11445 and nvidia-smi. Exit 1 if anything answers (clean runs need Du down).
  header             print the result header (host, GPU, CPU, RAM, BIOS RAM voltage/timings and PBO as given via --bios/--pbo, llama.cpp build).
  speed              prompt-shape replay (560/1900/4000/+--shapes), --reps 20-30, p50/p90/p99/max, errors, share over --client-limit.
                     --contend N  runs N background generators on --contend-base while measuring (realistic / worst case, plan 10.1 item 5).
                     --ctx-axis   repeats at each ctx in 2048..16384 (restarts nothing: ollama sends num_ctx per call; for llama-server pass one --ctx per launch).
  quality            Prong A banks (Defeater 14, Pursuits) via scripts/prong_a_runner.py; --kv fp16|q8_0|q4_0 is recorded (the server must already run with that KV type).
  code               coding bank via scripts/code_bench.py (15 tasks; saturated by Qwen3.6-35B); --bank hard|both adds scripts/code_bench_hard.py (8 multi-file/edit tasks).
  voice              Prong A voice bank (P-0010 etc.) via scripts/voice_gen.py: --bank base (55 frozen) | bank2 (100 from scripts/voice_bank_grow.py) | both.
                     Generation only; blind grading is scripts/voice_packets.py then voice_score.py (Claude label, never Travis's).
  soak               --minutes N of repeated 1900-shape calls with CPU temp/power/clock and GPU temp/power/clock sampled every --sample-s s into a CSV.
  verdict            compare --candidate and --incumbent result JSONs against the D-1000 thresholds; prints PASS/FAIL per rule and the tie class.
  matrix             print the P1-P4 checklist and which of the unfiled items have a script path yet.

Every command that touches a model takes the gpu_lock (scripts/gpu_lock.py) so concurrent sessions never overlap on the 1080 Ti.
Backends: --backend ollama | openai, as in scripts/prong_a_runner.py. Writes only inside --out-dir. No model is loaded except the one named.

    python scripts/moe_seat_benchmark.py preflight
    python scripts/moe_seat_benchmark.py speed --backend openai --base http://127.0.0.1:8080 --model X --tag X_ncmoe30 --bios "DDR4 3200 CL16 1.35V" --pbo "PBO off"
    python scripts/moe_seat_benchmark.py verdict --candidate A.json --incumbent B.json --machine ramses
"""
import argparse, csv, json, os, platform, socket, statistics as st, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

PORTS = {11433: "hot lane (Du)", 11439: "judge1", 11440: "judge2", 11442: "dreamer", 11445: "spare"}
SHAPES = [560, 1900, 4000]
CTX_AXIS = [2048, 3072, 4096, 6144, 8192, 16384]
# D-1000 thresholds (docs/staged/moe_seat_benchmark.md 10.1): ruled.
SPEED_RATIO = 0.67
OVER_LIMIT_MAX = 0.05
TIE_SPEED = 0.5          # 2x or better at equal quality: background seat only
QUALITY_SLACK_CASES = 1


def _run(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 20), **kw).stdout.strip()
    except Exception as e:
        return f"unavailable: {e!r}"[:120]


def port_open(p):
    s = socket.socket(); s.settimeout(0.5)
    try:
        return s.connect_ex(("127.0.0.1", p)) == 0
    finally:
        s.close()


def header(a):
    import psutil
    vm = psutil.virtual_memory()
    return {"when": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "host": socket.gethostname(), "os": platform.platform(),
            "cpu": platform.processor(), "cores_phys": psutil.cpu_count(logical=False), "cores_log": psutil.cpu_count(),
            "ram_total_gb": round(vm.total / 2**30, 1),
            "gpu": _run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version,power.limit", "--format=csv,noheader"]),
            "bios_ram": getattr(a, "bios", "") or "NOT RECORDED (pass --bios 'speed/timings/voltage')",
            "pbo": getattr(a, "pbo", "") or "NOT RECORDED (pass --pbo '...')",
            "llama_build": getattr(a, "llama_build", "") or "", "label": "inferred (screening)"}


def sample_hw():
    """One reading of CPU/GPU temp, power, clocks. CPU temp is best effort on Windows (often unavailable without a vendor tool)."""
    import psutil
    row = {"t": round(time.time(), 1), "cpu_pct": psutil.cpu_percent(), "ram_used_gb": round(psutil.virtual_memory().used / 2**30, 2),
           "swap_used_gb": round(psutil.swap_memory().used / 2**30, 2)}
    f = psutil.cpu_freq()
    row["cpu_mhz"] = round(f.current) if f else None
    try:
        t = psutil.sensors_temperatures()  # not on Windows; kept for Linux hosts
        row["cpu_temp_c"] = max(x.current for v in t.values() for x in v) if t else None
    except Exception:
        row["cpu_temp_c"] = None
    out = _run(["nvidia-smi", "--query-gpu=temperature.gpu,power.draw,clocks.sm,memory.used,clocks_throttle_reasons.active",
                "--format=csv,noheader,nounits"], timeout=10)
    try:
        g = [x.strip() for x in out.splitlines()[0].split(",")]
        row.update(gpu_temp_c=g[0], gpu_w=g[1], gpu_sm_mhz=g[2], gpu_mem_mb=g[3], gpu_throttle=g[4])
    except Exception:
        row["gpu_err"] = out[:60]
    return row


class Sampler(threading.Thread):
    def __init__(self, path, every):
        super().__init__(daemon=True); self.path, self.every, self.stop_ev, self.rows = path, every, threading.Event(), []

    def run(self):
        while not self.stop_ev.is_set():
            self.rows.append(sample_hw()); self.stop_ev.wait(self.every)

    def finish(self):
        self.stop_ev.set(); self.join(5)
        if self.rows:
            keys = sorted({k for r in self.rows for k in r})
            with open(self.path, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(self.rows)
        return self.rows


def pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs); i = min(len(xs) - 1, int(round(q * (len(xs) - 1))))
    return round(xs[i], 2)


def stats(rows, limit):
    ok = [r for r in rows if "error" not in r]; walls = [r["wall_s"] for r in ok]
    return {"n": len(rows), "errors": len(rows) - len(ok),
            "wall_p50": pct(walls, .5), "wall_p90": pct(walls, .9), "wall_p99": pct(walls, .99), "wall_max": max(walls) if walls else None,
            "ttft_p90": pct([r["ttft_s"] for r in ok if r.get("ttft_s") is not None], .9),
            "decode_tps_p50": pct([r["decode_tps"] for r in ok if r.get("decode_tps")], .5),
            "prefill_tps_p50": pct([r["prefill_tps"] for r in ok if r.get("prefill_tps")], .5),
            "over_client_limit_share": round((len(rows) - len(ok) + sum(1 for w in walls if w > limit)) / len(rows), 3) if rows else None}


def contend(a, stop_ev, counter):
    import shape_bench as SB
    ns = argparse.Namespace(backend=a.backend, base=a.contend_base or a.base, model=a.contend_model or a.model, ctx=a.ctx, timeout=a.timeout)
    while not stop_ev.is_set():
        SB.one(ns, 1900, int(time.time()) % 997); counter[0] += 1


def cmd_speed(a):
    import shape_bench as SB
    from gpu_lock import hold
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    shapes = [int(x) for x in a.shapes.split(",")] if a.shapes else SHAPES
    ctxs = CTX_AXIS if a.ctx_axis else [a.ctx]
    res = {"header": header(a), "model": a.model, "tag": a.tag, "backend": a.backend, "contend": a.contend, "client_limit_s": a.client_limit, "by_ctx": {}}
    with hold(f"moe_seat_speed_{a.tag}"):
        samp = Sampler(out / f"{a.tag}_speed_hw.csv", a.sample_s); samp.start()
        stop, cnt, thr = threading.Event(), [0], []
        for _ in range(a.contend):
            t = threading.Thread(target=contend, args=(a, stop, cnt), daemon=True); t.start(); thr.append(t)
        try:
            for ctx in ctxs:
                ns = argparse.Namespace(backend=a.backend, base=a.base, model=a.model, ctx=ctx, timeout=a.timeout)
                res["by_ctx"][str(ctx)] = {}
                for tok in shapes:
                    if tok + a.max_out + 64 > ctx:   # shape cannot fit this context: record, do not fake
                        res["by_ctx"][str(ctx)][str(tok)] = {"skipped": "shape plus output exceeds ctx"}; continue
                    rows = [SB.one(ns, tok, r) for r in range(a.reps)]
                    res["by_ctx"][str(ctx)][str(tok)] = {"stats": stats(rows[1:] if a.reps > 3 else rows, a.client_limit), "cold": rows[0], "rows": rows}
                    print(a.tag, ctx, tok, res["by_ctx"][str(ctx)][str(tok)]["stats"], flush=True)
        finally:
            stop.set(); hw = samp.finish()
        res["contend_background_calls"] = cnt[0]
        res["hw_peak"] = {"ram_used_gb": max((r["ram_used_gb"] for r in hw), default=None), "swap_used_gb": max((r["swap_used_gb"] for r in hw), default=None),
                          "gpu_mem_mb": max((int(float(r["gpu_mem_mb"])) for r in hw if r.get("gpu_mem_mb")), default=None)}
    (out / f"{a.tag}_speed.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


def cmd_sub(a, script, extra, name):
    """Run an existing bench script under the gpu lock and stamp a header file beside it."""
    from gpu_lock import hold
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    meta = json.dumps({"kv": getattr(a, "kv", None), "ctx": a.ctx, "header": header(a)})
    with hold(f"moe_seat_{name}_{a.tag}"):
        rc = subprocess.call([sys.executable, str(ROOT / "scripts" / script)] + extra + ["--meta", meta])
    (out / f"{a.tag}_{name}_header.json").write_text(json.dumps(header(a), indent=1), encoding="utf-8")
    return rc


def cmd_soak(a):
    from gpu_lock import hold
    import shape_bench as SB
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    ns = argparse.Namespace(backend=a.backend, base=a.base, model=a.model, ctx=a.ctx, timeout=a.timeout)
    rows, t_end = [], time.time() + a.minutes * 60
    with hold(f"moe_seat_soak_{a.tag}"):
        samp = Sampler(out / f"{a.tag}_soak_hw.csv", a.sample_s); samp.start()
        try:
            i = 0
            while time.time() < t_end:
                r = SB.one(ns, 1900, i); r["t"] = round(time.time(), 1); rows.append(r); i += 1
        finally:
            hw = samp.finish()
    third = max(1, len(rows) // 3)
    first, last = [r["wall_s"] for r in rows[:third] if "error" not in r], [r["wall_s"] for r in rows[-third:] if "error" not in r]
    res = {"header": header(a), "tag": a.tag, "minutes": a.minutes, "calls": len(rows), "stats": stats(rows, a.client_limit),
           "first_third_wall_median": st.median(first) if first else None, "last_third_wall_median": st.median(last) if last else None,
           "throttle_slowdown": round(st.median(last) / st.median(first), 3) if first and last else None,
           "gpu_throttle_reasons_seen": sorted({r.get("gpu_throttle") for r in hw if r.get("gpu_throttle")}),
           "cpu_temp_available": any(r.get("cpu_temp_c") is not None for r in hw), "rows": rows}
    (out / f"{a.tag}_soak.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("soak", a.tag, {k: res[k] for k in ("calls", "throttle_slowdown", "gpu_throttle_reasons_seen", "cpu_temp_available")})


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def cmd_verdict(a):
    """Apply D-1000. Inputs: speed JSON (has by_ctx/shape stats) and, optionally, quality JSON from prong_a_runner for each side."""
    c, i = _load(a.candidate), _load(a.incumbent)
    lines, ok_all = [], True

    def rule(name, ok, why):
        nonlocal ok_all
        ok_all &= bool(ok); lines.append(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")

    ratios = {}
    ctx = str(a.ctx)
    for shape in (a.shape or "560,1900,4000").split(","):
        cs, is_ = (c.get("by_ctx", {}).get(ctx, {}).get(shape, {}).get("stats"), i.get("by_ctx", {}).get(ctx, {}).get(shape, {}).get("stats"))
        if not cs or not is_ or not cs.get("wall_p90") or not is_.get("wall_p90"):  # 0 or None: nothing measured
            rule(f"speed@{shape}", False, "missing stats on one side (run `speed` for both, same ctx and machine)"); continue
        r = cs["wall_p90"] / is_["wall_p90"]; ratios[shape] = r
        rule(f"speed@{shape} p90 wall <= {SPEED_RATIO}x", r <= SPEED_RATIO, f"{cs['wall_p90']}s vs {is_['wall_p90']}s = {r:.2f}x")
        rule(f"over-client-limit@{shape} < {OVER_LIMIT_MAX:.0%}", (cs["over_client_limit_share"] or 0) < OVER_LIMIT_MAX, f"{cs['over_client_limit_share']}")
        t_ok = cs.get("ttft_p90") is not None and is_.get("ttft_p90") is not None and cs["ttft_p90"] <= is_["ttft_p90"] * 1.0 + 1e-9
        rule(f"TTFT p90 gate@{shape}", t_ok, f"{cs.get('ttft_p90')}s vs incumbent {is_.get('ttft_p90')}s (hard gate, plan 10.1 item 2)")
    q_ratio_ok = None
    if a.cand_quality and a.inc_quality:
        cq, iq = _load(a.cand_quality), _load(a.inc_quality)
        for bank in ("defeater", "pursuits"):
            x, y = cq[bank], iq[bank]
            rule(f"quality:{bank} within {QUALITY_SLACK_CASES} case", x["correct"] >= y["correct"] - QUALITY_SLACK_CASES, f"{x['correct']}/{x['n_cases_scored']} vs {y['correct']}/{y['n_cases_scored']}")
            rule(f"quality:{bank} no constant-answer collapse", not x["constant_answer"] or bool(y["constant_answer"]), f"candidate constant={x['constant_answer']}")
            rule(f"quality:{bank} schema-valid >= incumbent", x["format_ok_rate"] >= y["format_ok_rate"], f"{x['format_ok_rate']} vs {y['format_ok_rate']}")
        q_ratio_ok = True
    else:
        lines.append("SKIP  quality: pass --cand-quality/--inc-quality (prong_a_runner JSON); quality not judged")
    hp = c.get("hw_peak") or {}
    rule("memory: no swap, peaks recorded", (hp.get("swap_used_gb") or 0) < 0.5 and hp.get("ram_used_gb") is not None, f"hw_peak={hp}")
    best = min(ratios.values()) if ratios else None
    tie = "background seat only (>=2x at equal quality; never Judge 1 or grounder)" if ok_all is False and best and best <= TIE_SPEED and q_ratio_ok else None
    lines.append(f"RESULT machine={a.machine}: {'ALL PASS (screening; a 30-50 case bank is still needed before a seat ruling)' if ok_all else 'NOT PROMOTABLE'}"
                 + (f" | tie class: {tie}" if tie else ""))
    print("\n".join(lines))
    return 0 if ok_all else 2


MATRIX = """P1 local box, Du down: speed (this script) for shortlist at ctx 2048..16384; llama-bench raw numbers; KV fp16/q8_0/q4_0 on shortlist  [script: speed, quality --kv]
P1+ contended runs with hubs generating: speed --contend 2 (worst case), realistic schedule = run the real hubs [script: speed --contend]
P1+ longer soak, CPU temp/power logged, BIOS RAM + PBO in header [script: soak, header] (CPU temp needs a vendor tool on Windows; csv records None otherwise)
P2 Prong A banks at the contexts P1 chose (Defeater 14, Pursuits, then Critic/Stage-B banks) [script: quality; Critic/Stage-B banks NOT wired: see job]
P2+ quality under q4_0 KV on Defeater/Critic [script: quality --kv q4_0 (Defeater, Pursuits wired; Critic bank not wired)]
P2+ harder coding bank (multi-file, edits to existing code) [script: code --bank hard|both; scripts/code_bench_hard.py, J-5034]
P2+ bigger blind voice bank beyond 55 fixtures [script: voice --bank bank2|both; fixtures from scripts/voice_bank_grow.py, J-5035]
P3 Ramses: self-contained carry-over script for Mixtral replacement [script: deploy/ramses/mixtral_replacement_bench.py (stdlib only, J-5036); the run needs the founder to carry it]
P4 report + per-prompt /decide with defeater (D-0876) [verdict prints the D-1000 table; the ruling is the founder's]"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, model=True):
        p.add_argument("--out-dir", default="docs/lab/moe_bench/seat"); p.add_argument("--bios", default=""); p.add_argument("--pbo", default="")
        p.add_argument("--llama-build", default="")
        if model:
            p.add_argument("--backend", choices=["ollama", "openai"], required=True); p.add_argument("--base", required=True)
            p.add_argument("--model", required=True); p.add_argument("--tag", required=True)
            p.add_argument("--ctx", type=int, default=8192); p.add_argument("--timeout", type=int, default=600)
            p.add_argument("--client-limit", type=float, default=90.0); p.add_argument("--sample-s", type=float, default=5.0)

    for n in ("preflight", "matrix"):
        sub.add_parser(n)
    common(sub.add_parser("header"), model=False)
    p = sub.add_parser("speed"); common(p)
    p.add_argument("--reps", type=int, default=25); p.add_argument("--shapes", default=""); p.add_argument("--max-out", type=int, default=128)
    p.add_argument("--contend", type=int, default=0); p.add_argument("--contend-base", default=""); p.add_argument("--contend-model", default="")
    p.add_argument("--ctx-axis", action="store_true")
    p = sub.add_parser("quality"); common(p); p.add_argument("--kv", choices=["fp16", "q8_0", "q4_0"], default="fp16"); p.add_argument("--runs", type=int, default=3)
    p = sub.add_parser("code"); common(p); p.add_argument("--kv", default=None)
    p.add_argument("--bank", choices=["easy", "hard", "both"], default="easy", help="easy = code_bench.py (15, saturated); hard = code_bench_hard.py (multi-file/edit)")
    p = sub.add_parser("voice"); common(p); p.add_argument("--bank", choices=["base", "bank2", "both"], default="bank2"); p.add_argument("--num-predict", type=int, default=350)
    p = sub.add_parser("soak"); common(p); p.add_argument("--minutes", type=float, default=12)
    p = sub.add_parser("verdict")
    p.add_argument("--candidate", required=True); p.add_argument("--incumbent", required=True); p.add_argument("--cand-quality"); p.add_argument("--inc-quality")
    p.add_argument("--machine", default="?"); p.add_argument("--ctx", type=int, default=8192); p.add_argument("--shape", default="")
    a = ap.parse_args()

    if a.cmd == "preflight":
        busy = {p: n for p, n in PORTS.items() if port_open(p)}
        print("ports answering:", busy or "none"); print("gpu:", _run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu", "--format=csv,noheader"]))
        print("CLEAN: Du is down" if not busy else "NOT CLEAN: stop these before a timing run (clean runs need Du down; plan section 6)")
        return 1 if busy else 0
    if a.cmd == "matrix":
        print(MATRIX); return 0
    if a.cmd == "header":
        print(json.dumps(header(a), indent=1)); return 0
    if a.cmd == "speed":
        cmd_speed(a); return 0
    if a.cmd == "quality":
        return cmd_sub(a, "prong_a_runner.py", ["--backend", a.backend, "--base", a.base, "--model", a.model, "--tag", f"{a.tag}_kv{a.kv}",
                                               "--out-dir", a.out_dir, "--ctx", str(a.ctx), "--runs", str(a.runs)], "quality")
    if a.cmd == "code":
        if a.bank in ("hard", "both"):  # J-5034: multi-file / edit bank, same flags, result file <tag>_codehard.json
            exh = ["--base-url", a.base, "--model", a.model, "--out", str(Path(a.out_dir) / f"{a.tag}_codehard.json"), "--ctx", str(a.ctx)]
            rc = cmd_sub(a, "code_bench_hard.py", exh + (["--ollama"] if a.backend == "ollama" else []), "codehard")
            if a.bank == "hard":
                return rc
        ex = ["--base-url", a.base, "--model", a.model, "--out", str(Path(a.out_dir) / f"{a.tag}_code.json"), "--ctx", str(a.ctx)]
        return cmd_sub(a, "code_bench.py", ex + (["--ollama"] if a.backend == "ollama" else []), "code")
    if a.cmd == "voice":
        from gpu_lock import hold
        Path(a.out_dir).mkdir(parents=True, exist_ok=True)
        tag = a.tag if a.bank == "base" else f"{a.tag}_{a.bank}"
        with hold(f"moe_seat_voice_{tag}"):
            rc = subprocess.call([sys.executable, str(ROOT / "scripts" / "voice_gen.py"), "--backend", "ollama" if a.backend == "ollama" else "llama_server", "--base", a.base,
                                  "--model", a.model, "--tag", tag, "--ctx", str(a.ctx), "--num-predict", str(a.num_predict), "--bank", a.bank])
        print("voice results: docs/lab/moe_bench/voice/results_%s.json (voice_gen.py's fixed location); next: voice_packets.py, blind grade, voice_score.py" % tag)
        return rc
    if a.cmd == "soak":
        cmd_soak(a); return 0
    if a.cmd == "verdict":
        return cmd_verdict(a)


if __name__ == "__main__":
    sys.exit(main())
