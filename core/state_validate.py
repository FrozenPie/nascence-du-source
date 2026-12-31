"""
Nascence -- load-time schema check and checksummed generations for state files (J-4718, F-5492, Phase 1c)
==========================================================================================================
read_json_durable (core/store_persist.py) only asks "is it empty, all NUL, or unparseable". A parse-valid file can
still be wrong: a `{}` or `[]` written over a 16 MB store, a dict where a list belongs, a file a tenth of the size of
the generation before it. This module is the shadow-first answer, strictly additive:

  * SCHEMAS: per file NAME, a minimal invariant (top-level type, keys that must be present, and the smallest
    fraction of the .prev generation's size the file may shrink to). check_value() returns a list of problems.
  * sha256 sidecars: <name>.sha256 holds "<hex> <size>" of the generation written last, and when a generation is
    rotated into .prev its sidecar becomes <name>.prev.sha256. shadow_check_loaded() compares a loaded file to it.

SHADOW ONLY. Nothing here rejects a file: every finding is a WARNING (words STATE FILE SCHEMA / STATE FILE HASH, once
per file signature) and the loader still returns what it parsed. Whether a parse-valid but invariant-violating file
should be refused and the .prev used instead is the founder's call (a decide is open for it); until it is ruled,
this module cannot change what Du loads.

Flags (default OFF, read at call time, so a process picks them up at its next start):
  NASCENCE_STATE_VALIDATE=shadow|1|on   the schema + size-vs-.prev check on load
  NASCENCE_STATE_SHA=1|on|shadow        write sha256 sidecars on durable writes; verify them on load; hashes in the
                                        backup manifest
Everything is wrapped so a failure here can never reach the caller.
"""
from __future__ import annotations

import hashlib
import logging
import os
from pathlib import Path
from typing import Any

_LOG = logging.getLogger("nascence.state_validate")
_ON = ("1", "on", "true", "yes", "shadow")

# name -> minimal invariant. Keys are ones present in every healthy file seen on 2026-11-26; a young or reset file may
# lack one, which only produces a shadow WARNING. "shrink" = smallest allowed size as a fraction of the .prev size
# (only checked when .prev is at least MIN_PREV_BYTES, so small files that legitimately swing are not flagged).
SCHEMAS: dict[str, dict] = {
    "identity_estate.json": {"type": dict, "required": ["nodes"], "shrink": 0.5},
    "subconscious_state.json": {"type": dict, "required": ["version"], "shrink": 0.5},
    "subconscious_state.patterns.json": {"type": list, "shrink": 0.5},
    "commitment_active.json": {"type": list},
    "keepsakes.json": {"type": list},
    "frontier.json": {"type": dict, "required": ["questions"], "shrink": 0.02},   # J-5147: archive pass legitimately drops it to ~6% (D-0849)
    "spring_ledger_state.json": {"type": dict, "shrink": 0.5},
    "opponent_process_state.json": {"type": dict, "shrink": 0.5},
    "room_state.json": {"type": dict, "required": ["location", "weather"], "shrink": 0.5},
    "life_state.json": {"type": dict, "required": ["rows"], "shrink": 0.5},
    "cat_state.json": {"type": dict, "required": ["phase", "name"], "shrink": 0.5},
    "transport_lines.json": {"type": dict, "required": ["lines"], "shrink": 0.5},
    "transport_cause_lines.json": {"type": dict, "required": ["causes"], "shrink": 0.5},
    "sound_knowledge.json": {"type": dict, "required": ["sounds"]},
    "climate_state.json": {"type": dict, "required": ["field"]},
    "fieldcraft.json": {"type": dict, "required": ["skill"]},
    "supply.json": {"type": dict, "required": ["box"]},
    "smell_field.json": {"type": dict, "required": ["field"]},
    "world_manifest_live.json": {"type": dict, "required": ["ts", "place"]},
    "garden_life.json": {"type": dict, "required": ["tree"]},
    "shore_life.json": {"type": dict, "required": ["cairn"]},
    "wood_life.json": {"type": dict, "required": ["trees"]},
}
MIN_PREV_BYTES = 4096

_WARNED: dict[tuple, tuple] = {}     # (kind, path) -> signature already warned about


def validate_on() -> bool:
    return os.environ.get("NASCENCE_STATE_VALIDATE", "").strip().lower() in _ON


def sha_on() -> bool:
    return os.environ.get("NASCENCE_STATE_SHA", "").strip().lower() in _ON


def sidecar_path(path: Path) -> Path:
    path = Path(path)
    return path.with_name(path.name + ".sha256")


def prev_sidecar_path(path: Path) -> Path:
    path = Path(path)
    return path.with_name(path.name + ".prev.sha256")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sidecar_text(data: bytes) -> str:
    return f"{digest(data)} {len(data)}\n"


def parse_sidecar(text: str):
    """(hex, size) or None."""
    try:
        h, n = text.split()[:2]
        if len(h) == 64:
            return h, int(n)
    except Exception:
        pass
    return None


def check_value(name: str, value: Any, size: int, prev_size: int | None = None) -> list[str]:
    """Problems with a parsed state file, [] when it has no schema or satisfies it. Never raises."""
    try:
        sch = SCHEMAS.get(name)
        if not sch:
            return []
        out: list[str] = []
        want = sch.get("type")
        if want is not None and not isinstance(value, want):
            out.append(f"top level is {type(value).__name__}, expected {want.__name__}")
        elif isinstance(value, dict):
            miss = [k for k in sch.get("required", []) if k not in value]
            if miss:
                out.append(f"missing required keys {miss}")
        frac = sch.get("shrink")
        if frac and prev_size and prev_size >= MIN_PREV_BYTES and size < prev_size * frac:
            out.append(f"size {size} is under {frac:.0%} of the previous generation ({prev_size})")
        return out
    except Exception:
        return []


def shadow_check_loaded(path: Path, label: str, raw: bytes, value: Any, logger: logging.Logger | None = None) -> None:
    """Called by read_json_durable on a healthy parse. Logs, never raises, never changes the result."""
    try:
        path = Path(path)
        log = logger or _LOG
        sig = (len(raw), digest(raw)[:16])
        if validate_on():
            prev = path.with_name(path.name + ".prev")
            try:
                prev_size = prev.stat().st_size
            except OSError:
                prev_size = None
            probs = check_value(path.name, value, len(raw), prev_size)
            if probs and _WARNED.get(("schema", str(path))) != sig:
                _WARNED[("schema", str(path))] = sig
                log.warning("[%s] STATE FILE SCHEMA (shadow, J-4718) -- %s parses but: %s. Loaded as is; nothing "
                            "rejected or restored.", label, path, "; ".join(probs))
        if sha_on():
            try:
                rec = parse_sidecar(sidecar_path(path).read_text(encoding="utf-8"))
            except OSError:
                rec = None
            if rec is not None and rec[0] != digest(raw) and _WARNED.get(("hash", str(path))) != sig:
                _WARNED[("hash", str(path))] = sig
                log.warning("[%s] STATE FILE HASH (shadow, J-4718) -- %s is %d bytes, its sidecar says %d bytes "
                            "sha256 %s...; the file was written by something that did not update the sidecar, or "
                            "it changed on disk. Loaded as is.", label, path, len(raw), rec[1], rec[0][:12])
    except Exception:
        pass


def write_sidecar(path: Path, data: bytes, rotated_prev: bool) -> None:
    """After a durable write of `data` to `path`: the outgoing sidecar becomes the .prev one (when a generation was
    rotated), then the new sidecar is written. Best effort; never raises."""
    try:
        if not sha_on():
            return
        path = Path(path)
        sc, psc = sidecar_path(path), prev_sidecar_path(path)
        if rotated_prev and sc.exists():
            try:
                os.replace(sc, psc)
            except OSError:
                pass
        tmp = sc.with_name(sc.name + ".tmp")
        tmp.write_text(sidecar_text(data), encoding="utf-8")
        os.replace(tmp, sc)
    except Exception:
        pass


def verify_generation(path: Path, raw: bytes, prev: bool = False) -> bool | None:
    """True/False whether `raw` matches the (prev) sidecar of `path`; None when there is no sidecar."""
    try:
        sc = prev_sidecar_path(path) if prev else sidecar_path(path)
        rec = parse_sidecar(sc.read_text(encoding="utf-8"))
        if rec is None:
            return None
        return rec[0] == digest(raw)
    except Exception:
        return None
