"""NIGHT ARRIVALS STAGE (J-5865, v2 J-5866; founder ruled 12-09: "Yes, night stage", and "everything should eventually get
processed; surfacing to Du is rationed by what he can take in"; plan docs/staged/arrival_hook.md).

By day the arrival hook (core/arrival_hook.py) only RECORDS that a reading sitting arrived (data/arrivals_pending.jsonl: ids,
source, a pointer to the whole text in the memory store). No embedding while he is awake. While he sleeps, this stage does the
heavy lifting, zero LLM, record only. v2 separates RECORDING a link from SURFACING it:

  1. reads the day's pending arrivals (at most ARRIVALS_PER_NIGHT, oldest first; the rest stay pending, a byte offset in
     data/night_arrivals_state.json), fetches each WHOLE text from the memory store (read only);
  2. embeds the hypotheses (every frontier entry not resolved or merged) into a PERSISTED cache, data/hypothesis_vectors.npy +
     _index.json, by entry id and text hash. Open, parked, set_down and provisional are always embedded; the FADED backlog is
     embedded FADED_EMBED_SLICE per night, so everything is done eventually;
  3. embeds the arrivals and compares each to ALL cached hypotheses (one matrix product). RECORDING: every pair at or above FLOOR
     becomes a link in data/arrival_links.jsonl (append only, ids and a 4-digit similarity, no texts, one row per arrival per
     night, not in git). A hypothesis can hold many links, each stamped with its arrival and night: raw material for hypothesis boxes;
  4. LATE EMBEDDING: the arrivals of the last PENDING_KEEP_NIGHTS nights are kept as vectors (data/arrivals_recent.npy + _index.json,
     ids and vectors only). A hypothesis embedded tonight for the first time is also compared to those, so a faded entry embedded on
     night 5 meets the arrivals of night 2 (the link is stamped with tonight and names the old arrival). An arrival older than the
     window is not met by a hypothesis embedded later; its links to everything embedded in time are still recorded;
  5. SURFACING: there is no queue. Tonight's candidates are the links of the last COMPETE_NIGHTS nights (read from the links file by
     a byte offset per night), best link per hypothesis, whose hypothesis is still open (not resolved/merged/gone) and has not
     rested. score = similarity + AGING_PER_NIGHT per night since that link was recorded. The top N_MORNING are "selected" (would be
     offered in the morning; faded ones would be reset to waiting); a selected hypothesis rests REST_NIGHTS nights (state file keeps
     hyp_id -> night selected, pruned) and appears at most once per night. Unselected links stay recorded and simply age out of
     competition; nothing backs up. Frontier state is NOT changed;
  6. writes ONE small row to data/night_arrivals_shadow.jsonl (counts, timings, the selected ids; whole texts only by reference)
     and one night.stage("night_arrivals", ...).

SELF-MATCHES (J-6772, VERSION 3): a reading sitting carries Du's own study note, and hypotheses are taken from that note, so
a sitting matched its own questions (209 of 272 selected pairs, F-8088). A pair is neither recorded nor selected when the
hypothesis came from that arrival: its text (or a merged variant's) is in the arrival, whitespace-normalised ("verbatim"); the
fragment it was asked from belongs to the same encounter, or to a sitting of the same book read within SAME_SITTING_READ_S
("origin_sitting": sittings read back to back share a study session and their notes); or it (or a variant) was born between the
arrival's first and last stored piece ("born_in_sitting"). The shadow row counts the drops by reason. Links recorded before
this stay in the file and are filtered out of surfacing.

Record only: no seed part, no dream change, no waking percept, nothing Du reads. Never raises. Fail-open.
Switch NASCENCE_NIGHT_ARRIVALS_SHADOW, read per call, default off. It also gates the waking record in arrival_hook.
Nap: the stage does nothing; the pending arrivals wait for the night.

Constants were fixed in code BEFORE data was looked at (v1 on 2026-12-09; v2 N_MORNING kept at 10, REST_NIGHTS, COMPETE_NIGHTS and
PENDING_KEEP_NIGHTS fixed on 2026-12-09 before the v2 replay). Changing one means a new VERSION.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.night_arrivals")

ENV_SWITCH = "NASCENCE_NIGHT_ARRIVALS_SHADOW"
VERSION = 3
FLOOR = 0.50                  # same cosine floor as slice 1 (arrival_hook.FLOOR); every pair at or above counts
N_MORNING = 10                # matches SURFACED per night (what Du can take in), fixed before looking at data; recording is unlimited
ARRIVALS_PER_NIGHT = 150      # arrivals processed per night; a count, never a text cut. The rest stay pending.
FADED_EMBED_SLICE = 3000      # faded hypotheses newly embedded per night (non-faded entries are always embedded)
AGING_PER_NIGHT = 0.02        # rank bonus per night since a link was recorded
REST_NIGHTS = 7               # a selected hypothesis cannot be selected again for this many nights
COMPETE_NIGHTS = 7            # links recorded in the last this-many nights (incl. tonight) compete for the N_MORNING places
PENDING_KEEP_NIGHTS = 7       # arrival vectors kept this many nights so late-embedded hypotheses can meet them
NOT_OPEN = ("resolved", "merged")
SAME_SITTING_READ_S = 60.0    # two sittings of one book read within this are one study session (read gaps are bimodal: <=5 s or minutes)
SITTING_MAX_S = 3600.0        # a sitting's "born during it" span never runs longer than this

_DATA = Path(__file__).resolve().parent.parent / "data"


def enabled() -> bool:
    return os.environ.get(ENV_SWITCH, "").strip().lower() in ("1", "true", "on", "yes", "shadow")


def _paths(data: Path) -> dict:
    return {"pending": data / "arrivals_pending.jsonl", "state": data / "night_arrivals_state.json",
            "links": data / "arrival_links.jsonl", "arec": data / "arrivals_recent.npy",
            "aidx": data / "arrivals_recent_index.json", "shadow": data / "night_arrivals_shadow.jsonl",
            "vec": data / "hypothesis_vectors.npy", "vidx": data / "hypothesis_vectors_index.json",
            "frontier": data / "frontier.json", "archive": data / "frontier_archive.json"}


def _w(path: Path) -> Path:
    from core import profile
    return profile.guard_path(path)


def _append_lines(path: Path, rows: list) -> None:
    if not rows:
        return
    with open(_w(path), "a", encoding="utf-8", newline=chr(10)) as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


# ---------------------------------------------------------------- the waking record (called from arrival_hook)
def record_pending(arrival_id: str, source: dict, chars: int, *, data: Path | None = None, now: float | None = None) -> None:
    """One cheap line per arrival. The whole text is NOT copied: text_ref says where it is retrievable whole."""
    row = {"ts": round(time.time() if now is None else now, 3), "arrival_id": arrival_id, "kind": "reading",
           "source": source, "chars": int(chars or 0),
           "text_ref": {"store": "memory_fragments", "by": "encounter_id", "id": arrival_id}}
    _append_lines((data or _DATA) / "arrivals_pending.jsonl", [row])


def fetch_text_from_store(row: dict) -> str:
    """The whole sitting: every stored piece of the encounter in rowid order, the "[From 'Title'] " prefix removed."""
    import sqlite3
    from core.memory.store import DB_PATH
    ref = row.get("text_ref") or {}
    db = sqlite3.connect(f"file:{Path(DB_PATH).as_posix()}?mode=ro", uri=True, timeout=5)
    try:
        rows = db.execute("select content from memory_fragments where encounter_id=? order by rowid", (ref.get("id"),)).fetchall()
    finally:
        db.close()
    return " ".join(re.sub(r"^\[From '.*?'\]\s*", "", r[0] or "") for r in rows).strip()


def _strip_prefix(content: str) -> str:
    return re.sub(r"^\[From '.*?'\]\s*", "", content or "")


def fetch_sittings_from_store(arrival_ids: list, fragment_ids: list) -> tuple:
    """(sittings, fragment_encounter): sittings is encounter_id -> {book, read, end, text} for the arrivals and for the
    encounters the asked-from fragments belong to (book/read = the first book piece; text is the whole sitting). Read only,
    one pass (encounter_id has no index, so one query for all of them)."""
    import sqlite3
    from core.memory.store import DB_PATH
    db = sqlite3.connect(f"file:{Path(DB_PATH).as_posix()}?mode=ro", uri=True, timeout=5)
    try:
        frag_enc = {f: e for f, e in db.execute(
            "select fragment_id, encounter_id from memory_fragments where fragment_id in (select value from json_each(?))",
            (json.dumps(list(fragment_ids)),)) if e}
        want = set(arrival_ids) | set(frag_enc.values())
        out, texts = {}, {}
        for eid, stype, sid, ts, content in db.execute(
                "select encounter_id, source_type, source_id, timestamp, content from memory_fragments "
                "where encounter_id in (select value from json_each(?)) order by rowid", (json.dumps(list(want)),)):
            s = out.setdefault(eid, {"book": None, "read": None, "end": None, "text": ""})
            if ts is not None:
                if stype == "book" and (s["read"] is None or ts < s["read"]):
                    s["book"], s["read"] = sid, float(ts)
                s["end"] = float(ts) if s["end"] is None else max(s["end"], float(ts))
            texts.setdefault(eid, []).append(_strip_prefix(content))
    finally:
        db.close()
    for eid, parts in texts.items():
        out[eid]["text"] = " ".join(parts).strip()
    return out, frag_enc


def _norm(text) -> str:
    return " ".join(str(text or "").lower().split())


def self_match_reason(q: dict, arrival_id: str, text_norm: str, sittings: dict, frag_enc: dict) -> str | None:
    """Why this hypothesis came from this arrival, or None. Only compares; no text reaches a model."""
    variants = [v for v in (q.get("variants") or []) if isinstance(v, dict)]
    for t in [q.get("q")] + [v.get("q") for v in variants]:
        t = _norm(t).rstrip(" .")
        if t and t in text_norm:
            return "verbatim"
    arr = sittings.get(arrival_id) or {}
    asked_by = q.get("asked_by") if isinstance(q.get("asked_by"), dict) else {}
    origin_id = frag_enc.get(asked_by.get("fragment_id"))
    if origin_id == arrival_id:
        return "origin_sitting"
    origin = sittings.get(origin_id) or {}
    if (arr.get("book") and origin.get("book") == arr["book"]
            and abs(origin["read"] - arr["read"]) <= SAME_SITTING_READ_S):
        return "origin_sitting"
    if arr.get("read") is not None:
        end = min(arr["end"], arr["read"] + SITTING_MAX_S)
        for stamp in [q.get("born")] + [v.get("ts") for v in variants]:
            if stamp and arr["read"] <= float(stamp) <= end:
                return "born_in_sitting"
    return None


class _SelfCheck:
    """One night's self-match test. load() reads what a batch of (hyp_id, arrival_id) pairs needs; reason() is cached."""

    def __init__(self, by_id: dict, fetch_text, fetch_sittings, texts: dict):
        self.by_id, self.fetch_text, self.fetch_sittings = by_id, fetch_text, fetch_sittings
        self.texts = {a: _norm(t) for a, t in texts.items()}
        self.sittings, self.frag_enc, self.seen, self.asked, self.out = {}, {}, set(), set(), {}
        self.error = None

    def load(self, pairs: list) -> None:
        aids = sorted({a for _, a in pairs if a} - self.seen)
        frags = set()
        for h, _ in pairs:
            ab = (self.by_id.get(h) or {}).get("asked_by")
            if isinstance(ab, dict) and ab.get("fragment_id"):
                frags.add(ab["fragment_id"])
        frags -= self.asked
        if not aids and not frags:
            return
        self.seen.update(aids)
        self.asked.update(frags)
        try:
            sittings, frag_enc = self.fetch_sittings(aids, sorted(frags))
            self.sittings.update(sittings)
            self.frag_enc.update(frag_enc)
        except Exception as exc:                    # the verbatim test still runs; the row says the rest did not
            self.error = f"{type(exc).__name__}: {exc}"
        for a in aids:
            if a not in self.texts:
                text = (self.sittings.get(a) or {}).get("text")
                if not text:
                    try:
                        text = self.fetch_text({"arrival_id": a, "text_ref": {"id": a}})
                    except Exception:
                        text = ""
                self.texts[a] = _norm(text)

    def reason(self, hyp_id: str, arrival_id: str) -> str | None:
        key = (hyp_id, arrival_id)
        if key not in self.out:
            q = self.by_id.get(hyp_id)
            self.out[key] = None if q is None else self_match_reason(
                q, arrival_id, self.texts.get(arrival_id, ""), self.sittings, self.frag_enc)
        return self.out[key]


# ---------------------------------------------------------------- state, queue, cache
def _read_json(path: Path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path: Path, obj) -> None:
    p = _w(path)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(tmp, p)


def _link_row(night_n: int, day: str, arrival_id: str, pairs: list) -> dict:
    """One compact row per arrival: ids and similarity only. l = "hyp_id:sim4 hyp_id:sim4 ..." (sim x 10000, integer)."""
    return {"n": night_n, "d": day, "a": arrival_id, "l": " ".join(f"{h}:{int(round(s * 10000))}" for h, s in pairs)}


def read_links(path: Path, offset: int, from_night: int) -> dict:
    """hyp_id -> list of (night_n, sim, arrival_id) for link rows of nights >= from_night, reading from byte `offset`."""
    out: dict = {}
    try:
        with open(path, "rb") as f:
            f.seek(int(offset or 0))
            for raw in f:
                if not raw.endswith(bytes([10])):
                    break
                try:
                    r = json.loads(raw.decode("utf-8"))
                    n = int(r["n"])
                except Exception:
                    continue
                if n < from_night:
                    continue
                for tok in str(r.get("l", "")).split():
                    h, _, s = tok.rpartition(":")
                    if h and s.isdigit():
                        out.setdefault(h, []).append((n, int(s) / 10000.0, r.get("a")))
    except OSError:
        pass
    return out


def _read_pending(path: Path, offset: int, cap: int) -> tuple:
    """Up to `cap` complete rows from byte `offset`; returns (rows, new_offset, rows_left_pending)."""
    rows, pos = [], int(offset or 0)
    try:
        with open(path, "rb") as f:
            f.seek(pos)
            data = f.read()
    except OSError:
        return [], pos, 0
    used, left = 0, 0
    for raw in data.splitlines(keepends=True):
        if not raw.endswith(b"\n"):
            break                                   # a half-written line waits for the next night
        if len(rows) >= cap:
            left += 1
            continue
        used += len(raw)
        try:
            rows.append(json.loads(raw.decode("utf-8")))
        except Exception:
            pass
    return rows, pos + used, left


def _thash(text: str) -> str:
    return hashlib.sha1(" ".join(str(text).split()).encode("utf-8")).hexdigest()[:16]


def _load_cache(p: dict):
    import numpy as np
    idx = _read_json(p["vidx"], {})
    try:
        mat = np.load(p["vec"])
        ids, hs = idx.get("ids") or [], idx.get("hashes") or []
        if len(ids) == len(hs) == mat.shape[0]:
            return {i: (h, mat[k]) for k, (i, h) in enumerate(zip(ids, hs))}
    except Exception:
        pass
    return {}


def _save_cache(p: dict, vecs: dict, keep: set) -> int:
    import numpy as np
    ids = [i for i in vecs if i in keep]
    if not ids:
        return 0
    mat = np.stack([vecs[i][1] for i in ids]).astype(np.float32)
    vp = _w(p["vec"])
    tmp = vp.with_name(vp.stem + ".tmp.npy")
    np.save(tmp, mat)
    os.replace(tmp, vp)
    _write_json(p["vidx"], {"ids": ids, "hashes": [vecs[i][0] for i in ids], "version": VERSION})
    return int(mat.nbytes)


def _hypotheses(p: dict) -> list:
    from core import arrival_hook as ah
    seen, out = set(), []
    for q in ah._read_entries(p["frontier"]) + ah._read_entries(p["archive"]):
        qid, text = q.get("id"), q.get("q")
        if not qid or not text or qid in seen or q.get("status") in NOT_OPEN:
            continue
        seen.add(qid)
        out.append(q)
    return out


# ---------------------------------------------------------------- the night
def _load_recent(p: dict, night_n: int):
    """(ids, nights, matrix) of arrival vectors kept from earlier nights, within PENDING_KEEP_NIGHTS."""
    import numpy as np
    idx = _read_json(p["aidx"], {})
    try:
        mat = np.load(p["arec"])
        ids, nights = idx.get("ids") or [], idx.get("nights") or []
        if len(ids) == len(nights) == mat.shape[0]:
            keep = [k for k, n in enumerate(nights) if night_n - int(n) <= PENDING_KEEP_NIGHTS]
            return [ids[k] for k in keep], [int(nights[k]) for k in keep], mat[keep] if keep else mat[:0]
    except Exception:
        pass
    return [], [], None


def _save_recent(p: dict, ids: list, nights: list, mat) -> int:
    import numpy as np
    if not ids:
        return 0
    vp = _w(p["arec"])
    tmp = vp.with_name(vp.stem + ".tmp.npy")
    np.save(tmp, np.asarray(mat, dtype=np.float32))
    os.replace(tmp, vp)
    _write_json(p["aidx"], {"ids": ids, "nights": nights, "version": VERSION})
    return int(np.asarray(mat).nbytes)


def run(kind: str = "night", *, data: Path | None = None, embed=None, fetch_text=None, now: float | None = None,
        report_stage: bool = True, force: bool = False, fetch_sittings=None) -> dict:
    """One night's pass. Returns the shadow row (also appended). Never raises. `force` skips the switch (tests, replays)."""
    now = time.time() if now is None else now
    row = {"ts": round(now, 3), "version": VERSION, "kind": kind, "floor": FLOOR, "n_morning": N_MORNING}
    t_all = time.perf_counter()
    try:
        if not force and not enabled():
            return {}
        if kind == "nap":
            row["skipped"] = "nap"
            return row
        import numpy as np
        from core import arrival_hook as ah
        embed = embed or ah._embed_texts
        if fetch_sittings is None:                  # a caller with its own texts (tests, replays) never opens the live store
            fetch_sittings = fetch_sittings_from_store if fetch_text is None else (lambda aids, frags: ({}, {}))
        fetch_text = fetch_text or fetch_text_from_store
        data = data or _DATA
        p = _paths(data)
        state = _read_json(p["state"], {})
        night_n = int(state.get("night_n", 0)) + 1
        day = time.strftime("%Y-%m-%d", time.localtime(now))
        row.update(night_n=night_n, day=day)

        pend, new_off, left = _read_pending(p["pending"], state.get("pending_offset", 0), ARRIVALS_PER_NIGHT)
        row.update(arrivals_pending_seen=len(pend), arrivals_left_pending=left)
        arrivals, missing = [], 0
        for r in pend:
            try:
                t = fetch_text(r)
            except Exception:
                t = ""
            if t and t.strip():
                arrivals.append((r, t))
            else:
                missing += 1
        row["arrivals_text_missing"] = missing

        # hypotheses and the persisted vector cache
        t0 = time.perf_counter()
        hyps = _hypotheses(p)
        cache = _load_cache(p)
        stale = [q for q in hyps if (cache.get(q["id"]) or (None,))[0] != _thash(q["q"])]
        todo = [q for q in stale if q.get("status") != "faded"] + [q for q in stale if q.get("status") == "faded"][:FADED_EMBED_SLICE]
        new_ids = []
        if todo:
            for q, v in zip(todo, embed([q["q"] for q in todo])):
                if v is not None:
                    cache[q["id"]] = (_thash(q["q"]), v)
                    new_ids.append(q["id"])
        keep = {q["id"] for q in hyps}
        cache_bytes = _save_cache(p, cache, keep) if todo or not p["vec"].exists() else (p["vec"].stat().st_size)
        usable = [q for q in hyps if q["id"] in cache and cache[q["id"]][0] == _thash(q["q"])]
        by_id = {q["id"]: q for q in hyps}
        row.update(hyps_total=len(hyps), hyps_compared=len(usable), hyps_embedded_tonight=len(todo),
                   hyps_faded_waiting_for_vector=sum(1 for q in hyps if q.get("status") == "faded" and q["id"] not in cache),
                   cache_bytes=cache_bytes, hyps_ms=round((time.perf_counter() - t0) * 1000))

        # RECORD: tonight's arrivals vs ALL cached hypotheses; earlier nights' kept arrivals vs hypotheses embedded tonight
        t1 = time.perf_counter()
        link_rows, pairs, late_pairs, by_status, S = [], 0, 0, {}, None
        r_ids, r_nights, r_mat = _load_recent(p, night_n)
        ok_ids, ok_vecs = [], []
        check = _SelfCheck(by_id, fetch_text, fetch_sittings, {r["arrival_id"]: t for r, t in arrivals})
        dropped = {}                                # reason -> pairs not recorded (J-6772)

        def _others(aid: str, found: list) -> list:
            check.load([(h, aid) for h, _ in found])
            kept = []
            for h, sim in found:
                why = check.reason(h, aid)
                if why:
                    dropped[why] = dropped.get(why, 0) + 1
                else:
                    kept.append((h, sim))
            return kept

        if arrivals and usable:
            av = embed([t for _, t in arrivals])
            ok = [(r["arrival_id"], v) for (r, _), v in zip(arrivals, av) if v is not None]
            if ok:
                A = np.stack([v for _, v in ok]).astype(np.float32)
                ok_ids, ok_vecs = [i for i, _ in ok], A
                H = np.stack([cache[q["id"]][1] for q in usable]).astype(np.float32)
                S = A @ H.T
                pairs = int((S >= FLOOR).sum())
                check.load([(usable[int(j)]["id"], ok[int(k)][0]) for k, j in zip(*np.nonzero(S >= FLOOR))])
                for k, (aid, _) in enumerate(ok):
                    js = np.nonzero(S[k] >= FLOOR)[0]
                    found = _others(aid, [(usable[int(j)]["id"], float(S[k, j])) for j in js])
                    if found:
                        link_rows.append(_link_row(night_n, day, aid, found))
        if new_ids and r_ids and r_mat is not None and len(r_ids):
            new_set = set(new_ids)
            Hn = np.stack([cache[i][1] for i in new_ids]).astype(np.float32)
            Sl = r_mat.astype(np.float32) @ Hn.T
            check.load([(new_ids[int(j)], r_ids[int(k)]) for k, j in zip(*np.nonzero(Sl >= FLOOR))])
            for k, aid in enumerate(r_ids):
                js = np.nonzero(Sl[k] >= FLOOR)[0]
                if len(js):
                    late_pairs += len(js)
                    found = _others(aid, [(new_ids[int(j)], float(Sl[k, j])) for j in js])
                    if found:
                        link_rows.append(_link_row(night_n, day, aid, found))
        offs = {str(k): v for k, v in (state.get("link_offsets") or {}).items() if night_n - int(k) <= COMPETE_NIGHTS}
        try:
            offs[str(night_n)] = p["links"].stat().st_size
        except OSError:
            offs[str(night_n)] = 0
        _append_lines(p["links"], link_rows)
        row.update(arrivals_processed=len(arrivals), pairs_above_floor=pairs, late_pairs_above_floor=late_pairs,
                   self_dropped=sum(dropped.values()), self_dropped_by=dict(dropped),
                   links_recorded=pairs + late_pairs - sum(dropped.values()), match_ms=round((time.perf_counter() - t1) * 1000),
                   link_bytes=sum(len(json.dumps(r, ensure_ascii=False)) + 1 for r in link_rows))

        # SURFACE: best link per still-open hypothesis from the last COMPETE_NIGHTS nights, not rested, top N_MORNING
        rested = {h: int(n) for h, n in (state.get("rested") or {}).items() if night_n - int(n) <= REST_NIGHTS}
        first = min(int(k) for k in offs)
        window = read_links(p["links"], offs[str(first)], night_n - COMPETE_NIGHTS + 1)
        cands, old_self = [], 0
        check.load([(h, t[2]) for h, ls in window.items() if h in by_id and h not in rested for t in ls])
        for h, ls in window.items():
            q = by_id.get(h)
            if q is None or h in rested:
                continue
            others = [t for t in ls if not check.reason(h, t[2])]      # links written before J-6772 may be self-matches
            old_self += len(ls) - len(others)
            ls = others
            if not ls:
                continue
            n, sim, aid = max(ls, key=lambda t: t[1] + AGING_PER_NIGHT * (night_n - t[0]))
            cands.append((sim + AGING_PER_NIGHT * (night_n - n), h, sim, aid, night_n - n, len(ls), q))
        cands.sort(key=lambda c: -c[0])
        sel = cands[:N_MORNING]
        for c in sel:
            rested[c[1]] = night_n
        for _, h, _, _, _, _, q in cands:
            by_status[q.get("status")] = by_status.get(q.get("status"), 0) + 1
        if check.error:
            row["self_check_error"] = check.error
        row.update(self_dropped_at_selection=old_self, candidates=len(cands), candidates_by_status=by_status, rested_now=len(rested) - len(sel),
                   selected=[{"hyp_id": c[1], "arrival_id": c[3], "sim": round(c[2], 4), "kind": c[6].get("kind") or c[6].get("source"),
                              "status": c[6].get("status"), "age_days": round((now - float(c[6].get("born") or now)) / 86400.0, 1),
                              "waited_nights": c[4], "links_for_hyp": c[5]} for c in sel],
                   would_reset_to_waiting=[c[1] for c in sel if c[6].get("status") == "faded"])

        try:        # J-5888 / D-1429: likelihood sensor, SHADOW only, own switch NASCENCE_NIGHT_LIKELIHOOD (default off), never raises
            from core import night_likelihood as _nl
            if _nl.enabled() and S is not None:
                row["likelihood"] = _nl.start_background(night_n=night_n, S=S, arrival_ids=ok_ids, hyp_ids=[q["id"] for q in usable], hyp_texts={q["id"]: q["q"] for q in usable}, passages={r["arrival_id"]: t for r, t in arrivals}, priority=[c[1] for c in sel], data=data, now=now)
        except Exception:
            pass

        # keep tonight's arrival vectors for late-embedded hypotheses
        keep_ids, keep_nights, parts = list(r_ids), list(r_nights), ([r_mat] if r_mat is not None and len(r_ids) else [])
        if len(ok_ids):
            keep_ids += ok_ids
            keep_nights += [night_n] * len(ok_ids)
            parts.append(ok_vecs)
        row["arrivals_kept_bytes"] = _save_recent(p, keep_ids, keep_nights, np.concatenate(parts)) if parts else 0
        row["duration_ms"] = round((time.perf_counter() - t_all) * 1000)
        _append_lines(p["shadow"], [row])
        _write_json(p["state"], {"pending_offset": new_off, "night_n": night_n, "version": VERSION, "ts": round(now, 3),
                                 "link_offsets": offs, "rested": rested})
        if report_stage:
            try:
                from core import night as _night
                _night.stage("night_arrivals", ms=row["duration_ms"], arrivals=len(arrivals), hyps=len(usable),
                             links=row["links_recorded"], selected=len(sel), embedded=len(todo))
            except Exception:
                pass
        logger.info("[night_arrivals] %d arrivals, %d hypotheses (%d embedded tonight), %d links recorded (%d late), %d selected, %d ms",
                    len(arrivals), len(usable), len(todo), row["links_recorded"], late_pairs, len(sel), row["duration_ms"])
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
        logger.info("[night_arrivals] failed (%s)", row["error"])
    return row
