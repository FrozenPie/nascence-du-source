"""DuX1 cat lab: read the live cat sources READ-ONLY and return plain rows (lab only; nothing in Du imports this).

Every live file is opened for reading only; the memory database is opened `mode=ro` and asked only selective
questions (a `content LIKE` filter with a LIMIT, or a `timestamp` range). Nothing is written under data/.
`extract()` returns a dict that `cat_volumes.build` takes; `save()` writes it under docs/lab/dux1_cat_data/src so a
build can be repeated without touching the live files again.
"""
import json
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LIVE = os.path.join(REPO, "data")
OUT = os.path.join(REPO, "docs", "lab", "dux1_cat_data")
SRC_FILE = os.path.join(OUT, "src", "cat_extract.json")
TOM_FILE = os.path.join(OUT, "src", "cat_tom_extract.json")
OWN = ("inner_thought", "lived", "action", "journal", "sound", "gist", "active_imagination", "resolution",
       "night_thought")
FRAG_COLS = "fragment_id, timestamp, origin, layer, content"
EARLY_DAYS = 10
EARLY_LIMIT = 12
NAME_LIMIT = 400


def _jsonl(name):
    """[(line number, row)] of one live ledger; a line that is not a JSON object is skipped and counted."""
    out, bad = [], 0
    with open(os.path.join(LIVE, name), "rb") as f:
        for n, line in enumerate(f, 1):
            try:
                row = json.loads(line.decode("utf-8"))
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict) and isinstance(row.get("ts"), (int, float)):
                out.append((n, row))
            else:
                bad += 1
    return out, bad


def _fragments(db, where, args, limit):
    rows = db.execute("SELECT %s FROM memory_fragments WHERE %s ORDER BY timestamp LIMIT %d"
                      % (FRAG_COLS, where, int(limit)), args).fetchall()
    return [dict(zip(("fragment_id", "ts", "origin", "layer", "content"), r)) for r in rows]


def extract(live=LIVE):
    with open(os.path.join(live, "cat_state.json"), "rb") as f:
        state = json.loads(f.read().decode("utf-8"))
    ident = {k: state.get(k) for k in ("phase", "name", "born_ts", "appeared_ts", "quirks", "firsts", "last_seen",
                                       "location", "activity", "mood", "name_invited")}
    src = {"state": ident, "skipped": {}}
    loop, src["skipped"]["cat_loop_ledger.jsonl"] = _jsonl("cat_loop_ledger.jsonl")
    # the world's side: a publish row only where her place or what she is doing changed (record on change)
    src["changes"] = [(n, r) for n, r in loop if r.get("kind") == "publish" and isinstance(r.get("tuple"), dict)
                      and (r.get("first") or (r.get("from") or {}).get("location") != r["tuple"].get("location")
                           or (r.get("from") or {}).get("activity") != r["tuple"].get("activity"))]
    src["publish_rows"] = sum(1 for _n, r in loop if r.get("kind") == "publish")
    # his side: the cat line that rode into his scene (what he was shown, whole)
    src["rides"] = [(n, r) for n, r in loop if r.get("kind") == "ride" and r.get("on") and r.get("text")]
    for key, name in (("hunts", "cat_hunt_ledger.jsonl"), ("harm", "cat_harm_ledger.jsonl"),
                      ("calls", "cat_call_ledger.jsonl"), ("seek", "cat_seek_ledger.jsonl")):
        src[key], src["skipped"][name] = _jsonl(name)
    ref, src["skipped"]["cat_referent_ledger.jsonl"] = _jsonl("cat_referent_ledger.jsonl")
    src["referent_rows"] = len(ref)
    src["referents"] = [(n, r) for n, r in ref if r.get("which") == "grey"]
    db = sqlite3.connect("file:%s?mode=ro" % os.path.join(live, "memory", "nascence.db").replace("\\", "/"), uri=True)
    try:
        own = "origin IN (%s)" % ",".join("?" * len(OWN))
        a = float(state.get("appeared_ts") or 0)
        src["frag_early"] = _fragments(
            db, "timestamp BETWEEN ? AND ? AND " + own + " AND (content LIKE '% cat %' OR content LIKE '% cat.%' "
            "OR content LIKE '% cat,%') AND content NOT LIKE '[Travis said to me]%'",
            (a - 86400, a + EARLY_DAYS * 86400) + OWN, EARLY_LIMIT)
        src["frag_naming"] = _fragments(db, "origin='action' AND content LIKE '%gave her a name today%'", (), 10)
        src["frag_firsts"] = _fragments(db, "origin='action' AND content LIKE 'cat_first %'", (), 20)
        name = state.get("name")
        src["frag_name"] = (_fragments(db, own + " AND content LIKE ?", OWN + ("%" + name + "%",), NAME_LIMIT)
                            if name else [])
    finally:
        db.close()
    return src


def save(src, path=SRC_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(src, f, ensure_ascii=False)
    return path


def extract_tom(live=LIVE):
    """The second cat, read-only: every row of his ledger, the slim state, and Du's referent rows that say tom."""
    tom, bad = _jsonl_at(live, "cat_tom_ledger.jsonl")
    ref, _ = _jsonl_at(live, "cat_referent_ledger.jsonl")
    with open(os.path.join(live, "cat_tom_state.json"), "rb") as f:
        st = json.loads(f.read().decode("utf-8"))
    return {"tom": tom, "tom_state": {k: st.get(k) for k in ("born_ts", "scars", "seen_close", "first_close_ts",
                                                             "visits", "fights", "standoffs", "yowl_bouts")},
            "referents_tom": [(n, r) for n, r in ref if r.get("which") == "tom"], "tom_skipped": bad}


def _jsonl_at(live, name):
    out, bad = [], 0
    with open(os.path.join(live, name), "rb") as f:
        for n, line in enumerate(f, 1):
            try:
                row = json.loads(line.decode("utf-8"))
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict) and isinstance(row.get("ts"), (int, float)):
                out.append((n, row))
            else:
                bad += 1
    return out, bad


def save_tom(src, path=TOM_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({k: src[k] for k in ("tom", "tom_state", "referents_tom", "tom_skipped") if k in src}, f,
                  ensure_ascii=False)
    return path


def save_all(src):
    save(src)
    return src


def load(path=SRC_FILE, tom_path=TOM_FILE):
    with open(path, encoding="utf-8") as f:
        src = json.load(f)
    if tom_path and os.path.exists(tom_path):
        with open(tom_path, encoding="utf-8") as f:
            src.update(json.load(f))
    for key in ("changes", "rides", "hunts", "harm", "calls", "seek", "referents", "tom", "referents_tom"):
        if key in src:
            src[key] = [tuple(x) for x in src[key]]
    return src


if __name__ == "__main__":
    s = extract()
    print(save(s), {k: len(v) for k, v in s.items() if isinstance(v, list)})
