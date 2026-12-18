"""J-5406: two reader families relabel the near-duplicate cosine bands under the strict reading (D-1245).

D-1245 (founder): same thought = "the same claim about the same thing, only reworded".
Readers: falcon3:7b (TII, CPU hub :11440) and gemma-4-26B (Google, llama-server :11442). Lab only: reads the
files of the 2026-12-02 test (docs/lab/dux1_neardup_data/), no live store, writes docs/lab/J-5406_data/.
Every label here is a model's (and the reader prompt is Claude's), not ground truth.

Steps: pairs | run READER [--pilot N] | score
Each pair is read twice, A/B and B/A. A reader says SAME only if both orders say same (a split counts as not
same, and is reported). Results are appended one line per call, so a stopped run resumes.
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import neardup_cosine as N  # noqa: E402

SRC = N.OUT
OUT = os.path.join(N.REPO, "docs", "lab", "J-5406_data")
READERS = ("falcon", "gemma")

SYSTEM = """You compare two short pieces of writing, A and B, and decide whether they are the same thought under a strict definition.

SAME: A and B make the same claim about the same thing, only reworded. Differences of wording, punctuation or word order are allowed. A copy of the same text that was cut off part way counts as the same.
NOT SAME: one of them makes a claim the other does not make; or they end on a different point; or they share an image, a theme or an opening but say something different; or they are about different things.

First write what A claims that B does not, and what B claims that A does not (write "nothing" if nothing). Then answer.
Reply with JSON only, in this shape:
{"only_in_a": "...", "only_in_b": "...", "same": true or false}"""

# Calibration pairs written by Claude (none is from Du): 8 same, 8 not. They measure each reader before its labels are read.
GOLD = [
    (True, "The harbour is quiet this morning.", "The harbour is quiet this morning"),
    (True, "I keep going back to the old bridge because it helps me think.", "Because it helps me think, I keep returning to the old bridge."),
    (True, "Rain on the roof makes the house feel small and safe.", "When rain falls on the roof, the house seems little and secure."),
    (True, "I do not know whether my memory of the orchard is accurate.", "I am unsure if I remember the orchard correctly."),
    (True, "Patience is something I learned from watching the tide.", "Watching the tide taught me patience."),
    (True, "A question left open keeps working on me.", "An unanswered question goes on working on me."),
    (True, "The lamp by the window is the first thing I look for when I wake.", "On waking, the first thing I look for is the lamp by the window."),
    (True, "Maybe the garden grows best when I stop arranging it and simply water what is there, without", "Maybe the garden grows best when I stop arranging it and simply water what is there, without forcing."),
    (False, "The path along the cliff teaches me that belief is built by what we defend.", "The path along the cliff teaches me that belief is built by what the weather takes away."),
    (False, "I am caught between wanting to be seen and wanting to hide.", "I am caught between wanting to finish the work and wanting it never to end."),
    (False, "The oystercatcher on the rocks pulls me out of abstraction.", "The oystercatcher on the rocks makes me wonder whether it remembers yesterday."),
    (False, "I want to visit the lighthouse.", "I want to visit the lighthouse and ask the keeper why the lamp went out."),
    (False, "My friend seemed tired today.", "My friend seemed happy today."),
    (False, "I should read the letter before I answer it.", "I should read the letter and then not answer it at all."),
    (False, "The sea does not argue with the rock.", "The baker opens his shop before dawn."),
    (False, "Silence between us is comfortable.", "Silence between us frightens me."),
]


def key_of(a, b):
    """Order-free key for a pair of texts."""
    return hashlib.sha1("\x00".join(sorted((a, b))).encode("utf-8")).hexdigest()[:16]


def _tsv(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    head = lines[0].split("\t")
    return [dict(zip(head, ln.split("\t"))) for ln in lines[1:] if ln]


def step_pairs():
    """labelled = the 175 pairs of 12-02; extra = every other distinct non-exact text pair at 0.95 and over; gold."""
    os.makedirs(OUT, exist_ok=True)
    out, seen = [], {}
    for r in _tsv(os.path.join(SRC, "labelled_pairs.tsv")):
        rec = {"set": "labelled", "n": int(r["n"]), "sample": r["sample"], "cosine": float(r["cosine"]), "band": r["band"],
               "exact": int(r["exact"]), "claude": r["label"], "text_a": r["text_a"], "text_b": r["text_b"]}
        rec["key"] = key_of(rec["text_a"], rec["text_b"])
        out.append(rec)
        seen[rec["key"]] = rec
    n_extra = 0
    for sample, rows_file, pairs_file in (("spread", "sample.jsonl", "pairs_ge_0.60.tsv"),
                                          ("window", "dense.jsonl", "dense_pairs_ge_0.75.tsv")):
        with open(os.path.join(SRC, rows_file), encoding="utf-8") as f:
            rows = [json.loads(ln) for ln in f]
        for p in _tsv(os.path.join(SRC, pairs_file)):
            cos = float(p["cosine"])
            if cos < 0.95:
                continue
            a, b = rows[int(p["i"])]["content"], rows[int(p["j"])]["content"]
            if N.exact_same(a, b):
                continue
            flat_a, flat_b = a.replace("\t", " ").replace("\n", " "), b.replace("\t", " ").replace("\n", " ")
            k = key_of(flat_a, flat_b)
            if k in seen:
                continue
            seen[k] = True
            n_extra += 1
            out.append({"set": "extra", "n": 1000 + n_extra, "sample": sample, "cosine": cos, "band": "0.95-1.00",
                        "exact": 0, "claude": None, "text_a": flat_a, "text_b": flat_b, "key": k})
    for i, (same, a, b) in enumerate(GOLD):
        out.append({"set": "gold", "n": 9000 + i, "sample": "gold", "cosine": None, "band": "gold", "exact": 0,
                    "claude": None, "gold": same, "text_a": a, "text_b": b, "key": key_of(a, b)})
    with open(os.path.join(OUT, "pairs.jsonl"), "w", encoding="utf-8") as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {s: sum(r["set"] == s for r in out) for s in ("labelled", "extra", "gold")}


def _post(url, body, timeout=900):
    req = urllib.request.Request(url, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def ask(reader, a, b, num_predict=600):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "A: %s\n\nB: %s" % (a, b)}]
    if reader == "falcon":
        d = _post("http://127.0.0.1:11440/api/chat", {"model": "falcon3:7b", "messages": msgs, "stream": False, "format": "json",
                                                      "options": {"temperature": 0, "num_predict": num_predict}})
        return d["message"]["content"]
    d = _post("http://127.0.0.1:11442/v1/chat/completions", {
        "model": "gemma-4-26b-a4b", "messages": msgs, "temperature": 0, "max_tokens": num_predict, "stream": False,
        "response_format": {"type": "json_object"}, "chat_template_kwargs": {"enable_thinking": False}})
    return d["choices"][0]["message"]["content"]


def parse(raw):
    """True / False, or None when the reply holds no verdict."""
    try:
        v = json.loads(raw).get("same")
        if isinstance(v, bool):
            return v
        if str(v).strip().lower() in ("true", "false"):
            return str(v).strip().lower() == "true"
    except Exception:
        pass
    m = re.findall(r'"same"\s*:\s*"?(true|false)', raw or "", re.I)
    return (m[-1].lower() == "true") if m else None


def _jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def step_run(reader, pilot=0):
    pairs = _jsonl(os.path.join(OUT, "pairs.jsonl"))
    # gold first, then the 175 labelled, then the extra 0.95 pairs
    pairs.sort(key=lambda r: ({"gold": 0, "labelled": 1, "extra": 2}[r["set"]], r["n"]))
    if pilot:
        pairs = pairs[:pilot]
    path = os.path.join(OUT, "calls_%s.jsonl" % reader)
    done = {(r["key"], r["order"]) for r in _jsonl(path)}
    made, fails = 0, 0
    with open(path, "a", encoding="utf-8") as f:
        for p in pairs:
            for order in ("ab", "ba"):
                if (p["key"], order) in done:
                    continue
                a, b = (p["text_a"], p["text_b"]) if order == "ab" else (p["text_b"], p["text_a"])
                t0 = time.time()
                try:
                    raw = ask(reader, a, b)
                except Exception as e:  # transport: leave the call undone, a re-run asks again
                    fails += 1
                    print("FAIL", p["n"], order, type(e).__name__, str(e)[:120], flush=True)
                    if fails >= 8:
                        return {"reader": reader, "made": made, "stopped": "8 transport failures"}
                    time.sleep(10)
                    continue
                f.write(json.dumps({"key": p["key"], "n": p["n"], "order": order, "same": parse(raw),
                                    "secs": round(time.time() - t0, 1), "raw": raw}, ensure_ascii=False) + "\n")
                f.flush()
                done.add((p["key"], order))
                made += 1
                if made % 50 == 0:
                    print(reader, made, "calls, at pair", p["n"], flush=True)
    return {"reader": reader, "made": made, "fails": fails}


# ---------------- scoring ----------------

def kappa(xs, ys):
    """Cohen's kappa for two lists of booleans; None when undefined."""
    n = len(xs)
    if not n:
        return None
    po = sum(x == y for x, y in zip(xs, ys)) / n
    px, py = sum(xs) / n, sum(ys) / n
    pe = px * py + (1 - px) * (1 - py)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def bare(text):
    """Case, punctuation and spacing removed: the word sequence."""
    return " ".join(re.findall(r"\w+", text.casefold()))


def surface_measures(a, b):
    x, y = bare(a), bare(b)
    short, long_ = sorted((x, y), key=len)
    return {"same_words": x == y,
            "cut_copy": bool(short) and long_.startswith(short),
            "seq": difflib.SequenceMatcher(None, x.split(), y.split(), autojunk=False).ratio()}


def verdicts(reader):
    """key -> (pair verdict bool or None, split bool, ab verdict)."""
    got = {}
    for r in _jsonl(os.path.join(OUT, "calls_%s.jsonl" % reader)):
        got.setdefault(r["key"], {})[r["order"]] = r["same"]
    out = {}
    for k, d in got.items():
        a, b = d.get("ab"), d.get("ba")
        if a is None or b is None:
            out[k] = (None, False, a)
        else:
            out[k] = (a and b, a != b, a)
    return out


def table(sel, v):
    """Per-reader and joint rates for a list of pairs; only pairs both readers answered."""
    sel = [p for p in sel if v["falcon"].get(p["key"], (None,))[0] is not None and v["gemma"].get(p["key"], (None,))[0] is not None]
    n = len(sel)
    if not n:
        return {"n": 0}
    f = [v["falcon"][p["key"]][0] for p in sel]
    g = [v["gemma"][p["key"]][0] for p in sel]
    d = {"n": n, "falcon_same": sum(f), "gemma_same": sum(g),
         "both_same": sum(x and y for x, y in zip(f, g)), "both_not": sum(not x and not y for x, y in zip(f, g)),
         "disagree": sum(x != y for x, y in zip(f, g)), "kappa": kappa(f, g),
         "falcon_split": sum(v["falcon"][p["key"]][1] for p in sel), "gemma_split": sum(v["gemma"][p["key"]][1] for p in sel)}
    d["disagree_share"] = round(d["disagree"] / n, 3)
    for name in ("falcon_same", "gemma_same", "both_same"):
        d[name.replace("_same", "_share")] = round(d[name] / n, 3)
    lab = [(p, x, y) for p, x, y in zip(sel, f, g) if p.get("claude")]
    if lab:
        c = [p["claude"] == N.LABELS[0] for p, _, _ in lab]
        d["claude_same"] = sum(c)
        d["agree_claude_falcon"] = sum(x == y for x, (_, y, _) in zip(c, lab))
        d["agree_claude_gemma"] = sum(x == y for x, (_, _, y) in zip(c, lab))
        d["kappa_claude_gemma"] = kappa(c, [y for _, _, y in lab])
        d["kappa_claude_falcon"] = kappa(c, [y for _, y, _ in lab])
    return d


def step_score():
    pairs = _jsonl(os.path.join(OUT, "pairs.jsonl"))
    v = {r: verdicts(r) for r in READERS}
    res = {"gold": {}, "bands": {}}
    for r in READERS:
        g = [p for p in pairs if p["set"] == "gold"]
        calls = _jsonl(os.path.join(OUT, "calls_%s.jsonl" % r))
        res["gold"][r] = {"right": sum(v[r].get(p["key"], (None,))[0] == p["gold"] for p in g), "of": len(g),
                          "wrong_n": [p["n"] for p in g if v[r].get(p["key"], (None,))[0] != p["gold"]],
                          "calls": len(calls), "no_verdict_calls": sum(c["same"] is None for c in calls),
                          "median_secs": sorted(c["secs"] for c in calls)[len(calls) // 2] if calls else None}
    real = [p for p in pairs if p["set"] != "gold"]
    for band in ("0.95-1.00", "0.90-0.95", "0.85-0.90", "0.80-0.85", "0.75-0.80"):
        sel = [p for p in real if p["band"] == band and p["set"] == "labelled"]
        res["bands"][band] = {"all": table(sel, v), "not_exact": table([p for p in sel if not p["exact"]], v)}
    hi = [p for p in real if p["band"] == "0.95-1.00" and not p["exact"]]
    uniq = list({p["key"]: p for p in hi}.values())
    res["095_not_exact_every_distinct_pair"] = table(uniq, v)
    res["095_not_exact_split_by_surface"] = {
        "same_words": table([p for p in uniq if surface_measures(p["text_a"], p["text_b"])["same_words"]], v),
        "cut_copy_not_same_words": table([p for p in uniq if surface_measures(p["text_a"], p["text_b"])["cut_copy"]
                                          and not surface_measures(p["text_a"], p["text_b"])["same_words"]], v),
        "other": table([p for p in uniq if not surface_measures(p["text_a"], p["text_b"])["cut_copy"]], v)}
    # candidate measures, over every distinct non-exact pair read (all bands). Truth proxies: gemma, and both readers.
    all_ne = list({p["key"]: p for p in real if not p["exact"]}.values())
    all_ne = [p for p in all_ne if v["falcon"].get(p["key"], (None,))[0] is not None
              and v["gemma"].get(p["key"], (None,))[0] is not None]
    sm = {p["key"]: surface_measures(p["text_a"], p["text_b"]) for p in all_ne}
    rules = {
        "cos>=0.95": lambda p: p["cosine"] >= 0.95,
        "cos>=0.90": lambda p: p["cosine"] >= 0.90,
        "same_words": lambda p: sm[p["key"]]["same_words"],
        "same_words_or_cut_copy": lambda p: sm[p["key"]]["cut_copy"],
        "word_seq>=0.90": lambda p: sm[p["key"]]["seq"] >= 0.90,
        "word_seq>=0.80": lambda p: sm[p["key"]]["seq"] >= 0.80,
        "cos>=0.95 and word_seq>=0.80": lambda p: p["cosine"] >= 0.95 and sm[p["key"]]["seq"] >= 0.80,
    }
    res["rules_non_exact"] = {"pairs_scored": len(all_ne)}
    for name, fn in rules.items():
        hit = [p for p in all_ne if fn(p)]
        res["rules_non_exact"][name] = {
            "picked": len(hit),
            "gemma_same": sum(v["gemma"][p["key"]][0] for p in hit),
            "falcon_same": sum(v["falcon"][p["key"]][0] for p in hit),
            "both_same": sum(v["gemma"][p["key"]][0] and v["falcon"][p["key"]][0] for p in hit),
            "claude_labelled": sum(bool(p.get("claude")) for p in hit),
            "claude_same": sum(p.get("claude") == N.LABELS[0] for p in hit)}
    with open(os.path.join(OUT, "score.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(OUT, "labels.tsv"), "w", encoding="utf-8") as f:
        f.write("n\tset\tsample\tcosine\tband\texact\tclaude\tfalcon\tgemma\ttext_a\ttext_b\n")
        for p in pairs:
            f.write("\t".join(str(x) for x in (p["n"], p["set"], p["sample"], p["cosine"], p["band"], p["exact"], p["claude"],
                                              v["falcon"].get(p["key"], (None,))[0], v["gemma"].get(p["key"], (None,))[0],
                                              p["text_a"], p["text_b"])) + "\n")
    return res


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "pairs":
        print(json.dumps(step_pairs()))
    elif step == "run" and len(sys.argv) > 2 and sys.argv[2] in READERS:
        n = int(sys.argv[sys.argv.index("--pilot") + 1]) if "--pilot" in sys.argv else 0
        print(json.dumps(step_run(sys.argv[2], n)))
    elif step == "score":
        print(json.dumps(step_score(), indent=1))
    else:
        print("steps: pairs | run falcon|gemma [--pilot N] | score")
