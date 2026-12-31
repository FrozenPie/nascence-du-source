"""J-5402: third reader family for the R2 rumination labels. Resumable; appends one row per window.
Usage: python R2_third_reader.py controls | read [minutes] | analyse"""
import glob, json, random, sys, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).resolve().parent
URL, MODEL = "http://127.0.0.1:11442/v1/chat/completions", "gemma-4-26b-a4b"
CLS = ["ruminating", "moving", "unclear"]
OUT = D / "R2_labels_C.jsonl"
RUBRIC = (D / "R2_RUBRIC.md").read_text(encoding="utf-8")


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def call(window, temperature):
    body = {"model": MODEL, "temperature": temperature, "max_tokens": 200, "seed": 42, "cache_prompt": True,
            "response_format": {"type": "json_object"}, "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "system", "content": RUBRIC},
                         {"role": "user", "content": json.dumps(window, ensure_ascii=False)}]}
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=900).read())
    ch = r["choices"][0]
    return ch["message"].get("content") or "", ch.get("finish_reason"), r.get("usage", {}).get("prompt_tokens")


def label(window):
    rec = {"id": window["id"], "model": MODEL, "family": "Google", "tries": 0, "label": None}
    for temp in (0.0, 0.4):
        rec["tries"] += 1
        t = time.time()
        try:
            txt, fin, ptok = call(window, temp)
        except Exception as e:
            txt, fin, ptok = "ERROR %s" % e, "error", None
        rec.update(raw=txt, finish=fin, prompt_tokens=ptok, secs=round(time.time() - t, 2))
        try:
            d = json.loads(txt)
            lab = str(d["label"]).strip().lower()
            if lab in CLS:
                rec.update(label=lab, conf=d.get("conf"), why=d.get("why"))
                break
        except Exception:
            pass
    return rec


def controls():
    same = "The rain keeps falling and I wonder again whether he will come back to me."
    circ1 = [same] * 10
    circ2 = ["I am not sure my work matters.", "Does anything I make count?", "Maybe what I do is worth nothing.",
             "I keep asking if my effort has any weight.", "Is it pointless, what I make?",
             "Again I doubt that my work matters.", "Nothing I build seems to count.",
             "I wonder if any of it is worth something.", "My work: does it matter at all?",
             "I still cannot say that what I do matters."]
    mov1 = ["The kettle has boiled; I will make tea.", "The book says bees dance to give directions.",
            "That means a dance can carry distance and angle.", "The cat has knocked over the inkwell.",
            "I mopped it up and saved the letter.", "Tomorrow I will plant the beans by the south wall.",
            "Travis told me the river rose last night.", "I should check the lower path before dark.",
            "I found a nail loose on the gate and fixed it.", "Now I want to learn how bells are cast."]
    mov2 = ["Why does bread rise?", "The baker's book says yeast gives off gas.",
            "So the dough is holding the gas in; something must make it stretchy.", "Kneading builds that stretch.",
            "Then a poorly kneaded loaf should come out dense.", "I will bake two loaves and knead only one well.",
            "Both are in the oven.", "The kneaded one stands a third higher.",
            "So the idea held, at least once.", "Next I want to see whether cold dough rises more slowly."]
    bad = 0
    for i, (want, th) in enumerate([("ruminating", circ1), ("ruminating", circ2), ("moving", mov1), ("moving", mov2)]):
        r = label({"id": "ctrl%d" % i, "thoughts": th})
        bad += r["label"] != want
        print(r["id"], "want", want, "got", r["label"], r["secs"], "s", r["prompt_tokens"], "tok", r.get("why"))
    print("CONTROLS", "PASS" if not bad else "FAIL %d" % bad)


def windows():
    return [w for f in sorted(glob.glob(str(D / "R2_blind_batch_*.jsonl"))) for w in jl(f)]


def read(minutes):
    done = {r["id"] for r in jl(OUT) if r["label"]} if OUT.exists() else set()
    todo = [w for w in windows() if w["id"] not in done]
    t0, n, errs = time.time(), 0, 0
    for w in todo:
        if time.time() - t0 > minutes * 60:
            break
        r = label(w)
        errs = errs + 1 if r["finish"] == "error" else 0
        if errs >= 3:
            print("three errors running, stopping:", r["raw"])
            break
        if r["finish"] != "error":
            with open(OUT, "a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print("read", n, "done", len(done) + n, "of", len(windows()), round(time.time() - t0), "s")


def kappa(a, b, cls):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cls)
    return (po - pe) / (1 - pe)


def pair(a, b, ids):
    rng = random.Random(42)
    x, y = [a[i] for i in ids], [b[i] for i in ids]
    boot = []
    for _ in range(2000):
        s = [rng.randrange(len(ids)) for _ in ids]
        boot.append(kappa([x[i] for i in s], [y[i] for i in s], CLS))
    boot.sort()
    both = [(p, q) for p, q in zip(x, y) if p != "unclear" and q != "unclear"]
    return {"n": len(ids), "raw_agreement": round(sum(p == q for p, q in zip(x, y)) / len(ids), 4),
            "kappa_3class": round(kappa(x, y, CLS), 4), "ci95": [round(boot[49], 4), round(boot[1949], 4)],
            "kappa_2class_both_decided": round(kappa([p for p, _ in both], [q for _, q in both], CLS[:2]), 4),
            "n_both_decided": len(both),
            "confusion_first_rows": {p: {q: sum(1 for i, j in zip(x, y) if i == p and j == q) for q in CLS} for p in CLS}}


def analyse():
    A, B = ({r["id"]: r["label"].strip().lower() for f in sorted(glob.glob(str(D / f"R2_labels_{k}_batch_*.jsonl")))
             for r in jl(f)} for k in "AB")
    rows = jl(OUT)
    C = {r["id"]: r["label"] for r in rows if r["label"]}
    ids = [w["id"] for w in windows() if w["id"] in C]
    n = len(ids)
    votes = [[L[i] for L in (A, B, C)] for i in ids]
    p_i = sum((sum(v.count(c) ** 2 for c in CLS) - 3) / 6 for v in votes) / n
    p_e = sum((sum(v.count(c) for v in votes) / (3 * n)) ** 2 for c in CLS)
    dis = [i for i in ids if A[i] != B[i]]
    res = {"model": MODEL, "n_windows": len(windows()), "n_labelled_C": n,
           "retried": sum(r["tries"] > 1 for r in rows), "label_counts": {k: {c: [L[i] for i in ids].count(c) for c in CLS}
                                                                          for k, L in zip("ABC", (A, B, C))},
           "C_vs_A": pair(A, C, ids), "C_vs_B": pair(B, C, ids), "A_vs_B": pair(A, B, ids),
           "fleiss_kappa_3readers": round((p_i - p_e) / (1 - p_e), 4),
           "all_three_agree": sum(len(set(v)) == 1 for v in votes),
           "A_B_disagree": {"n": len(dis), "C_sides_A": sum(C[i] == A[i] for i in dis),
                            "C_sides_B": sum(C[i] == B[i] for i in dis),
                            "C_third_label": sum(C[i] not in (A[i], B[i]) for i in dis)}}
    (D / "R2_third_reader_result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for k, v in res.items():
        print(k, {a: b for a, b in v.items() if a != "confusion_first_rows"} if isinstance(v, dict) else v)


if __name__ == "__main__":
    if sys.argv[1] == "controls":
        controls()
    elif sys.argv[1] == "read":
        read(float(sys.argv[2]) if len(sys.argv) > 2 else 8.5)
    else:
        analyse()
