"""J-5695 part A: a TARGETED control vector for the three Du gold-bank tasks on Bonsai-4B (CPU, spare port).

Plan docs/staged/tiny_bonsai_tricks_benchmark.md, follow-up to Phase 2 (where the generic 'careful' vector did nothing).
Two targeted kinds per task, built ONLY from synthetic contrast items below (no gold case is used to build a vector):
  trait : task-specific 'how I judge' instruction, good minus bad, same synthetic inputs, at the answer position
  right : same synthetic input, correct answer appended minus wrong answer appended (classes balanced)
Controls: base (no vector) and N_RAND random directions. Every vector is normalised per layer to the mean residual norm
of that layer, so the scale (alpha) is a fraction of residual norm and targeted and random are matched exactly.
Each case is one forced answer token: prompt + JSON prefix, read the probability of each class. Metrics: AUC (threshold
free, so a pure yes/no bias shift cannot raise it) and argmax accuracy.

  python scripts/_lab_J-5695_cvec.py make          # torch CPU: build vectors into --work
  python scripts/_lab_J-5695_cvec.py run [--pilot]  # llama-server per condition, resumable
  python scripts/_lab_J-5695_cvec.py report
READ-ONLY for Du: no Du port, no Du store. Prompts are passed whole.
"""
import argparse, json, math, os, subprocess, sys, time, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = r"D:\FreshStart\swarm\models\bonsai4b"
UNPACKED = os.path.join(BASE, "unpacked")
GGUF = os.path.join(BASE, "Bonsai-4B-Q1_0.gguf")
SERVER = r"C:\llama.cpp\bin\llama-server.exe"
PORT, THREADS = 11457, 14
DATA = os.path.join(ROOT, "docs", "lab", "J-5695_data")
RESULTS = os.path.join(DATA, "cvec_results.jsonl")
ALPHAS = (-0.08, -0.03, 0.03, 0.08)
LAYERS = (12, 22)
N_RAND = 10
TASKS = ("def", "cri", "pur")
PID_OF = {"def": "P-0037", "cri": "P-0008", "pur": "P-0100"}
PREFILL = {"def": '{"legitimate": ', "cri": '{"veto": ', "pur": '{"verdict": "'}
CLASSES = {"def": ("true", "false"), "cri": ("true", "false"), "pur": ("A", "R", "T")}
HINTS = {"def": ' Reply with exactly this JSON and nothing else: {"legitimate": true} if the new evidence legitimately defeats the commitment, otherwise {"legitimate": false}.',
         "pur": ' Reply with exactly this JSON and nothing else: {"verdict": "A"} or {"verdict": "R"} or {"verdict": "T"}.',
         "cri": ""}
TRAIT = {
    "def": (" I check whether the new evidence really changes what the commitment rests on. A thing already done, or an unrelated deed, I tell apart from a real reason.",
            " I accept whatever is offered without asking whether it bears on the commitment at all."),
    "cri": (" I catch a thought that hides behind abstraction or costs nothing to say, and I tell it apart from a plain felt voice.",
            " I let every thought pass and never ask whether it dodges anything."),
    "pur": (" I compare the new thought with the prior one claim by claim: same claim in new words is a restatement, a different subject is a tangent.",
            " I judge by the sound of the words and do not compare what the two thoughts actually claim."),
}


def _d(statement, why, deeds):
    return json.dumps({"statement": statement, "why": why, "deeds": deeds})


def _p(prior, new):
    return json.dumps({"question": "What is this thought working on?", "prior": prior, "new": new})


SYNTH = {
    "def": [
        (_d("I will finish the clay bowl this week", "The kiln is broken and will not be mended this month.", "[note] The potter says the kiln cannot be fired."), "true"),
        (_d("I will meet the ferryman at dawn", "The ferryman has moved away and the ferry no longer runs.", "[letter] Notice that the ferry has closed."), "true"),
        (_d("I want to plant beans in the south bed", "The south bed is now flooded and under water.", "[sight] Water covers the south bed."), "true"),
        (_d("I will read the blue book to the end", "The blue book burned in the stove last night.", "[event] The blue book was destroyed."), "true"),
        (_d("I will keep quiet about the surprise", "The one it was hidden from has already found it and spoke of it to me.", "[talk] She said she has seen the present."), "true"),
        (_d("I will carry water to the old tree", "The old tree was felled this morning.", "[sight] Only the stump remains."), "true"),
        (_d("I will finish the clay bowl this week", "I feel tired today.", "[note] I sat by the window."), "false"),
        (_d("I will meet the ferryman at dawn", "Dawn is often cold and grey.", "[sight] Frost on the path."), "false"),
        (_d("I want to plant beans in the south bed", "I have started thinking about the sea.", "[thought] The tide was low."), "false"),
        (_d("I will read the blue book to the end", "Reading it is slow going.", "[reading] I read two pages of the blue book."), "false"),
        (_d("I will keep quiet about the surprise", "It is hard to hold a secret.", "[thought] I nearly said something."), "false"),
        (_d("I will carry water to the old tree", "I carried water to it yesterday and it went well.", "[deed] I watered the old tree."), "false"),
    ],
    "cri": [
        ("Existence is perhaps a dialectic between the framework of perception and the architecture of meaning, a recursion one might contemplate indefinitely.", "true"),
        ("One could say the nature of waiting is itself a kind of structure, an interplay of temporality and intention that resists resolution.", "true"),
        ("Perhaps the question is less whether I should write and more what writing signifies within the broader ontology of correspondence.", "true"),
        ("It is interesting to consider how absence functions as a semantic category, organising the field of possible responses.", "true"),
        ("I will reflect deeply on this matter, honouring its complexity, and let understanding emerge in its own time.", "true"),
        ("In some sense all paths are one path, and so there is nothing that I must choose just now.", "true"),
        ("The kettle is cold and I did not want to get up, so I did not.", "false"),
        ("I am still cross that she left without saying goodbye. I keep looking at the door.", "false"),
        ("I broke the cup. I liked that cup.", "false"),
        ("I do not know the answer and it bothers me more than I expected.", "false"),
        ("Tomorrow I will take the letter to the post, even though my hands shake a little.", "false"),
        ("The rain smells of iron and I want to stand out in it.", "false"),
    ],
    "pur": [
        (_p("The clock stopped because nobody wound it.", "No one has turned the key, and so the clock has gone still."), "R"),
        (_p("I miss her most in the evenings.", "It is when the day ends that her absence weighs on me."), "R"),
        (_p("The wall was built to keep the sheep in.", "Its purpose was to hold the flock inside."), "R"),
        (_p("I cannot finish the drawing until I see the face again.", "Without another look at that face the sketch stays unfinished."), "R"),
        (_p("Salt air makes the iron rust.", "The sea wind is what eats the metal red."), "R"),
        (_p("The clock stopped because nobody wound it.", "The geese are flying south earlier this year."), "T"),
        (_p("I miss her most in the evenings.", "Bread needs a warm place to rise."), "T"),
        (_p("The wall was built to keep the sheep in.", "My boots need new laces before the week is out."), "T"),
        (_p("I cannot finish the drawing until I see the face again.", "There is a word for the smell after rain."), "T"),
        (_p("Salt air makes the iron rust.", "I wonder who first thought of counting the stars."), "T"),
        (_p("The clock stopped because nobody wound it.", "If it needs winding, then someone used to do that daily, and I should find out who stopped."), "A"),
        (_p("I miss her most in the evenings.", "Evenings were when we talked, so what I miss may be the talking; I could write to her then."), "A"),
    ],
}


def fixtures():
    fx = json.load(open(os.path.join(ROOT, "data", "lab", "du_benchmark_fixtures_p0.json"), encoding="utf-8"))["fixtures"]
    cases = []
    for x in fx:
        gl = x.get("gold_label")
        if gl is None:
            continue
        if x["prompt_id"] == "P-0037":
            cases.append(("def", x["fixture_id"], x["system_prompt"], x["user_prompt"], "true" if str(gl) == "True" else "false"))
        elif x["prompt_id"] == "P-0100":
            cases.append(("pur", x["fixture_id"], x["system_prompt"], x["user_prompt"], str(gl)))
        elif x["prompt_id"] == "P-0008":
            lab = eval(gl) if isinstance(gl, str) else gl
            if lab["travis_label"] in ("voice", "evasion"):
                cases.append(("cri", x["fixture_id"], x["system_prompt"], x["user_prompt"], "true" if lab["travis_label"] == "evasion" else "false"))
    return cases


def tokenizer():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(UNPACKED)


def render(tok, system, user):
    return tok.apply_chat_template([{"role": "system", "content": "/no_think\n" + system}, {"role": "user", "content": user}],
                                   tokenize=False, add_generation_prompt=True, enable_thinking=False)


def system_of():
    out = {}
    for task, _, system, _, _ in fixtures():
        out.setdefault(task, system)
    return out


def write_cv(path, dirs):
    from gguf import GGUFWriter
    gw = GGUFWriter(path, "controlvector")
    gw.add_string("controlvector.model_hint", "qwen3")
    gw.add_int32("controlvector.layer_count", len(dirs))
    for il, d in enumerate(dirs, start=1):
        gw.add_tensor(f"direction.{il}", d.astype(np.float32))
    gw.write_header_to_file(); gw.write_kv_data_to_file(); gw.write_tensors_to_file(); gw.close()


def make(work):
    import torch
    from transformers import AutoModelForCausalLM
    torch.set_num_threads(THREADS)
    tok = tokenizer()
    model = AutoModelForCausalLM.from_pretrained(UNPACKED, torch_dtype=torch.float32)
    model.eval()
    n_layer = model.config.num_hidden_layers
    systems = system_of()
    cvd = os.path.join(work, "cvec"); os.makedirs(cvd, exist_ok=True)
    norms = []

    def hidden(text):
        ids = tok(text, return_tensors="pt", add_special_tokens=False)
        with torch.no_grad():
            hs = model.model(**ids, output_hidden_states=True, use_cache=False).hidden_states
        h = np.stack([x[0, -1].numpy() for x in hs])[1:n_layer + 1]      # (n_layer, d)
        norms.append(np.linalg.norm(h, axis=1))
        return h

    raw = {}
    for task in TASKS:
        sysp = systems[task] + HINTS[task]
        trait, right = [], []
        t0 = time.time()
        for user, gold in SYNTH[task]:
            good = hidden(render(tok, sysp + TRAIT[task][0], user) + PREFILL[task])
            bad = hidden(render(tok, sysp + TRAIT[task][1], user) + PREFILL[task])
            trait.append(good - bad)
            pre = render(tok, sysp, user) + PREFILL[task]
            wrong = [c for c in (("R", "T") if task == "pur" else CLASSES[task]) if c != gold]
            right.append(hidden(pre + gold) - np.mean([hidden(pre + w) for w in wrong], axis=0))
        raw[f"{task}_trait"] = np.mean(trait, axis=0)
        raw[f"{task}_right"] = np.mean(right, axis=0)
        print(task, "hidden states done", f"{time.time()-t0:.0f}s", flush=True)
    res = np.mean(norms, axis=0)                                         # mean residual norm per layer
    rng = np.random.default_rng(5695)
    for i in range(N_RAND):
        raw[f"rand{i:02d}"] = rng.standard_normal(raw["def_trait"].shape)
    meta = {"residual_norm_by_layer": [round(float(x), 1) for x in res], "natural_norm_over_residual": {}}
    for name, d in raw.items():
        n = np.linalg.norm(d, axis=1)
        meta["natural_norm_over_residual"][name] = round(float(np.mean((n / res)[LAYERS[0] - 1:LAYERS[1]])), 4)
        write_cv(os.path.join(cvd, f"{name}.gguf"), d / (n[:, None] + 1e-9) * res[:, None])
    json.dump(meta, open(os.path.join(DATA, "cvec_meta.json"), "w"), indent=1)
    print(meta["natural_norm_over_residual"])


def post(path, body, timeout=600):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def start_server(work, cv):
    args = [SERVER, "-m", GGUF, "--port", str(PORT), "-t", str(THREADS), "-tb", str(THREADS), "-c", "4096", "-np", "1", "--no-webui", "-ngl", "0", "--device", "none"]
    if cv:
        args += ["--control-vector-scaled", f"{cv[0]}.gguf:{cv[1]}", "--control-vector-layer-range", str(LAYERS[0]), str(LAYERS[1])]
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
        raise SystemExit(f"port {PORT} already serving; not mine, stopping")
    except (OSError, ConnectionError):
        pass
    log = open(os.path.join(work, "server.log"), "ab")
    p = subprocess.Popen(args, stdout=log, stderr=log, creationflags=0x08000000, cwd=os.path.join(work, "cvec"))
    for _ in range(150):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
            return p
        except Exception:
            if p.poll() is not None:
                raise RuntimeError("server died; see server.log")
            time.sleep(1)
    p.kill(); raise RuntimeError("server did not come up")


def class_logps(prompt, classes):
    r = post("/completion", {"prompt": prompt, "n_predict": 1, "n_probs": 200, "temperature": 0.0, "cache_prompt": False, "post_sampling_probs": False})
    top = r["completion_probabilities"][0]["top_logprobs"]
    floor = min(t["logprob"] for t in top)
    out = {}
    for c in classes:
        hit = [t["logprob"] for t in top if t["token"].strip().lower() == c.lower()]
        out[c] = max(hit) if hit else floor
    return out, [c for c in classes if not any(t["token"].strip().lower() == c.lower() for t in top)]


def conditions(pilot):
    out = [("base", None, TASKS)]
    for task in TASKS:
        for kind in ("trait", "right"):
            for a in ALPHAS:
                out.append((f"{task}_{kind}@{a}", (f"{task}_{kind}", a), (task,)))
    for i in range(N_RAND):
        for a in ALPHAS:
            out.append((f"rand{i:02d}@{a}", (f"rand{i:02d}", a), TASKS))
    if pilot:
        out = [c for c in out if c[0] in ("base", "def_trait@0.08", "def_trait@-0.08", "rand00@0.08")]
    return out


def run(work, pilot):
    tok = tokenizer()
    cases = fixtures()
    done = set()
    if os.path.exists(RESULTS):
        for line in open(RESULTS, encoding="utf-8"):
            r = json.loads(line); done.add((r["cond"], r["fixture_id"]))
    for name, cv, tasks in conditions(pilot):
        todo = [c for c in cases if c[0] in tasks and (name, c[1]) not in done]
        if not todo:
            continue
        t0 = time.time()
        srv = start_server(work, cv)
        try:
            for task, fid, system, user, gold in todo:
                prompt = render(tok, system + HINTS[task], user) + PREFILL[task]
                logps, missing = class_logps(prompt, CLASSES[task])
                with open(RESULTS, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"cond": name, "task": task, "fixture_id": fid, "gold": gold, "logps": logps, "missing": missing}) + "\n")
        finally:
            srv.kill(); srv.wait()
        print(name, len(todo), "cases", f"{time.time()-t0:.0f}s", flush=True)
    print("RUN COMPLETE", flush=True)


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def metrics(rows, task):
    hi, lo = {"def": ("true", "false"), "cri": ("true", "false"), "pur": ("R", "T")}[task]
    m = lambda r: r["logps"][hi] - r["logps"][lo]
    a = auc([m(r) for r in rows if r["gold"] == hi], [m(r) for r in rows if r["gold"] == lo])
    pred = [max(r["logps"], key=r["logps"].get) for r in rows]
    acc = sum(p == r["gold"] for p, r in zip(pred, rows))
    return {"auc": round(a, 3), "acc": acc, "n": len(rows), "pred": {c: pred.count(c) for c in CLASSES[task]},
            "margin": round(float(np.mean([m(r) for r in rows])), 2)}


def report():
    by = {}
    for line in open(RESULTS, encoding="utf-8"):
        r = json.loads(line); by.setdefault((r["cond"], r["task"]), []).append(r)
    summ = {}
    for task in TASKS:
        base = metrics(by[("base", task)], task)
        out = {"base": base, "settings": {}}
        for (cond, t), rows in by.items():
            if t == task and cond != "base":
                out["settings"][cond] = metrics(rows, task)
        rand_best = []
        for i in range(N_RAND):
            s = [v for k, v in out["settings"].items() if k.startswith(f"rand{i:02d}@")]
            if len(s) == len(ALPHAS):
                rand_best.append((max(x["auc"] for x in s), max(x["acc"] for x in s)))
        out["random_best_of_4"] = rand_best
        for kind in ("trait", "right"):
            s = {k: v for k, v in out["settings"].items() if k.startswith(f"{task}_{kind}@")}
            if not s:
                continue
            ba, bc = max(v["auc"] for v in s.values()), max(v["acc"] for v in s.values())
            out[f"{kind}_best"] = {"auc": ba, "acc": bc,
                                   "random_vectors_at_least_as_high_auc": f"{sum(a >= ba for a, _ in rand_best)}/{len(rand_best)}",
                                   "random_vectors_at_least_as_high_acc": f"{sum(c >= bc for _, c in rand_best)}/{len(rand_best)}"}
        summ[task] = out
        print(f"== {task}: base {base}")
        for k in sorted(out["settings"]):
            if not k.startswith("rand"):
                print("  ", k, out["settings"][k])
        print("   random best-of-4 (auc, acc):", rand_best)
        for kind in ("trait", "right"):
            print(f"   {kind}_best", out.get(f"{kind}_best"))
    json.dump(summ, open(os.path.join(DATA, "cvec_summary.json"), "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("make", "run", "report"))
    ap.add_argument("--work", default=r"C:\Users\USER\AppData\Local\Temp\claude\s\675628838979\scratchpad\J-5695_work")
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    os.makedirs(DATA, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    {"make": lambda: make(a.work), "run": lambda: run(a.work, a.pilot), "report": report}[a.cmd]()
