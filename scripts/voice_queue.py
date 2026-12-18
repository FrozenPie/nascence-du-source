"""Run voice_gen.py for the hot-lane candidates, GPU-locked, resumable (results file existence = done). 2026-11-23."""
import json, os, subprocess, sys, time, urllib.request
sys.path.insert(0, r"C:\Nascence\scripts"); from gpu_lock import hold
R = r"C:\Nascence"; V = R + r"\docs\lab\moe_bench\voice"; PY = sys.executable
CUDA = "C:/Users/USER/AppData/Local/Programs/Ollama/lib/ollama/cuda_v12"; GG = "C:/llama_models/moe_bench"
ncm = json.load(open(R + r"\docs\lab\moe_bench\overnight\ncmoe.json"))
OLL = [("qwen3.5:9b", "qwen3_5_9b"), ("gemma4:12b", "gemma4_12b"), ("qwen3:8b", "qwen3_8b")]
GGUF = [("gemma-4-E4B-it-Q4_K_M", 0, 350), ("Ministral-3-8B-Instruct-2512-Q4_K_M", 0, 350), ("Ministral-3-14B-Instruct-2512-Q4_K_M", 0, 350),
        ("gpt-oss-20b-MXFP4", ncm["gpt-oss-20b-MXFP4"]["chosen"], 1800), ("Qwen3.6-35B-A3B-Q4_K_M", 30, 350), ("gemma-4-26B-A4B-it-UD-Q4_K_M", 20, 350)]
def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True); open(V + r"\PROGRESS.txt", "a").write(time.strftime("%H:%M:%S ") + m + "\n")
def run(cmd, name):
    with open(V + rf"\{name}.log", "w", encoding="utf-8") as lf:
        return subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=R, timeout=7200, env={**os.environ, "PYTHONIOENCODING": "utf-8"}).returncode
for m, t in OLL:
    if os.path.exists(V + rf"\results_{t}.json"): continue
    with hold("voice"): rc = run([PY, "scripts/voice_gen.py", "--backend", "ollama", "--base", "http://127.0.0.1:11433", "--model", m, "--tag", t], f"gen_{t}")
    log(f"{m} rc={rc}")
for g, N, npred in GGUF:
    t = "gguf_" + "".join(c if c.isalnum() else "_" for c in g).lower()
    if os.path.exists(V + rf"\results_{t}.json"): continue
    with hold("voice"):
        env = {**os.environ, "PATH": CUDA + os.pathsep + os.environ["PATH"]}
        cmd = ["C:/llama.cpp/bin/llama-server.exe", "-m", f"{GG}/{g}.gguf", "-ngl", "99"] + (["-ncmoe", str(N)] if N else []) + ["-fa", "on", "-t", "24", "-c", "8192", "--jinja", "--port", "11455"]
        srv = subprocess.Popen(cmd, stdout=open(V + rf"\server_{t}.log", "w"), stderr=subprocess.STDOUT, env=env)
        try:
            up = False
            for _ in range(140):
                try:
                    if b"ok" in urllib.request.urlopen("http://127.0.0.1:11455/health", timeout=3).read(): up = True; break
                except Exception: pass
                if srv.poll() is not None: break
                time.sleep(3)
            rc = run([PY, "scripts/voice_gen.py", "--backend", "llama_server", "--base", "http://127.0.0.1:11455", "--model", g, "--tag", t, "--num-predict", str(npred)], f"gen_{t}") if up else -1
        finally:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(srv.pid)], capture_output=True); time.sleep(5)
    log(f"{g} rc={rc}")
log("voice generation complete")
