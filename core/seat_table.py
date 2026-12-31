"""Seat table (plan prompt_seat_routing): P0 map (J-5276) + P1 resolver and lints (J-5699). READ-ONLY.

Maps every registered prompt (docs/prompt_registry.jsonl) to the seat(s) it uses TODAY, derived from the
registry's own `lane` text and the live `core.schema.SERVE_CHAINS`. Every generated row is mode "inherit".
The live call path imports this module only when flow switch `seat_resolver` is on, and then only a hand-written
`live` row in data/prompt_seat_table.json (absent by default) can move a call. It sends no prompt and writes nothing.

Public:
  build_table(registry_path=None) -> {prompt_id: {seats, ports, mode, keys, status}}
  seat_of(prompt_id, table=None)  -> ordered list of ports (first healthy wins) or []
  replay(calls_path, table=None)  -> report dict (mismatches, unmapped, counts)
The replay opens data/llm_calls.jsonl for reading only.
"""
from __future__ import annotations

import json
import logging
import os
import re

from core import dreamer_engine as _dreamer

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(_ROOT, "docs", "prompt_registry.jsonl")
CALLS = os.path.join(_ROOT, "data", "llm_calls.jsonl")
logger = logging.getLogger("nascence.seat_table")

_PORT_RE = re.compile(r"(?<![\d.])(1\d{4})(?!\d)")
# Lane words that mean a SERVE_CHAINS entry when the text names no port.
_WORD_CHAIN = (("judge_mixtral", "judge_mixtral"), ("judge_panel", "judge_panel"), ("hot", "hot"))


def _port_of(url: str) -> str:
    m = re.search(r":(\d{4,5})\b", url or "")
    return m.group(1) if m else ""


def _chain_ports(name: str) -> list:
    try:
        from core.schema import SERVE_CHAINS
        return [_port_of(u) for u in SERVE_CHAINS.get(name, [])]
    except Exception:
        return []


def _ports_from_lane(lane: str) -> list:
    """Ordered distinct ports named in the registry lane text; if none, try a SERVE_CHAINS word."""
    seen = []
    for p in _PORT_RE.findall(lane or ""):
        if p not in seen:
            seen.append(p)
    low0 = (lane or "").lower()
    if seen:
        # Failover/live-chain ports the code really uses for the lane words named (SERVE_CHAINS is today's truth).
        if "background" in low0 and "never spills" not in low0:
            seen += [p for p in _chain_ports("background") if p not in seen]
        if "mixtral" in low0:
            seen += [p for p in _chain_ports("judge_mixtral") if p not in seen]
        return seen
    low = (lane or "").lower()
    for word, chain in _WORD_CHAIN:
        if word in low:
            return _chain_ports(chain)
    return []


# Caller labels in llm_calls.jsonl that are not module paths -> the registry module they stand for.
_LABEL_MODULE = {"judge_panel": "core.judge_panel", "judge_panel.curiosity_prefire": "core.judge_panel",
                 "left_lane": "core.left_lane", "lane2": "core.lane2"}

# Registry lane text that disagrees with what the code serves (found by the replay, J-5276). Reported as
# drift, never silently allowed into the table: prompt id -> (port actually served, why).
KNOWN_DRIFT: dict = {}   # empty since J-5330 (P-0049 lane text fixed in the registry)


def _norm_key(key: str) -> tuple:
    mod, _, q = key.partition(":")
    return mod, q.split("#", 1)[0]


def build_table(registry_path: str | None = None) -> dict:
    table = {}
    with open(registry_path or REGISTRY, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            ports = _ports_from_lane(r.get("lane", ""))
            table[r["id"]] = {
                "seats": ports[:],
                "ports": ports,
                "mode": "inherit",
                "keys": [_norm_key(k) for k in r.get("keys", [])],
                "status": r.get("status", ""),
                "kind": r.get("kind", ""),
                "lane_text": r.get("lane", ""),
            }
    return table


def seat_of(prompt_id: str, table: dict | None = None) -> list:
    t = table if table is not None else build_table()
    return list((t.get(prompt_id) or {}).get("seats", []))


def _candidates(table: dict, module: str, fn) -> list:
    out = []
    for pid, row in table.items():
        for mod, q in row["keys"]:
            if mod != module:
                continue
            if not fn or not q or q == fn or q.endswith(fn) or fn.endswith(q) or q.split(".")[-1] == fn.split(".")[-1]:
                out.append(pid)
                break
    return out


def replay(calls_path: str | None = None, table: dict | None = None, limit: int = 0) -> dict:
    """Check each logged call's served port against its prompt's table seats. Read-only."""
    t = table if table is not None else build_table()
    rep = {"rows": 0, "ok": 0, "ok_ambiguous": 0, "mismatch": 0, "unmapped": 0, "no_seat": 0,
           "mismatches": {}, "unmapped_callers": {}}
    with open(calls_path or CALLS, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            rep["rows"] += 1
            module = str(r.get("by", "")).split(":")[0]
            module = _LABEL_MODULE.get(module, module)
            fn = r.get("fn")
            port = _port_of(r.get("node", ""))
            cands = _candidates(t, module, fn)
            if not cands:
                rep["unmapped"] += 1
                k = f"{module}|{fn}"
                rep["unmapped_callers"][k] = rep["unmapped_callers"].get(k, 0) + 1
                continue
            allowed = set()
            for pid in cands:
                allowed.update(t[pid]["ports"])
            if not allowed:
                rep["no_seat"] += 1
                continue
            drift = [p for p in cands if p in KNOWN_DRIFT and KNOWN_DRIFT[p][0] == port]
            if drift:
                rep["known_drift"] = rep.get("known_drift", 0) + 1
            elif port in allowed:
                rep["ok" if len(cands) == 1 else "ok_ambiguous"] += 1
            else:
                rep["mismatch"] += 1
                k = f"{module}|{fn}|served:{port}|table:{sorted(allowed)}|{','.join(cands)}"
                rep["mismatches"][k] = rep["mismatches"].get(k, 0) + 1
    return rep


# ---------------------------------------------------------------- P1: seat list, routing table, resolver, lints
# data/prompt_seat_table.json (written by hand under a ruling, never by this code):
#   {"rows": {"P-0037": {"seats": ["judge_falcon3"], "mode": "live", "ruling": "D-xxxx", "bank": "name",
#                        "family_must_differ_from": "P-0022", "since": "..."}},
#    "cpu_threads": {"seat name": n}}          (optional override / new CPU seat budget)
# mode: inherit | shadow | live. Only `live` moves a call; `shadow` also runs seats[0] beside it (core/seat_shadow.py);
# a missing row is inherit.
TABLE = os.path.join(_ROOT, "data", "prompt_seat_table.json")
MODES = ("inherit", "shadow", "live")
MACHINE_THREADS = 64          # the Threadripper; only LOCAL CPU hubs count against it
# name: (url, model family, cpu threads on this machine per scripts/launch_servers.ps1, or None)
SEATS = {
    "hot": ("http://127.0.0.1:11433", "qwen", None),
    "background": ("http://LAN-HOST:11441", "cohere", None),
    "judge_gemma": (_dreamer.judge1_url(), "gemma", None if _dreamer.judge1_moved() else 14),   # D-1463: no threads of its own
    "judge_falcon3": ("http://127.0.0.1:11440", "falcon", 14),
    "dreamer": ("http://127.0.0.1:11442", "gemma" if _dreamer.is_gemma() else "yi",      # D-1462
                _dreamer.THREADS if _dreamer.is_gemma() else 20),
    "take_falcon3": ("http://127.0.0.1:11445", "falcon", 16),
    "judge_mixtral": ("http://LAN-HOST:11438", "mistral", None),
    "tiebreak_granite": ("http://LAN-HOST:11437", "granite", None),
    "witness_deepseek": ("http://LAN-HOST:11444", "deepseek", None),
}
_FAMILY_BY_PORT = {_port_of(u): fam for u, fam, _ in SEATS.values()}
_logged: set = set()


def load_rows(path: str | None = None) -> dict:
    """The routing file as a dict; absent or unreadable = {} (everything inherits)."""
    try:
        with open(path or TABLE, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _families(pid: str, rows: dict, base: dict) -> set:
    row = rows.get(pid) or {}
    if row.get("mode") == "live":
        return {SEATS[s][1] for s in row.get("seats", []) if s in SEATS}
    return {_FAMILY_BY_PORT[p] for p in seat_of(pid, base) if p in _FAMILY_BY_PORT}


def row_problems(pid: str, rows: dict, base: dict) -> list:
    """What is wrong with one row. A live row with any problem is not applied (it inherits)."""
    row = rows.get(pid)
    if not isinstance(row, dict):
        return [f"{pid}: row is not an object"]
    out = []
    mode = row.get("mode", "inherit")
    seats = row.get("seats") or []
    if mode not in MODES:
        out.append(f"{pid}: unknown mode {mode!r}")
    if pid not in base:
        out.append(f"{pid}: not a registered prompt")
    if not isinstance(seats, list) or any(s not in SEATS for s in seats):
        out.append(f"{pid}: seat not in the seat list: {seats}")
        return out
    if mode != "live":
        return out
    if not seats:
        out.append(f"{pid}: live row names no seat")
    if not re.fullmatch(r"D-\d+", str(row.get("ruling") or "")):
        out.append(f"{pid}: live row has no ruling id (D-0876)")
    if not row.get("bank"):
        out.append(f"{pid}: live row has no gold bank")
    other = row.get("family_must_differ_from")
    if (base.get(pid) or {}).get("kind") == "judge" and not other:
        out.append(f"{pid}: live judge row names no family_must_differ_from")
    if other:
        theirs = _families(other, rows, base)
        clash = {SEATS[s][1] for s in seats} & theirs
        if not theirs:
            out.append(f"{pid}: cannot tell which model family serves {other}")
        elif clash:
            out.append(f"{pid}: same model family as {other}: {sorted(clash)}")
    return out


def lint(table_path: str | None = None, registry_path: str | None = None) -> list:
    """Section 4.5 lints over the whole routing file. An absent file is clean apart from the thread budget."""
    path = table_path or TABLE
    data = load_rows(path)
    out = []
    if os.path.exists(path) and not data:
        out.append(f"{path}: unreadable or not a JSON object")
    rows = data.get("rows") or {}
    base = build_table(registry_path)
    for pid in sorted(rows):
        out += row_problems(pid, rows, base)
    budget = {n: t for n, (_u, _f, t) in SEATS.items() if t}
    budget.update(data.get("cpu_threads") or {})
    total = sum(budget.values())
    if total > MACHINE_THREADS:
        out.append(f"CPU thread budget {total} > {MACHINE_THREADS}: {budget}")
    return out


def prompt_of(module: str, qual: str, cls_module: str, cls: str, base: dict):
    """The one registered prompt a calling frame stands for, or None when none or more than one fits.
    Judge-panel calls are never matched: the panel owns its own seats."""
    if module == "core.judge_panel":
        return None
    hits = set()
    for pid, row in base.items():
        for mod, q in row["keys"]:
            if (mod, q) == (module, qual) or (row.get("kind") == "node" and (mod, q) == (cls_module, cls)):
                hits.add(pid)
    if len(hits) > 1:       # J-6057: the generic NodeBase.run dispatch row gives way to the node's own row
        hits = {p for p in hits if base[p].get("kind") != "dispatch"}
    return hits.pop() if len(hits) == 1 else None


def shadow_row(module: str, qual: str, cls_module: str = "", cls: str = "", hint: str | None = None,
               table_path: str | None = None, registry_path: str | None = None):
    """(prompt_id, seat name) for this call's well-formed `shadow` row, else None. Never raises."""
    try:
        rows = load_rows(table_path).get("rows") or {}
        if not any(isinstance(r, dict) and r.get("mode") == "shadow" for r in rows.values()):
            return None
        base = build_table(registry_path)
        pid = hint or prompt_of(module, qual, cls_module, cls, base)
        row = rows.get(pid)
        if not isinstance(row, dict) or row.get("mode") != "shadow" or not row.get("seats"):
            return None
        if row_problems(pid, rows, base):
            return None
        return pid, row["seats"][0]
    except Exception:
        logger.debug("shadow row lookup failed", exc_info=True)
        return None


def resolve(module: str, qual: str, cls_module: str = "", cls: str = "", hint: str | None = None,
            table_path: str | None = None, registry_path: str | None = None) -> list:
    """Seat URLs for this call, or [] to inherit. Never raises."""
    try:
        rows = load_rows(table_path).get("rows") or {}
        if not any(isinstance(r, dict) and r.get("mode") == "live" for r in rows.values()):
            return []
        base = build_table(registry_path)
        pid = hint or prompt_of(module, qual, cls_module, cls, base)
        row = rows.get(pid)
        if not isinstance(row, dict) or row.get("mode") != "live":
            return []
        problems = row_problems(pid, rows, base)
        if problems:
            for p in problems:
                if p not in _logged:
                    _logged.add(p)
                    logger.warning("seat table row ignored: %s", p)
            return []
        return [SEATS[s][0] for s in row["seats"]]
    except Exception:
        logger.debug("seat resolve failed", exc_info=True)
        return []
