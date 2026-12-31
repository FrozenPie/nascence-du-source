"""Overnight model-shakeup queue, 2026-11-22 (Du down, hubs stopped by the founder). Hot-lane first.
Resumable: every step writes docs/lab/moe_bench/overnight/done/<step>.ok|.fail and is skipped when a marker exists.
Every GPU step holds scripts/gpu_lock.py. Logs: docs/lab/moe_bench/overnight/logs/. Progress: docs/lab/moe_bench/overnight/PROGRESS.txt.
Run:  python scripts/overnight_queue.py          (nothing here edits core/, nodes/, data/ or commits anything)
"""
import json, os, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(r"C:\Nascence"); sys.path.insert(0, str(ROOT / "scripts"))
from gpu_lock import hold

BENCH = ROOT / "docs" / "lab" / "moe_bench"; OV = BENCH / "overnight"; LOGS = OV / "logs"; DONE = OV / "done"
for d in (LOGS, DONE, BENCH / "shape", BENCH / "prong_a", BENCH / "kv", BENCH / "cpu_bench"): d.mkdir(parents=True, exist_ok=True)
PY = sys.executable
CUDA = "C:/Users/USER/AppData/Local/Programs/Ollama/lib/ollama/cuda_v12"
OLL = "http://127.0.0.1:11433"; LS = "http://127.0.0.1:11455"; GG = Path("C:/llama_models/moe_bench")
LSRV = "C:/llama.cpp/bin/llama-server.exe"; LBENCH = "C:/llama.cpp/bin/llama-bench.exe"
ROSTER = json.loads((BENCH / "roster.json").read_text(encoding="utf-8"))

OLL_CTX = {"MichelRosselli/bonsai-27b:latest": 4096}
# models that think regardless of the switch need token room (deepseek-r1) ; value = (code_bench max tokens, prong_a max tokens)
OLL_TOK = {"deepseek-r1:8b": (6144, 2500)}
GGUF_TOK = {"gpt-oss-20b-MXFP4": (4096, 2500)}
OLL_CODE_DONE = {"qwen3.5:9b": "qwen35_9b", "gemma4:12b": "gemma4_12b", "phi4:latest": "phi4", "MichelRosselli/bonsai-27b:latest": "bonsai27"}
LAYERS = {"gpt-oss-20b-MXFP4": [24, 16, 12, 8, 4], "Qwen3-Coder-30B-A3B-Instruct-Q4_K_M": [48, 40, 34, 30, 26, 22]}


def tag(m): return re.sub(r"[^A-Za-z0-9]+", "_", m).strip("_").lower()


def progress(msg):
    line = f"{time.strftime('%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OV / "PROGRESS.txt", "a", encoding="utf-8") as f: f.write(line + "\n")


def marker(name): return DONE / f"{name}.ok", DONE / f"{name}.fail"


def finished(name): return any(p.exists() for p in marker(name))


def run_cmd(name, cmd, env=None, timeout=5400, split=False):
    ok_m, fail_m = marker(name); t0 = time.time()
    e = dict(os.environ); e.update(env or {}); e["PYTHONIOENCODING"] = "utf-8"
    with open(LOGS / f"{name}.log", "w", encoding="utf-8") as lf:
        try:
            err = open(LOGS / f"{name}.err", "w", encoding="utf-8") if split else subprocess.STDOUT
            rc = subprocess.run(cmd, stdout=lf, stderr=err, env=e, timeout=timeout, cwd=str(ROOT)).returncode
        except subprocess.TimeoutExpired:
            rc = -999
    (ok_m if rc == 0 else fail_m).write_text(f"rc={rc} s={int(time.time()-t0)}")
    progress(f"{'OK  ' if rc == 0 else 'FAIL'} {name} rc={rc} {int(time.time()-t0)}s")
    return rc == 0


def step(name, cmd, owner="overnight", env=None, timeout=5400, split=False):
    if finished(name): return True
    with hold(owner):
        return run_cmd(name, cmd, env, timeout, split)


def ollama_stop(m):
    subprocess.run(["ollama", "stop", m], capture_output=True)


# ---------------------------------------------------------------- Ollama hot-lane models
def ollama_model(m):
    t = tag(m); ctx = OLL_CTX.get(m, 8192); ct, pt = OLL_TOK.get(m, (2048, 150))
    step(f"ollama_pa_{t}", [PY, "scripts/prong_a_runner.py", "--backend", "ollama", "--base", OLL, "--model", m, "--tag", t, "--ctx", str(ctx),
                            "--max-tokens", str(pt), "--timeout", "300", "--out-dir", str(BENCH / "prong_a"), "--meta", json.dumps({"runtime": "ollama"})])
    step(f"ollama_shape_{t}", [PY, "scripts/shape_bench.py", "--backend", "ollama", "--base", OLL, "--model", m, "--ctx", str(ctx), "--out", str(BENCH / "shape" / f"ollama_{t}.json")])
    if m in OLL_CODE_DONE: (marker(f"ollama_code_{t}")[0]).write_text("done earlier today")
    step(f"ollama_code_{t}", [PY, "scripts/code_bench.py", "--ollama", "--base-url", OLL, "--model", m, "--think", "off", "--ctx", str(ctx), "--max-tokens", str(ct),
                             "--timeout", "900", "--out", str(BENCH / f"code_ollama_{t}_off.json"), "--meta", json.dumps({"runtime": "ollama", "model": m, "ctx": ctx})])
    ollama_stop(m)


# ---------------------------------------------------------------- GGUF via llama-server
def vram_peak_run(name, N, path):
    out = BENCH / "kv" / f"sweep_{name}_ncmoe{N}"
    smp = subprocess.Popen(["nvidia-smi", "-lms", "200", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], stdout=open(str(out) + ".vram", "w"))
    env = dict(os.environ); env["PATH"] = CUDA + os.pathsep + env["PATH"]
    try:
        r = subprocess.run([LBENCH, "-m", str(path), "-ngl", "99", "-ncmoe", str(N), "-fa", "1", "-t", "24", "-p", "1900", "-n", "64", "-r", "1", "-o", "json"],
                           capture_output=True, text=True, env=env, timeout=1500)
        rows = json.loads(r.stdout) if r.returncode == 0 else []
    except Exception:
        rows = []
    finally:
        smp.terminate()
    vals = [int(x) for x in open(str(out) + ".vram").read().split() if x.strip().isdigit()]
    tg = next((x["avg_ts"] for x in rows if not x.get("n_prompt")), None); pp = next((x["avg_ts"] for x in rows if x.get("n_prompt")), None)
    return {"ncmoe": N, "vram_peak_mib": max(vals) if vals else None, "decode_tps": tg, "prefill_tps": pp}


def find_ncmoe(name):
    f = OV / "ncmoe.json"; known = json.loads(f.read_text()) if f.exists() else {}
    if name in known: return known[name]["chosen"]
    path = GG / f"{name}.gguf"; rows = []; best = None; prev_tg = None
    with hold("overnight-sweep"):
        for N in LAYERS[name]:
            r = vram_peak_run(tag(name), N, path); rows.append(r); progress(f"sweep {name} {r}")
            if r["decode_tps"] is None or (r["vram_peak_mib"] or 99999) > 10000 or (prev_tg and r["decode_tps"] < 0.5 * prev_tg): break
            best, prev_tg = N, r["decode_tps"]
    known[name] = {"chosen": best, "rows": rows}; f.write_text(json.dumps(known, indent=1))
    return best


def gguf_model(name, spec):
    t = tag(name); path = GG / f"{name}.gguf"
    if not path.exists(): progress(f"SKIP {name}: file missing for now"); return False
    if all(finished(f"gguf_{k}_{t}") for k in ("pa", "shape", "code")): return True
    N = spec.get("ncmoe")
    if N is None: N = find_ncmoe(name)
    if N is None: progress(f"SKIP {name}: no ncmoe fits"); return True
    ct, pt = GGUF_TOK.get(name, (2048, 150))
    with hold("overnight-gguf"):
        env = dict(os.environ); env["PATH"] = CUDA + os.pathsep + env["PATH"]
        cmd = [LSRV, "-m", str(path), "-ngl", "99"] + (["-ncmoe", str(N)] if N else []) + ["-fa", "on", "-t", "24", "-c", "8192", "--jinja", "--port", "11455"]
        srv = subprocess.Popen(cmd, stdout=open(LOGS / f"server_{t}.log", "w"), stderr=subprocess.STDOUT, env=env)
        try:
            up = False
            for _ in range(140):
                try:
                    import urllib.request
                    if b"ok" in urllib.request.urlopen(LS + "/health", timeout=3).read(): up = True; break
                except Exception: pass
                if srv.poll() is not None: break
                time.sleep(3)
            if not up: progress(f"FAIL {name}: server did not come up"); (marker(f"gguf_pa_{t}")[1]).write_text("no server"); return True
            meta = json.dumps({"runtime": "llama-server", "gguf": name, "ngl": 99, "ncmoe": N, "threads": 24, "ctx": 8192})
            if not finished(f"gguf_pa_{t}"):
                run_cmd(f"gguf_pa_{t}", [PY, "scripts/prong_a_runner.py", "--backend", "openai", "--base", LS, "--model", name, "--tag", "gguf_" + t, "--max-tokens", str(pt),
                                         "--timeout", "300", "--out-dir", str(BENCH / "prong_a"), "--meta", meta])
            if not finished(f"gguf_shape_{t}"):
                run_cmd(f"gguf_shape_{t}", [PY, "scripts/shape_bench.py", "--backend", "openai", "--base", LS, "--model", name, "--meta", meta, "--out", str(BENCH / "shape" / f"gguf_{t}.json")])
            if not finished(f"gguf_code_{t}"):
                run_cmd(f"gguf_code_{t}", [PY, "scripts/code_bench.py", "--base-url", LS, "--model", name, "--think", "off", "--max-tokens", str(ct), "--timeout", "900",
                                           "--out", str(BENCH / f"code_gguf_{t}_off.json"), "--meta", meta])
        finally:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(srv.pid)], capture_output=True); time.sleep(5)
    return True


# ---------------------------------------------------------------- extras
def kv_sweeps():
    known = json.loads((OV / "ncmoe.json").read_text()) if (OV / "ncmoe.json").exists() else {}
    for name, spec in ROSTER["hot_lane_gguf_llama_server"].items():
        if name.startswith("_"): continue
        N = spec.get("ncmoe") if spec.get("ncmoe") is not None else (known.get(name) or {}).get("chosen")
        if not N or not (GG / f"{name}.gguf").exists(): continue
        for q in ("f16", "q8_0", "q4_0"):
            n = f"kv_{tag(name)}_{q}"
            step(n, [LBENCH, "-m", str(GG / f"{name}.gguf"), "-ngl", "99", "-ncmoe", str(N), "-fa", "1", "-ctk", q, "-ctv", q, "-t", "24", "-d", "0,4096", "-p", "512", "-n", "64", "-r", "2",
                     "-o", "json"], owner="overnight-kv", env={"PATH": CUDA + os.pathsep + os.environ["PATH"]}, timeout=3000, split=True)
            # llama-bench writes json to stdout; capture it into the log, then copy
            lg = LOGS / f"{n}.log"
            if lg.exists(): (BENCH / "kv" / f"{n}.json").write_text(lg.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")


def cpu_benches():
    for name in ROSTER["hot_lane_gguf_llama_server"]:
        if name.startswith("_") or not (GG / f"{name}.gguf").exists(): continue
        n = f"cpu_{tag(name)}"
        step(n, [LBENCH, "-m", str(GG / f"{name}.gguf"), "-ngl", "0", "-t", "24", "-p", "1100", "-n", "64", "-r", "2", "-o", "json"], owner="overnight-cpu", timeout=3000, split=True)
        lg = LOGS / f"{n}.log"
        if lg.exists(): (BENCH / "cpu_bench" / f"{n}.json").write_text(lg.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")


def main():
    progress("=== overnight queue start ===")
    ol = ROSTER["hot_lane_ollama"]; first, rest = ol[:6], ol[6:]
    for m in first: ollama_model(m)
    step("eye_bench", [PY, "scripts/eye_bench.py", "--base", OLL, "--models", "gemma4:12b,gemma4:e4b,qwen3.5:9b", "--out", str(BENCH / "eye_bench.json")], owner="overnight-eye", timeout=3000)
    ggufs = {k: v for k, v in ROSTER["hot_lane_gguf_llama_server"].items() if not k.startswith("_")}
    order = ["Qwen3.6-35B-A3B-Q4_K_M", "gemma-4-26B-A4B-it-UD-Q4_K_M", "Qwen3-Coder-30B-A3B-Instruct-Q4_K_M", "gpt-oss-20b-MXFP4",
             "Ministral-3-14B-Instruct-2512-Q4_K_M", "gemma-4-E4B-it-Q4_K_M", "Ministral-3-8B-Instruct-2512-Q4_K_M"]
    missing = [n for n in order if n in ggufs and not gguf_model(n, ggufs[n])]
    for m in rest: ollama_model(m)
    kv_sweeps(); cpu_benches()
    for _ in range(40):  # downloads may still be finishing: retry missing GGUFs for up to ~2 h
        missing = [n for n in missing if not gguf_model(n, ggufs[n])]
        if not missing: break
        time.sleep(180)
    kv_sweeps(); cpu_benches()
    progress("=== overnight queue complete ===")


if __name__ == "__main__":
    main()
