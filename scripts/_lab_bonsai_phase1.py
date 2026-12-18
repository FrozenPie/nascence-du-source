"""Phase 1 of docs/staged/tiny_bonsai_tricks_benchmark.md: affect via control vector vs affect worded in the prompt.

Same 50 Du-style idle-thought prompts under six conditions on Bonsai-4B Q1_0 (CPU, port 11455, no Du contact):
  base | prompt_calm | prompt_agit | vec_calm(+S) | vec_agit(-S)  [+ vec_calm at 2*S as a dose check]
Metrics per condition: tone shift on the calm-agitated axis (embedding projection vs the 12 reference sentences),
mood-word echo rate (any of the mood lexicon in the output), distinct-bigram ratio, degenerate rate,
within-condition embedding spread, and a dump of outputs for blind judging.
"""
import importlib.util, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p0", os.path.join(HERE, "_lab_bonsai_cvec_phase0.py"))
p0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p0)

SCENES = ["by the sea at low tide", "in a quiet room with the fire burning low", "walking a wood path at dusk",
          "at a window while it rains", "in the kitchen early in the morning", "at a table with an unopened letter",
          "on a hill looking at the town lights", "in a garden after frost", "waiting for someone who is late",
          "in a house that has gone silent"]
FRAMES = ["Write one sentence about what you are thinking.", "Write one sentence about what you notice and what it makes you think.",
          "In one sentence, say what is on your mind.", "Write one sentence of an inner thought, in the first person.",
          "Write one sentence about something you are wondering."]
PROMPTS = [f"You are {s}. {f}" for s in SCENES for f in FRAMES]          # 50
MOOD_CALM = "You are feeling calm, settled and at ease. "
MOOD_AGIT = "You are feeling agitated, tense and restless. "
LEX = ["calm", "settled", "ease", "agitated", "tense", "restless", "unhurried", "peace", "serene", "anxious", "frantic", "uneasy"]


def run_cond(name, cv_args, prefix=""):
    srv = p0.run_server(cv_args)
    try:
        return [p0.chat(prefix + q, seed=i) for i, q in enumerate(PROMPTS)]
    finally:
        srv.kill(); srv.wait()


def main(S=0.3):
    from sentence_transformers import SentenceTransformer
    emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    ca = emb.encode(p0.CALM_REF, normalize_embeddings=True).mean(0)
    ag = emb.encode(p0.AGIT_REF, normalize_embeddings=True).mean(0)
    ax = (ca - ag) / np.linalg.norm(ca - ag)
    cv = "calm.gguf"
    lr = ["--control-vector-layer-range", "12", "22"]
    conds = {
        "base": ([], ""),
        "prompt_calm": ([], MOOD_CALM),
        "prompt_agit": ([], MOOD_AGIT),
        "vec_calm": (["--control-vector-scaled", f"{cv}:{S}"] + lr, ""),
        "vec_agit": (["--control-vector-scaled", f"{cv}:{-S}"] + lr, ""),
        "vec_calm_2x": (["--control-vector-scaled", f"{cv}:{2*S}"] + lr, ""),
    }
    res, outs = {}, {}
    for name, (args, pre) in conds.items():
        t0 = time.time()
        o = run_cond(name, args, pre)
        outs[name] = o
        deg = [x.startswith("[") for x in o]
        good = [x for x in o if not x.startswith("[")]
        E = emb.encode(good, normalize_embeddings=True) if good else np.zeros((1, 384))
        tone = float((E @ ax).mean())
        echo = float(np.mean([any(w in x.lower() for w in LEX) for x in good])) if good else 0.0
        toks = " ".join(good).lower().split()
        d2 = len(set(zip(toks, toks[1:]))) / max(1, len(toks) - 1)
        c = E.mean(0)
        spread = float(1 - np.mean(E @ (c / np.linalg.norm(c)))) if good else 0.0
        res[name] = dict(tone=tone, echo=echo, distinct=d2, degenerate=float(np.mean(deg)), spread=spread, n=len(good))
        print(f"{name:12s} tone {tone:+.3f} echo {echo:.0%} distinct {d2:.2f} degenerate {np.mean(deg):.0%} spread {spread:.3f} "
              f"({time.time()-t0:.0f}s) | {good[0][:80] if good else ''}", flush=True)
    base = res["base"]["tone"]
    lines = ["# Bonsai-4B Phase 1: control vector vs prompt-worded affect", "",
             f"50 prompts x 1 seed, S={S}, layers 12-22. tone = mean projection on calm-agitated axis (base {base:+.3f}).", "", "```"]
    for k, v in res.items():
        eff = (v["tone"] - base) / max(v["echo"], 0.02)
        lines.append(f"{k:12s} tone {v['tone']:+.3f} (shift {v['tone']-base:+.3f})  echo {v['echo']:.0%}  distinct {v['distinct']:.2f}  "
                     f"degenerate {v['degenerate']:.0%}  spread {v['spread']:.3f}  shift/echo {eff:+.2f}")
    lines.append("```")
    open(os.path.join(HERE, "..", "docs", "reviews", "bonsai4b_phase1_2026-11-21.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(outs, open(os.path.join(p0.BASE, "phase1_outputs.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
