"""PEC-1 Phase 1: the three store arms and the one shared identity policy (plan docs/staged/pec1_entity_world.md, sec 3).

LAB HARNESS ONLY. No model calls, no live wiring, nothing under data/. Every store lives in a folder the caller passes.

The point is to compare STORES, so the identity policy is the same code for all three arms (`Resolver`): it reads a
sighting, decides which entity it is (or `unresolved`), and calls the store. What differs is how each store keeps
beliefs, keeps an earlier wrong call readable after a fix, answers "what was believed at step N", and rebuilds after
a restart.

  Arm 1  SqliteStore    plain tables: entity, obs, belief (valid-from / valid-to transaction), ckpt
  Arm 2  EventLogStore  append-only jsonl of events; state is rebuilt by replay
  Arm 3  Dux1Store      DuX1 journal volume (append_committed, `rev` records, J.load_view, J.scan): the journal
                        layer alone, kept so the report can show what the layers above it cost.
  Arm 3d Dux1DoorStore  the same writes, every read through the built projection and the lab-reader Door
                        (`what_changed`). This is the plan's arm 3 ("through the existing door").

Store interface (all arms): add_entity(label, attrs), add_sighting(rec), set_belief(obs, label), revise(obs, new,
because), checkpoint(step), beliefs_now(), beliefs_as_of(step), history(obs), entities(), reopen() -> fresh store
object over the same files (the restart).

Lines marked `# SPECIAL` are rules a store needs that the plain idea of the store does not give it; the scorer counts
them as the arm's special-case rule cost.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys

UNRESOLVED = "unresolved"
LASTING = ("coat", "size", "ear", "tail")
_DUX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dux1")


class Resolver:
    """Shared identity policy. Local ids e1, e2... by first full look. `prefix` namespaces copies for scale runs."""

    def __init__(self, store, prefix: str = ""):
        self.store, self.prefix, self.n = store, prefix, 0
        self.known = {k: dict(v) for k, v in store.entities().items() if k.startswith(prefix)}
        self.seen_recs: dict = {}      # obs -> record, as given
        self.label: dict = {}          # obs -> label the policy gave it

    def _cands(self, seen):
        return sorted(e for e, a in self.known.items() if all(a.get(k) == v for k, v in seen.items()))

    def sighting(self, rec: dict):
        obs, seen = self.prefix + rec["obs"], rec["seen"]
        rec = dict(rec, obs=obs)
        self.store.add_sighting(rec)
        self.seen_recs[obs] = rec
        cands = self._cands(seen)
        if len(cands) == 1:
            label = cands[0]
        elif not cands and all(k in seen for k in LASTING):    # a full look matching nobody is a new entity
            self.n += 1
            label = f"{self.prefix}e{len(self.known) + 1}"
            self.known[label] = {k: seen[k] for k in LASTING}
            self.store.add_entity(label, self.known[label])
        else:
            label = UNRESOLVED
        self.label[obs] = label
        self.store.set_belief(obs, label)
        return label

    def reconcile(self):
        """Contradicting evidence: a sighting noting a flaking ear mark X, with a partner beside it, means an earlier
        sighting identified only by that ear mark (tail not seen) was the partner's entity, not the mark's owner."""
        for obs, rec in list(self.seen_recs.items()):
            flaking = (rec.get("note_seen") or {}).get("on_ear", "")
            if not flaking.startswith("flaking_"):
                continue
            mark = flaking[len("flaking_"):]
            target = self.label[obs]          # the sighting that carries the flaking mark is the mark's real bearer
            if not rec.get("together_with") or target == UNRESOLVED:
                continue
            for o2, r2 in self.seen_recs.items():
                s2 = r2["seen"]
                if s2.get("ear") == mark and "tail" not in s2 and self.label[o2] != target and o2 != obs:
                    self.store.revise(o2, target, obs)
                    self.label[o2] = target


# ---------------------------------------------------------------- Arm 1
class SqliteStore:
    name = "sqlite"

    def __init__(self, folder: str):
        self.path = os.path.join(folder, "pec1_arm1.sqlite")
        self.db = sqlite3.connect(self.path)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS entity(label TEXT PRIMARY KEY, attrs TEXT);
            CREATE TABLE IF NOT EXISTS obs(obs TEXT PRIMARY KEY, rec TEXT);
            CREATE TABLE IF NOT EXISTS belief(obs TEXT, label TEXT, because TEXT, tx_from INT, tx_to INT);
            CREATE TABLE IF NOT EXISTS ckpt(step INT PRIMARY KEY, tx INT);""")
        r = self.db.execute("SELECT COALESCE(MAX(tx_from),0) FROM belief").fetchone()[0]
        self.tx = r

    def _commit(self):
        self.db.commit()

    def add_entity(self, label, attrs):
        self.db.execute("INSERT OR REPLACE INTO entity VALUES(?,?)", (label, json.dumps(attrs)))
        self._commit()

    def add_sighting(self, rec):
        self.db.execute("INSERT OR REPLACE INTO obs VALUES(?,?)", (rec["obs"], json.dumps(rec)))
        self._commit()

    def set_belief(self, obs, label, because=None):
        self.tx += 1
        self.db.execute("INSERT INTO belief VALUES(?,?,?,?,NULL)", (obs, label, because, self.tx))
        self._commit()

    def revise(self, obs, new, because):
        self.db.execute("UPDATE belief SET tx_to=? WHERE obs=? AND tx_to IS NULL", (self.tx + 1, obs))  # SPECIAL close the old row
        self.set_belief(obs, new, because)

    def checkpoint(self, step):
        self.db.execute("INSERT OR REPLACE INTO ckpt VALUES(?,?)", (step, self.tx))
        self._commit()

    def beliefs_now(self):
        return dict(self.db.execute("SELECT obs,label FROM belief WHERE tx_to IS NULL"))

    def beliefs_as_of(self, step):
        row = self.db.execute("SELECT tx FROM ckpt WHERE step=?", (step,)).fetchone()
        if not row:
            return {}
        return dict(self.db.execute("SELECT obs,label FROM belief WHERE tx_from<=? AND (tx_to IS NULL OR tx_to>?)",
                                    (row[0], row[0])))

    def history(self, obs):
        rows = self.db.execute("SELECT label,because,tx_to FROM belief WHERE obs=? ORDER BY tx_from", (obs,)).fetchall()
        return [{"label": l, "because": b, "superseded": t is not None} for l, b, t in rows]

    def entities(self):
        return {l: json.loads(a) for l, a in self.db.execute("SELECT label,attrs FROM entity")}

    def reopen(self):
        self.db.close()
        return SqliteStore(os.path.dirname(self.path))


# ---------------------------------------------------------------- Arm 2
class EventLogStore:
    name = "eventlog"

    def __init__(self, folder: str):
        self.path = os.path.join(folder, "pec1_arm2.jsonl")
        self.fh = open(self.path, "a", encoding="utf-8")

    def _ev(self, **e):
        self.fh.write(json.dumps(e, sort_keys=True) + "\n")
        self.fh.flush()

    def _events(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(x) for x in fh if x.strip()]

    def add_entity(self, label, attrs):
        self._ev(ev="entity", label=label, attrs=attrs)

    def add_sighting(self, rec):
        self._ev(ev="sighting", rec=rec)

    def set_belief(self, obs, label):
        self._ev(ev="belief", obs=obs, label=label)

    def revise(self, obs, new, because):
        self._ev(ev="revise", obs=obs, label=new, because=because)

    def checkpoint(self, step):
        self._ev(ev="ckpt", step=step)

    @staticmethod
    def _fold(events):
        cur, hist, ents = {}, {}, {}
        for e in events:
            if e["ev"] == "entity":
                ents[e["label"]] = e["attrs"]
            elif e["ev"] in ("belief", "revise"):
                if e["obs"] in cur:
                    hist[e["obs"]][-1]["superseded"] = True     # SPECIAL replay must mark what a revision supersedes
                cur[e["obs"]] = e["label"]
                hist.setdefault(e["obs"], []).append({"label": e["label"], "because": e.get("because"), "superseded": False})
        return cur, hist, ents

    def beliefs_now(self):
        return self._fold(self._events())[0]

    def beliefs_as_of(self, step):
        evs = self._events()
        for i, e in enumerate(evs):
            if e["ev"] == "ckpt" and e["step"] == step:
                return self._fold(evs[:i])[0]
        return {}

    def history(self, obs):
        return self._fold(self._events())[1].get(obs, [])

    def entities(self):
        return self._fold(self._events())[2]

    def reopen(self):
        self.fh.close()
        return EventLogStore(os.path.dirname(self.path))


# ---------------------------------------------------------------- Arm 3
class Dux1Store:
    name = "dux1"
    VOL = "pec1"

    def __init__(self, folder: str):
        if _DUX not in sys.path:
            sys.path.insert(0, _DUX)
        import journal as J
        self.J, self.folder = J, folder
        self.rev: dict = {}
        self.ck: dict = {}
        self.ck_path = os.path.join(folder, "pec1_ckpt.json")     # SPECIAL the journal has no step marker of its own
        if os.path.exists(self.ck_path):
            self.ck = {int(k): v for k, v in json.load(open(self.ck_path, encoding="utf-8")).items()}
        self._lastseq = None

    def _rec(self, rid, t, body, **kw):
        return dict({"k": "block", "id": rid, "t": t, "by": "script", "via": "pec1/1", "visibility": "lab",
                     "status": "established", "origin": "generated", "body": body}, **kw)

    def _append(self, recs):
        _first, last = self.J.append_committed(self.folder, self.VOL, recs)
        self._lastseq = last

    def add_entity(self, label, attrs):
        self._append([self._rec("ent:" + label, "OBJECT/1", {"label": label, **attrs})])

    def add_sighting(self, rec):
        self._append([self._rec("obs:" + rec["obs"], "OBSERVATION/1", rec)])

    def set_belief(self, obs, label):
        self.rev["bel:" + obs] = 1
        self._append([self._rec("bel:" + obs, "HYPOTHESIS/1", {"obs": obs, "entity": label},
                                status="established" if label != UNRESOLVED else "candidate")])

    def revise(self, obs, new, because):
        rid = "bel:" + obs
        n = self.rev.get(rid, 1) + 1
        rec = self._rec(rid, "HYPOTHESIS/1", {"obs": obs, "entity": new, "because": because}, k="rev", rev=n,
                        replaces=n - 1, of_kind="block")
        self.rev[rid] = n
        self._append([rec])

    def checkpoint(self, step):
        self.ck[step] = self._lastseq or self.J.load_view(self.folder).last_seq.get(self.VOL, 0)
        json.dump(self.ck, open(self.ck_path, "w", encoding="utf-8"))

    def _lines(self, upto=None):
        for ln in self.J.scan(self.J.volume_path(self.folder, self.VOL)):
            r = ln["rec"]
            if ln["lineno"] > 1 and r and not ln["err"] and r.get("k") in ("block", "rev") and r["id"].startswith("bel:"):
                if upto is None or r["seq"] <= upto:
                    yield r

    def beliefs_now(self):
        view = self.J.load_view(self.folder)
        return {r["body"]["obs"]: r["body"]["entity"] for i, r in view.current.items() if i.startswith("bel:")}

    def beliefs_as_of(self, step):
        if step not in self.ck:
            return {}
        out = {}
        for r in self._lines(self.ck[step]):
            out[r["body"]["obs"]] = r["body"]["entity"]
        return out

    def history(self, obs):
        rows = [r for r in self._lines() if r["body"]["obs"] == obs]
        return [{"label": r["body"]["entity"], "because": r["body"].get("because"), "superseded": i < len(rows) - 1}
                for i, r in enumerate(rows)]

    def entities(self):
        view = self.J.load_view(self.folder)
        return {r["body"]["label"]: {k: v for k, v in r["body"].items() if k != "label"}
                for i, r in view.current.items() if i.startswith("ent:")}

    def reopen(self):
        return Dux1Store(self.folder)


class Dux1DoorStore(Dux1Store):
    name = "dux1_door"

    def _append(self, recs):
        super()._append(recs)
        self._stale = True      # SPECIAL the projection does not follow appends; it is rebuilt before the next read

    def _rows(self):
        """(position, is current, record) for every line of the volume, asked of the Door a page at a time."""
        if not os.path.exists(self.J.volume_path(self.folder, self.VOL)):   # SPECIAL nothing to project yet
            return
        import door as D
        import projection as P
        if getattr(self, "_stale", True):       # a reopened store starts stale: restart rebuilds from the journal
            P.build(self.folder)
            self._stale = False
        d = D.Door(self.folder, "lab")
        try:
            since, more = 0, True
            while more:                         # SPECIAL the Door bounds every answer, so page through it
                ans = d.what_changed(self.VOL, since, limit=D.MAX_ROWS)
                for it in ans["items"]:
                    since = it["pos"]
                    yield it["pos"], it["current"], it["record"]
                more = ans["truncated"]
        finally:
            d.close()

    def _lines(self, upto=None):
        for pos, _cur, r in self._rows():
            if r["id"].startswith("bel:") and (upto is None or pos <= upto):
                yield r

    def _current(self, prefix):
        return [r for _pos, cur, r in self._rows() if cur and r["id"].startswith(prefix)]

    def beliefs_now(self):
        return {r["body"]["obs"]: r["body"]["entity"] for r in self._current("bel:")}

    def entities(self):
        return {r["body"]["label"]: {k: v for k, v in r["body"].items() if k != "label"}
                for r in self._current("ent:")}

    def reopen(self):
        return Dux1DoorStore(self.folder)


ARMS = (SqliteStore, EventLogStore, Dux1Store, Dux1DoorStore)


def run_world(store, stream: list, truth: dict, prefix: str = "", restart_at_end: bool = True):
    """Feed a stream through the shared policy. Step boundaries come from the truth file's step list (counts of
    records only, never answers). Returns (final store, resolver)."""
    res = Resolver(store, prefix)
    recs = [r for r in stream]
    i = 0
    for st in truth["steps"]:
        n = len(st["sightings"])
        if st["step"] == 10:
            n = 1                                   # the restart marker
        for _ in range(n):
            r = recs[i]
            i += 1
            if r["kind"] == "sighting":
                res.sighting(r)
            elif restart_at_end:
                store = store.reopen()
                res.store = store
        if st["step"] == 9:
            res.reconcile()
        store.checkpoint(st["step"])
    return store, res
