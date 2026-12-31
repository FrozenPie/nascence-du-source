"""Creation-time detail beside core/creation_facts.py (J-5989, plan knowledge; switch `creation_facts`, default OFF).

J-5957 stamped every memory row with its cycle, moment and writing site. This module adds the three things that
census left for a follow-up, each one a short key/value row in a second side table `creation_facts_detail`
(kind, id, key, value, ts), written once per key and never changed:
  formed_by_thought   memory id of the idle thought that formed a stand, hypothesis or guidance belief
  prompt_key          registry key of the prompt that produced a stored thought (kind 'fragment')
  direction           'sent' or 'received' on a letter row (kind 'fragment')
  made_by / words / form / claim_status   the shape of a stand at formation (J-6302, see stand_shape)
  thought_about / same_thought_intention  of the thought a stand came from: its about tag, and yes or no, did it
                      carry an intention (held by thought_tags until the background scan forms the stand)
  exchange_cycle_id / said_fragments   for a guidance belief: the cycle of the exchange and the memory ids of what
                      Travis said (the belief is built at sleep, so the creation cycle is not the exchange cycle)

Record only: nothing here is read by recall, ranking, a prompt or any behaviour. A fact not known is not written
(never guessed). Every function is fail-open, returns quickly and does nothing while the switch is off.
"""
from __future__ import annotations

import json
import logging
import re
import time

from core import creation_facts as _cf

logger = logging.getLogger("nascence.creation_facts_detail")

_SCHEMA = ("CREATE TABLE IF NOT EXISTS creation_facts_detail (kind TEXT NOT NULL, id TEXT NOT NULL, key TEXT NOT NULL, "
           "value TEXT, ts REAL, PRIMARY KEY (kind, id, key))")
_SQL = "INSERT OR IGNORE INTO creation_facts_detail VALUES (?,?,?,?,?)"

IDLE_THOUGHT_PROMPT_KEY = "nodes.inner_monologue_node:InnerMonologueNode._think#_sysp"   # registry P-0022

_STATE: dict = {"fid": None, "pending": []}   # the idle thought now being worked on: its memory id once stored


def _put(rows: list) -> bool:
    """Write (kind, id, key, value) rows on a short connection of their own. Never raises."""
    if not rows or not _cf.on():
        return False
    try:
        from core import profile
        from core.memory import store
        profile.guard_path(store.DB_PATH)
        now = time.time()
        conn = store._connect()
        try:
            conn.execute(_SCHEMA)
            for kind, ident, key, value in rows:
                if ident and value not in (None, ""):
                    conn.execute(_SQL, (str(kind), str(ident), str(key), str(value), now))
            conn.commit()
        finally:
            conn.close()
        return True
    except Exception as exc:
        logger.debug("[creation_facts_detail] not recorded: %s", exc)
        return False


def annotate(kind: str, ident, key: str, value) -> bool:
    return _put([(kind, ident, key, value)])


def thought_tags(thought: str, about, intention) -> None:
    """The node is about to scan `thought`: hold its about tag and whether it carried an intention, by its own words.
    A few are kept because a slow scan can finish after the next thought."""
    try:
        key = _flat(thought)
        if key:
            held = _STATE.setdefault("tags", {})
            held[key] = (str(about or "").strip(), "yes" if str(intention or "").strip() else "no")
            while len(held) > 8:
                del held[next(iter(held))]
    except Exception:
        pass


def thought_began() -> None:
    """A new idle thought begins: forget the last one's id and any item still waiting for it."""
    try:
        _STATE["fid"] = None
        _STATE["pending"] = []
    except Exception:
        pass


def thought_stored(fid, prompt_key: str = "") -> None:
    """The idle thought now has a memory id. Items formed before it was stored are linked now; the prompt key (the
    node knows it, the store does not) is written on the thought's own row."""
    try:
        if not fid or not _cf.on():
            return
        _STATE["fid"] = str(fid)
        rows = [(k, i, "formed_by_thought", str(fid)) for k, i in _STATE["pending"]]
        _STATE["pending"] = []
        if prompt_key:
            rows.append(("fragment", fid, "prompt_key", prompt_key))
        _put(rows)
    except Exception:
        pass


def _thought_ref(thought_text) -> str | None:
    """Memory id of the stored thought `thought_text`, only when it is exactly the last stored idle thought."""
    try:
        from core import source_record as _srec
        ref = _srec.last_thought_ref(thought_text) if thought_text else None
        return str(ref[1]) if ref else None
    except Exception:
        return None


def formed(kind: str, ident, thought_text: str = "") -> None:
    """A stand or hypothesis was written. Records the cycle facts (core.creation_facts.note) and the thought that
    formed it: found by its exact text when given, else the idle thought now being worked on, linked as soon as
    that thought has an id. Unknown stays unwritten."""
    try:
        if not ident or not _cf.on():
            return
        _cf.note(kind, ident)
        fid = _thought_ref(thought_text) or (None if thought_text else _STATE["fid"])
        if fid:
            _put([(kind, ident, "formed_by_thought", fid)])
        elif not thought_text:
            _STATE["pending"].append((kind, str(ident)))
    except Exception:
        pass


_PLAN_RX = re.compile(r"^\W*(?:i\s+(?:will|shall|must|should|need to|want to|am going to|have to)|i['’]ll|i['’]m going to)\b", re.I)
_FIRST_PERSON_RX = re.compile(r"\b(?:i|me|my|mine|myself|we|us|our)\b|\bi['’]\w+", re.I)


def _flat(text) -> str:
    return " ".join(str(text or "").replace("’", "'").lower().split()).strip(" .!?;:,'\"")


def stand_shape(ident, statement: str, thought: str) -> None:
    """J-6302 (J-6289 section 5): what a stand looked like when it was formed, from code alone. `words` says whether the
    statement is inside the thought as written or is the scanner's wording; `form` is a surface label, not a judgment of
    worth; claim_status is what is true by construction at formation and is never a truth value. A fact not known is
    not written."""
    try:
        if not ident or not _cf.on():
            return
        s = _flat(statement)
        rows = [("stand", ident, "made_by", "idle_scan"), ("stand", ident, "claim_status", "said_untested")]
        if s:
            form = ("first_person_plan" if _PLAN_RX.search(s) else
                    "first_person_other" if _FIRST_PERSON_RX.search(s) else "no_first_person")
            rows.append(("stand", ident, "form", form))
            if _flat(thought):
                rows.append(("stand", ident, "words", "own_verbatim" if s in _flat(thought) else "scanner_wording"))
        tags = _STATE.get("tags", {}).get(_flat(thought))
        if tags:     # an empty about is not written
            rows += [("stand", ident, "thought_about", tags[0]), ("stand", ident, "same_thought_intention", tags[1])]
        _put(rows)
    except Exception:
        pass


def guidance_belief(belief: dict, r: dict) -> None:
    """A guidance belief was created (at sleep, from a lesson captured in an earlier exchange)."""
    try:
        if not _cf.on() or not isinstance(belief, dict):
            return
        ident = belief.get("id")
        _cf.note("guidance_belief", ident)
        said = belief.get("source_fragment_ids") or []
        _put([("guidance_belief", ident, "exchange_cycle_id", (r or {}).get("cycle_id")),
              ("guidance_belief", ident, "said_fragments", json.dumps([str(s) for s in said]) if said else None)])
    except Exception:
        pass


def letter(fid, direction: str) -> None:
    """A letter row was stored: `direction` is 'sent' (I wrote it) or 'received' (a friend wrote it)."""
    if fid and direction in ("sent", "received"):
        _put([("fragment", fid, "direction", direction)])


def read(kind: str, ident) -> dict:
    """All detail keys of `kind:ident` as a dict. For tests and the DuX1 writer; nothing in the live mind calls it."""
    try:
        from core.memory import store
        conn = store._connect()
        try:
            rows = conn.execute("SELECT key, value FROM creation_facts_detail WHERE kind=? AND id=?",
                                (str(kind), str(ident))).fetchall()
        finally:
            conn.close()
        return {r[0]: r[1] for r in rows}
    except Exception:
        return {}
