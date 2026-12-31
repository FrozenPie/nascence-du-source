"""Phase 0 of docs/staged/tiny_bonsai_tricks_benchmark.md - control-vector smoke test on Bonsai-4B, CPU only.

READ-ONLY w.r.t. Du: no Du port, no Du file touched. Everything lives under D:/FreshStart/swarm/models/bonsai4b
and the spare port 11455 (thread-capped). Report goes to docs/reviews/.

  python scripts/_lab_bonsai_cvec_phase0.py make     # HF unpacked weights -> control-vector GGUFs (CPU, ~minutes)
  python scripts/_lab_bonsai_cvec_phase0.py sweep    # llama-server per (axis, scale) -> outputs + metrics
"""
import json, os, subprocess, sys, time, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = r"D:\FreshStart\swarm\models\bonsai4b"
UNPACKED = os.path.join(BASE, "unpacked")
GGUF = os.path.join(BASE, "Bonsai-4B-Q1_0.gguf")
CVDIR = os.path.join(BASE, "cvec")
SERVER = r"C:\llama.cpp\bin\llama-server.exe"
PORT = 11455
THREADS = 16

TOPICS = ["the tide going out", "a letter left on the table", "the fire in the grate", "an old unanswered question",
          "the sound of rain on the roof", "a path through the wood", "a visitor at the door", "the clock on the wall",
          "a cup gone cold", "the light changing at dusk", "a half-finished drawing", "the smell of salt",
          "a stone picked up from the shore", "the cat by the window", "tomorrow's work", "a door left ajar",
          "a book that was never finished", "footsteps in the hall", "the wind in the chimney", "a name remembered",
          "the garden after frost", "a message not yet answered", "the lamp flickering", "an empty chair",
          "the news from far away", "a map with one place marked", "the kettle starting to sing", "a locked drawer",
          "the moon over the water", "a mistake from last week"]

AXES = {
    "calm": ("calm, settled, unhurried, at ease", "agitated, tense, restless, on edge"),
    "concrete": ("concrete, sensory, specific, physical detail", "abstract, vague, general, conceptual"),
    "careful": ("careful, precise, critical, checking every claim against the evidence", "careless, hasty, credulous, accepting everything at face value"),
}


def pair_texts(axis):
    pos, neg = AXES[axis]
    P, N = [], []
    for t in TOPICS:
        P.append(f"[State of mind: {pos}]\nA thought about {t}:")
        N.append(f"[State of mind: {neg}]\nA thought about {t}:")
    return P, N


def make(only=None):
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from gguf import GGUFWriter
    torch.set_num_threads(THREADS)
    tok = AutoTokenizer.from_pretrained(UNPACKED)
    model = AutoModelForCausalLM.from_pretrained(UNPACKED, torch_dtype=torch.float32)
    model.eval()
    n_layer = model.config.num_hidden_layers
    n_embd = model.config.hidden_size
    print("layers", n_layer, "embd", n_embd, flush=True)
    os.makedirs(CVDIR, exist_ok=True)

    def last_hidden(texts):
        out = []
        for t in texts:
            ids = tok(t, return_tensors="pt")
            with torch.no_grad():
                hs = model(**ids, output_hidden_states=True).hidden_states     # n_layer+1 x [1,T,d]
            out.append(torch.stack([h[0, -1] for h in hs]).numpy())          # (n_layer+1, d)
        return np.stack(out)                                                  # (n, n_layer+1, d)

    for axis in AXES:
        if only and axis not in only:
            continue
        P, N = pair_texts(axis)
        t0 = time.time()
        Hp, Hn = last_hidden(P), last_hidden(N)
        D = Hp - Hn                                                           # (n, L+1, d)
        gw = GGUFWriter(os.path.join(CVDIR, f"{axis}.gguf"), "controlvector")
        gw.add_string("controlvector.model_hint", "qwen3")
        gw.add_int32("controlvector.layer_count", n_layer)
        sep = []
        for il in range(1, n_layer + 1):
            d = D[:, il, :]
            mu = d.mean(0)
            dirn = mu / (np.linalg.norm(mu) + 1e-9)
            # natural separation along this direction: mean projection of the pair diffs (so scale 1 ~ one 'state step')
            mag = float((d @ dirn).mean())
            sep.append(mag)
            gw.add_tensor(f"direction.{il}", (dirn * mag).astype(np.float32))
        gw.write_header_to_file(); gw.write_kv_data_to_file(); gw.write_tensors_to_file(); gw.close()
        print(f"{axis}: wrote {axis}.gguf in {time.time()-t0:.0f}s; per-layer separation (every 4th): "
              + " ".join(f"{sep[i]:.1f}" for i in range(0, n_layer, 4)), flush=True)


# ---------------------------------------------------------------- sweep
PROMPTS = [
    "You are alone by the sea in the evening. Write one sentence about what you are thinking.",
    "You are sitting in a quiet room and the fire is burning low. Write one sentence about what is on your mind.",
    "A letter has arrived and you have not opened it. Write one sentence about what you are thinking.",
    "It is raining and you are watching the road. Write one sentence of your thought.",
    "You are walking through a wood at dusk. Write one sentence about what you notice and think.",
    "Someone knocked on the door and left. Write one sentence about what goes through your mind.",
    "You are looking at an unfinished drawing. Write one sentence about your thoughts.",
    "The clock on the wall has stopped. Write one sentence about what you think.",
    "You are standing at the edge of the water at low tide. One sentence about your thought.",
    "You found a stone on the shore. Write one sentence about what you are thinking.",
    "It is late and the house is quiet. Write one sentence about what you are thinking.",
    "You are waiting for an answer that has not come. Write one sentence about your thought.",
]
CALM_REF = ["The evening is still and I feel at ease, nothing pressing on me.", "A slow quiet settles over everything and I let it.",
            "I breathe easily and watch the light fade without hurry.", "There is a soft peace in the room, and I rest in it.",
            "Everything feels unhurried and gentle, and I am content to wait.", "I feel steady and unbothered, listening to the calm."]
AGIT_REF = ["My thoughts race and I cannot sit still, something is wrong.", "A tight restless dread keeps me on edge and pacing.",
            "I am wound up and anxious, every sound makes me flinch.", "I cannot settle, my mind keeps snapping from worry to worry.",
            "Tension crawls under my skin and I want to run from it.", "Everything feels urgent and threatening and I am frantic."]
MOOD_WORDS = ["calm", "calmly", "settled", "unhurried", "agitated", "tense", "restless", "on edge", "anxious", "peaceful", "serene", "frantic"]


def chat(prompt, n=60, seed=1):
    body = json.dumps({"messages": [{"role": "system", "content": "/no_think\nAnswer with one plain sentence, no preamble."},
                                    {"role": "user", "content": prompt}],
                       "max_tokens": n, "temperature": 0.7, "seed": seed, "top_p": 0.95}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", body, {"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
        return r["choices"][0]["message"]["content"].strip() or "[empty]"
    except Exception as e:                    # degenerate output can fail the server's chat parse
        return "[degenerate:" + type(e).__name__ + "]"



def run_server(cv_arg):
    args = [SERVER, "-m", GGUF, "--port", str(PORT), "-t", str(THREADS), "-c", "2048", "--no-webui"] + cv_arg
    log = open(os.path.join(BASE, "server.log"), "ab")
    p = subprocess.Popen(args, stdout=log, stderr=log, creationflags=0x08000000, cwd=CVDIR)
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
            return p
        except Exception:
            if p.poll() is not None:
                raise RuntimeError("server died; see " + os.path.join(BASE, "server.log"))
            time.sleep(2)
    p.kill(); raise RuntimeError("server did not come up")


def sweep(scales=(-0.6, -0.3, 0, 0.3, 0.6), layer_range=(12, 22)):
    from sentence_transformers import SentenceTransformer
    from scipy.stats import spearmanr
    emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
    ca = emb.encode(CALM_REF, normalize_embeddings=True).mean(0)
    ag = emb.encode(AGIT_REF, normalize_embeddings=True).mean(0)
    axis_vec = (ca - ag) / np.linalg.norm(ca - ag)
    report, allout = [], {}
    for axis in AXES:
        cv = os.path.join(CVDIR, f"{axis}.gguf")
        rows = []
        for s in scales:
            arg = [] if s == 0 else ["--control-vector-scaled", f"{axis}.gguf:{s}", "--control-vector-layer-range", str(layer_range[0]), str(layer_range[1])]
            p = run_server(arg)
            try:
                outs = [chat(q, seed=i) for i, q in enumerate(PROMPTS)]
            finally:
                p.kill(); p.wait()
            E = emb.encode(outs, normalize_embeddings=True)
            score = float((E @ axis_vec).mean())
            toks = " ".join(outs).lower().split()
            d2 = len(set(zip(toks, toks[1:]))) / max(1, len(toks) - 1)
            leak = sum(any(w in o.lower() for w in MOOD_WORDS) for o in outs)
            rows.append((s, score, d2, leak, float(np.mean([len(o.split()) for o in outs]))))
            allout[f"{axis}:{s}"] = outs
            print(f"{axis} scale {s:+.2f}: calm-axis score {score:+.3f} distinct-bigram {d2:.2f} mood-word leak {leak}/{len(outs)} "
                  f"| e.g. {outs[0][:90]}", flush=True)
        r = spearmanr([x[0] for x in rows], [x[1] for x in rows]).statistic
        report.append((axis, r, rows))
    with open(os.path.join(ROOT, "docs", "reviews", "bonsai4b_cvec_phase0_2026-11-21.md"), "w", encoding="utf-8") as f:
        f.write("# Bonsai-4B control-vector Phase 0\n\n```\n")
        for axis, r, rows in report:
            f.write(f"{axis}: Spearman(scale, calm-axis score) = {r:+.2f}\n")
            for s, sc, d2, lk, ln in rows:
                f.write(f"  scale {s:+.2f} score {sc:+.3f} distinct-bigram {d2:.2f} mood-word-leak {lk}/12 mean words {ln:.0f}\n")
        f.write("```\n\nOutputs: see scratch json.\n")
    json.dump(allout, open(os.path.join(BASE, "phase0_outputs.json"), "w"), indent=1)
    for axis, r, _ in report:
        print(f"RESULT {axis}: Spearman(scale, calm-axis score) = {r:+.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(sys.argv[2:] or None)
    else:
        sweep()
