"""prompt_manager P0 widening (J-5693, D-1487 option 1): one hash-only provenance row per model call.

`core.prompt_budget.observe_assembly` covers only the idle thought. `observe_call` is called once from
`core.model_client.call_node`, and `observe_payload` once before each raw post (J-6157, F-7180: the senders that do
not go through call_node), so every station gets a row naming the
job (the same `module:line(Class)` label as the HUD call log), the SHA-256 of the whole rendered request (system and
user, as submitted before any cap), its sizes, lane, model and whether `_cap_prompt` would have cut it.

RECORD ONLY, founder-side, behind flow switch `prompt_call_provenance` (default OFF). It stores no prompt text and
nothing reads it; it cannot cut, change or delay a prompt, and any failure is swallowed. Rows go to
data/prompt_call_provenance.jsonl (rotated at 10 MB, one backup). The write goes through profile.guard_path.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import OrderedDict
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "data"
_FILE = _DATA / "prompt_call_provenance.jsonl"     # tests monkeypatch this
_MAX_BYTES = 10 * 1024 * 1024
_CHECK_EVERY = 200
_appends = 0
_NOTES: "OrderedDict[str, dict]" = OrderedDict()   # assembly hash -> what core.prompt_budget saw of it (J-6198)
_NOTES_KEPT = 32


def _assembly_hash(system_prompt: str, user_prompt: str) -> str:
    sysb = (system_prompt or "").encode("utf-8", "replace")
    usrb = (user_prompt or "").encode("utf-8", "replace")
    return hashlib.sha256(sysb + b"\x1f" + usrb).hexdigest()[:16]


def note_assembly(system_prompt: str, user_prompt: str, extra: dict) -> None:
    """Keep what the assembler knows about a prompt (cycle, Table lines) for the call row with the same hash.
    Memory only, the last few; never raises."""
    try:
        key = _assembly_hash(system_prompt, user_prompt)
        _NOTES[key] = dict(extra)
        _NOTES.move_to_end(key)
        while len(_NOTES) > _NOTES_KEPT:
            _NOTES.popitem(last=False)
    except Exception:
        pass


def _node_class(depth: int = 12) -> str:
    """Class name of the node whose NodeBase method is on the stack, or "". Never raises."""
    try:
        import sys
        f = sys._getframe(1)
        for _ in range(depth):
            if f is None:
                return ""
            if f.f_code.co_filename.endswith("node_base.py") and "self" in f.f_locals:
                return type(f.f_locals["self"]).__name__
            f = f.f_back
    except Exception:
        pass
    return ""


def observe_call(system_prompt: str, user_prompt: str, delivered_chars: int, base_url: str = "",
                 caller: str = "", model: str = "", num_ctx=None, fn: str = "", params: dict | None = None) -> None:
    """Append one hash-only row. Returns None, never raises, does nothing while the switch is off."""
    global _appends
    try:
        from core import flow_switch
        if not flow_switch.on("prompt_call_provenance"):
            return
        from core import profile
        path = profile.guard_path(_FILE)
        sysb = (system_prompt or "").encode("utf-8", "replace")
        usrb = (user_prompt or "").encode("utf-8", "replace")
        rec = {"ts": round(time.time(), 1), "caller": caller or "?", "fn": fn or None,
               "assembly_sha256": _assembly_hash(system_prompt, user_prompt),
               "system_sha256": hashlib.sha256(sysb).hexdigest()[:16] if sysb else None,
               "user_sha256": hashlib.sha256(usrb).hexdigest()[:16],
               "chars_system": len(system_prompt or ""), "chars_user": len(user_prompt or ""),
               "chars_delivered": delivered_chars, "lane": base_url or None, "model": model or None,
               "num_ctx": num_ctx}
        if (fn or "").startswith("NodeBase."):     # J-6197: every node station shares one sending function
            node = _node_class()
            if node:
                rec["node"] = node
        if params:
            # execution fingerprint (plan 6.2): the same words to the same model on the same lane with the same
            # sampling. The model is its name; the lanes give no digest without a request of their own.
            rec.update(params)
            rec["execution_sha256"] = hashlib.sha256(json.dumps(
                [rec["assembly_sha256"], rec["model"], rec["lane"], num_ctx, params], sort_keys=True,
                default=str).encode("utf-8")).hexdigest()[:16]
        rec.update(_NOTES.get(rec["assembly_sha256"]) or {})
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        _appends += 1
        if _appends >= _CHECK_EVERY:
            _appends = 0
            try:
                if path.stat().st_size > _MAX_BYTES:
                    import os
                    os.replace(path, path.with_suffix(".jsonl.1"))
            except Exception:
                pass
    except Exception:
        pass


def _text(content) -> str:
    """The text of one message: a string, or the text parts of an OpenAI-style list (pictures are not hashed)."""
    if isinstance(content, list):
        return "\n".join(str(p.get("text") or "") for p in content if isinstance(p, dict) and p.get("type") == "text")
    return str(content or "")


def observe_payload(payload: dict, url: str = "", outer: tuple = ()) -> None:
    """One `observe_call` row for a sender that posts its own payload. Call it right before the post. The label is the
    same one the station's llm_latency row carries: RAW_HTTP_CALLER when an entry point has set it (judge_panel
    rule/rule_detail), else the first frame outside `outer` (a shared primitive names its caller), else the sending
    frame. The hash is of the text as submitted, before numbers are hidden. Returns None, never raises."""
    try:
        from core import flow_switch
        if not flow_switch.on("prompt_call_provenance"):
            return
        from core import model_client, telemetry
        caller, fn = telemetry.RAW_HTTP_CALLER.get() or ("", "")
        if not caller:
            caller, fn = telemetry.caller_outside(__name__, *outer)
        if not caller:
            f = sys._getframe(1)
            caller = f"{f.f_globals.get('__name__', '')}:{f.f_lineno}"
            fn = getattr(f.f_code, "co_qualname", "") or f.f_code.co_name
        msgs = payload.get("messages") or []
        system = "\n".join(_text(m.get("content")) for m in msgs if m.get("role") == "system")
        user = "\n".join(_text(m.get("content")) for m in msgs if m.get("role") != "system")
        opts = payload.get("options") or {}
        params = {"temperature": opts.get("temperature", payload.get("temperature")),
                  "max_tokens": opts.get("num_predict", payload.get("max_tokens")),
                  "json_mode": bool(payload.get("format") or payload.get("response_format")),
                  "think": payload.get("think"), "grammar": None}
        observe_call(system, user, len(user), url, caller, model_client._telemetry_model(url, payload.get("model")),
                     opts.get("num_ctx"), fn, params)
    except Exception:
        pass
