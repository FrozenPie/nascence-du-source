"""J-6373 / T-0020: follow one thought across the stores. Founder-side, read-only, no LLM; nothing reaches Du.

    python scripts/thought_trace.py --phrase "the stopped clock" --out <dir>
    python scripts/thought_trace.py --fragment <fragment_id> --out <dir>
    options: --threshold 0.70 (cosine for "same by meaning")  --db <copy of nascence.db>  --data <data dir>

Every store is read from a copy made in <out>/copy (the DB from --db, or copied there once). Two kinds of hit:
  text     the phrase is in the row (or, for a fragment, 60 percent of its content words are)
  meaning  the row's vector is within --threshold of the query (stored vectors, else embedded here on CPU)
monologue_log.jsonl is matched by text only: its thoughts are the inner_thought fragments, which are matched by
meaning. So are Study and subconscious_log unless --embed-all. Writes <out>/trace.tsv in time order (whole rows, nothing clipped) and prints counts per store.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import shutil
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import topic_perseveration as _tp  # noqa: E402
from core.memory import store  # noqa: E402  (embedder only; no DB call)

# file -> (text fields, id field, embed rows that hold no vector)
JSONL = {
    "dream_log.jsonl": (("narrative", "final_narrative"), "dream_id", True),
    "moments.jsonl": (("thought",), "mid", False),
    "monologue_log.jsonl": (("thought",), "train_id", False),
    "subconscious_log.jsonl": (("seed", "contemplation", "what_spoke"), "kind", False),
    "commitment_ledger.jsonl": (("statement", "new_statement"), "id", True),
    "curiosity_queue.jsonl": (("raw_text",), "id", True),
    "percepts_by_moment.jsonl": (("text",), "mid", False),
}
DOCS = ("letters", "Study", "Journal")
JSON_Q = ("frontier.json", "frontier_archive.json")


def rows_of(data: Path, copy: Path, embed_all: bool):
    """(ts, store, id, text, stored vector or None, may embed)."""
    for name, (fields, idf, may) in JSONL.items():
        src = data / name
        if not src.exists():
            print(f"missing: {name}")
            continue
        shutil.copy2(src, copy / name)
        with open(copy / name, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                text = "\n".join(str(r[k]) for k in fields if r.get(k))
                if text:
                    e = r.get("emb")
                    yield r.get("ts"), name, r.get(idf) or "", text, (e if e and len(e) == 384 else None), may or embed_all
    for name in JSON_Q:
        if (data / name).exists():
            shutil.copy2(data / name, copy / name)
            for q in json.loads((copy / name).read_text(encoding="utf-8"))["questions"]:
                yield q.get("born"), name, q.get("id"), q.get("q") or "", None, True
    for d in DOCS:
        for p in sorted((data / d).glob("*.md")):
            body = p.read_text(encoding="utf-8", errors="replace")
            yield p.stat().st_mtime, d, p.name, body, None, embed_all or d != "Study"


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--phrase")
    g.add_argument("--fragment")
    ap.add_argument("--out", required=True)
    ap.add_argument("--db")
    ap.add_argument("--cache", help="npz of embedded texts, reused between runs (default <out>/vectors.npz)")
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--threshold", type=float, default=0.70)
    ap.add_argument("--embed-all", action="store_true",
                    help="also match Study and subconscious_log by meaning (slow on CPU: over an hour more)")
    ap.add_argument("--threads", type=int, default=4, help="CPU threads for the embedder")
    a = ap.parse_args()
    import torch
    torch.set_num_threads(a.threads)
    data, out = Path(a.data), Path(a.out)
    copy = out / "copy"
    copy.mkdir(parents=True, exist_ok=True)
    db = Path(a.db) if a.db else copy / "nascence.db"
    if not db.exists():
        for suffix in ("", "-wal"):
            src = data / "memory" / ("nascence.db" + suffix)
            if src.exists():
                shutil.copy2(src, copy / src.name)
    con = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
    if a.fragment:
        row = con.execute("select content from memory_fragments where fragment_id=?", (a.fragment,)).fetchone()
        if not row:
            sys.exit(f"no fragment {a.fragment}")
        query = row[0]
    else:
        query = a.phrase
    qv = store._embed(query)
    qw = _tp._content(query)
    ql = query.lower().strip()

    def by_text(text):
        if a.phrase:
            return ql in text.lower()
        return len(qw) >= 4 and len(qw & _tp._content(text)) / len(qw) >= 0.6

    def unit(v):
        v = np.asarray(v, dtype=np.float32)
        n = np.linalg.norm(v)
        return v / n if n else v

    qv = unit(qv)
    hits, to_embed = [], []
    for fid, ts, origin, content, e in con.execute(
            "select fragment_id,timestamp,origin,content,embedding from memory_fragments"):
        content = content or ""
        sim = float(unit(np.frombuffer(e, dtype=np.float32)) @ qv) if e and len(e) == 1536 else None
        text = by_text(content)
        if text or (sim is not None and sim >= a.threshold):
            hits.append((ts, "fragment:" + str(origin), fid, "text" if text else "meaning", sim, content))
    con.close()
    for ts, name, rid, text, vec, may in rows_of(data, copy, a.embed_all):
        t = by_text(text)
        if vec is not None:
            sim = float(unit(vec) @ qv)
        elif may:
            to_embed.append((ts, name, rid, text, t))
            continue
        else:
            sim = None
        if t or (sim is not None and sim >= a.threshold):
            hits.append((ts, name, rid, "text" if t else "meaning", sim, text))
    # one vector per distinct text, kept between runs: ledgers repeat the same statement many times
    cache_path = Path(a.cache) if a.cache else out / "vectors.npz"
    cache = {}
    if cache_path.exists():
        z = np.load(cache_path)
        cache = dict(zip(z["keys"].tolist(), z["vecs"]))
    key = lambda t: hashlib.sha1(t.encode("utf-8", "replace")).hexdigest()
    new = list({key(c[3]): c[3] for c in to_embed if key(c[3]) not in cache}.items())
    print(f"{len(to_embed)} rows hold no vector, {len(new)} distinct texts to embed", flush=True)
    for i in range(0, len(new), 512):
        chunk = new[i:i + 512]
        for (k, _), v in zip(chunk, store._embed_batch([t for _, t in chunk])):
            if v is not None:
                cache[k] = unit(v)
        if i % 5120 == 0:
            print(f"  {i + len(chunk)}/{len(new)}", flush=True)
    if new:
        np.savez(cache_path, keys=np.array(list(cache)), vecs=np.vstack(list(cache.values())))
    for ts, name, rid, text, t in to_embed:
        v = cache.get(key(text))
        sim = float(v @ qv) if v is not None else None
        if t or (sim is not None and sim >= a.threshold):
            hits.append((ts, name, rid, "text" if t else "meaning", sim, text))

    hits.sort(key=lambda h: float(h[0] or 0))
    with open(out / "trace.tsv", "w", encoding="utf-8") as f:
        f.write("time\tstore\tid\tmatch\tcosine\ttext\n")
        for ts, name, rid, how, sim, text in hits:
            when = dt.datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M") if ts else "?"
            flat = " ".join(str(text).split())
            f.write(f"{when}\t{name}\t{rid}\t{how}\t{'' if sim is None else round(sim, 3)}\t{flat}\n")
    count = collections.defaultdict(lambda: [0, 0, None, None])
    for ts, name, _, how, _, _ in hits:
        c = count[name]
        c[0 if how == "text" else 1] += 1
        day = dt.datetime.fromtimestamp(float(ts)).strftime("%m-%d") if ts else "?"
        c[2] = c[2] or day
        c[3] = day
    print(f"query: {query}\n{len(hits)} hits in {len(count)} stores -> {out / 'trace.tsv'}")
    print("store | by text | by meaning only | first | last")
    for name, (t, m, first, last) in sorted(count.items(), key=lambda kv: -(kv[1][0] + kv[1][1])):
        print(f"{name} | {t} | {m} | {first} | {last}")


if __name__ == "__main__":
    main()
