"""Nascence — THE EYE, Stage 1 "first sight" (docs/staged/drawing_hand.md Phase 2 and "Founder direction on the eye";
F-5498, D-0955/D-0956 direction; D-1011). An image goes in; his own impression in words comes out; NO grade, NO score,
no readout.

THREE LAYERS, stored separately in data/art/<stem>.eye.json (the plan's Stage 1 rule; a later interpretation never rewrites
the observation):
  observation        the image (its file, sha256, size), the time, the source ("generated" = a render of his own words, kept
                     distinguishable from an outside "photograph": the closed-loop caveat)
  perceptual_record  the observer's description in words (the model, the prompt id, the text)
  interpretation     HIS reading of it. Empty here: only his own later thought could fill it, and this module never writes
                     one for him.

FLAG  NASCENCE_EYE   unset/0 = OFF (default): nothing is read, called or written.
                     shadow = log the would-be call to data/eye_log.jsonl and store nothing (no model call, no image sent).
                     1/on/live = look, store the record. Read at call time.
SEAT (one setting):
  NASCENCE_EYE_SEAT   a lane name from core.schema.SERVE_CHAINS or an http(s) URL; default "hot" (his own Self model
                      qwen3.5:9b is the plan's primary observer, vision-capable). A second family as a decoupled
                      comparison, in shadow only, is a later step.
  NASCENCE_EYE_MODEL  optional model tag override.
  Since J-5864 the hot lane is llama-server with no vision projector: a live look on that seat makes no call and logs one
  "skipped" row (J-5914). A seat on an ollama-native vision lane works as before.
  2026-12-11 (founder): the launcher now points the seat at the 26B on :11442 (vision projector, data/eye_engine.txt
  "qwen" restores the ollama below).
  J-5924: the launcher points the seat at a CPU-only ollama on :11446 with qwen3.5:9b (supervisor "eye_ollama"). Measured
  there on two stored renders: 15-17 s a look including the model load, about 7.5 GB RAM while looking, GPU untouched.

HOW IT REACHES HIM: only as a consequence in his world: image_engine.desk_tail() adds the newest picture's impression to a
deliberate look at the desk. It is never put in a prompt as a report, never graded, never shown as a gauge. Any
perceptual-signature table would be a founder-side instrument and is not built here.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import time
from pathlib import Path

from core import profile
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send

_DATA = Path(__file__).parent.parent / "data"
_ART = _DATA / "art"
_LOG = _DATA / "eye_log.jsonl"

MIN_CHARS = 20

# The one new prompt site (P-… in docs/prompt_registry.jsonl). No scoring question is asked, on purpose.
PROMPT_GENERATED = ("This is a picture that you made. Say in two or three plain sentences what you see in it, in your own "
                    "voice: what is shown and how it looks. Describe it; do not judge it.")
PROMPT_PHOTOGRAPH = ("This is a photograph. Say in two or three plain sentences what you see in it, in your own voice: "
                     "what is shown and how it looks. Describe it; do not judge it.")


def mode() -> str:
    v = os.environ.get("NASCENCE_EYE", "").strip().lower()
    if v == "shadow":
        return "shadow"
    if v in ("1", "true", "on", "yes", "live"):
        return "live"
    return "off"


def seat() -> tuple[str, str]:
    """(base_url, model). ('', '') = no usable seat. Env wins; default lane 'hot'."""
    name = (os.environ.get("NASCENCE_EYE_SEAT", "") or "hot").strip()
    model = os.environ.get("NASCENCE_EYE_MODEL", "").strip()
    if name.lower().startswith(("http://", "https://")):
        url = name
    else:
        try:
            from core.schema import SERVE_CHAINS
            chain = SERVE_CHAINS.get(name) or []
            url = chain[0] if chain else ""
        except Exception:
            url = ""
    if url and not model:
        try:
            from core.model_client import _model_for
            model = _model_for(url)
        except Exception:
            model = ""
    return url, model


NO_PROJECTOR = "hot lane is llama-server with no vision projector (--mmproj); no call made"


def _blind_seat(url: str) -> bool:
    """J-5914: True when the seat is the hot lane served by llama-server. It is launched with no --mmproj and has no
    /api/chat, so a look can only fail (and count against the lane's breaker). Fail-open: False."""
    try:
        from core.model_client import _hot_llama_on
        return _hot_llama_on(url)
    except Exception:
        return False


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
            f.write(json.dumps({"ts": round(time.time(), 1), "mode": mode(), **rec}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _clean(text: str) -> str:
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S | re.I).strip()
    t = re.sub(r"\s+", " ", t)
    return t  # whole: the description is model-read text (J-5768); num_predict bounds the reply


def _post_args(prompt: str, image_b64: str, base_url: str, model: str) -> dict:
    """session.post keywords for one look. On :11442 (the 26B with its projector) the picture goes as an OpenAI image
    part, re-encoded to PNG first when it is not PNG or JPEG: llama-server cannot read the webp his renders are."""
    from core import dreamer_engine as _dreamer
    if not _dreamer.serves_llama(base_url):
        return {"url": f"{base_url}/api/chat", "json": {"model": model, "stream": False, "think": False,
                "messages": [{"role": "user", "content": prompt, "images": [image_b64]}],
                "options": {"temperature": 0.3, "num_predict": 160}}}
    raw = base64.b64decode(image_b64)
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "png"
    elif raw[:2] == b"\xff\xd8":
        mime = "jpeg"
    else:
        import io
        from PIL import Image
        out = io.BytesIO()
        Image.open(io.BytesIO(raw)).save(out, "PNG")
        mime, image_b64 = "png", base64.b64encode(out.getvalue()).decode("ascii")
    return {"url": f"{base_url}/v1/chat/completions", "json": {"model": model, "stream": False, "max_tokens": 160, "temperature": 0.3,
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{image_b64}"}}]}]}}


async def attempt_look(image_b64: str, source: str, base_url: str, model: str, timeout: int = 300) -> str:
    """The only model call in this module: one image to a vision-capable ollama-native lane (/api/chat with `images`),
    think off, a short answer. Returns the raw text; every failure is the caller's to catch."""
    import aiohttp
    prompt = PROMPT_GENERATED if source == "generated" else PROMPT_PHOTOGRAPH
    from core import dreamer_engine as _dreamer
    timeout = _dreamer.call_timeout(base_url, timeout)       # a look may wait behind a dream on :11442
    # J-4998 (D-1004's defeater needs this measured): the call goes through the same lane breaker and writes the same
    # data/llm_latency.jsonl row every other model call does (caller label image_eye:look). Fail-open: a telemetry or breaker
    # error never changes the result.
    import asyncio
    from core import model_client as mc
    t0 = time.monotonic()
    ok = False
    gate = "go"
    try:
        gate = mc._breaker_gate(base_url, [])
    except Exception:
        pass
    try:
        _pcp.observe_payload({"model": model, "messages": [{"role": "user", "content": prompt}]}, base_url)
        async with aiohttp.ClientSession() as session:
            async with session.post(**_post_args(prompt, image_b64, base_url, model), timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
                resp.raise_for_status()
                data = await resp.json()
        ok = True
        try:
            mc._breaker_success(base_url)
        except Exception:
            pass
        data = _dreamer.chat_reply(data)
        return (data.get("message") or {}).get("content") or ""
    except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
        try:
            mc._breaker_failure(base_url, isinstance(exc, asyncio.TimeoutError), timeout, gate == "probe")
        except Exception:
            pass
        raise
    finally:
        if gate == "probe":
            try:
                mc._breaker_release_probe(base_url)
            except Exception:
                pass
        try:
            from core import telemetry
            telemetry.log_llm_latency(model, base_url, "image_eye:look", time.monotonic() - t0, ok,   # the seat's own model
                                      think=False, fn="image_eye.attempt_look")
        except Exception:
            pass


def look_at(image_path: Path, source: str = "generated", post=None) -> dict | None:
    """Look at one image. OFF -> None. SHADOW -> logs the would-be call, returns None, stores nothing, sends nothing.
    LIVE -> one call, then the three-layer record is written beside the image and returned. Never raises. `post` is an
    injectable coroutine function with attempt_look's signature (tests)."""
    try:
        m = mode()
        if m == "off":
            return None
        image_path = Path(image_path)
        url, model = seat()
        if m == "shadow":
            if _writable():
                _log({"event": "would_look", "image": image_path.name, "source": source, "seat": url, "model": model,
                      "prompt": PROMPT_GENERATED if source == "generated" else PROMPT_PHOTOGRAPH})
            return None
        if not _writable() or not url or not image_path.exists():
            _log({"event": "skipped", "image": image_path.name, "why": "no_seat" if not url else "not_writable_or_missing"})
            return None
        if _blind_seat(url):
            _log({"event": "skipped", "image": image_path.name, "why": NO_PROJECTOR})
            return None
        raw = image_path.read_bytes()
        import asyncio
        t0 = time.time()
        text = _clean(asyncio.run((post or attempt_look)(base64.b64encode(raw).decode("ascii"), source, url, model)))
        if len(text) < MIN_CHARS:
            _log({"event": "unusable", "image": image_path.name, "chars": len(text)})
            return None
        rec = {"observation": {"image": image_path.name, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                               "time": round(time.time(), 1), "source": source},
               "perceptual_record": {"text": text, "observer": model, "prompt": "generated" if source == "generated" else "photograph",
                                     "ms": int((time.time() - t0) * 1000)},
               "interpretation": {"text": "", "by": "du"}}
        out = image_path.with_name(image_path.stem + ".eye.json")
        tmp = out.with_name(out.name + ".tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        from core.store_persist import fsync_replace; fsync_replace(tmp, out)
        _log({"event": "looked", "image": image_path.name, "ms": rec["perceptual_record"]["ms"], "chars": len(text)})
        return rec
    except Exception as e:                                  # noqa: BLE001 — fail-open: a missed look is a log row
        _log({"event": "failed", "error": f"{type(e).__name__}: {str(e)[:160]}"})
        return None


def after_render(image_path: Path) -> None:
    """Called by the engine worker once a picture is filed: look at it when the eye is live/shadow. A render is always source
    'generated'."""
    if mode() != "off":
        look_at(image_path, "generated")


def impression(art_dir: Path, stem: str) -> str:
    """The perceptual-record text for one picture, '' when none or the eye is not live. Read-only."""
    try:
        if mode() != "live":
            return ""
        d = json.loads((Path(art_dir) / f"{stem}.eye.json").read_text(encoding="utf-8"))
        return str((d.get("perceptual_record") or {}).get("text") or "")
    except Exception:
        return ""
