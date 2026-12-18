"""J-5858: name the biggest v4 theme sub-clusters with the model (follows J-5851; review
docs/reviews/theme_test_subclusters_2026-12-09.md). Offline, Du down. Imports nothing from core/ or nodes/, reads only the
J-5838 sample and the J-5851 data, writes only under docs/lab/J-5858_data/ (model words about Du's text: never commit it).

Method, fixed before any result (same as the v3 naming so the two compare):
  Leaves   the 10 biggest v4 leaves at depth >= 1 (all of docs/lab/J-5851_data/v4_leaves.json order by size; ties by id).
           The 5 biggest of them are also reported on their own.
  Naming   M.NAME_SYS unchanged, whole members, C.chunks (36000 chars a call, more calls when more), the running view
           passed to later calls. Members in sample order. No text is cut.
  Model    hot lane :11433 (llama-server, qwen3.5:9b), thinking off, JSON mode, 1500 reply tokens, temperature 0.2
           (0.5, 0.8 only when the reply is not a JSON object), as J-5838 ask(). Only the wire format differs: llama-server
           has /v1/chat/completions, not /api/chat.
  Named    name is a non-empty string other than "N/A".
  Round trip  "name. description" embedded with the same MiniLM on CPU (whole, parts averaged if over the window).
           Reported: own leaf is nearest (a) among the 10 named leaves, comparable with v3's among-named measure, and
           (b) among all 95 leaves, with own rank.

    python docs/lab/J-5858_theme_leaf_names.py name [N]     (N = only the first N leaves: the pilot; resumable)
    python docs/lab/J-5858_theme_leaf_names.py roundtrip
"""
import importlib.util, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("j5851", os.path.join(HERE, "J-5851_theme_meaning.py"))
M = importlib.util.module_from_spec(_s)
sys.modules["j5851"] = M
_s.loader.exec_module(M)
B, C = M.B, M.C
OUT = os.path.join(HERE, "J-5858_data")
URL, CTX, REPLY, TOP = "http://127.0.0.1:11433/v1/chat/completions", 24576, 1500, 10


def load(n, default=None):
    return C.load(n, default, folder=OUT)


def save(n, obj):
    C.OUT = OUT
    return C.save(n, obj)


def biggest():
    leaves = C.load("v4_leaves.json", folder=M.OUT)["leaves"]
    subs = sorted([l for l in leaves if l["depth"] >= 1], key=lambda l: (-len(l["members"]), l["id"]))
    return leaves, subs[:TOP]


def ask(system, user, log):
    for temp in (0.2, 0.5, 0.8):
        body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "max_tokens": REPLY, "temperature": temp, "stream": False,
                "chat_template_kwargs": {"enable_thinking": False}, "response_format": {"type": "json_object"}}
        req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
        use, ch = data.get("usage") or {}, data["choices"][0]
        raw = ch["message"].get("content") or ""
        row = dict(log, temp=temp, prompt_tokens=use.get("prompt_tokens"), reply_tokens=use.get("completion_tokens"),
                   finish=ch.get("finish_reason"), seconds=round(time.time() - t0, 1), reply=raw)
        with open(os.path.join(OUT, "calls.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if (use.get("prompt_tokens") or 0) + REPLY > CTX:
            raise RuntimeError("prompt does not fit the window whole")
        try:
            out = json.loads(raw)
            if isinstance(out, dict):
                return out
        except ValueError:
            pass
    return None


def name(limit=TOP):
    _, info = M.sample()
    place = {f: i for i, f in enumerate(info)}
    names = load("names.json", {})
    for leaf in biggest()[1][:limit]:
        c = leaf["id"]
        if c in names:
            continue
        ms = sorted(leaf["members"], key=place.get)
        parts = C.chunks([" ".join(info[f]["text"].split()) for f in ms])
        assert sum(len(p) for p in parts) == len(ms)
        out = None
        for k, part in enumerate(parts):
            seen = "" if out is None else "\n\nMy view after the earlier memories of this group:\n" + json.dumps(out)
            got = ask(M.NAME_SYS, "Memories in the group:\n\n%s%s" % ("\n\n---\n\n".join(part), seen),
                      {"leaf": c, "part": k + 1, "of": len(parts)})
            out = got or out
        o = out or {}
        names[c] = {"name": o.get("name"), "description": o.get("description"), "coherent": o.get("coherent"),
                    "members": len(ms), "calls": len(parts)}
        save("names.json", names)
        print(c, len(ms), len(parts), names[c]["coherent"], names[c]["name"], "|", names[c]["description"], flush=True)


def named(rec):
    n = rec.get("name")
    return isinstance(n, str) and n.strip() not in ("", "N/A")


def roundtrip():
    import numpy as np, torch
    torch.set_num_threads(4)
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(M.EMBED_MODEL, device="cpu")
    V = M.vectors()
    leaves, top = biggest()
    names = load("names.json", {})
    cen = {l["id"]: M.centroid(l["members"], V) for l in leaves}
    ids = [l["id"] for l in top]
    rows = []
    for l in top:
        c, rec = l["id"], names[l["id"]]
        row = {"leaf": c, "members": len(l["members"]), "named": named(rec), "coherent": rec["coherent"]}
        row["shares_members_with"] = {o["id"]: len(set(o["members"]) & set(l["members"])) for o in top
                                      if o["id"] != c and set(o["members"]) & set(l["members"])}
        if row["named"]:
            ps = M.parts_of(m.tokenizer, " ".join(("%s. %s" % (rec["name"], rec["description"] or "")).split()))
            w = np.array([len(m.tokenizer(p)["input_ids"]) for p in ps], dtype=float)[:, None]
            v = (m.encode(ps, normalize_embeddings=True) * w).sum(0) / w.sum()
            v = v / np.linalg.norm(v)
            sim = {k: M.cos(v, x) for k, x in cen.items()}
            row.update(sim_own=round(sim[c], 3), nearest_of_top=max(ids, key=sim.get),
                       rank_of_all=1 + sum(1 for k in sim if sim[k] > sim[c]), nearest_of_all=max(sim, key=sim.get))
        rows.append(row)
    res = {"leaves_total": len(leaves), "rows": rows}
    for n in (5, TOP):
        r = [x for x in rows[:n] if x["named"]]
        ranks = sorted(x["rank_of_all"] for x in r)
        res["top%d" % n] = {"asked": n, "named": len(r), "coherent_false": sum(1 for x in r if x["coherent"] is False),
                            "own_nearest_among_10": sum(x["nearest_of_top"] == x["leaf"] for x in r),
                            "own_nearest_among_all": sum(x["rank_of_all"] == 1 for x in r),
                            "own_in_top5_of_all": sum(k <= 5 for k in ranks), "ranks_of_all": ranks}
    save("roundtrip.json", res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "name":
        name(int(sys.argv[2]) if len(sys.argv) > 2 else TOP)
    else:
        roundtrip()
