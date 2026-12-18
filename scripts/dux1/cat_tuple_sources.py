"""DuX1 cat tuple lab: read-only extract for the "which cat" label join (lab only; nothing in Du imports this).

Reads, for reading only: data/cat_referent_ledger.jsonl (every row, with its line number), data/cat_loop_ledger.jsonl
(the grey cat's published state), data/cat_tom_ledger.jsonl and data/cat_tom_state.json (the second cat, the tom),
data/geometry_tuples.jsonl (291 MB: streamed line by line, only a slim label row is kept per line, only from `since`
on), and the existing lab volumes in docs/lab/dux1_cat_data (through the library's reader). Nothing is written
under data/. No model call.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import journal as J                      # noqa: E402
import cat_sources as CS                 # noqa: E402
import cat_volumes as CV                 # noqa: E402

LIVE = CS.LIVE
CAT_LAB = CV.OUT
TS_HEAD = re.compile(rb'^\{"ts": ?([0-9.]+)')


def slim_tuple(row):
    """The situation labels of one geometry tuple the join uses (core/geometry_census.py snapshot, about line 329)."""
    obj = row.get("objects") or {}
    cat = obj.get("cat") or {}
    return {"ts": row.get("ts"), "place": row.get("place"), "standpoint": row.get("standpoint"),
            "in_transit": row.get("in_transit"), "cat_at": row.get("cat_at"), "cat_loc": cat.get("location"),
            "cat_act": cat.get("activity"), "distant": bool(obj.get("distant_cat_recent")),
            "cat_ref": row.get("cat_ref"), "light": row.get("light_band"), "sun": (row.get("sun") or {}).get("phase")}


def tuples(path, since):
    """Slim label rows from `since` on, in file order. The file is streamed; a line is parsed only when its leading
    ts is at or after `since` (or cannot be read cheaply)."""
    out, bad = [], 0
    with open(path, "rb") as f:
        for line in f:
            m = TS_HEAD.match(line)
            if m and float(m.group(1)) < since:
                continue
            try:
                row = json.loads(line.decode("utf-8", "replace"))
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict) and isinstance(row.get("ts"), (int, float)) and row["ts"] >= since:
                out.append(slim_tuple(row))
    out.sort(key=lambda r: r["ts"])
    return out, bad


def tom_visits(rows):
    """[(begin, end, where)] from the tom ledger's visit_begin / visit_end pairs, and the moments he was shown or heard."""
    visits, events, open_ = [], [], None
    for _n, r in rows:
        k = r.get("kind")
        if k == "visit_begin":
            open_ = [r["ts"], None, r.get("where")]
        elif k == "visit_end" and open_:
            open_[1] = r["ts"]
            visits.append(tuple(open_))
            open_ = None
        elif k == "seen":
            events.append((r["ts"], r["ts"], "seen", r.get("his_place")))
        elif k == "yowl":
            events.append((r["ts"], r["ts"] + float(r.get("until_s") or 0), "yowl", r.get("his_place")))
    if open_:
        visits.append((open_[0], open_[0] + 3600, open_[2]))
    return visits, events


def cat_lab_records(folder=CAT_LAB):
    """({id: record with "_volume"}, {bracket id: [member ids]}) of the existing cat lab volumes, through the
    library's reader (journal.load_view). Read only."""
    view = J.load_view(folder)
    return view.current, view.members


def extract(live=LIVE):
    ref, bad_ref = _jsonl(live, "cat_referent_ledger.jsonl")
    loop, _ = _jsonl(live, "cat_loop_ledger.jsonl")
    tom, _ = _jsonl(live, "cat_tom_ledger.jsonl")
    with open(os.path.join(live, "cat_tom_state.json"), "rb") as f:
        tom_state = json.loads(f.read().decode("utf-8"))
    with open(os.path.join(live, "cat_state.json"), "rb") as f:
        grey_state = json.loads(f.read().decode("utf-8"))
    since = min(r["ts"] for _n, r in ref) - 3600 if ref else 0
    tup, bad_t = tuples(os.path.join(live, "geometry_tuples.jsonl"), since)
    visits, events = tom_visits(tom)
    return {"referents": ref, "pubs": [(r["ts"], r["tuple"].get("location"), r["tuple"].get("activity"))
                                       for _n, r in loop if r.get("kind") == "publish" and isinstance(r.get("tuple"), dict)],
            "tom_visits": visits, "tom_events": events, "tuples": tup,
            "tom_state": {k: tom_state.get(k) for k in ("born_ts", "scars", "location", "visits", "fights", "standoffs",
                                                        "seen_close", "first_close_ts", "yowl_bouts", "ate_from_saucer")},
            "tom_ledger": {"rows": len(tom), "first_ts": tom[0][1]["ts"] if tom else None,
                           "last_ts": tom[-1][1]["ts"] if tom else None},
            "grey_state": {k: grey_state.get(k) for k in ("name", "born_ts", "appeared_ts", "phase")},
            "grey_distant": grey_state.get("distant"),
            "skipped": {"referent": bad_ref, "tuples": bad_t}}


def _jsonl(live, name):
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


def save(src, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(src, f, ensure_ascii=False)
    return path


def load(path):
    with open(path, encoding="utf-8") as f:
        src = json.load(f)
    for key in ("referents", "pubs", "tom_visits", "tom_events"):
        src[key] = [tuple(x) for x in src[key]]
    return src
