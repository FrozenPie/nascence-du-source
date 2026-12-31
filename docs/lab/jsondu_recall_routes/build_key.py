"""J-4566 step 1: the answer key. Written BEFORE any route is run, and built by none of them.

Method (independent of the routes): scan the raw journal lines (not the projection, not the door) for every
HYPOTHESIS block. Its object is read from the hypothesis id (hyp:inf_<object>_<ts>_<n>). The object's class word
comes from the OBJECT record (object_class, else the last token of the object id). The key for a case is every
EXPERIENCE record (a thought/fragment) whose `experienced` time is within +-WINDOW seconds of the hypothesis time
AND whose text contains that class word as a whole word. A case is kept when the key has at least MIN_KEY records.

Known bias, stated up front: the key is defined by the word, so a word-match baseline that is handed the word
can recover it. The routes under test are handed only a record id (the hypothesis), never the word.
"""
import json
import os
import re
import sys

VOL = sys.argv[1]
OUT = sys.argv[2]
WINDOW = 600.0
MIN_KEY = 3


def rd(name):
    with open(os.path.join(VOL, name), encoding="utf-8") as f:
        for line in f:
            if line.startswith("{"):
                try:
                    yield json.loads(line)
                except ValueError:
                    pass


world = list(rd("world.jsondu"))
objs = {r["id"]: r for r in world if r.get("t") == "OBJECT/1"}
hyps = [r for r in world if r.get("t") == "HYPOTHESIS/1" and r.get("k") == "block"]
exps = [r for r in rd("memory.jsondu") if r.get("t") == "EXPERIENCE/1"]
cases = []
for h in hyps:
    m = re.match(r"hyp:inf_(.+)_(\d+)_(\d+)$", h["id"])
    if not m:
        continue
    oid = "obj:" + m.group(1)
    o = objs.get(oid)
    # the most specific word is the one in the object id (garden_plant_dandelion_b443 -> dandelion); the
    # object_class field is too generic ("plant")
    toks = [t for t in m.group(1).split("_") if not re.fullmatch(r"[0-9a-f]{4}|\d+", t)]
    word = toks[-1].lower()
    ts = h["times"]["interpretation"]
    pat = re.compile(r"\b" + re.escape(word.lower()) + r"s?\b")
    key = [e["id"] for e in exps
           if abs(e["times"]["experienced"] - ts) <= WINDOW and pat.search(e["body"].get("content", "").lower())]
    cases.append({"hyp": h["id"], "object": oid, "word": word, "ts": ts, "n_key": len(key), "key": key,
                  "hyp_text": h["body"].get("hypothesis", "")[:200]})
kept = [c for c in cases if c["n_key"] >= MIN_KEY]
# Relaxation (only 1 of 9 hypotheses has nearby thoughts in the 4000-thought Phase 0 sample): extra cases are
# OBSERVATION records of objects, same key rule. One case per object, objects whose word is at least 5 letters,
# ranked by key size then id, up to EXTRA cases.
EXTRA = 5
obs_cases = {}
for r in world:
    if r.get("t") != "OBSERVATION/1" or r.get("k") != "block":
        continue
    m = re.match(r"obs:obs_(.+)_(\d+)(~\d+)?$", r["id"])
    if not m or not r.get("times"):
        continue
    toks = [t for t in m.group(1).split("_") if not re.fullmatch(r"[0-9a-f]{4}|\d+", t)]
    word = toks[-1].lower() if toks else ""
    if len(word) < 5 or any(c["word"] == word for c in kept):
        continue
    ts = list(r["times"].values())[0]
    pat = re.compile(r"\b" + re.escape(word) + r"s?\b")
    key = [e["id"] for e in exps
           if abs(e["times"]["experienced"] - ts) <= WINDOW and pat.search(e["body"].get("content", "").lower())]
    if len(key) >= MIN_KEY and (word not in obs_cases or len(key) > obs_cases[word]["n_key"]):
        obs_cases[word] = {"hyp": r["id"], "object": "obj:" + m.group(1), "word": word, "ts": ts, "n_key": len(key),
                           "key": key, "hyp_text": "(observation seed)", "seed_kind": "observation"}
extra = sorted(obs_cases.values(), key=lambda c: (-c["n_key"], c["hyp"]))[:EXTRA]
kept = kept + extra
json.dump({"window_s": WINDOW, "min_key": MIN_KEY, "n_hypotheses": len(cases), "cases": kept,
           "dropped": [{"hyp": c["hyp"], "word": c["word"], "n_key": c["n_key"]} for c in cases if c["n_key"] < MIN_KEY]},
          open(OUT, "w", encoding="utf-8"), indent=1)
print("hypotheses", len(cases), "kept", len(kept), [(c["word"], c["n_key"]) for c in kept])
