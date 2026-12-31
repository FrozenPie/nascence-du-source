"""J-5465 (F-6438): rebuild the J-3048 REFUTED gold pairs.  READ-ONLY toward Du, no model calls.

F-6438: the ruling-to-tension join is only reliable where data/tension_judge_attempts.jsonl covers the ruling.
  in-window (J-3050 log, 11-07+)  tension_id and label come from the attempts row; the full thought is the resolved_thought
                                  light event within MATCH_S whose first 40 chars match (the log keeps only thought[:300]).
  pre-window (the 60 v1 refuted)  tension_id_reliable=False, no member events; label and thought only.
The v1 closures are copied unchanged (their id comes from the tension record itself). v1 files are not touched.

build   writes v2/gold_pairs.jsonl and v2/blind_sheet.txt (refuted only, shuffled, no verdict or sim)
labels  merges v2/refuted_labels.json with the v1 closure labels into v2/gold_labels.json
"""
from __future__ import annotations

import collections
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

import j3048_tension_gold_build as b

V1 = b.OUT
V2 = b.OUT / "v2"
MATCH_S = 120.0
SEED = 5465


def _head(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()[:40]


def in_window_pairs(conn, attempts: list, tensions: list, light_rows: list) -> tuple:
    by_id = {t["id"]: t for t in tensions}
    by_head = collections.defaultdict(list)
    for r in light_rows:
        by_head[_head(r[3])].append(r)
    out, st = [], collections.Counter()
    for a in attempts:
        if a.get("verdict") != "refuted":
            continue
        st["refuted_attempts"] += 1
        cands = [r for r in by_head.get(_head(a.get("thought")), []) if abs(r[1] - a["ts"]) <= MATCH_S]
        if not cands:
            st["no_light_event"] += 1
            continue
        t = by_id.get(a["tension_id"])
        if t is None:
            st["tension_record_gone"] += 1
            continue
        ev = min(cands, key=lambda r: abs(r[1] - a["ts"]))
        out.append({"source": "refuted", "tension_id": a["tension_id"], "tension_id_reliable": True,
                    "label": a["label"], "count": t.get("count"), "thought": ev[3] or "", "thought_full_found": True,
                    "about": b.about_of(ev[2]), "ts": a["ts"], "sim": a.get("sim"), "event_id": ev[0],
                    "events": b.member_events(conn, t, a["ts"], chars=sys.maxsize),
                    "panel": {"verdict": False, "how": "attempts_log"}})
    return out, st


def mark_pre_window(pair: dict, window_start: float) -> dict:
    """A v1 refuted pair: its tension id came from the label/centroid join, so drop the id's member events."""
    if pair["ts"] >= window_start:
        raise ValueError(f"{pair['gid']} is in the attempts window; rebuild it from the log instead")
    return dict(pair, tension_id_reliable=False, events=[])


def blind_text(r: dict) -> str:
    if r["tension_id_reliable"]:
        return b.blind_text(r)
    return f"=== {r['gid']} ===\nTENSION: {r['label']}\nTHOUGHT: {r['thought']}\n"


def build() -> None:
    conn = sqlite3.connect(b.DB_URI, uri=True)
    attempts = b._jl(b.LIVE / "tension_judge_attempts.jsonl")
    window_start = min(a["ts"] for a in attempts)
    v1 = b._jl(V1 / "gold_pairs.jsonl")
    closures = [dict(r, tension_id_reliable=True) for r in v1 if r["source"] == "closure"]
    old = [mark_pre_window(r, window_start) for r in v1 if r["source"] == "refuted"]
    light_rows, _ = b.load_light(conn)
    pool, st = in_window_pairs(conn, attempts, b.load_tensions(), light_rows)
    new = b.pick_refuted(pool, 60, SEED)
    for k, r in enumerate(new, 1):
        r["gid"] = f"N{k:03d}"
    V2.mkdir(parents=True, exist_ok=True)
    with open(V2 / "gold_pairs.jsonl", "w", encoding="utf-8") as f:
        for r in closures + old + new:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    sheet = old + new
    random.Random(SEED + 1).shuffle(sheet)
    (V2 / "blind_sheet.txt").write_text("\n".join(blind_text(r) for r in sheet), encoding="utf-8")
    print(f"closures {len(closures)} pre-window {len(old)} in-window {len(new)} of pool {len(pool)}; {dict(st)}")


def labels() -> None:
    rows = b._jl(V2 / "gold_pairs.jsonl")
    v1 = json.loads((V1 / "gold_labels.json").read_text(encoding="utf-8"))
    mine = json.loads((V2 / "refuted_labels.json").read_text(encoding="utf-8"))
    out = {}
    for r in rows:
        g = r["gid"]
        if r["source"] == "closure":
            out[g] = v1["labels"][g]
        else:
            code = mine["labels"][g]          # "S" | "R" | "U", "?" suffix = unsure
            out[g] = {"label": code[0], "unsure": code.endswith("?")}
    doc = {"labeller": mine["labeller"], "written_before_replay": True,
           "criteria": v1["criteria"] + " v2 (J-5465): closure labels carried from v1; refuted pairs relabelled, "
                       "pre-window ones from label and thought only (no member events).",
           "labels": out}
    (V2 / "gold_labels.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    c = collections.Counter((r["source"], r["tension_id_reliable"], out[r["gid"]]["label"]) for r in rows)
    print(sorted(c.items()))
    print("unsure", sum(v["unsure"] for v in out.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"build": build, "labels": labels}[sys.argv[1]]()
