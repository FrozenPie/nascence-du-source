"""J-5909, sleep_as_a_mode 3.8 Phase 4a: offline reading of night-arrival pairs with the hot-lane model.

Reads data/arrival_links.jsonl, the frontier files and the memory store (sqlite mode=ro) only; imports nothing from core.
Writes only under docs/lab/J-5909_data/. Texts go into the prompt whole; a pair that would not fit the window is skipped
and counted. Subcommands: sample, read (needs llama-server on :11433), volume, measure.
"""
import collections
import hashlib
import json
import random
import re
import shutil
import sqlite3
import statistics
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "docs" / "lab" / "J-5909_data"
SERVER = "http://127.0.0.1:11433"
SEED = 5909
NUM_CTX, MAX_TOKENS = 24576, 800
BANDS = (("high", 0.63, 9.0, 34), ("middle", 0.55, 0.60, 33), ("floor", 0.50, 0.52, 33))
N_CONTROL = 15
RELATIONS = ("supports", "cuts_against", "follows_from", "bears_other", "does_not_bear")
METHOD = "pair_read_prompt_v1 temperature=0.2 thinking=off, both texts whole"

SYSTEM = (
    "I am reading two things side by side: a passage I took in from my reading, and one thing I am holding open "
    "(a claim or a question of mine). I say how the passage bears on what I am holding, judging only from the two "
    "texts in front of me. Any of the answers below is a good answer.\n\n"
    "supports: the passage gives me a reason to think the claim holds, or helps answer the question the way it leans.\n"
    "cuts_against: the passage gives me a reason to doubt the claim, or counts against what the question assumes.\n"
    "follows_from: one of the two follows from the other (I say which way).\n"
    "bears_other: the passage bears on it in some other way (I say how).\n"
    "does_not_bear: the passage does not bear on it.\n\n"
    "I reply with one JSON object and nothing else:\n"
    '{"relation": "supports|cuts_against|follows_from|bears_other|does_not_bear", '
    '"why": "one or two sentences", "sure": a number from 0 to 1 saying how sure I am}'
)
USER = "THE PASSAGE I TOOK IN:\n\n{passage}\n\nWHAT I AM HOLDING OPEN:\n\n{hyp}"


def jl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def links():
    out = {}
    for r in jl(DATA / "arrival_links.jsonl"):
        for tok in r["l"].split():
            h, _, s = tok.rpartition(":")
            k = (r["a"], h)
            out[k] = max(out.get(k, 0.0), int(s) / 10000.0)
    return out


def hypotheses():
    d = {}
    for f in ("frontier.json", "frontier_archive.json"):
        for q in json.load(open(DATA / f, encoding="utf-8")).get("questions") or []:
            if q.get("id") and q.get("q"):
                d.setdefault(q["id"], q)
    return d


def arrival_text(aid):
    """Same join as core/night_arrivals.py fetch_text_from_store."""
    db = sqlite3.connect("file:%s?mode=ro" % (DATA / "memory" / "nascence.db").as_posix(), uri=True, timeout=5)
    try:
        rows = db.execute("select content from memory_fragments where encounter_id=? order by rowid", (aid,)).fetchall()
    finally:
        db.close()
    return " ".join(re.sub(r"^\[From '.*?'\]\s*", "", r[0] or "") for r in rows).strip()


def sample():
    rng = random.Random(SEED)
    L, H = links(), hypotheses()
    texts = {a: arrival_text(a) for a in sorted({a for a, _ in L})}
    usable = {k: s for k, s in L.items() if k[1] in H and texts[k[0]]}
    per_a, per_h, picked = collections.Counter(), collections.Counter(), []
    for band, lo, hi, want in BANDS:
        pool = sorted(k for k, s in usable.items() if lo <= s < hi)
        rng.shuffle(pool)
        got = []
        while pool and len(got) < want:
            # least-used arrival first, then least-used hypothesis; ties keep the shuffled order
            i = min(range(len(pool)), key=lambda j: (per_a[pool[j][0]], per_h[pool[j][1]], j))
            a, h = pool.pop(i)
            per_a[a] += 1
            per_h[h] += 1
            got.append({"a": a, "h": h, "sim": usable[(a, h)], "band": band, "control": False})
        picked += got
    arrs, hyps = sorted({a for a, _ in usable}), sorted({h for _, h in usable})
    seen = set()
    while len(seen) < N_CONTROL:
        k = (rng.choice(arrs), rng.choice(hyps))
        if k not in L and k not in seen:
            seen.add(k)
            picked.append({"a": k[0], "h": k[1], "sim": None, "band": "control", "control": True})
    rng.shuffle(picked)
    meta = {"seed": SEED, "link_pairs": len(L), "usable_pairs": len(usable), "arrivals": len(arrs), "hyps": len(hyps),
            "links_sha256": hashlib.sha256((DATA / "arrival_links.jsonl").read_bytes()).hexdigest(),
            "bands": [list(b) for b in BANDS], "band_pool": {b[0]: sum(1 for s in usable.values() if b[1] <= s < b[2]) for b in BANDS}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sample.json").write_text(json.dumps({"meta": meta, "pairs": picked}, indent=1), encoding="utf-8")
    print(meta)
    print(collections.Counter(p["band"] for p in picked), "arrivals", len({p["a"] for p in picked}),
          "hyps", len({p["h"] for p in picked}))


def post(path, body):
    req = urllib.request.Request(SERVER + path, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode("utf-8"))


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None, "no json object"
    try:
        o = json.loads(m.group(0))
    except Exception as exc:
        return None, "bad json: %s" % exc
    if o.get("relation") not in RELATIONS:
        return None, "relation outside the five"
    try:
        sure = float(o.get("sure"))
    except Exception:
        return None, "sure is not a number"
    if not 0 <= sure <= 1:
        return None, "sure outside 0..1"
    return {"relation": o["relation"], "why": str(o.get("why") or ""), "sure": sure}, None


def read():
    pairs = json.loads((OUT / "sample.json").read_text(encoding="utf-8"))["pairs"]
    H = hypotheses()
    with urllib.request.urlopen(SERVER + "/props", timeout=30) as r:
        model = Path(json.loads(r.read())["model_path"]).name
    path = OUT / "readings.jsonl"
    done = {(r["a"], r["h"]) for r in jl(path)} if path.exists() else set()
    for i, p in enumerate(pairs):
        if (p["a"], p["h"]) in done:
            continue
        passage, hyp = arrival_text(p["a"]), H[p["h"]]["q"]
        user = USER.format(passage=passage, hyp=hyp)
        ntok = len(post("/tokenize", {"content": SYSTEM + "\n" + user})["tokens"])
        row = dict(p, i=i, model=model, prompt_tokens_est=ntok, passage_chars=len(passage),
                   passage_sha1=hashlib.sha1(passage.encode("utf-8")).hexdigest(), hyp_text=hyp,
                   hyp_kind=H[p["h"]].get("kind") or H[p["h"]].get("source"))
        if ntok + MAX_TOKENS + 64 > NUM_CTX:
            row["skipped"] = "over window"
        else:
            t0 = time.time()
            res = post("/v1/chat/completions", {
                "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                "temperature": 0.2, "seed": SEED, "max_tokens": MAX_TOKENS,
                "chat_template_kwargs": {"enable_thinking": False}})
            ch = res["choices"][0]
            row.update(seconds=round(time.time() - t0, 3), read_at=round(t0, 3), raw=ch["message"].get("content"),
                       finish=ch.get("finish_reason"), usage=res.get("usage"))
            parsed, err = parse(row["raw"])
            row.update(parsed or {"parse_error": err})
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(i, row.get("seconds"), row.get("relation") or row.get("parse_error") or row.get("skipped"), flush=True)


def volume():
    """Build the lab DuX1 volume from readings.jsonl and validate it. No change to scripts/dux1."""
    sys.path.insert(0, str(ROOT / "scripts" / "dux1"))
    import journal as J
    import validate as V
    import projection as P
    from door import Door
    rows = [r for r in jl(OUT / "readings.jsonl") if r.get("relation")]
    base = {"by": "script", "via": "J-5909/1", "visibility": "lab"}
    schema = [dict(base, k="block", id="type:PAIR_READING", t="PAYLOAD_TYPE/1", status="candidate",
                   body={"name": "PAIR_READING", "versions": [1],
                         "indexed": ["relation", "pair", "target", "other", "rater"]})]
    blocks, reads = {}, []
    for r in rows:
        hid, aid = "hyp:" + r["h"], "arr:" + r["a"]
        blocks[hid] = dict(base, k="block", id=hid, t="HYPOTHESIS/1", status="candidate",
                           body={"text": r["hyp_text"], "kind": r["hyp_kind"], "frontier_id": r["h"]})
        blocks[aid] = dict(base, k="block", id=aid, t="EXTERNAL/1", status="candidate",
                           body={"store": "memory_fragments", "by": "encounter_id", "id": r["a"],
                                 "chars": r["passage_chars"], "sha1": r["passage_sha1"]})
        reads.append(dict(base, k="assess", id="pr:%s:%s:J5909" % (r["a"], r["h"]), t="PAIR_READING/1", by="agent",
                          status="candidate",
                          body={"rater": r["model"], "method": METHOD, "target": hid, "other": aid,
                                "pair": "%s|%s" % (aid, hid), "relation": r["relation"], "confidence": r["sure"],
                                "why": r["why"], "read_at": r["read_at"]}))
    folder = OUT / "volume"
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    recs = [blocks[k] for k in sorted(blocks)] + reads
    J.run_conversion(str(folder), "J5909-1", {"schema": schema, "readings": recs},
                     {"readings.jsonl": {"store": "docs/lab/J-5909_data/readings.jsonl"}}, ["schema", "readings"])
    rep = V.validate_dir(str(folder))
    print("validate ok", rep.ok, "errors", len(rep.errors), rep.errors[:3])
    db = OUT.parent / "J-5909_data" / "volume" / "projection_tmp.db"
    P.build(str(folder), str(db))
    d = Door(str(folder), "lab", str(db))
    probe = reads[0]["body"]
    for name, ans in (("count_by relation", d.count_by("PAIR_READING", "relation")),
                      ("count_by target", d.count_by("PAIR_READING", "target", limit=5)),
                      ("evidence_for hyp", d.evidence_for(probe["target"], depth="id"))):
        print(name, json.dumps(ans, ensure_ascii=False, default=str)[:700])
    d.db.close()
    db.unlink()


def measure():
    rows = jl(OUT / "readings.jsonl")
    read_ = [r for r in rows if "seconds" in r]
    ok = [r for r in read_ if r.get("relation")]
    secs = sorted(r["seconds"] for r in read_)
    groups = {"linked": [r for r in ok if not r["control"]], "control": [r for r in ok if r["control"]]}
    for b in ("high", "middle", "floor"):
        groups["band_" + b] = [r for r in ok if r["band"] == b]
    out = {"rows": len(rows), "skipped_over_window": sum(1 for r in rows if r.get("skipped")),
           "parse_failures": len(read_) - len(ok), "finish_length": sum(1 for r in read_ if r.get("finish") == "length"),
           "sec_median": statistics.median(secs), "sec_p90": secs[int(0.9 * (len(secs) - 1))],
           "sec_mean": round(statistics.mean(secs), 2),
           "pairs_per_60min_at_mean": int(3600 / statistics.mean(secs)),
           "prompt_tokens_max": max(r["prompt_tokens_est"] for r in rows)}
    for name, g in groups.items():
        c = collections.Counter(r["relation"] for r in g)
        out[name] = {"n": len(g), **{k: c[k] for k in RELATIONS},
                     "does_not_bear_share": round(c["does_not_bear"] / len(g), 3) if g else None,
                     "mean_sure": round(statistics.mean(r["sure"] for r in g), 3) if g else None}
    out["sure_values"] = dict(collections.Counter(r["sure"] for r in ok).most_common())
    (OUT / "measures.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"sample": sample, "read": read, "volume": volume, "measure": measure}[sys.argv[1]]()
