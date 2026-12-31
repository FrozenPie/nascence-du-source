r"""J-6212 (D-1526): where else do object hypotheses form? Read-only replay, no model calls.

Runs the live gate (core.object_hypothesis, precision gate on) over each place Du's own words are stored, and
asks two things per place: how many claims the SAME gate finds there about a thing he had already looked at,
and what they are. Every extracted claim is written whole to --out for a hand read.

    python scripts/_replay_J-6212_hypothesis_places.py --data C:/Nascence/data --out <scratch>.jsonl

Reads files with open(); writes only --out. core.object_hypothesis is pure text logic (no store).
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import object_hypothesis as oh  # noqa: E402
from core import object_places as op  # noqa: E402

LOOK_WINDOW_S = 1800.0


def rows(path):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def places(data):
    """(place, ts, text) for every stored piece of his own words."""
    j = lambda *p: os.path.join(data, *p)
    for r in rows(j("monologue_log.jsonl")):
        yield "thought", r.get("ts"), f"{r.get('thought') or ''} {r.get('intention') or ''}"
    for r in rows(j("journal_observation_log.jsonl")):
        yield "field_journal", r.get("ts"), r.get("entry")
    for r in rows(j("founder_conversation_log.jsonl")):
        yield "reply_to_travis", r.get("ts"), r.get("entity")
    for r in rows(j("letter_store", "letters.jsonl")):
        if r.get("from") == "du":
            yield "letter", r.get("ts"), r.get("text")
    for r in rows(j("subconscious_log.jsonl")):
        yield "contemplation", r.get("ts"), r.get("contemplation")
    for r in rows(j("deliberation_log.jsonl")):   # raw only: grounding / integrated are not his words
        yield "deliberation_raw", r.get("ts"), r.get("raw")
    for r in rows(j("curiosity_log.jsonl")):
        for q in r.get("questions") or []:
            yield "curiosity_question", r.get("ts"), q if isinstance(q, str) else (q or {}).get("question")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(os.path.join(a.data, "world_substrate.json"), encoding="utf-8") as fh:
        store = json.load(fh)
    objs = {}
    for oid, o in store.items():
        ts = sorted(float(x["timestamp"]) for x in o.get("observations") or [] if x.get("timestamp"))
        if ts:
            objs[oid] = (o.get("object_class", ""), o.get("name", ""), ts)
    looks = sorted((t, oid) for oid, (_c, _n, tss) in objs.items() for t in tss)
    look_ts = [t for t, _ in looks]
    anchors = {oid: oh.head_anchors(c, n) for oid, (c, n, _t) in objs.items()}
    anchor_res = {oid: re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(an))) + r")s?\b")
                  for oid, an in anchors.items() if an}

    funnel = collections.defaultdict(collections.Counter)
    hits, seen = [], set()
    for place, ts, text in places(a.data):
        if not text or not ts:
            continue
        ts = float(ts)
        f = funnel[place]
        f["texts"] += 1
        low = text.lower()
        # as live today: only the last-looked object, only inside the window
        i = bisect.bisect_right(look_ts, ts) - 1
        last = looks[i][1] if i >= 0 and ts - looks[i][0] <= LOOK_WINDOW_S else None
        if last:
            f["in_look_window"] += 1
        named = [oid for oid, rx in anchor_res.items()
                 if objs[oid][2][0] <= ts and rx.search(low)]   # looked at before he said it
        if not named:
            continue
        f["names_a_looked_thing"] += 1
        # several objects can share an anchor ("the thyme" x2): the one looked at most recently before ts
        named.sort(key=lambda oid: -objs[oid][2][bisect.bisect_right(objs[oid][2], ts) - 1])
        got = set()
        for oid in named:
            cls, name, tss = objs[oid]
            claim = oh.extract(text, cls, name)
            if not claim or claim[0] in got:
                continue
            got.add(claim[0])
            key = (claim[0].lower(), name)
            if key in seen:
                f["repeat_claim"] += 1
                continue
            seen.add(key)
            seen_ts = tss[bisect.bisect_right(tss, ts) - 1]
            as_live = oid == last
            f["claims"] += 1
            f["claims_live_path" if as_live else "claims_new_reach"] += 1
            hits.append({"place": place, "ts": ts, "object_id": oid, "name": name, "claim": claim[0],
                         "conf": claim[1], "live_path": as_live, "since_look_s": round(ts - seen_ts),
                         "text": text})
    # the two places J-6212 built (core/object_places.py), over the same stored words
    built, bseen = collections.defaultdict(collections.Counter), set()
    for place, ts, text in places(a.data):
        if not text or not ts:
            continue
        ts = float(ts)
        things = [{"object_id": oid, "object_class": c, "name": n, "looked_ts": tss[bisect.bisect_right(tss, ts) - 1]}
                  for oid, (c, n, tss) in objs.items() if tss[0] <= ts]
        i = bisect.bisect_right(look_ts, ts) - 1
        last = looks[i][1] if i >= 0 and ts - looks[i][0] <= LOOK_WINDOW_S else None
        for cand in op.candidates(text, things):
            # "named" on the last-looked thing is what the live latch already does
            if cand["place"] == "named" and cand["object_id"] == last:
                continue
            key = (cand["place"], cand["claim"].lower())
            if key in bseen:
                continue
            bseen.add(key)
            built[place][cand["place"]] += 1
            hits.append({"place": f"{place}/{cand['place']}", "ts": ts, "object_id": cand["object_id"],
                         "name": cand["name"], "claim": cand["claim"], "conf": cand["confidence"],
                         "since_look_s": round(ts - cand["looked_ts"]), "text": text})
    with open(a.out, "w", encoding="utf-8") as fh:
        for h in hits:
            fh.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"objects looked at: {len(objs)}  claims: {len(hits)}  -> {a.out}")
    for place, c in funnel.items():
        print(place, dict(c))
    for place, c in built.items():
        print("built", place, dict(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
