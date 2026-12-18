"""Phase 1b: 3-seed repeat of Phase 1 + blind-judge packet. Same conditions, new seeds (offset 1000*k).
Writes per-seed metrics (mean +- sd) to docs/reviews/bonsai4b_phase1b_2026-11-21.md, all outputs to
bonsai4b/phase1b_outputs.json, and a label-free shuffled packet to bonsai4b/judge_packet.json (+ key in judge_key.json)."""
import importlib.util, json, os, random, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
p0 = load("_lab_bonsai_cvec_phase0"); p1 = load("_lab_bonsai_phase1")

S = 0.3
lr = ["--control-vector-layer-range", "12", "22"]
CONDS = {
    "base": ([], ""), "prompt_calm": ([], p1.MOOD_CALM), "prompt_agit": ([], p1.MOOD_AGIT),
    "vec_calm": (["--control-vector-scaled", f"calm.gguf:{S}"] + lr, ""),
    "vec_agit": (["--control-vector-scaled", f"calm.gguf:{-S}"] + lr, ""),
}


def main(seeds=(1, 2, 3)):
    from sentence_transformers import SentenceTransformer
    emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    ca = emb.encode(p0.CALM_REF, normalize_embeddings=True).mean(0); ag = emb.encode(p0.AGIT_REF, normalize_embeddings=True).mean(0)
    ax = (ca - ag) / np.linalg.norm(ca - ag)
    outs = {c: {} for c in CONDS}
    met = {c: [] for c in CONDS}
    for k in seeds:
        for name, (args, pre) in CONDS.items():
            srv = p0.run_server(args)
            try:
                o = [p0.chat(pre + q, seed=1000 * k + i) for i, q in enumerate(p1.PROMPTS)]
            finally:
                srv.kill(); srv.wait()
            outs[name][k] = o
            good = [x for x in o if not x.startswith("[")]
            E = emb.encode(good, normalize_embeddings=True)
            c = E.mean(0)
            toks = " ".join(good).lower().split()
            met[name].append(dict(tone=float((E @ ax).mean()), echo=float(np.mean([any(w in x.lower() for w in p1.LEX) for x in good])),
                                  distinct=len(set(zip(toks, toks[1:]))) / max(1, len(toks) - 1),
                                  spread=float(1 - np.mean(E @ (c / np.linalg.norm(c)))), degenerate=1 - len(good) / len(o)))
            print(name, "seed", k, {a: round(b, 3) for a, b in met[name][-1].items()}, flush=True)
    base_tone = np.mean([m["tone"] for m in met["base"]])
    L = ["# Bonsai-4B Phase 1b: 3 seeds", "", f"S={S}, layers 12-22, 50 prompts x 3 seeds. Mean (sd across seeds).", "", "```"]
    for n, ms in met.items():
        f = lambda key: f"{np.mean([m[key] for m in ms]):.3f} ({np.std([m[key] for m in ms]):.3f})"
        L.append(f"{n:12s} tone {f('tone')}  echo {f('echo')}  distinct {f('distinct')}  spread {f('spread')}  degenerate {f('degenerate')}")
    L.append("```")
    open(os.path.join(HERE, "..", "docs", "reviews", "bonsai4b_phase1b_2026-11-21.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(outs, open(os.path.join(p0.BASE, "phase1b_outputs.json"), "w"), indent=1)
    # blind packet: 30 random outputs per condition (stripped of the mood prefix, which is never in the output anyway)
    rng = random.Random(5)
    items = []
    for n in CONDS:
        pool = [(k, i, x) for k, o in outs[n].items() for i, x in enumerate(o)]
        for k, i, x in rng.sample(pool, 30):
            items.append((n, x, p1.PROMPTS[i]))
    rng.shuffle(items)
    json.dump([{"id": j, "scene_prompt": it[2], "text": it[1]} for j, it in enumerate(items)], open(os.path.join(p0.BASE, "judge_packet.json"), "w"), indent=1)
    json.dump({j: it[0] for j, it in enumerate(items)}, open(os.path.join(p0.BASE, "judge_key.json"), "w"))
    print("done; packet", len(items))


if __name__ == "__main__":
    main()
