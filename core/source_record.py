"""Where a written thing came from, recorded at the moment of writing (founder 2026-12-09, "before he starts, in a
shape DuX1 can read"; shm_spine section 13; switch `source_record`).

Record only. Nothing here is read by recall, ranking, a prompt or any behaviour.

An item is `kind:id` with the id its store already uses (fragment, question, finding, follow_return, challenge,
retraction). No second id system. Two things are written:
  - one `source_state` row per item: writer (the code that wrote it), source_kind (event or retelling, see
    ORIGIN_SOURCE_KIND), state, confidence, partial, and the sources IN ORDER as [kind, id, rev] where rev is the
    source memory's content_hash at the time of use;
  - one `made_from` edge per source in the existing memory_edges table (product -> source). No recall reader takes
    that type.

state: 'recorded' (sources named) | 'primary' (a percept: nothing further to name) | 'not_recorded' (unknown; nothing
is ever guessed from similarity).
  - one `written_by` row per item whose words a model wrote (D-1467, docs/staged/provenance_labels.md): the model that
    ACTUALLY answered (after any failover), its server, the calling site and function, and the share of the item that
    is in that reply word for word. Replies are held in memory only (`heard`, called by the model client); an item is
    attributed when its words are in a reply and were NOT in that call's prompt. No row = writer unknown, never guessed.

A failure of the recorder is logged at WARNING the first time at each site in a process, then at DEBUG.

confidence is how sure the RECORD of the source is, never how true the content is. Always below 1; NULL when unknown.
partial=1: the sources named are some of what went in, not all.

Every function is fail-open and does nothing while the switch is off.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from collections import deque

logger = logging.getLogger("nascence.source_record")

SWITCH = "source_record"
EDGE = "made_from"
MAX_CONFIDENCE = 0.99
SURE_CODE = 0.95      # the writing code held the id
SURE_GIVEN = 0.8      # it was given to the writer; that it was used is not checked

_SCHEMA = ("CREATE TABLE IF NOT EXISTS source_state (kind TEXT NOT NULL, id TEXT NOT NULL, writer TEXT, "
           "source_kind TEXT, state TEXT NOT NULL, confidence REAL, partial INTEGER NOT NULL DEFAULT 0, "
           "sources TEXT NOT NULL DEFAULT '[]', ts REAL, PRIMARY KEY (kind, id))")

_BY_SCHEMA = ("CREATE TABLE IF NOT EXISTS written_by (kind TEXT NOT NULL, id TEXT NOT NULL, model TEXT NOT NULL, "
              "server TEXT, site TEXT, fn TEXT, share REAL, others TEXT, ts REAL, PRIMARY KEY (kind, id))")
PERCEPT_ORIGINS = frozenset({"thermal", "touch", "sound", "smell", "light", "listening"})
# What kind of thing a memory of this origin is. An origin not listed here (lived, letter, peer, ...) is 'unknown'
# unless its writer says: those origins hold more than one kind of thing.
ORIGIN_SOURCE_KIND = {
    **{o: "percept" for o in PERCEPT_ORIGINS},
    "reading": "outside_text", "research": "outside_text", "teacher": "told_to_me",
    "action": "own_act", "inner_thought": "own_thought", "study": "own_note", "journal": "own_note",
    "nature": "own_note",   # D-1401: his nature study is his own writing, not a percept
    "work": "own_note", "session_summary": "retelling",
    "system_note": "system_text", "dream": "dream",
    "subconscious_synthesis": "own_musing", "active_imagination": "own_musing", "night_thought": "own_musing",
    "consolidation": "retelling", "gist": "retelling", "understanding": "retelling",
    "understanding_from_guidance": "retelling", "chapter": "retelling", "essay": "retelling",
    "journal_week": "retelling", "journal_moon": "retelling", "journal_solstice": "retelling",
    "standing_insight": "retelling",
}


_WARNED: set = set()      # sites whose failure has been said once in this process
_KNOWN: dict = {}         # bare id -> the kind its writer said it is (for ids in neither id store)


def _failed(site: str, msg: str, *args) -> None:
    """The log file holds no DEBUG lines, so the first failure at each site is a WARNING."""
    level = logging.DEBUG if site in _WARNED else logging.WARNING
    _WARNED.add(site)
    logger.log(level, msg, *args)


def known(kind: str, ident) -> None:
    """A writer about to store a row says what one of its bare source ids is."""
    if kind and ident and on():
        if len(_KNOWN) >= 500:
            _KNOWN.clear()
        _KNOWN[str(ident).strip()] = str(kind)


def has(kind: str, ident) -> bool:
    """Is there a source_state row for this item? False while the switch is off."""
    if not ident or not on():
        return False
    try:
        conn = _open()
        try:
            return conn.execute("SELECT 1 FROM source_state WHERE kind=? AND id=?", (kind, str(ident))).fetchone() is not None
        finally:
            conn.close()
    except Exception as exc:
        _failed("has", "[source_record] %s:%s not looked up: %s", kind, ident, exc)
        return False


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


# ── who wrote the words ─────────────────────────────────────────────────────────────────────────────────────────────
_HEARD: deque = deque(maxlen=300)   # recent model replies of this process, newest last
_PROBE, _MIN_TEXT = 40, 16
NOT_MODEL_ORIGINS = PERCEPT_ORIGINS | {"reading", "research", "seed"}     # the world's or an author's words


def _norm(text) -> str:
    return " ".join(str(text or "").replace("\\n", " ").replace("\\t", " ").replace('\\"', '"').lower().split())


def _model_name(server: str, model: str) -> tuple[str, str]:
    """(name, blob) for what a server called its model. A .gguf path is its file name. llama-server on an ollama blob
    (J-5966 / F-6948, the hot lane) says only the blob path: the name is then the one the port is configured to
    serve, and `blob` keeps the short sha. An unconfigured port keeps the sha as the name."""
    leaf = model.replace("\\", "/").rsplit("/", 1)[-1]
    if leaf.endswith(".gguf"):
        return leaf, ""
    if not leaf.startswith("sha256-"):
        return model, ""
    blob = leaf[:19]                       # "sha256-" + 12 hex digits
    try:
        from core import model_client
        for port, tag in model_client._MODEL_BY_BASE.items():
            if f":{port}" in (server or ""):
                return tag, blob
    except Exception:
        pass
    return blob, blob


def heard(server: str, model: str, reply: str, prompt: str = "", site: str = "", fn: str = "") -> None:
    """A model answered. Called by the senders; memory only, no file, never raises."""
    try:
        if reply and on():
            name, blob = _model_name(server, str(model or "unknown"))
            _HEARD.append({"model": name, "blob": blob,
                           "server": server or "", "site": site or "", "fn": fn or "",
                           "reply": _norm(reply), "prompt": _norm(prompt)})
    except Exception as exc:
        _failed("heard", "[source_record] reply not noted: %s", exc)


def who_wrote(text) -> dict | None:
    """{model, server, site, fn, share, others} for `text`, from the replies whose new words it holds. None = unknown."""
    try:
        t = _norm(text)
        if len(t) < _MIN_TEXT or not _HEARD:
            return None
        n = min(12, len(t) // _PROBE + 1)
        probes = [t] if len(t) <= _PROBE else [t[a:a + _PROBE] for a in
                                              sorted({round(i * (len(t) - _PROBE) / max(1, n - 1)) for i in range(n)})]
        newest = list(_HEARD)[::-1]
        hits: dict = {}                       # model -> [count, entry]
        for p in probes:
            e = next((e for e in newest if p in e["reply"] and p not in e["prompt"]), None)
            if e:
                hits.setdefault(e["model"], [0, e])[0] += 1
        if not hits:
            return None
        ranked = sorted(hits.items(), key=lambda kv: -kv[1][0])
        e = ranked[0][1][1]
        return {"model": e["model"], "blob": e.get("blob", ""), "server": e["server"], "site": e["site"], "fn": e["fn"],
                "share": round(sum(v[0] for v in hits.values()) / len(probes), 2),
                "others": [m for m, _ in ranked[1:]]}
    except Exception as exc:
        _failed("who_wrote", "[source_record] who_wrote failed: %s", exc)
        return None


def who_answered(user_prompt) -> dict | None:
    """{model, server} of the newest reply given to exactly this user prompt. None = unknown."""
    try:
        u = _norm(user_prompt)
        if len(u) < _PROBE:
            return None
        e = next((e for e in list(_HEARD)[::-1] if e["prompt"].endswith(u)), None)
        return {"model": e["model"], "server": e["server"]} if e else None
    except Exception:
        return None


def dream(dream_id: str, scenes) -> dict:
    """Who wrote this dream's scenes: recorded, and returned as the additive key for its log row ({} = unknown)."""
    try:
        text = " ".join(str(s.get("narrative") or "") for s in scenes or [])
        who = who_wrote(text) if on() else None
        if not who:
            return {}
        record("dream", dream_id, writer="nodes.dream_node", source_kind="dream", by=who)
        return {"written_by": who}
    except Exception as exc:
        _failed("dream", "[source_record] dream writer not recorded: %s", exc)
        return {}


def stamp(row: dict, text) -> dict:
    """Add `written_by` to a file-store row (letters, teacher pieces) when the writer is known. Returns the row."""
    try:
        who = who_wrote(text) if on() else None
        if who:
            row["written_by"] = {k: who[k] for k in ("model", "server", "share")}
            if who.get("blob"):
                row["written_by"]["blob"] = who["blob"]
    except Exception as exc:
        _failed("stamp", "[source_record] row not stamped: %s", exc)
    return row


def _open():
    """The memory db, fenced like every other writer: a non-live process may not touch the live file."""
    from core import profile
    from core.memory import store
    profile.guard_path(store.DB_PATH)
    conn = store._connect()
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE name='source_state'").fetchone():
        conn.execute(_SCHEMA)
    return conn


def _typed(conn, ref) -> tuple[str, str] | None:
    """(kind, id) for a source reference. A bare id is looked up in the two id stores; found in neither it is
    'unknown_ref', never assumed."""
    if isinstance(ref, (tuple, list)):
        kind, ident = str(ref[0] or ""), str(ref[1] or "").strip()
        return (kind, ident) if kind and ident else None
    ident = str(ref or "").strip()
    if not ident:
        return None
    if ident.startswith("file:"):
        return ("file", ident[5:])
    if ident.startswith(("http://", "https://")):
        return ("url", ident)
    for kind, table, col in (("fragment", "memory_fragments", "fragment_id"), ("shadow_event", "shadow_events", "event_id")):
        try:
            if conn.execute(f"SELECT 1 FROM {table} WHERE {col}=?", (ident,)).fetchone():
                return (kind, ident)
        except Exception:
            pass
    if ident in _KNOWN:
        return (_KNOWN[ident], ident)
    if ident.startswith("dream_"):
        return ("dream", ident)
    return ("unknown_ref", ident)


def record(kind: str, ident, sources=None, *, writer: str = "", source_kind: str = "", confidence: float | None = None,
           primary: bool = False, partial: bool = False, text: str = "", by: dict | None = None) -> bool:
    """Write or add to the record for item `kind:ident`. `sources` = bare ids or (kind, id) pairs, in order. A later
    call adds sources and can say what kind it is; the first writer name stays. `text` = the item's words, to find the
    model that wrote them; `by` = {"model", ...} when the caller already holds it."""
    if not ident or not on():
        return False
    try:
        conn = _open()
        try:
            ident = str(ident)
            old = conn.execute("SELECT writer, source_kind, state, confidence, partial, sources, ts FROM source_state "
                               "WHERE kind=? AND id=?", (kind, ident)).fetchone()
            have = json.loads(old[5]) if old else []
            seen = {(s[0], s[1]) for s in have}
            sure = min(MAX_CONFIDENCE, float(SURE_CODE if confidence is None else confidence))
            fresh = []
            for ref in sources or []:
                t = _typed(conn, ref)
                if not t or t in seen or t == (kind, ident):
                    continue
                seen.add(t)
                rev = None
                if t[0] == "fragment":
                    try:
                        row = conn.execute("SELECT content_hash FROM memory_fragments WHERE fragment_id=?",
                                           (t[1],)).fetchone()
                        rev = row[0] if row else None
                    except Exception:
                        pass
                fresh.append([t[0], t[1], rev])
            have += fresh
            state = "recorded" if have else ("primary" if primary or (old and old[2] == "primary") else "not_recorded")
            if state == "not_recorded":
                conf = None
            elif old and old[3] is not None and not fresh and confidence is None:
                conf = old[3]
            else:
                conf = sure
            skind = source_kind or (old[1] if old else "") or "unknown"
            conn.execute("INSERT OR REPLACE INTO source_state VALUES (?,?,?,?,?,?,?,?,?)",
                         (kind, ident, (old[0] if old else "") or writer or "unknown", skind, state, conf,
                          int(bool(partial) or bool(old and old[4])), json.dumps(have, ensure_ascii=False),
                          old[6] if old else time.time()))
            if fresh:
                from core import memory_edges
                conn.execute(memory_edges._SCHEMA)
                for sk, si, _rev in fresh:
                    memory_edges.add_edge(kind, ident, sk, si, EDGE, weight=sure,
                                          provenance=writer or (old[0] if old else "") or "unknown", conn=conn)
            conn.commit()
            try:      # its own try and commit: a writer that cannot be recorded never costs the source record
                who = by or (who_wrote(text) if text else None)
                if who and who.get("model"):
                    conn.execute(_BY_SCHEMA)
                    conn.execute("INSERT OR REPLACE INTO written_by VALUES (?,?,?,?,?,?,?,?,?)",
                                 (kind, ident, who["model"], who.get("server"), who.get("site"), who.get("fn"),
                                  who.get("share"), json.dumps(who.get("others") or []), time.time()))
                    conn.commit()
            except Exception as exc:
                _failed("written_by", "[source_record] %s:%s writer not recorded: %s", kind, ident, exc)
        finally:
            conn.close()
        return True
    except Exception as exc:
        _failed("record", "[source_record] %s:%s not recorded: %s", kind, ident, exc)
        return False


def fragment(fid, sources=None, **kw) -> bool:
    """record() for a memory fragment: what a writer calls when it holds more than store_fragment was given."""
    return record("fragment", fid, sources, **kw)


_AWAITING: list = []              # memories written because of the idle thought that is not stored yet
_LAST_THOUGHT: list = ["", None]  # (text, fragment id) of the last idle thought stored this run


def moved_by_thought(fid) -> None:
    """`fid` was written because of the idle thought now being worked on; linked once that thought has an id."""
    if fid and on():
        _AWAITING.append(fid)


def new_thought() -> None:
    """A new idle thought begins: anything still waiting was moved by a thought that was never stored (unknown)."""
    _AWAITING.clear()


def thought_stored(fid, text: str) -> None:
    waiting = list(_AWAITING)
    _AWAITING.clear()
    if not fid:
        return
    _LAST_THOUGHT[:] = [(text or "").strip(), fid]
    for item in waiting:
        fragment(item, [("fragment", fid)])


def last_thought_ref(text: str):
    """The id of the last stored idle thought, only if `text` is exactly it; else None."""
    t = (text or "").strip()
    return ("fragment", _LAST_THOUGHT[1]) if t and _LAST_THOUGHT[1] and t == _LAST_THOUGHT[0] else None


def _caller(skip: int) -> str:
    try:
        f = sys._getframe(skip + 1)
        while f and f.f_code.co_name in ("store_fragment", "_store_fragment"):
            f = f.f_back
        return f"{f.f_globals.get('__name__', '?')}.{f.f_code.co_name}"
    except Exception:
        return "unknown"


def on_write(fid: str, origin: str, derived_from=None, source_id=None, writer: str = "", text: str = "") -> None:
    """Called once for every new memory row: records what the write itself already holds."""
    if not on():
        return
    try:
        refs: list = []
        for item in derived_from or []:
            if isinstance(item, str):
                refs.append(item)
            elif isinstance(item, dict) and "target_ids" in item:
                refs.extend(str(i) for i in item["target_ids"])
        if source_id:
            refs.append(("file", str(source_id)))
        fragment(fid, refs, writer=writer or _caller(2), source_kind=ORIGIN_SOURCE_KIND.get(origin, "unknown"),
                 primary=origin in PERCEPT_ORIGINS, text="" if origin in NOT_MODEL_ORIGINS else text)
    except Exception as exc:
        _failed("on_write", "[source_record] on_write failed: %s", exc)
