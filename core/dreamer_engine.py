"""Which model serves the dreamer hub (:11442): "gemma" (llama-server, Gemma-4-26B-A4B) or "yi" (yi:34b on
nascence_cpu_server.py). D-1462 (Travis, 2026-12-11); trial J-5918.

THE ONE SWITCH is the file  data/dreamer_engine.txt . First word "yi" = the old hub, exactly as it was. File absent or
any other word = gemma.
REVERT:  Set-Content C:\\Nascence\\data\\dreamer_engine.txt yi
then stop and start the servers (Control Panel) and Du.

Everything that must agree reads this module: core/model_client.py (request shape and model label), core/peers.py and
nodes/dream_node.py (model labels), core/seat_table.py (family), scripts/supervisor.py (what to start and watch), and
scripts/launch_servers.ps1 (runs this file with --launch). If the llama-server binary or the model file is missing the
answer is "yi" for all of them, so the client can never send llama requests to the old hub.

Memory (J-5918 and the 2026-12-11 check): about 30 GB resident while loaded, so the server sleeps (unloads) after 60 s
idle, as the yi hub did, and reloads on the next request. Threads 16 of the 32 physical cores: the figure the trial was
measured at; the resident judge (14) and take (16) hubs are idle most of the time.

The answer is latched at first read in each process. Env NASCENCE_DREAMER_ENGINE (yi|gemma) wins, for tests.

TWO MORE SEATS ride on this server, each with its own one switch (both fall back by themselves when the engine is yi):
  data/judge1_engine.txt  (D-1463) "12b" = the gemma4:12b judge-1 hub on :11439 as before. Absent = every call that went
                          there comes here and :11439 is not started.
                          REVERT:  Set-Content C:\\Nascence\\data\\judge1_engine.txt 12b
  data/eye_engine.txt     (founder, 2026-12-11) "qwen" = the eye is the CPU-only ollama on :11446 as before. Absent = the
                          eye looks here (the server loads the vision projector MMPROJ) and :11446 is not started.
                          REVERT:  Set-Content C:\\Nascence\\data\\eye_engine.txt qwen
Each revert needs the servers and Du stopped and started.
"""
from __future__ import annotations

import contextvars
import os
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
ENGINE_FILE = _ROOT / "data" / "dreamer_engine.txt"
PORT = 11442
LLAMA_BIN = Path(r"C:\llama.cpp\bin\llama-server.exe")
GGUF = Path(r"C:\llama_models\moe_bench\gemma-4-26B-A4B-it-UD-Q4_K_M.gguf")
GEMMA_TAG = "gemma-4-26b-a4b"
YI_TAG = "yi:34b-v1.5"
CTX = 8192                      # the window the yi hub ran at; = core/model_client.py _NUM_CTX_BY_BASE["11442"]
THREADS = 16
SLEEP_IDLE_S = 60               # with only the dreams and four friends on it
SLEEP_IDLE_SHARED_S = 900       # D-1463: judge calls too. Last run: 60 s = 17 reloads, 900 s = 7 (cpu_lane_load 12-11)
JUDGE1_FILE = _ROOT / "data" / "judge1_engine.txt"
JUDGE1_12B_URL = "http://127.0.0.1:11439"
JUDGE1_12B_TAG = "gemma4:12b"
QUEUE_TIMEOUT_S = 900           # a call may wait behind a dream or a letter on the one slot
EYE_FILE = _ROOT / "data" / "eye_engine.txt"
EYE_OLLAMA_URL = "http://127.0.0.1:11446"
MMPROJ = Path(r"C:\llama_models\gemma4_26b_mmproj\mmproj-BF16.gguf")
CACHE_RAM_MIB = 512             # llama-server's host prompt cache defaults to 8 GiB (F-6889)
ENV = {"CUDA_VISIBLE_DEVICES": "-1", "GGML_VK_VISIBLE_DEVICES": "-1"}     # CPU only: the 1080 Ti is the hot lane's
ENV_DROP = ("GGML_BACKEND_PATH",)       # set by the hot llama launcher; would load the CUDA backend here

_latched: str | None = None
_SENT: contextvars.ContextVar = contextvars.ContextVar("nascence_raw_sent", default=None)   # (url, prompt) of post_args
_seat_latched: dict = {}


def _resolve() -> str:
    try:
        words = ENGINE_FILE.read_text(encoding="utf-8-sig").split()
        if words and words[0].lower() == "yi":
            return "yi"
    except Exception:
        pass
    return "gemma" if LLAMA_BIN.is_file() and GGUF.is_file() else "yi"


def engine() -> str:
    """"gemma" or "yi"."""
    global _latched
    env = os.environ.get("NASCENCE_DREAMER_ENGINE", "").strip().lower()
    if env in ("yi", "gemma"):
        return env
    if _latched is None:
        _latched = _resolve()
    return _latched


def is_gemma() -> bool:
    return engine() == "gemma"


def model_tag() -> str:
    return GEMMA_TAG if is_gemma() else YI_TAG


def serves_llama(base_url: str) -> bool:
    """True when `base_url` is the local dreamer hub and it is a llama-server (OpenAI /v1, no /api/chat)."""
    u = base_url or ""
    return is_gemma() and any(f"{h}:{PORT}" in u for h in ("127.0.0.1", "localhost"))


def _kept_old(name: str, path: Path, env_name: str, old: str) -> bool:
    """True when the switch (env first, for tests, then the file's first word) says the old seat. Latched per process."""
    env = os.environ.get(env_name, "").strip().lower()
    if env:
        return env == old
    if name not in _seat_latched:
        try:
            words = path.read_text(encoding="utf-8-sig").split()
        except Exception:
            words = []
        _seat_latched[name] = bool(words) and words[0].lower() == old
    return _seat_latched[name]


def judge1_moved() -> bool:
    return is_gemma() and not _kept_old("judge1", JUDGE1_FILE, "NASCENCE_JUDGE1_ENGINE", "12b")


def judge1_url() -> str:
    return f"http://127.0.0.1:{PORT}" if judge1_moved() else JUDGE1_12B_URL


def judge1_model() -> str:
    return GEMMA_TAG if judge1_moved() else JUDGE1_12B_TAG


def eye_here() -> bool:
    return is_gemma() and MMPROJ.is_file() and not _kept_old("eye", EYE_FILE, "NASCENCE_EYE_ENGINE", "qwen")


def call_timeout(url: str, default: float) -> float:
    """The client timeout for one call to `url`: at least QUEUE_TIMEOUT_S on this server, else `default`."""
    return max(default, QUEUE_TIMEOUT_S) if serves_llama(url) else default


def post_args(url: str, payload: dict) -> dict:
    """session.post keywords for a caller that built an ollama /api/chat payload itself. Any other server: unchanged."""
    try:
        _SENT.set((url, "\n".join(str(m.get("content") or "") for m in payload.get("messages") or [])))
    except Exception:
        _SENT.set(None)
    if not serves_llama(url):
        return {"url": f"{url}/api/chat", "json": payload}
    opts = payload.get("options") or {}
    body = {"model": GEMMA_TAG, "messages": payload.get("messages") or [], "stream": False,
            "chat_template_kwargs": {"enable_thinking": bool(payload.get("think"))}}
    if "temperature" in opts:
        body["temperature"] = opts["temperature"]
    if "num_predict" in opts:
        body["max_tokens"] = opts["num_predict"]
    if payload.get("format") == "json":
        body["response_format"] = {"type": "json_object"}
    return {"url": f"{url}/v1/chat/completions", "json": body}


def _note(out):
    """D-1467: note which model wrote this raw-posted reply (memory only, core/source_record)."""
    try:
        sent = _SENT.get()
        _SENT.set(None)
        if sent and isinstance(out, dict):
            from core import source_record as _srec
            _srec.heard(sent[0], out.get("model"), (out.get("message") or {}).get("content") or "", sent[1], "raw_post")
    except Exception:
        pass
    return out


def chat_reply(data):
    """The ollama reply shape those callers read, from either server's JSON."""
    return _note(_shape(data))


def _shape(data):
    if not isinstance(data, dict) or "choices" not in data:
        return data
    msg = ((data.get("choices") or [{}])[0].get("message")) or {}
    use = data.get("usage") or {}
    return {"model": data.get("model"), "message": {"role": "assistant", "content": msg.get("content") or ""},
            "done": True, "prompt_eval_count": use.get("prompt_tokens"), "eval_count": use.get("completion_tokens")}


def sleep_idle_s() -> int:
    return SLEEP_IDLE_SHARED_S if (judge1_moved() or eye_here()) else SLEEP_IDLE_S


def server_args() -> list[str]:
    eye = ["--mmproj", str(MMPROJ), "--no-mmproj-offload"] if eye_here() else []
    return ["-m", str(GGUF), "--alias", GEMMA_TAG, "-ngl", "0", "-t", str(THREADS), "-c", str(CTX), "-np", "1",
            "--jinja", "--no-webui", "--cache-ram", str(CACHE_RAM_MIB), "--ctx-checkpoints", "2",
            "--sleep-idle-seconds", str(sleep_idle_s()), *eye, "--host", "127.0.0.1", "--port", str(PORT)]


def launch_detached(log_dir: Path | None = None) -> int:
    """Start the Gemma server detached (used by launch_servers.ps1; the supervisor builds its own Popen)."""
    log_dir = log_dir or (_ROOT / "data" / "logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, **ENV}
    for k in ENV_DROP:
        env.pop(k, None)
    with open(log_dir / f"cpu_tier_{PORT}.log.err", "ab") as log:
        proc = subprocess.Popen([str(LLAMA_BIN), *server_args()], stdout=log, stderr=log, env=env,
                                creationflags=0x00000008 | 0x00000200)     # detached, own process group
    return proc.pid


if __name__ == "__main__":
    # --judge1 prints moe|12b, --eye prints moe|ollama (for the .ps1 files)
    if "--judge1" in sys.argv:
        print("moe" if judge1_moved() else "12b")
        sys.exit(0)
    if "--eye" in sys.argv:
        print("moe" if eye_here() else "ollama")
        sys.exit(0)
    # exit 3 = "the engine is yi, start the old hub yourself"
    if not is_gemma():
        print("yi")
        sys.exit(3)
    if "--launch" in sys.argv:
        print(f"gemma pid {launch_detached()}")
    else:
        print("gemma")
