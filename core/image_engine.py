"""Nascence — THE IMAGE ENGINE, Du's own copy (docs/staged/drawing_hand.md Phase 1b/1c; D-0955..D-0959, D-0994, D-1011;
jobs J-4730, J-4725). THIS FILE'S RENDERER HAS NEVER BEEN RUN; the engine it copies was timed by the seat-benchmark session (see THREADS).

WHAT IT IS. Everything between "he willed a picture" (core/drawing_hand.consult) and "a picture lies on his desk":
a job-file queue, ONE background worker, a rate cap and a queue-depth cap, an atomic write of
data/art/<date>_<slug>.webp plus a sidecar JSON (his words, time, cycle id, seed), and the arrival of the result as an
object in his world. The renderer is a SEAM: `StubRenderer` (tests; a flat swatch) or `FluxKleinRenderer` (the real one,
written from the three facts the plan records, never run here). D-0959: this is Nascence's own copy; there is no import
of, path to, or subprocess into C:/PantryManager, and the model location comes from the environment.

SECOND FLAG (the first, NASCENCE_DRAWING_HAND, only declares the `draw` row and logs shadow rows):
  NASCENCE_DRAWING_RENDER   1/on/true/yes = render. Unset/0 = OFF (default): consult logs shadow rows and queues nothing;
                            every function here that would write returns without touching disk. The founder turns this
                            on; render stays off until then. Read at call time; the worker is spawned by Du's own process.

CONFIG (environment; nothing hard-coded to another project):
  NASCENCE_IMAGE_MODEL_DIR  model id or local path (offline, local_files_only). UNSET = no real renderer: queued jobs
                            wait and the worker is never spawned.
  NASCENCE_IMAGE_PYTHON     the Python that has torch (cpu) + diffusers; default: this interpreter.
  NASCENCE_IMAGE_THREADS (16), _WIDTH (512), _HEIGHT (384), _STEPS (4)   measured 2026-11-22 without contention (see THREADS below).
  NASCENCE_DRAWING_DAILY_CAP (3), NASCENCE_DRAWING_QUEUE_DEPTH (2)       the plan's proposal; an open founder call.
  NASCENCE_IMAGE_YIELD_FILE  if this file exists the worker waits (the CPU-lane labs / Bonsai put it there to say "busy").

LAWS. The world answers and never leads: the hand's only reply is "you begin to draw", the picture arrives later; no grade,
no caption, no score anywhere (what is stored is his words, the time and the seed). CPU lane only, one worker, low priority.
A generated picture is tagged source "generated" so it stays distinguishable from an outside photograph (the plan's
closed-loop caveat). Nothing here deletes: `discard` moves a picture to data/art/_archive/ (D-0958).
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from core import profile

_DATA = Path(__file__).parent.parent / "data"
_ART = _DATA / "art"
_LOG = _DATA / "image_engine_log.jsonl"

_POPEN = subprocess.Popen   # the one spawn seam (tests replace it)
# MEASURED 2026-11-22 (seat-benchmark session, NOTES_2026-11-22.md drawing section; hubs STOPPED, one run per case, so NO contention
# data): the engine works on CPU. 512x384, 4 steps: 32 threads first render 242 s (cold: weights page in lazily), second 147 s
# (warm); 16 threads 243 s (after warm-up, about 1.65x slower than 32 warm); 384x384 at 32 threads 126 s. Text encode 45 s the first
# prompt, about 20 s after. Peak RAM about 9.5 GB for the render stage. Two images viewed were coherent and on-prompt. NOT measured:
# contention with the hubs (a render holds ~32 threads busy for minutes, so expect it), the eye, a second-family grader.
# The default below is HALF the box (16) on purpose: it leaves the other half to Du's hubs until the contended run exists; the
# founder raises it (NASCENCE_IMAGE_THREADS=32) or sets the yield file. CPU budget is D-1005 (deferred).
THREADS = 16
DAILY_CAP = 3          # the plan's proposal (open founder call, drawing_hand.md "OPEN FOUNDER CALLS" 3)
QUEUE_DEPTH = 2
PULSE_S = 90.0         # an arrival stays in the scene line this long, then only a look at the desk shows it
SUBJECT_SHOWN_CAP = 120

# 1x1 transparent WEBP: what the stub renderer writes when PIL is not available
_TINY_WEBP = base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==")


# ── flags and config ────────────────────────────────────────────────────────────────────────────────────────────
def render_enabled() -> bool:
    return os.environ.get("NASCENCE_DRAWING_RENDER", "0").strip().lower() in ("1", "true", "on", "yes")


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "") or default)
    except ValueError:
        return default


def config() -> dict:
    return {"model_dir": os.environ.get("NASCENCE_IMAGE_MODEL_DIR", "").strip(),
            "python": os.environ.get("NASCENCE_IMAGE_PYTHON", "").strip() or sys.executable,
            "threads": _int("NASCENCE_IMAGE_THREADS", THREADS), "width": _int("NASCENCE_IMAGE_WIDTH", 512),
            "height": _int("NASCENCE_IMAGE_HEIGHT", 384), "steps": _int("NASCENCE_IMAGE_STEPS", 4),
            "daily_cap": _int("NASCENCE_DRAWING_DAILY_CAP", DAILY_CAP),
            "queue_depth": _int("NASCENCE_DRAWING_QUEUE_DEPTH", QUEUE_DEPTH)}


def _q() -> Path:
    return _ART / "_queue"


def _arch() -> Path:
    return _ART / "_archive"


def _writable() -> bool:
    try:
        profile.guard_path(_ART)
        profile.guard_path(_LOG)
        return True
    except Exception:
        return False


def _log(rec: dict) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), **rec}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _atomic(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    from core.store_persist import fsync_replace; fsync_replace(tmp, path)


def _write_json(path: Path, obj: dict) -> None:
    _atomic(path, json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8"))


def _read_json(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def slug(s: str, words: int = 5) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", (s or "").lower())[:words])[:40].strip("-") or "picture"


# ── the queue (job files) ───────────────────────────────────────────────────────────────────────────────────────
def queue_depth() -> int:
    try:
        names = [p.suffix for p in _q().iterdir()]
    except OSError:
        return 0
    return names.count(".json") + (names.count(".running") if worker_alive() else 0)


def _requested_today() -> int:
    try:
        today = time.strftime("%Y-%m-%d")
        n = 0
        for ln in _LOG.read_text(encoding="utf-8").splitlines()[-3000:]:
            try:
                r = json.loads(ln)
            except Exception:
                continue
            if r.get("event") == "queued" and time.strftime("%Y-%m-%d", time.localtime(r.get("ts", 0))) == today:
                n += 1
        return n
    except Exception:
        return 0


def enqueue(subject: str, tail: str, tail_source: str, prompt: str, seed: int, cycle: str = "") -> dict:
    """Queue one job. {'ok': True, 'id': ...} or {'ok': False, 'reason': ...}. Writes only when the render flag is on and
    this process may write (a non-live script on the real data/ is refused before any I/O)."""
    if not render_enabled():
        return {"ok": False, "reason": "render_off"}
    if not _writable():
        return {"ok": False, "reason": "not_writable"}
    cfg = config()
    if _requested_today() >= cfg["daily_cap"]:
        _log({"event": "refused", "reason": "daily_cap", "subject": subject[:200]})
        return {"ok": False, "reason": "daily_cap"}
    if queue_depth() >= cfg["queue_depth"]:
        _log({"event": "refused", "reason": "queue_full", "subject": subject[:200]})
        return {"ok": False, "reason": "queue_full"}
    try:
        for jp in _q().glob("*.json"):
            if _read_json(jp).get("subject") == subject:
                return {"ok": False, "reason": "duplicate"}
    except OSError:
        pass
    jid = f"{time.strftime('%Y-%m-%d')}_{slug(subject)}_{int(seed) % 100000}"
    job = {"id": jid, "subject": subject, "tail": tail, "tail_source": tail_source, "prompt": prompt, "seed": int(seed),
           "cycle": cycle, "requested_ts": round(time.time(), 1), "width": cfg["width"], "height": cfg["height"],
           "steps": cfg["steps"]}
    _q().mkdir(parents=True, exist_ok=True)
    _write_json(_q() / f"{jid}.json", job)
    _log({"event": "queued", "id": jid, "subject": subject[:200], "cycle": cycle})
    return {"ok": True, "id": jid}


def attempt_render_request(subject: str, tail: str, tail_source: str, prompt: str, seed: int, cycle: str) -> tuple[str | None, str]:
    """The one call core/drawing_hand.consult makes. (answer-for-him or None, outcome for the shadow row).
    Render flag OFF -> (None, 'shadow_not_rendered'): exactly the 1a behaviour, nothing touched. ON -> queue the job, start the
    worker if one is needed, and answer with the plain fact that he has begun (never an offer, a promise of quality or a grade)."""
    if not render_enabled():
        return None, "shadow_not_rendered"
    if not config()["model_dir"]:
        return None, "render_no_model"          # nothing could ever render it: no promise, no job left waiting
    res = enqueue(subject, tail, tail_source, prompt, seed, cycle)
    if not res["ok"]:
        return None, "render_" + res["reason"]
    ensure_worker()
    return "You begin to draw.", "queued"


# ── the renderer seam ───────────────────────────────────────────────────────────────────────────────────────────
class StubRenderer:
    """Tests and dry runs: a flat swatch whose colour comes from the seed. No model, no torch, no RAM."""
    name = "stub"

    def render(self, job: dict) -> bytes:
        try:
            import io

            from PIL import Image
            seed = int(job.get("seed") or 0)
            im = Image.new("RGB", (int(job.get("width") or 64) // 8 or 8, int(job.get("height") or 48) // 8 or 6),
                           (seed % 256, (seed // 7) % 256, (seed // 31) % 256))
            buf = io.BytesIO()
            im.save(buf, format="WEBP")
            return buf.getvalue()
        except Exception:
            return _TINY_WEBP


class FluxKleinRenderer:
    """The real engine, from the three facts the plan records (drawing_hand.md, "OWN IMAGE ENGINE COPY"): the text encoder
    runs ONCE per prompt in its own stage and is freed; the worker keeps only transformer + VAE; the VAE is float32 and the
    pipeline runs output_type="latent" and decodes in float32 (the bf16 decode hangs on CPU torch). UNVERIFIED: this file has
    never run it (D-1011: the box is busy with the seat benchmarks). The diffusers calls are all inside render(), so the
    first real run, with real timings, adjusts them in one place."""
    name = "flux2_klein_4b"

    def __init__(self, model_dir: str, threads: int = 8):
        self.model_dir, self.threads, self._pipe = model_dir, threads, None

    def render(self, job: dict) -> bytes:
        import gc
        import io

        import torch
        from diffusers import Flux2KleinPipeline
        torch.set_num_threads(self.threads)
        kw = dict(torch_dtype=torch.bfloat16, local_files_only=True)
        with torch.no_grad():
            t0 = time.time()
            enc = Flux2KleinPipeline.from_pretrained(self.model_dir, transformer=None, vae=None, **kw)     # stage 1: encode
            out = enc.encode_prompt(prompt=job["prompt"], device=torch.device("cpu"))
            embeds = (out[0] if isinstance(out, tuple) else out).cpu()
            del enc
            gc.collect()                                                                                    # the 7.7 GB encoder is freed
            job["encode_ms"] = int((time.time() - t0) * 1000)
            t1 = time.time()
            if self._pipe is None:                                                                          # stage 2: transformer + VAE only
                self._pipe = Flux2KleinPipeline.from_pretrained(self.model_dir, text_encoder=None, tokenizer=None, **kw)
                self._pipe.vae.to(dtype=torch.float32)
            pipe = self._pipe
            latents = pipe(prompt_embeds=embeds, width=int(job["width"]), height=int(job["height"]),
                           num_inference_steps=int(job["steps"]), guidance_scale=1.0, output_type="latent",
                           generator=torch.Generator("cpu").manual_seed(int(job["seed"]))).images
            decoded = pipe.vae.decode(latents.to(torch.float32), return_dict=False)[0]
            img = pipe.image_processor.postprocess(decoded, output_type="pil")[0]
            buf = io.BytesIO()
            img.save(buf, format="WEBP", quality=88)
            job["diffuse_ms"] = int((time.time() - t1) * 1000)
            return buf.getvalue()


def get_renderer():
    """The configured real renderer, or None when no model is configured (then nothing is ever rendered)."""
    cfg = config()
    return FluxKleinRenderer(cfg["model_dir"], cfg["threads"]) if cfg["model_dir"] else None


# ── the worker ──────────────────────────────────────────────────────────────────────────────────────────────────
def claim_next() -> tuple[Path, dict] | None:
    """Oldest queued job, claimed by an atomic rename to .running (a second claimer simply loses the rename)."""
    try:
        files = sorted((p for p in _q().iterdir() if p.suffix == ".json"), key=lambda p: (p.stat().st_mtime_ns, p.name))
    except OSError:
        return None
    for p in files:
        run = p.with_suffix(".running")
        try:
            os.replace(p, run)
        except OSError:
            continue
        job = _read_json(run)
        if job:
            return run, job
        run.with_suffix(".failed").write_text("unreadable job file", encoding="utf-8")
        run.unlink(missing_ok=True)
    return None


def _free_name(stem: str) -> str:
    n, name = 1, stem
    while any((d / f"{name}{x}").exists() for d in (_ART, _arch()) for x in (".webp", ".json")):
        n += 1
        name = f"{stem}_{n}"
    return name


def run_next(renderer) -> dict:
    """Render ONE queued job and file it. {'outcome': 'idle'|'rendered'|'failed', ...}. Never raises."""
    got = claim_next()
    if got is None:
        return {"outcome": "idle"}
    run, job = got
    t0 = time.time()
    try:
        data = renderer.render(job)
        if not data:
            raise ValueError("empty render")
        _ART.mkdir(parents=True, exist_ok=True)
        stem = _free_name(f"{time.strftime('%Y-%m-%d')}_{slug(job.get('subject', ''))}")
        side = {"stem": stem, "file": f"{stem}.webp", "subject": job.get("subject"), "tail": job.get("tail"),
                "tail_source": job.get("tail_source"), "prompt": job.get("prompt"), "seed": job.get("seed"),
                "cycle": job.get("cycle"), "requested_ts": job.get("requested_ts"), "rendered_ts": round(time.time(), 1),
                "render_ms": int((time.time() - t0) * 1000), "width": job.get("width"), "height": job.get("height"),
                "steps": job.get("steps"), "engine": getattr(renderer, "name", "?"), "source": "generated",
                "announced_ts": None, "deleted_at": None}
        for k in ("encode_ms", "diffuse_ms"):
            if k in job:
                side[k] = job[k]
        _write_json(_ART / f"{stem}.json", side)          # sidecar first, the picture last: the picture is the arrival
        _atomic(_ART / f"{stem}.webp", data)
        run.unlink(missing_ok=True)
        _log({"event": "rendered", "id": job.get("id"), "stem": stem, "ms": side["render_ms"], "engine": side["engine"]})
        try:
            from core import image_eye
            image_eye.after_render(_ART / f"{stem}.webp")
        except Exception:
            pass
        try:   # J-5734 (D-0955): founder-side grading row, never reaches him; NASCENCE_DRAWING_GRADE, default off
            from core import drawing_grade
            drawing_grade.after_look(stem)
        except Exception:
            pass
        return {"outcome": "rendered", "stem": stem}
    except Exception as e:                                  # noqa: BLE001 — fail-open: a failed picture is a log row
        try:
            os.replace(run, run.with_suffix(".failed"))
        except OSError:
            pass
        _log({"event": "failed", "id": job.get("id"), "error": f"{type(e).__name__}: {str(e)[:160]}"})
        return {"outcome": "failed", "error": type(e).__name__}


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        try:
            import ctypes
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)      # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return False
            code = ctypes.c_ulong(0)
            ok = ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
            ctypes.windll.kernel32.CloseHandle(h)
            return bool(ok) and code.value == 259                           # STILL_ACTIVE (an exited process with an open handle is not)
        except Exception:
            return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


LOCK_MAX_AGE_S = 6 * 3600.0      # a lock older than this is treated as stale (a reused PID cannot hold it forever)


def worker_alive() -> bool:
    d = _read_json(_q() / "worker.lock")
    if not d or time.time() - float(d.get("ts") or 0) > LOCK_MAX_AGE_S:
        return False
    return _pid_alive(int(d.get("pid") or 0))


def _acquire_lock() -> bool:
    """Take worker.lock atomically (O_EXCL). A lock whose owner is gone (or too old) is removed and taken once."""
    lock = _q() / "worker.lock"
    for _ in range(2):
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            d = _read_json(lock)
            if d.get("pid") == os.getpid():
                return True
            if worker_alive():
                return False
            lock.unlink(missing_ok=True)
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps({"pid": os.getpid(), "ts": round(time.time(), 1)}))
        return True
    return False


def _should_yield() -> bool:
    f = os.environ.get("NASCENCE_IMAGE_YIELD_FILE", "").strip()
    return bool(f) and Path(f).exists()


def worker_main(renderer=None, max_jobs: int | None = None, poll_s: float = 5.0) -> int:
    """Body of the ONE worker process: take the lock, render queued jobs one at a time (waiting while a CPU-lane lab holds
    the yield file), exit when the queue is empty. Returns the number of jobs finished (any outcome)."""
    renderer = renderer or get_renderer()
    if renderer is None or not _writable():
        return 0
    _q().mkdir(parents=True, exist_ok=True)
    lock = _q() / "worker.lock"
    n = 0
    while max_jobs is None or n < max_jobs:
        if not _acquire_lock():
            break
        try:
            for orphan in _q().glob("*.running"):          # a worker killed mid-render left these: run them again
                try:
                    os.replace(orphan, orphan.with_suffix(".json"))
                except OSError:
                    pass
            while max_jobs is None or n < max_jobs:
                if _should_yield():
                    time.sleep(poll_s)
                    continue
                if run_next(renderer)["outcome"] == "idle":
                    break
                n += 1
        finally:
            lock.unlink(missing_ok=True)
        if not any(p.suffix == ".json" for p in _q().iterdir()):     # a job enqueued just before the lock dropped is not stranded
            break
    return n


def ensure_worker(popen=None) -> bool:
    """Start the worker if there is work, a real renderer is configured and none is running. Low priority, no window,
    detached from Du's own console. True if one was started. Never raises."""
    try:
        if not render_enabled() or queue_depth() == 0 or not config()["model_dir"] or worker_alive():
            return False
        popen = popen or _POPEN
        cmd = [config()["python"], "-m", "core.image_engine", "--worker"]
        flags = 0
        if os.name == "nt":
            flags = 0x00004000 | 0x08000000 | 0x00000200      # BELOW_NORMAL_PRIORITY | CREATE_NO_WINDOW | NEW_PROCESS_GROUP
        popen(cmd, cwd=str(Path(__file__).parent.parent), creationflags=flags, stdin=subprocess.DEVNULL,
              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
        _log({"event": "worker_started"})
        return True
    except Exception:
        return False


# ── his pictures: arrival, the desk, discard ────────────────────────────────────────────────────────────────────
_PIC_CACHE: dict = {}    # J-4998: {(art dir, file name): ((mtime_ns, size), parsed sidecar)} -- a re-parse only when a file changed


def pictures(include_deleted: bool = False) -> list[dict]:
    """Sidecars of the pictures that exist (a sidecar whose .webp is absent is not one yet), oldest first.
    J-4998: one scandir per call (names + stat), a sidecar re-read only when its mtime/size changed -- the old full
    parse of every *.json (eye records too) per scene tick was O(n) JSON reads (225 ms at 500 pictures, measured)."""
    out = []
    try:
        names, jsons = set(), []
        with os.scandir(_ART) as it:
            for e in it:
                if e.name.endswith(".webp"):
                    names.add(e.name)
                elif e.name.endswith(".json"):
                    jsons.append(e)
        live = set()
        for e in sorted(jsons, key=lambda x: x.name):
            key = (str(_ART), e.name)
            live.add(key)
            try:
                st = e.stat()
                sig = (st.st_mtime_ns, st.st_size)
            except OSError:
                continue
            hit = _PIC_CACHE.get(key)
            if hit and hit[0] == sig:
                d = hit[1]
            else:
                d = _read_json(Path(e.path))
                _PIC_CACHE[key] = (sig, d)
            if d.get("stem") and f"{d['stem']}.webp" in names and (include_deleted or not d.get("deleted_at")):
                out.append(dict(d))
        for k in [k for k in _PIC_CACHE if k[0] == str(_ART) and k not in live]:
            _PIC_CACHE.pop(k, None)
    except OSError:
        pass
    return sorted(out, key=lambda d: d.get("rendered_ts") or 0)


def _shown(subject: str) -> str:
    return " ".join((subject or "").split())[:SUBJECT_SHOWN_CAP]


def scene_clause() -> str:
    """One sentence for the study's scene line: a picture that has just arrived stays mentioned for PULSE_S, then only a look
    at the desk shows it. '' for nothing / a non-live process. His own subject words, no caption, no grade."""
    try:
        if not _ART.exists() or not _writable():
            return ""
        now = time.time()
        for d in reversed(pictures()):
            ts = d.get("announced_ts")
            if ts is None:
                d["announced_ts"] = now
                _write_json(_ART / f"{d['stem']}.json", d)
                _log({"event": "arrived", "stem": d["stem"]})
                ts = now
            if now - float(ts) < PULSE_S:
                sub = _shown(d.get("subject"))
                return f"A picture you made lies on the desk: {sub}." if sub else "A picture you made lies on the desk."
        return ""
    except Exception:
        return ""


def desk_tail() -> str:
    """Appended to a deliberate look at the desk: the pictures there (up to three, newest last), in his own words; for the
    newest, what he saw looking at it when the eye is live (his own impression; no grade). '' when there are none."""
    try:
        if not _ART.exists():
            return ""
        pics = pictures()[-3:]
        if not pics:
            return ""
        parts = [f" A picture you made of {_shown(d.get('subject'))} lies there." for d in pics]
        try:
            from core import image_eye
            imp = image_eye.impression(_ART, pics[-1]["stem"])
            if imp:
                parts.append(f" Looking at it, you see: {imp}")
        except Exception:
            pass
        return "".join(parts)
    except Exception:
        return ""


def discard(stem: str, now: float | None = None) -> dict:
    """D-0958: HIS own picture only. Sets deleted_at in the sidecar, moves the picture (and any eye record) to
    data/art/_archive/ where the founder can read it. Never unlinks. {'ok': bool, ...}."""
    try:
        if not _writable() or not re.fullmatch(r"[\w.-]+", stem or ""):
            return {"ok": False, "reason": "refused"}
        side = _ART / f"{stem}.json"
        d = _read_json(side)
        if not d.get("stem") or d.get("deleted_at"):
            return {"ok": False, "reason": "no_such_picture"}
        d["deleted_at"] = now or round(time.time(), 1)
        _arch().mkdir(parents=True, exist_ok=True)
        _write_json(side, d)
        for suffix in (".webp", ".json", ".eye.json"):
            src = _ART / f"{stem}{suffix}"
            if src.exists():
                os.replace(src, _arch() / src.name)
        _log({"event": "discarded", "stem": stem})
        return {"ok": True}
    except Exception:
        return {"ok": False, "reason": "error"}


def status() -> dict:
    return {"render": render_enabled(), "queued": queue_depth(), "worker": worker_alive(),
            "model_configured": bool(config()["model_dir"]), "pictures": len(pictures())}


if __name__ == "__main__":
    if "--worker" in sys.argv:
        profile.mark_live()                       # the worker writes only under data/art; same fence as the live process
        sys.exit(0 if worker_main() >= 0 else 1)
