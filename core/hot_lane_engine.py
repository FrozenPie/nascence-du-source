"""Which engine serves the hot lane (:11433): "llama" (llama.cpp llama-server) or "ollama". D-1422, J-5682.

ONE SOURCE OF TRUTH for three readers that must always agree, or the hot lane is dead (llama payloads sent to an
ollama server, or the reverse):
  - core/model_client.py   (which request shape to send)
  - scripts/supervisor.py  (which server to start and watch on :11433)
  - scripts/launch_servers.ps1 (Control Panel [1]/[2]; reads the same file by hand, same rule)

The switch is the one-line file  data/hot_lane_engine.txt  whose first word is "llama". File absent, empty or any
other word means ollama. REVERT = delete that file (or write "ollama"), then restart the supervisor
(scripts/start_supervisor_detached.ps1) and Du.

The answer is LATCHED at first read in each process, so a file edited while Du or the supervisor is running cannot
make one of them switch alone; both change only at their next start. The one exception is env NASCENCE_HOT_LLAMA
(1/true/on/yes or 0/false/off/no), which wins over the file when set and is read every call: it exists for tests and
lab runs, and is not set by any launcher.
"""
from __future__ import annotations

import os
from pathlib import Path

ENGINE_FILE = Path(__file__).resolve().parent.parent / "data" / "hot_lane_engine.txt"
_TRUE = ("1", "true", "on", "yes")
_FALSE = ("0", "false", "off", "no")
_latched: str | None = None


def _read_file() -> str:
    try:
        words = ENGINE_FILE.read_text(encoding="utf-8").split()
        return "llama" if words and words[0].strip().lower() == "llama" else "ollama"
    except Exception:
        return "ollama"


def engine() -> str:
    """"llama" or "ollama"."""
    global _latched
    env = os.environ.get("NASCENCE_HOT_LLAMA", "").strip().lower()
    if env in _TRUE:
        return "llama"
    if env in _FALSE:
        return "ollama"
    if _latched is None:
        _latched = _read_file()
    return _latched


def is_llama() -> bool:
    return engine() == "llama"


def lane_self_check(port: int = 11433, timeout: float = 3.0) -> str:
    """Ask the live lane which kind of server it is and compare with engine(). Returns a one-line verdict and logs an
    ERROR when they disagree. llama-server answers /health and not /api/tags; ollama the reverse. Never raises."""
    import logging
    import urllib.request
    log = logging.getLogger("hot_lane_engine")

    def _ok(path: str) -> bool:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=timeout) as r:
                return r.status == 200
        except Exception:
            return False
    try:
        want = engine()
        has_tags, has_health = _ok("/api/tags"), _ok("/health")
        if not has_tags and not has_health:
            msg = f"hot lane :{port} not answering (/api/tags and /health both failed); configured engine={want}"
            log.warning(msg)
            return msg
        seen = "ollama" if has_tags else "llama"
        if seen != want:
            msg = (f"HOT LANE ENGINE MISMATCH: data/hot_lane_engine.txt / env says {want} but :{port} answers like "
                   f"{seen} (/api/tags={has_tags}, /health={has_health}). Every hot-lane call will fail. Fix: make the "
                   f"switch and the running server agree, restart via scripts/start_supervisor_detached.ps1")
            log.error(msg)
            return msg
        return f"hot lane engine ok: {want}"
    except Exception as exc:
        return f"self-check failed: {exc}"
