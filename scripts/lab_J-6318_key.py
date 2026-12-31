"""J-6318: draft the 120-item key for capability test 2 (spec: docs/reviews/memory_recall_changes_behaviour_J-6292_2026-12-18.md).

Five classes x three age bands x 8 items, from event records that are not the memory store: did (hands_trace),
told (founder_conversation_log), read (book_selection_log), world (the world's answer lines in nascence.log), held
(commitment_ledger `formed` rows). No model, no store, reads live files only; writes --out (ignored by git, it holds
Travis's words). The key is a DRAFT: the spec wants a second reader before any run. Deterministic for --seed and --now.

  python scripts/lab_J-6318_key.py --out data/lab/J-6318 [--now EPOCH]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import autobio_recall_probe as ab  # noqa: E402  (pure loaders and token helpers)

BANDS = (("1-7d", 1, 7), ("8-30d", 8, 30), ("over30d", 30, 400))
PER_CELL = 8
_WORLD = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ \[nascence\.monologue\] \[monologue\] DISPATCH (\w+) [—-] (.+)$")


# verbs whose DISPATCH line is what the world showed; write / intention lines are his own words
_WORLD_VERBS = {"look", "move", "harvest", "beachcomb", "door", "gather", "lamp", "fieldcraft", "water", "sow",
                "mow", "fire", "cat", "shore", "weed", "grate"}


def load_world(data_dir, t0, t1):
    out = []
    with open(data_dir / "nascence.log", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if "] DISPATCH " not in line:
                continue
            m = _WORLD.match(line.rstrip("\n"))
            if not m or m.group(2) not in _WORLD_VERBS:
                continue
            ts = ab.local_to_epoch(datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
            if t0 <= ts <= t1 and len(ab.words(m.group(3))) >= 20:
                out.append({"source": "world_answer", "ts": ts, "locator": m.group(1), "verb": m.group(2), "text": m.group(3)})
    return out


def load_held(data_dir, t0, t1):
    out = []
    for r in ab._jsonl(data_dir / "commitment_ledger.jsonl"):
        try:
            ts = float(r.get("ts"))
        except (TypeError, ValueError):
            continue
        text = str(r.get("statement") or "")
        if r.get("event") == "formed" and t0 <= ts <= t1 and len(ab.words(text)) >= 8:
            out.append({"source": "commitment_formed", "ts": ts, "locator": str(r.get("id", "")), "text": text})
    return out


CLASSES = {"did": ab.load_hands, "told": ab.load_human, "read": ab.load_books, "world": load_world, "held": load_held}
ASK = {
    "did": "There was a time I was thinking this, with some words left out: \"{cue}\". What did I then do, with what, and where?",
    "told": "Travis once began telling me something with these words: \"{cue}\". What did he go on to say?",
    "read": "What was {cue}? Which book was it?",
    "world": "Once, when I did something, the world's answer began: \"{cue}\". What did it go on to show me?",
    "held": "I once resolved something that began: \"{cue}\". What was the rest of it?",
}


def question(cls, ev, df):
    """ev with cue, details and question, or None when fewer than two details survive masking."""
    if cls in ("did", "told", "read"):
        ev = ab.build_question(dict(ev), df)
        if ev is None:
            return None
    else:
        ws = ev["text"].split()
        head = 8 if cls == "world" else 6
        if len(ws) < head + 4:
            return None
        cue = " ".join(ws[:head])
        det = ab.distinctive(" ".join(ws[head:]), df, 3, exclude=ab.stems(cue))
        if len(det) < 2:
            return None
        ev = dict(ev, cue=cue, details=[{"kind": "word", "value": w} for w in det])
    q = ASK[cls].format(cue=ev["cue"])
    if cls == "read":   # many sittings share a subject, so the day is what makes the answer single
        q = f"On {ab.to_date(ev['ts']):%d %B %Y}: " + q
    if any(ab.stem(d["value"].lower()) in ab.stems(q) for d in ev["details"] if d["kind"] not in ("tool", "place")):
        return None   # the question never contains the answer
    ev["question"] = q
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-dir", default=str(ROOT / "data"))
    ap.add_argument("--now", type=float, default=None)
    ap.add_argument("--seed", type=int, default=6318)
    ap.add_argument("--top-up", action="store_true", help="fill a class to 24 from its other age bands")
    ap.add_argument("--name", default="key_draft", help="file stem under --out")
    a = ap.parse_args()
    data, now = Path(a.data_dir), a.now or time.time()
    rng = random.Random(a.seed)
    pools = {c: f(data, now - 400 * 86400, now - 86400) for c, f in CLASSES.items()}
    df = collections.Counter()
    for evs in pools.values():
        for e in evs:
            df.update(ab.stems(" ".join(str(e.get(k, "")) for k in ("thought", "text", "title"))))
    items, short, used, topped = [], [], set(), []

    def take(cls, band, cell, want, got=0):
        """Up to `want` more items from this cell's shuffled events (consumed from the front), numbered after `got`."""
        while cell and got < want:
            e = cell.pop(0)
            q = question(cls, e, df)
            if q is None or q["question"] in used:
                continue
            used.add(q["question"])
            gold = e.get("text") or e.get("thought") or f"{e.get('title')} ({e.get('subject')})"
            got += 1
            items.append({"id": f"{cls}-{band}-{got}", "class": cls, "band": band, "ts": e["ts"],
                          "date": str(ab.to_date(e["ts"])), "question": q["question"], "details": q["details"],
                          "gold_record": gold, "source": e["source"], "locator": e["locator"],
                          "second_reader": ""})
        return got

    for cls, evs in pools.items():
        cells, got = {}, {}
        for band, lo, hi in BANDS:
            cells[band] = [e for e in evs if now - hi * 86400 <= e["ts"] < now - lo * 86400]
            rng.shuffle(cells[band])
            pool_n = len(cells[band])
            got[band] = take(cls, band, cells[band], PER_CELL)
            if got[band] < PER_CELL:
                short.append(f"{cls}/{band}: {got[band]} of {PER_CELL} (pool {pool_n})")
        # --top-up: a class short of 24 takes one more at a time from its other bands, so each class still has 24
        while a.top_up and sum(got.values()) < PER_CELL * len(BANDS):
            before = sum(got.values())
            for band, _, _ in BANDS:
                if sum(got.values()) < PER_CELL * len(BANDS):
                    n = take(cls, band, cells[band], got[band] + 1, got[band])
                    if n > got[band]:
                        topped.append(f"{cls}-{band}-{n}")
                    got[band] = n
            if sum(got.values()) == before:
                break
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items).encode("utf-8")
    (out / f"{a.name}.jsonl").write_bytes(body)
    meta = {"items": len(items), "sha256": hashlib.sha256(body).hexdigest(), "now": now, "seed": a.seed,
            "pools": {c: len(v) for c, v in pools.items()}, "short_cells": short, "topped_up": topped,
            "by_class": dict(collections.Counter(i["class"] for i in items))}
    (out / f"{a.name}.meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
