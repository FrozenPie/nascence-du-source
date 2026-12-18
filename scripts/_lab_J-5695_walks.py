"""J-5695 part B: does curvature-weighted walking of memory_edges help a model ANSWER better? (CPU, spare port)

Plan docs/staged/tiny_bonsai_tricks_benchmark.md, follow-up to Phase 3, which measured only reach.
Each seed fragment gets the same question under five contexts: none, or the first N_CTX other fragments met by a walk
under uniform / neg_curv / pos_curv / hub_pref. Same amount of context per policy; same sampling seed per seed fragment.
Outputs are scored two ways: embedding / n-gram measures, and a blind read (packet shuffled per seed, key kept apart).

  python scripts/_lab_J-5695_walks.py walk      # read memory.db mode=ro, build contexts
  python scripts/_lab_J-5695_walks.py answer    # llama-server (Bonsai-8B Q1_0; the ternary 8B does not load in this llama.cpp), resumable
  python scripts/_lab_J-5695_walks.py packet    # blind packet (+ separate key)
  python scripts/_lab_J-5695_walks.py report GRADES.json
Du's store is opened read-only; fragment text goes only to the work dir. Fragments are passed whole.
"""
import argparse, collections, json, os, random, re, sqlite3, subprocess, time, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = "file:" + os.path.join(ROOT, "data", "memory", "nascence.db").replace("\\", "/") + "?mode=ro"
MODEL = r"D:\FreshStart\swarm\models\Bonsai-8B-Q1_0.gguf"
SERVER = r"C:\llama.cpp\bin\llama-server.exe"
PORT, THREADS, CTX = 11458, 14, 16384
DATA = os.path.join(ROOT, "docs", "lab", "J-5695_data")
ANSWERS = os.path.join(DATA, "walk_answers.jsonl")
HUBCAP, HUBK, ALPHA, B, N_CTX, MAXSTEP, NSEED = 150, -0.5, 0.5, 4.0, 3, 60, 40
POL = ["uniform", "neg_curv", "pos_curv", "hub_pref"]
CONDS = ["none"] + POL
SYSTEM = "/no_think\nI am thinking to myself. I answer in my own words, in at most three plain sentences."
ASK = "What do I understand about the thought now that I did not see before?"


def walk_cmd(work):
    import networkx as nx
    from scipy.optimize import linprog
    from networkx.algorithms.community import louvain_communities
    db = sqlite3.connect(DB, uri=True)
    G = nx.Graph()
    for sk, si, dk, di in db.execute("select src_kind, src_id, dst_kind, dst_id from memory_edges order by edge_id"):
        a, b = f"{sk}:{si}", f"{dk}:{di}"
        if a != b:
            G.add_edge(a, b)
    deg = dict(G.degree())
    text = {f"fragment:{i}": c.strip() for i, c in db.execute("select fragment_id, content from memory_fragments") if c and c.strip()}
    print("graph", G.number_of_nodes(), G.number_of_edges(), flush=True)
    mu_c, kc, dist_c = {}, {}, {}

    def mu(x):
        if x not in mu_c:
            nb = list(G.neighbors(x)); d = {x: ALPHA}
            for y in nb:
                d[y] = d.get(y, 0) + (1 - ALPHA) / len(nb)
            mu_c[x] = d
        return mu_c[x]

    def kappa(u, v):
        k = (u, v) if u < v else (v, u)
        if k in kc:
            return kc[k]
        if deg[u] > HUBCAP or deg[v] > HUBCAP:
            kc[k] = HUBK; return HUBK
        mu_u, mu_v = mu(u), mu(v)
        su, sv = list(mu_u), list(mu_v)
        dist = np.zeros((len(su), len(sv)))
        for i, a in enumerate(su):
            if a not in dist_c:
                dist_c[a] = nx.single_source_shortest_path_length(G, a, cutoff=3)
            for j, b in enumerate(sv):
                dist[i, j] = dist_c[a].get(b, 4)
        m, n = len(su), len(sv)
        Aeq, beq = [], []
        for i in range(m):
            r = np.zeros(m * n); r[i * n:(i + 1) * n] = 1; Aeq.append(r); beq.append(mu_u[su[i]])
        for j in range(n):
            r = np.zeros(m * n); r[j::n] = 1; Aeq.append(r); beq.append(mu_v[sv[j]])
        res = linprog(dist.ravel(), A_eq=np.array(Aeq), b_eq=np.array(beq), bounds=(0, None), method="highs")
        kc[k] = float(1 - res.fun)
        return kc[k]

    def weight(p, u, v):
        if p == "uniform": return 1.0
        if p == "neg_curv": return float(np.exp(-B * kappa(u, v)))
        if p == "pos_curv": return float(np.exp(B * kappa(u, v)))
        return float(deg[v])

    def walk(p, s, rng):
        got, seen_text, cur, prev, steps = [], {text[s]}, s, None, 0
        while len(got) < N_CTX and steps < MAXSTEP:
            nb = list(G.neighbors(cur))
            if prev is not None and len(nb) > 1:
                nb = [x for x in nb if x != prev] or nb
            w = np.array([weight(p, cur, x) for x in nb]); w = w / w.sum()
            prev, cur = cur, nb[rng.choice(len(nb), p=w)]
            steps += 1
            if cur in text and text[cur] not in seen_text:
                got.append(cur); seen_text.add(text[cur])
        return got, steps

    comms = louvain_communities(G, seed=3)
    cid = {n: i for i, cs in enumerate(comms) for n in cs}
    pool = sorted(n for n in G.nodes if n in text and 2 <= deg[n] <= HUBCAP and 80 <= len(text[n]) <= 1200)
    random.Random(5695).shuffle(pool)
    items, used_text = [], set()
    for idx, s in enumerate(pool):
        if len(items) >= NSEED:
            break
        if text[s] in used_text:
            continue
        ctx = {}
        for pi, p in enumerate(POL):
            got, steps = walk(p, s, np.random.default_rng([5695, idx, pi]))
            ctx[p] = {"ids": got, "steps": steps, "communities": len({cid[n] for n in got} | {cid[s]}), "chars": sum(len(text[n]) for n in got)}
        if any(len(c["ids"]) < N_CTX for c in ctx.values()):
            continue
        used_text.add(text[s])
        items.append({"seed_id": s, "ctx": ctx})
        print(len(items), {p: (c["steps"], c["communities"], c["chars"]) for p, c in ctx.items()}, flush=True)
    ids = {i["seed_id"] for i in items} | {n for i in items for c in i["ctx"].values() for n in c["ids"]}
    json.dump(items, open(os.path.join(DATA, "walk_contexts.json"), "w"), indent=1)
    json.dump({n: text[n] for n in ids}, open(os.path.join(work, "walk_texts.json"), "w", encoding="utf-8"), ensure_ascii=False)


def load(work):
    return (json.load(open(os.path.join(DATA, "walk_contexts.json"))),
            json.load(open(os.path.join(work, "walk_texts.json"), encoding="utf-8")))


def user_prompt(item, text, cond):
    parts = ["The thought I have now:\n" + text[item["seed_id"]]]
    if cond != "none":
        parts.append("Other things that come back to me:\n" + "\n".join("- " + text[n] for n in item["ctx"][cond]["ids"]))
    parts.append(ASK)
    return "\n\n".join(parts)


def read_answers():
    if not os.path.exists(ANSWERS):
        return {}
    return {(r["i"], r["cond"]): r for r in map(json.loads, open(ANSWERS, encoding="utf-8"))}


def answer(work, limit):
    items, text = load(work)
    done = read_answers()
    todo = [(i, c) for i in range(len(items) if not limit else limit) for c in CONDS if (i, c) not in done]
    if not todo:
        print("RUN COMPLETE"); return
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
        raise SystemExit(f"port {PORT} already serving; not mine, stopping")
    except OSError:
        pass
    log = open(os.path.join(work, "server_walks.log"), "ab")
    srv = subprocess.Popen([SERVER, "-m", MODEL, "--port", str(PORT), "-t", str(THREADS), "-tb", str(THREADS), "-c", str(CTX), "-np", "1",
                            "--no-webui", "-ngl", "0", "--device", "none"], stdout=log, stderr=log, creationflags=0x08000000)
    try:
        for _ in range(180):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
            except Exception:
                if srv.poll() is not None:
                    raise RuntimeError("server died; see server_walks.log")
                time.sleep(1)
        for i, cond in todo:
            body = {"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_prompt(items[i], text, cond)}],
                    "max_tokens": 200, "temperature": 0.7, "top_p": 0.95, "seed": 100 + i, "cache_prompt": False,
                    "chat_template_kwargs": {"enable_thinking": False}}
            t0 = time.time()
            req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            row = {"i": i, "cond": cond, "answer": (r["choices"][0]["message"].get("content") or "").strip(),
                   "finish": r["choices"][0].get("finish_reason"), "prompt_tokens": r["usage"]["prompt_tokens"], "secs": round(time.time() - t0, 1)}
            with open(ANSWERS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(i, cond, row["prompt_tokens"], row["secs"], row["finish"], flush=True)
    finally:
        srv.kill(); srv.wait()
    print("RUN COMPLETE", flush=True)


def packet(work):
    items, text = load(work)
    ans = read_answers()
    rng = random.Random(77)
    out, key = [], {}
    for i, it in enumerate(items):
        order = CONDS[:]; rng.shuffle(order)
        key[i] = dict(zip("ABCDE", order))
        out.append(f"#### {i} SEED: {text[it['seed_id']]}")
        out += [f"[{l}] {ans[(i, c)]['answer']}" for l, c in zip("ABCDE", order)]
    open(os.path.join(work, "packet.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump(key, open(os.path.join(DATA, "walk_blind_key.json"), "w"))


def grams(s, n=5):
    w = re.findall(r"[a-z']+", s.lower())
    return [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]


def report(work, grades_path):
    from sentence_transformers import SentenceTransformer
    import torch
    torch.set_num_threads(THREADS)
    items, text = load(work)
    ans = read_answers()
    emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    E = lambda s: emb.encode(s, normalize_embeddings=True)
    key = json.load(open(os.path.join(DATA, "walk_blind_key.json")))
    grades = json.load(open(grades_path))          # {"<i>": {"A": 0..2, ..., "best": "C"}}
    per = {c: collections.defaultdict(list) for c in CONDS}
    for i, it in enumerate(items):
        seed = text[it["seed_id"]]
        e_seed = E(seed)
        for letter, c in key[str(i)].items():
            a = ans[(i, c)]["answer"]
            g = grams(a)
            ctx = [text[n] for n in it["ctx"][c]["ids"]] if c != "none" else []
            cg = set(x for t in ctx for x in grams(t))
            sg = set(grams(seed))
            ea = E(a)
            d = per[c]
            d["grade"].append(grades[str(i)][letter])
            d["best"].append(1.0 if letter in grades[str(i)]["best"] else 0.0)
            d["cos_seed"].append(float(ea @ e_seed))
            d["copy_seed"].append(float(np.mean([x in sg for x in g])) if g else 0.0)
            d["copy_ctx"].append(float(np.mean([x in cg for x in g])) if g else 0.0)
            if ctx:
                d["cos_ctx"].append(float(np.mean([ea @ v for v in E(ctx)])))
                d["ctx_cos_seed"].append(float(np.mean([e_seed @ v for v in E(ctx)])))
                for k in ("steps", "communities", "chars"):
                    d[k].append(it["ctx"][c][k])
    out = {c: {k: round(float(np.mean(v)), 3) for k, v in d.items()} for c, d in per.items()}
    rng = np.random.default_rng(1)

    def paired(a, b):
        d = np.array(per[a]["grade"], float) - np.array(per[b]["grade"], float)
        boot = d[rng.integers(0, len(d), (20000, len(d)))].mean(1)
        return {"mean_diff": round(float(d.mean()), 3), "ci95": [round(float(np.quantile(boot, q)), 3) for q in (0.025, 0.975)],
                "better": int((d > 0).sum()), "worse": int((d < 0).sum())}

    out["paired_grade"] = {f"{a}-{b}": paired(a, b) for a, b in (("neg_curv", "uniform"), ("neg_curv", "hub_pref"), ("neg_curv", "pos_curv"),
                                                                ("neg_curv", "none"), ("uniform", "none"))}
    json.dump(out, open(os.path.join(DATA, "walk_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("walk", "answer", "packet", "report"))
    ap.add_argument("grades", nargs="?")
    ap.add_argument("--work", default=r"C:\Users\USER\AppData\Local\Temp\claude\s\675628838979\scratchpad\J-5695_work")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(DATA, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    if a.cmd == "walk": walk_cmd(a.work)
    elif a.cmd == "answer": answer(a.work, a.limit)
    elif a.cmd == "packet": packet(a.work)
    else: report(a.work, a.grades)
