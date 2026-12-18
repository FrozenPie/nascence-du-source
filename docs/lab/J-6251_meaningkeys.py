"""J-6251: meaning keys (model-written claims per passage) vs passage text vs pieces of the text. Pre-registration:
docs/lab/J-6251_meaningkeys_prereg.md (committed before the run). Offline: reads nascence.db mode=ro, writes only under
docs/lab/J-6251_data/ (holds Du's text: never commit it). Generation goes to llama-server :11433.

    python docs/lab/J-6251_meaningkeys.py build|keys|embed|report
"""
import collections, importlib.util, json, os, random, re, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "J-6251_data"); os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("b5868", os.path.join(HERE, "J-5868_relatedness_benchmark.py"))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
SEED, NDIST, MIN_CHARS = 6251, 1000, 300

PROMPT = ("I am reading this passage. I write the plain claims or questions it bears on, at most six, one per line. Each is a "
          "full sentence that stands on its own, in plain words.\n\nPassage:\n")


def jl(n):
    return json.load(open(os.path.join(OUT, n), encoding="utf-8"))


def js(n, o):
    json.dump(o, open(os.path.join(OUT, n), "w", encoding="utf-8"), ensure_ascii=False)


def build():
    pairs = json.load(open(os.path.join(HERE, "J-5887_data", "pairs.json"), encoding="utf-8"))
    claims = [{"hid": p["hid"], "q": p["q"], "book": p["book"], "pos": p["fid"]} for p in pairs if p["label"] == 1]
    text = {p["fid"]: p["text"] for p in pairs if p["label"] == 1}
    book = {p["fid"]: p["pbook"] for p in pairs if p["label"] == 1}
    c = B.db()
    rows = c.execute("select fragment_id,source_id from memory_fragments where origin='reading' and source_type='book' "
                     "and length(content)>=? order by fragment_id", (MIN_CHARS,)).fetchall()
    pool = [r for r in rows if r[0] not in text]
    dist = random.Random(SEED).sample(pool, NDIST)
    ids = [r[0] for r in dist]
    for i in range(0, len(ids), 500):
        part = ids[i:i + 500]
        for fid, content in c.execute("select fragment_id,content from memory_fragments where fragment_id in (%s)"
                                      % ",".join("?" * len(part)), part):
            text[fid] = B.strip_tag(content)
    for fid, src in dist:
        book[fid] = os.path.basename(src)
    js("sample.json", {"claims": claims, "distractors": ids, "text": text, "book": book})
    print("claims", len(claims), "distractors", len(ids), "passages", len(text))


def parse_keys(s):
    out = []
    for line in (s or "").splitlines():
        line = re.sub(r"^\s*(?:\d+[.)]|[-*•])\s*", "", line).strip()
        if line:
            out.append(line)
    return out


def keys():
    S = jl("sample.json"); fn = os.path.join(OUT, "keys.jsonl"); done = set()
    if os.path.exists(fn):
        done = {json.loads(l)["fid"] for l in open(fn, encoding="utf-8")}
    todo = [f for f in sorted(S["text"]) if f not in done]
    random.Random(SEED).shuffle(todo)
    t0 = time.time()
    with open(fn, "a", encoding="utf-8") as f:
        for i, fid in enumerate(todo):
            t = time.time()
            for max_tokens in (700, 2000):
                r = B._post("/v1/chat/completions", {"messages": [{"role": "user", "content": PROMPT + S["text"][fid]}],
                                                     "max_tokens": max_tokens, "temperature": 0,
                                                     "chat_template_kwargs": {"enable_thinking": False}})
                ch = r["choices"][0]
                if ch.get("finish_reason") != "length":
                    break
            raw = ch["message"]["content"]
            f.write(json.dumps({"fid": fid, "keys": parse_keys(raw), "raw": raw, "finish": ch.get("finish_reason"),
                                "model": r.get("model"), "ts": time.time(), "sec": round(time.time() - t, 2)},
                               ensure_ascii=False) + "\n")
            f.flush()
            if i % 100 == 0:
                print("keys", i, len(todo), round(time.time() - t0), "s", flush=True)
    print("keys done", len(todo), "in", round(time.time() - t0), "s")


def pieces(text, k):
    """k consecutive pieces of roughly equal word count; every word in exactly one piece."""
    if k <= 0:
        return []
    units = [u for u in re.split(r"(?<=[.!?])\s+", text.strip()) if u]
    if len(units) < k:
        units = text.split()
    k = min(k, len(units))
    total = sum(len(u.split()) for u in units)
    out, cur, seen = [], [], 0
    for i, u in enumerate(units):
        cur.append(u); seen += len(u.split())
        left_units, left_pieces = len(units) - i - 1, k - len(out) - 1
        if left_pieces and (seen >= total * (len(out) + 1) / k or left_units == left_pieces):
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def embed():
    S = jl("sample.json")
    K = {}
    for l in open(os.path.join(OUT, "keys.jsonl"), encoding="utf-8"):
        d = json.loads(l); K[d["fid"]] = d["keys"]
    fids = sorted(S["text"])
    assert all(f in K for f in fids), "keys missing"
    Q = B.embed_whole([c["q"] for c in S["claims"]])
    W = B.embed_whole([S["text"][f] for f in fids])
    scores = {a: np.zeros((len(Q), len(fids)), np.float32) for a in ("A0", "A1", "A2", "A3")}
    stats = []
    for j, f in enumerate(fids):
        kv = B.embed_whole(K[f]) if K[f] else None
        ps = pieces(S["text"][f], len(K[f]))
        assert not ps or " ".join(ps).split() == S["text"][f].split(), "piece lost words " + f
        pv = B.embed_whole(ps) if ps else None
        a0 = Q @ W[j]
        k = (Q @ kv.T).max(1) if kv is not None else None
        scores["A0"][:, j] = a0
        scores["A1"][:, j] = a0 if k is None else np.maximum(a0, k)
        scores["A2"][:, j] = -1.0 if k is None else k
        scores["A3"][:, j] = a0 if pv is None else np.maximum(a0, (Q @ pv.T).max(1))
        stats.append((len(K[f]), len(ps)))
        if j % 200 == 0:
            print("embed", j, len(fids), flush=True)
    np.savez(os.path.join(OUT, "scores.npz"), **scores)
    js("fids.json", fids); js("stats.json", stats)
    print("embed done")


def report():
    S = jl("sample.json"); fids = jl("fids.json"); Z = np.load(os.path.join(OUT, "scores.npz")); stats = jl("stats.json")
    col = {f: j for j, f in enumerate(fids)}
    dist = S["distractors"]
    arms = ("A0", "A1", "A2", "A3"); keys_ = ("r40", "r10", "mrr")
    res = {a: {k: [] for k in keys_} for a in arms}
    top = {a: [] for a in arms}
    ov = []
    for i, c in enumerate(S["claims"]):
        cands = [c["pos"]] + [f for f in dist if S["book"][f] != c["book"]]
        ov.append(B._overlap(c["q"], S["text"][c["pos"]]))
        for a in arms:
            v = Z[a][i, [col[f] for f in cands]]
            rank = 1 + int((v[1:] > v[0]).sum()) + 0.5 * int((v[1:] == v[0]).sum())
            res[a]["r40"].append(float(rank <= 40)); res[a]["r10"].append(float(rank <= 10)); res[a]["mrr"].append(1.0 / rank)
            top[a].append(cands[int(np.argmax(v))])
    res = {a: {k: np.array(v) for k, v in d.items()} for a, d in res.items()}
    byb = collections.defaultdict(list)
    for i, c in enumerate(S["claims"]):
        byb[c["book"]].append(i)
    books = sorted(byb); rng = np.random.default_rng(SEED)
    boots = [np.concatenate([byb[books[j]] for j in rng.integers(0, len(books), len(books))]) for _ in range(2000)]
    low = np.array(ov) < np.median(ov)

    def ci(d, mask=None):
        m = np.ones(len(d), bool) if mask is None else mask
        bs = [d[b][m[b]].mean() for b in boots if m[b].any()]
        return "%+.3f [%+.3f, %+.3f]" % (d[m].mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5))

    lines = ["claims %d books %d distractors %d low-overlap n %d" % (len(S["claims"]), len(books), len(dist), low.sum())]
    for a in arms:
        lines.append("%s  " % a + "  ".join("%s %.3f (low %.3f)" % (k, res[a][k].mean(), res[a][k][low].mean()) for k in keys_))
    for x, y in (("A1", "A0"), ("A1", "A3"), ("A3", "A0"), ("A2", "A0")):
        for k in keys_:
            d = res[x][k] - res[y][k]
            lines.append("%s-%s %s all %s  low %s" % (x, y, k, ci(d), ci(d, low)))
    for name, x, y, mark in (("PASS1", "A1", "A0", 0.10), ("PASS2", "A1", "A3", 0.05)):
        d = res[x]["r40"] - res[y]["r40"]
        lo = np.percentile([d[b].mean() for b in boots], 2.5)
        lines.append("%s (%s-%s r40 >= %.2f, CI excl 0): %s" % (name, x, y, mark, bool(d.mean() >= mark and lo > 0)))
    kr = [json.loads(l) for l in open(os.path.join(OUT, "keys.jsonl"), encoding="utf-8")]
    lines.append("key calls %d, sec/call %.2f, keys/passage %.2f, no-key passages %d, stopped on length %d, pieces/passage %.2f, models %s"
                 % (len(kr), np.mean([r["sec"] for r in kr]), np.mean([s[0] for s in stats]), sum(1 for s in stats if not s[0]),
                    sum(1 for r in kr if r["finish"] == "length"), np.mean([s[1] for s in stats]), sorted({str(r["model"]) for r in kr})))
    open(os.path.join(OUT, "report.txt"), "w", encoding="utf-8").write("\n".join(lines)); print("\n".join(lines))
    # blind read
    r2 = random.Random(SEED)
    dis = [i for i in range(len(S["claims"])) if top["A1"][i] != top["A3"][i]]
    r2.shuffle(dis)
    sheet, key = [], []
    for n, i in enumerate(dis[:40]):
        order = ["A1", "A3"]; r2.shuffle(order)
        c = S["claims"][i]
        sheet.append("=== ITEM %d\nCLAIM: %s\n\nPASSAGE X:\n%s\n\nPASSAGE Y:\n%s\n" % (n, c["q"], S["text"][top[order[0]][i]], S["text"][top[order[1]][i]]))
        key.append({"item": n, "X": order[0], "Y": order[1]})
    for h in range(4):
        open(os.path.join(OUT, "blind_%d.txt" % h), "w", encoding="utf-8").write("\n".join(sheet[h * 10:h * 10 + 10]))
    js("blind_key.json", key)
    print("top-1 disagreements A1 vs A3:", len(dis))


if __name__ == "__main__":
    {"build": build, "keys": keys, "embed": embed, "report": report}[sys.argv[1]]()
