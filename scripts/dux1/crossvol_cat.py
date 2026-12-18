"""DuX1 cross-volume fixture (J-5384, plan sec 3.4b, D-1192): the cat and Du's percepts of the cat as separate volumes
with separate writers. Lab only; nothing in Du imports this. No model calls.

Sources are COPIES. `copy_sources` reads the live files read-only (binary read, never opened for writing) and writes
the copies under docs/lab/dux1_crossvol_data/src. Everything else here reads only the copies.

Volumes and their one writer each (rule 1: a link lives in the volume of whoever asserts it):
  schema       PAYLOAD_TYPE records for the kinds below and one KIND_OWNER record per kind (rule 2)
  cat          CAT_STATE `cat:self` (the cat's own account: by world, hidden) and CAT_EVENT rows (cat_found_ledger)
  tom          TOM_EVENT rows (cat_tom_ledger): a second entity with its own writer
  du_percepts  PERCEPT rows (cat_referent_ledger, Du's own words) and PERCEPT_OF / REFERS_TO links into other
               volumes. PERCEPT_OF pins the revision of `cat:self` it was made against (rule 3) and is hidden from Du
  observer     RATING (a rating by someone other than Du: hidden, rule 8), RATES links, and the SITUATION bracket whose
               members live in three volumes

Visibility of CAT_EVENT and TOM_EVENT (`du`) is this fixture's choice so the Du-side rules can be exercised. It is
not a ruling about what Du may read.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J          # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(REPO, "docs", "lab", "dux1_crossvol_data")
SRC = os.path.join(DATA, "src")
LIVE = os.path.join(REPO, "data")
WHOLE = ("cat_state.json", "cat_state.json.prev", "cat_tom_ledger.jsonl", "cat_found_ledger.jsonl")
HEAD = ("cat_referent_ledger.jsonl", 400)          # the first 400 lines only: the file is 2 MB and grows
OWNERS = {"PAYLOAD_TYPE": "schema", "KIND_OWNER": "schema", "CAT_STATE": "cat", "CAT_EVENT": "cat",
          "TOM_EVENT": "tom", "PERCEPT": "du_percepts", "PERCEPT_OF": "du_percepts", "REFERS_TO": "du_percepts",
          "RATING": "observer", "RATES": "observer", "SITUATION": "observer"}
VIA = {"schema": "crossvol_schema/1", "cat": "cat_writer/1", "tom": "tom_writer/1",
       "du_percepts": "du_percept_writer/1", "observer": "observer_writer/1"}
N_PERCEPTS = 12
N_EVENTS = 6


def copy_sources(dst=SRC):
    """Copy the live cat files into the lab folder. Live files are opened for reading only."""
    os.makedirs(dst, exist_ok=True)
    for name in WHOLE:
        shutil.copyfile(os.path.join(LIVE, name), os.path.join(dst, name))
    name, n = HEAD
    with open(os.path.join(LIVE, name), "rb") as f, open(os.path.join(dst, name), "wb") as out:
        for i, line in enumerate(f):
            if i >= n:
                break
            out.write(line)
    return dst


def have_sources(src=SRC):
    return all(os.path.exists(os.path.join(src, n)) for n in WHOLE + (HEAD[0],))


def _jsonl(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                out.append((n, row))
    return out


def blk(vol, rid, t, by, body, vis="lab", **kw):
    r = {"k": "block", "id": rid, "t": t, "by": by, "via": VIA[vol], "visibility": vis, "origin": "imported",
         "body": body}
    r.update(kw)
    return r


def rel(vol, rid, t, a, b, vis="lab", to_vol=None, to_rev=None, by=None):
    """A link, written in the volume of whoever asserts it. `to_vol` names the volume the target lives in;
    `to_rev` pins the revision the link was made against. A link Du may read is his own (`by: du`); a hidden one
    is a script candidate."""
    by = by or ("du" if vis == "du" else "script")
    r = {"k": "rel", "id": rid, "t": t, "by": by, "via": VIA[vol], "visibility": vis, "origin": "inferred",
         "tier": "asserted", "status": "candidate" if by == "script" else "established", "from": a, "to": b,
         "body": {}}
    if to_vol is not None:
        r["to_vol"] = to_vol
    if to_rev is not None:
        r["to_rev"] = to_rev
    return r


def write(folder, run_id, vol, recs):
    """One writer, one volume, one run."""
    return J.run_conversion(folder, run_id, {vol: recs}, {vol: {"store": "copy under docs/lab/dux1_crossvol_data"}},
                            [vol])


def schema_records(owners=OWNERS):
    out = [blk("schema", "type:" + n, "PAYLOAD_TYPE/1", "script", {"name": n, "versions": [1]}, origin="generated")
           for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    out += [blk("schema", "owner:" + n, "KIND_OWNER/1", "script", {"kind": n, "volume": v}, origin="generated")
            for n, v in sorted(owners.items())]
    return out


def cat_state_record(src, name):
    """`cat:self` from one copy of cat_state.json. Keys starting with `_` are the engine's scratch and are left out."""
    with open(os.path.join(src, name), encoding="utf-8") as f:
        state = json.load(f)
    body = {k: v for k, v in state.items() if not k.startswith("_")}
    body["copy_of"] = "data/" + name          # also keeps the two copies distinct if the cat did not move between them
    return blk("cat", "cat:self", "CAT_STATE/1", "world", body, src={"store": "data/" + name})


def cat_events(src, n=N_EVENTS):
    return [blk("cat", "catev:found:%d" % ln, "CAT_EVENT/1", "instrument", row, vis="du",
                times={"event": row["ts"]}, src={"store": "data/cat_found_ledger.jsonl", "line": ln})
            for ln, row in _jsonl(os.path.join(src, "cat_found_ledger.jsonl"))[:n]
            if isinstance(row.get("ts"), (int, float))]


def tom_events(src, n=N_EVENTS):
    return [blk("tom", "tomev:%d" % ln, "TOM_EVENT/1", "instrument", row, vis="du", times={"event": row["ts"]},
                src={"store": "data/cat_tom_ledger.jsonl", "line": ln})
            for ln, row in _jsonl(os.path.join(src, "cat_tom_ledger.jsonl"))[:n]
            if isinstance(row.get("ts"), (int, float))]


def percepts(src, n=N_PERCEPTS, pin=1):
    """Du's percepts (his own words, readable by him) and one PERCEPT_OF link each to the cat's record, pinned."""
    rows = [(ln, r) for ln, r in _jsonl(os.path.join(src, HEAD[0]))
            if r.get("source") in ("look", "react") and isinstance(r.get("ts"), (int, float))][:n]
    out = []
    for ln, row in rows:
        pid = "percept:%d" % ln
        out.append(blk("du_percepts", pid, "PERCEPT/1", "du", {"source": row.get("source"), "text": row.get("text"),
                       "place": row.get("place"), "which": row.get("which")}, vis="du", origin="experienced",
                       times={"experienced": row["ts"]}, src={"store": "data/cat_referent_ledger.jsonl", "line": ln}))
        out.append(rel("du_percepts", "pof:" + pid, "PERCEPT_OF/1", pid, "cat:self", to_vol="cat", to_rev=pin))
    return out


def observer_records(percept_id):
    """A hidden rating of one percept by someone other than Du, and the situation bracket across three volumes."""
    rid = "rating:" + percept_id
    return [blk("observer", rid, "RATING/1", "script", {"rater": "fixture", "of": percept_id, "outcome": "no_evidence",
                "note": "a fixture rating, not a judgement"}, origin="inferred", status="candidate"),
            rel("observer", "rates:" + percept_id, "RATES/1", rid, percept_id, to_vol="du_percepts"),
            {"k": "bracket", "id": "sit:1", "t": "SITUATION/1", "by": "script", "via": VIA["observer"],
             "visibility": "lab", "status": "candidate"},
            {"k": "member", "id": "sit:1:m1", "br": "sit:1", "by": "script", "via": VIA["observer"],
             "visibility": "lab", "add": ["cat:self", percept_id, rid]}]


def build(folder, src=SRC, upto=6):
    """The fixture, one run per writer, in an order that makes Du write his links BEFORE the cat has written:
      1 schema   2 du_percepts (links to a cat record that does not exist yet)   3 cat (cat_state.json.prev)
      4 tom      5 observer    6 cat again (cat_state.json: `cat:self` becomes revision 2)
    Returns the id of the percept the observer rated."""
    du = percepts(src)
    first = du[0]["id"]
    steps = [("schema-1", "schema", schema_records),
             ("du-1", "du_percepts", lambda: du),
             ("cat-1", "cat", lambda: [cat_state_record(src, "cat_state.json.prev")] + cat_events(src)),
             ("tom-1", "tom", lambda: tom_events(src)),
             ("observer-1", "observer", lambda: observer_records(first)),
             ("cat-2", "cat", lambda: [cat_state_record(src, "cat_state.json")])]
    for run_id, vol, recs in steps[:upto]:
        write(folder, run_id, vol, recs())
    return first


if __name__ == "__main__":
    print(copy_sources())
