"""Shadow-only name resolver from Du's own naming deeds (J-5800, F-6771 / F-6297; flow switch `name_resolver_shadow`).

A name Du gave a thing is his own act. This maps a name to what it names using ONLY his own deed records:
  1. data/cat_referent_ledger.jsonl rows with source == "naming" ("named her Smoke-Root" -> the grey cat; the tom's
     naming row carries extra name/key),
  2. core.life_traces named individuals (life individuals with a "name"),
  3. data/cat_state.json "name" (his companion's name; corroborates 1).
Never a judge, grounder, model call or world feed. Confidence is never 1.0 (nothing is a fact for Du): one own record
0.7, two independent own records that agree 0.85.

SHADOW ONLY: `observe(site, text)` is called with the text a helper tool is about to read (left-lane grounder input,
deliberation integrate input, and the judge panel input,
which is the live one (J-6686: the grounder path is stopped by D-1217 and the live take is paused). For each known name found it appends what the resolver WOULD have said, with source and
confidence, to data/name_resolver_shadow.jsonl. Nothing here changes any prompt; the return value is ignored by the
callers. Off unless flow switch `name_resolver_shadow` is on; every path is fail-open and returns None/[].
Read it offline: does the helper input mention a known name, and would a lookup have said what it names.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.name_resolver_shadow")

_DATA = Path(__file__).resolve().parent.parent / "data"
_LEDGER = _DATA / "cat_referent_ledger.jsonl"          # tests monkeypatch
_CAT_STATE = _DATA / "cat_state.json"                   # tests monkeypatch
_LOG = _DATA / "name_resolver_shadow.jsonl"             # tests monkeypatch
SWITCH = "name_resolver_shadow"
_NAMING = re.compile(r"^named\s+(?:the\s+)?(?:(?:her|him|it)\s+)?(?:(?P<what>[a-z][a-z ]*?)\s+)?(?P<name>[A-Z][\w'-]*(?:\s+[A-Z][\w'-]*)*)\s*$")
_CACHE_S = 60.0
_cache: dict = {"ts": 0.0, "v": None, "sig": None}


def _on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def _ledger_names() -> list[dict]:
    out: list[dict] = []
    try:
        if not _LEDGER.exists():
            return out
        with open(_LEDGER, "rb") as f:
            for raw in f:
                if b'"naming"' not in raw:
                    continue
                try:
                    r = json.loads(raw.decode("utf-8", "replace"))
                except Exception:
                    continue
                if r.get("source") != "naming":
                    continue
                text = str(r.get("text") or "")
                name = str(r.get("name") or "").strip()
                what = ""
                if not name:
                    m = _NAMING.match(text)
                    if not m:
                        continue
                    name, what = m.group("name"), (m.group("what") or "")
                which = str(r.get("which") or "")
                if not what:
                    what = str(r.get("key") or "").replace("_", " ")
                if which in ("grey", "tom"):
                    what = "the grey cat (my companion)" if which == "grey" else "the other cat, the tom" + (f" ({what})" if what else "")
                elif what:
                    what = what if what.startswith("the ") else f"the {what}"
                if name and what:
                    out.append({"name": name, "what": what, "source": "cat_referent_ledger:naming", "ts": r.get("ts")})
    except Exception:
        logger.debug("[name_resolver_shadow] ledger read failed", exc_info=True)
    return out


def _life_names() -> list[dict]:
    out: list[dict] = []
    try:
        from core import life as _life
        for key, ind in ((_life._load().get("individuals") or {}).items()):
            nm = str((ind or {}).get("name") or "").strip()
            if nm:
                out.append({"name": nm, "what": "the " + str(key).replace("_", " ") + (f" at the {ind['place']}" if ind.get("place") else ""),
                            "source": "life_traces:give_name", "ts": next((h.get("ts") for h in (ind.get("history") or []) if str(h.get("event", "")).startswith("named")), None)})
    except Exception:
        logger.debug("[name_resolver_shadow] life read failed", exc_info=True)
    return out


def _cat_state_name() -> str:
    try:
        return str((json.loads(_CAT_STATE.read_text(encoding="utf-8")) or {}).get("name") or "").strip()
    except Exception:
        return ""


def table(refresh: bool = False) -> dict:
    """{name: {name, what, source, sources, confidence, ts}} built only from his own naming deeds. Cached 60 s."""
    try:
        now = time.time()
        if not refresh and _cache["v"] is not None and now - _cache["ts"] < _CACHE_S:
            return _cache["v"]
        rows = _ledger_names() + _life_names()
        cs = _cat_state_name()
        tab: dict = {}
        for r in rows:
            e = tab.setdefault(r["name"], {"name": r["name"], "what": r["what"], "source": r["source"], "sources": [], "ts": r.get("ts")})
            if r["source"] not in e["sources"]:
                e["sources"].append(r["source"])
            if r.get("ts") and (not e.get("ts") or r["ts"] > e["ts"]):
                e["ts"], e["what"], e["source"] = r["ts"], r["what"], r["source"]
        if cs and cs in tab and "cat_state:name" not in tab[cs]["sources"]:
            tab[cs]["sources"].append("cat_state:name")
        for e in tab.values():
            e["confidence"] = 0.85 if len(e["sources"]) >= 2 else 0.7
        _cache.update(ts=now, v=tab)
        return tab
    except Exception:
        return {}


def resolve(name: str) -> dict | None:
    """What `name` names, from his own deeds, or None. Pure lookup, no switch check (callers that only read)."""
    try:
        return table().get(str(name or "").strip())
    except Exception:
        return None


def find_names(text: str) -> list[dict]:
    try:
        tab = table()
        if not tab or not text:
            return []
        pat = re.compile(r"(?<![\w-])(" + "|".join(re.escape(n) for n in sorted(tab, key=len, reverse=True)) + r")(?![\w-])")
        seen, out = set(), []
        for m in pat.finditer(text):
            if m.group(1) not in seen:
                seen.add(m.group(1))
                out.append(tab[m.group(1)])
        return out
    except Exception:
        return []


def observe(site: str, text: str) -> list[dict]:
    """Shadow: log which known names `text` mentions and what the resolver would have said. [] when off or nothing found."""
    try:
        if not _on():
            return []
        hits = find_names(str(text or ""))
        for h in hits:
            from core import shadow_log
            from core.text_clip import clip_field
            i = str(text).find(h["name"])
            shadow_log.append(_LOG, {
                "ts": round(time.time(), 1), "site": site, "name": h["name"], "what": h["what"],
                "would_say": f"{h['name']} is {h['what']} (I named it myself)", "source": h["source"],
                "sources": h["sources"], "confidence": h["confidence"], "named_ts": h.get("ts"),
                "context": clip_field(str(text)[max(0, i - 60): i + len(h["name"]) + 60], 200)})   # log row only, no model reads it
        return hits
    except Exception:
        return []
