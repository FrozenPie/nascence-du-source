"""J-5952: record-built prompts P0 (night pair reading in two forms through scripts/dux1n) and P0b (grammar check).

Lab only. Reads data/ (arrival_links, frontier, memory store mode=ro) through the J-5909 helpers; imports nothing from
core/ or nodes/; writes only under docs/lab/J-5952_data/. Texts go into every prompt whole.
Subcommands: hardneg, dump, run FORM TAG [SEED], second FORM TAG, measure, p0b.
"""
import collections, hashlib, json, os, random, re, statistics, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import night_pair_read_j5909 as N
from scripts.dux1n import model as M, open_volume
from scripts.dux1n.writer import Writer

OUT = ROOT / "docs" / "lab" / "J-5952_data"
SERVER, NUM_CTX, MAX_TOKENS = N.SERVER, N.NUM_CTX, 600
RATER = "model:qwen3.5-9b@hot"
STOP = set("about their there which would could should these those where while being other because between through "
           "again against before after under over into from with have has had that this what when whom whose than then "
           "them they also only just such very more most much many some each every both even still does done doing".split())

# ---- free-prose form (the J-5909 form, polarity wording corrected) --------------------------------------------
F_SYSTEM = (
    "I am reading two things side by side: a passage I took in from my reading, and one thing I am holding open "
    "(a claim or a question of mine). I say how the passage bears on what I am holding, judging only from the two "
    "texts in front of me. Any of the answers below is a good answer.\n\n"
    "supports: if the passage is right, the claim holds (or the question's leaning is right). The passage gives me a reason to believe it.\n"
    "cuts_against: if the passage is right, the claim is false or weaker. The passage conflicts with it about the same thing. "
    "A passage that argues one side of some other point, or that is about the same subject with a different emphasis, does not cut against it.\n"
    "follows_from: one of the two follows from the other (I say which way).\n"
    "bears_other: the passage bears on it in some other way (I say how).\n"
    "does_not_bear: the passage does not bear on it, even if both are about a similar subject.\n\n"
    "I reply with one JSON object and nothing else:\n"
    '{"relation": "supports|cuts_against|follows_from|bears_other|does_not_bear", '
    '"why": "one or two sentences", "sure": a number from 0 to 1 saying how sure I am}')
F_USER = N.USER
F_TO_VERDICT = {"supports": "for", "cuts_against": "against", "follows_from": "partly", "bears_other": "partly",
                "does_not_bear": "does_not_bear"}
COARSE = {"supports": "S", "for": "S", "cuts_against": "A", "against": "A", "follows_from": "P", "bears_other": "P",
          "partly": "P", "does_not_bear": "N", "unclear": "U", "unreadable": "U"}

# ---- record-built form: the wording of the choices is generated from the link type's own vocabulary -----------
LINK_T = "BEARS_ON/1"
GLOSS = {"for": "if A is right, B holds (or B's leaning is right); A gives a reason to believe B",
         "against": "if A is right, B is false or weaker; A conflicts with B about the same thing (an opposite side of some other point, or the same subject with a different emphasis, is not against)",
         "partly": "A bears on B in part, or in some other way, which I say in the why",
         "does_not_bear": "A does not bear on B, even if both are about a similar subject",
         "unclear": "I cannot tell from these two texts"}


def registry():
    return M.TypeRegistry([M.link_type_block("BEARS_ON", verdicts=["unreadable"], lab_only=True)])


def vocabulary(reg):
    return [w for w in reg.verdicts(LINK_T) if w != "unreadable"]


def render_prompt(reg, rec_a, rec_b, handles=("A", "B")):
    """The prompt is a function of two whole records and the registry. Handles are valid for this one call."""
    ha, hb = handles
    words = vocabulary(reg)
    system = ("I am reading two records side by side. Record %s is a passage I took in from my reading. Record %s is one thing I am "
              "holding open (a claim or a question of mine). I say how %s bears on %s, judging only from the two texts in front of me. "
              "Any of these answers is a good answer.\n\n%s\n\nI reply in exactly this shape and nothing else:\n"
              "verdict: <one of %s>\nwhy: <my reason, as long as it needs to be>" % (
                  ha, hb, ha, hb, "\n".join("%s: %s" % (w, GLOSS[w].replace("A", ha).replace("B", hb) if len(ha) == 1 else GLOSS[w]) for w in words),
                  ", ".join(words)))
    user = "RECORD %s (a passage I took in):\n\n%s\n\nRECORD %s (what I am holding open):\n\n%s" % (
        ha, rec_a["body"]["text"], hb, rec_b["body"]["text"])
    return system, user


def parse_r(text, reg):
    m = re.search(r"verdict:\s*\**\s*([a-z_]+)", text or "", re.I)
    if not m:
        return None, "no verdict line"
    w = m.group(1).lower()
    if w not in vocabulary(reg):
        return None, "verdict %r outside the vocabulary" % w
    m2 = re.search(r"why:\s*(.+)", text, re.S | re.I)
    why = (m2.group(1).strip() if m2 else "")
    if not why:
        return None, "no why"
    return {"verdict": w, "why": why}, None


def post(path, body, server=SERVER):
    req = urllib.request.Request(server + path, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def toks(s):
    return {w for w in re.findall(r"[a-z]{5,}", s.lower()) if w not in STOP}


def has_quote(passage, hyp, n=8):
    w = re.findall(r"\w+", hyp.lower())
    p = " ".join(re.findall(r"\w+", passage.lower()))
    return any(" ".join(w[i:i + n]) in p for i in range(max(0, len(w) - n + 1)))


def hardneg():
    sample = json.loads((N.OUT / "sample.json").read_text(encoding="utf-8"))["pairs"]
    L, H = N.links(), N.hypotheses()
    arrs = sorted({p["a"] for p in sample})
    texts = {a: N.arrival_text(a) for a in arrs}
    chosen = sorted(arrs, key=lambda a: (len(texts[a]), a))[:3]
    used = {(p["a"], p["h"]) for p in sample}
    import math
    df = collections.Counter(w for a in arrs for w in toks(texts[a]))
    idf = lambda w: math.log((1 + len(arrs)) / (1 + df.get(w, 0))) + 1
    picked = []
    for a in chosen:
        pt = toks(texts[a])
        cand = []
        for hid, q in H.items():
            if (a, hid) in L or (a, hid) in used or not q.get("q"):
                continue
            ht = toks(q["q"])
            shared = ht & pt
            if len(re.findall(r"\w+", q["q"])) < 9 or len(shared) < 3 or has_quote(texts[a], q["q"]):
                continue
            cand.append((sum(idf(w) for w in shared), hid))
        cand.sort(reverse=True)
        for sc, hid in cand[:5]:
            picked.append({"a": a, "h": hid, "sim": None, "band": "hardneg", "control": False, "overlap": round(sc, 3)})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "hardneg.json").write_text(json.dumps(picked, indent=1), encoding="utf-8")
    print(len(picked), "hard negatives on", [a[:8] for a in chosen])


def dump():
    """Print the 3 passages and the hard-negative hypotheses, for the hand read (done before any model answer)."""
    hn = json.loads((OUT / "hardneg.json").read_text(encoding="utf-8"))
    H = N.hypotheses()
    for a in dict.fromkeys(p["a"] for p in hn):
        print("=== PASSAGE", a[:8], "\n", N.arrival_text(a), "\n")
        for i, p in enumerate(hn):
            if p["a"] == a:
                print("HN%d [%s] overlap %.2f: %s\n" % (hn.index(p), p["h"], p["overlap"], H[p["h"]]["q"]))


def all_pairs():
    sample = json.loads((N.OUT / "sample.json").read_text(encoding="utf-8"))["pairs"]
    hn = json.loads((OUT / "hardneg.json").read_text(encoding="utf-8"))
    return [dict(p, pid="S%d" % i) for i, p in enumerate(sample)] + [dict(p, pid="HN%d" % i) for i, p in enumerate(hn)]


def env(by="script", **kw):
    e = {"by": by, "who": "J-5952" if by == "script" else "qwen3.5-9b@hot", "via": "J-5952/1", "visibility": "lab",
         "at": round(time.time(), 3), "src": "J-5952:lab"}
    e.update(kw)
    return e


def run(form, tag, seed=5909):
    """Read every pair in `form` ("F" free prose, "R" record-built); write blocks, link, call record and reading to a lab volume."""
    reg = registry()
    vol = OUT / ("vol_%s_%s.dux1n" % (form, tag))
    H = N.hypotheses()
    pairs = all_pairs()
    with urllib.request.urlopen(SERVER + "/props", timeout=30) as r:
        model = Path(json.loads(r.read())["model_path"]).name
    rawf = OUT / ("raw_%s_%s.jsonl" % (form, tag))
    done = {r["pid"] for r in N.jl(rawf)} if rawf.exists() else set()
    w = Writer(str(vol), create=True, registry=reg, proving=False, auto_seal=False)
    try:
        for p in pairs:
            if p["pid"] in done:
                continue
            passage, hyp = N.arrival_text(p["a"]), H[p["h"]]["q"]
            aid, hid = "arr:" + p["a"], "hyp:" + p["h"]
            rec_a = M.text_block(passage, **env())
            rec_a.update(id=aid, t="PASSAGE/1")
            rec_b = M.text_block(hyp, **env())
            rec_b.update(id=hid, t="HOLDING/1")
            for rec in (rec_a, rec_b):
                try:
                    w.append(rec)
                except Exception:
                    pass
            if form == "F":
                system, user = F_SYSTEM, F_USER.format(passage=passage, hyp=hyp)
            else:
                system, user = render_prompt(reg, rec_a, rec_b)
            ntok = len(post("/tokenize", {"content": system + "\n" + user})["tokens"])
            row = dict(pid=p["pid"], a=p["a"], h=p["h"], band=p["band"], control=p["control"], form=form, tag=tag,
                       prompt_tokens=ntok, system_chars=len(system))
            if ntok + MAX_TOKENS + 64 > NUM_CTX:
                row["skipped"] = "over window"
            else:
                t0 = time.time()
                res = post("/v1/chat/completions", {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                                                    "temperature": 0.2, "seed": seed, "max_tokens": MAX_TOKENS,
                                                    "chat_template_kwargs": {"enable_thinking": False}})
                ch = res["choices"][0]
                raw = ch["message"].get("content")
                row.update(seconds=round(time.time() - t0, 3), raw=raw, finish=ch.get("finish_reason"), usage=res.get("usage"))
                if form == "F":
                    parsed, err = N.parse(raw)
                    if parsed:
                        parsed = {"verdict": F_TO_VERDICT[parsed["relation"]], "why": parsed["why"], "native": parsed["relation"], "sure": parsed["sure"]}
                else:
                    parsed, err = parse_r(raw, reg)
                row.update(parsed or {"parse_error": err})
                verdict = parsed["verdict"] if parsed else "unreadable"
                why = parsed["why"] if parsed else (raw or "")
                lid = "bl:%s:%s" % (p["a"][:12], p["h"])
                call = "call:%s:%s:%s" % (form, tag, p["pid"])
                w.append({"k": "block", "id": call, "t": "CALL/1", "rev": 1, **env(), "body": {
                    "prompt_key": "pair_read_%s/1" % form, "handles": {"A": aid, "B": hid}, "revisions": {aid: 1, hid: 1},
                    "model": model, "lane": "hot", "prompt_tokens": ntok}})
                if "bears_on" not in row:
                    w.append(M.link(lid, LINK_T, [{"id": aid, "role": "from"}, {"id": hid, "role": "to"}], **env(status="candidate")))
                w.append(M.reading("rd:%s:%s:%s" % (form, tag, p["pid"]), lid, RATER, "pair_read_%s/1" % form, verdict=verdict,
                                   body={"why": why, "call": call}, **env("agent")))
            with open(rawf, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(p["pid"], row.get("seconds"), row.get("verdict") or row.get("parse_error") or row.get("skipped"), flush=True)
    finally:
        w.close(seal=True)


def second(form, tag):
    """Second pass: ask the volume before calling. Count how many of the pairs the lookup says are already read."""
    vol = OUT / ("vol_%s_%s.dux1n" % (form, tag))
    rows = [r for r in N.jl(OUT / ("raw_%s_%s.jsonl" % (form, tag))) if "verdict" in r or "parse_error" in r]
    t0 = time.time()
    with open_volume(str(vol), "lab", registry=registry()) as v:
        hit = sum(1 for r in rows if v.pair_read("arr:" + r["a"], "hyp:" + r["h"], RATER))
        miss = len(rows) - hit
        other = sum(1 for r in rows[:20] if v.pair_read("arr:" + r["a"], "hyp:" + r["h"], "model:other@x"))
    res = {"form": form, "tag": tag, "pairs": len(rows), "skipped_by_lookup": hit, "would_call": miss,
           "other_rater_false_hits": other, "lookup_seconds": round(time.time() - t0, 4)}
    print(json.dumps(res))
    (OUT / ("second_%s_%s.json" % (form, tag))).write_text(json.dumps(res), encoding="utf-8")


def hand():
    return json.loads((OUT / "hand_labels.json").read_text(encoding="utf-8"))


def measure():
    labels = hand()
    out = {}
    runs = {}
    for f in sorted(OUT.glob("raw_*.jsonl")):
        key = f.stem[4:]
        rows = N.jl(f)
        called = [r for r in rows if "seconds" in r]
        ok = [r for r in called if r.get("verdict")]
        c = {r["pid"]: COARSE[r.get("native") or r["verdict"]] for r in ok}
        runs[key] = c
        m = {"called": len(called), "parsed": len(ok), "parse_share": round(len(ok) / len(called), 3) if called else None,
             "unreadable": len(called) - len(ok), "finish_length": sum(1 for r in called if r.get("finish") == "length"),
             "sec_mean": round(statistics.mean(r["seconds"] for r in called), 2),
             "prompt_tokens_mean": round(statistics.mean(r["prompt_tokens"] for r in rows)),
             "prompt_tokens_max": max(r["prompt_tokens"] for r in rows),
             "system_chars": rows[0]["system_chars"]}
        lab = [(r["pid"], labels[r["pid"]]) for r in called if r["pid"] in labels]
        ex = sum(1 for pid, h in lab if c.get(pid) == COARSE[h])
        bn = sum(1 for pid, h in lab if (c.get(pid) in ("S", "A", "P")) == (COARSE[h] in ("S", "A", "P")))
        m.update(hand_n=len(lab), exact_agree=ex, bears_agree=bn)
        hn = [r for r in ok if r["pid"].startswith("HN")]
        m["hardneg_n"] = len(hn)
        m["hardneg_does_not_bear"] = sum(1 for r in hn if c[r["pid"]] == "N")
        hnl = [r for r in hn if labels.get(r["pid"]) and COARSE[labels[r["pid"]]] == "N"]
        m["hardneg_handN_n"] = len(hnl)
        m["hardneg_handN_called_N"] = sum(1 for r in hnl if c[r["pid"]] == "N")
        ctl = [r for r in ok if r["control"]]
        m["control_N"] = "%d/%d" % (sum(1 for r in ctl if c[r["pid"]] == "N"), len(ctl))
        lk = [r for r in ok if r["pid"].startswith("S") and not r["control"]]
        m["linked_dist"] = dict(collections.Counter(c[r["pid"]] for r in lk))
        out[key] = m
    keys = sorted(runs)
    out["pairwise_label_agreement"] = {}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            common = [p for p in runs[a] if p in runs[b]]
            out["pairwise_label_agreement"]["%s|%s" % (a, b)] = "%d/%d" % (sum(1 for p in common if runs[a][p] == runs[b][p]), len(common))
    (OUT / "measures.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def p0b():
    """Does the llama-server build honour a JSON schema or a GBNF grammar on a lane, and what does it cost in tokens/s."""
    reg = registry()
    H = N.hypotheses()
    p = all_pairs()[2]
    passage, hyp = N.arrival_text(p["a"]), H[p["h"]]["q"]
    a = M.text_block(passage, **env()); b = M.text_block(hyp, **env())
    system, user = render_prompt(reg, a, b)
    words = vocabulary(reg)
    schema = {"type": "object", "properties": {"verdict": {"type": "string", "enum": words}, "why": {"type": "string"}},
              "required": ["verdict", "why"], "additionalProperties": False}
    gbnf = 'root ::= "verdict: " (%s) "\\nwhy: " [^\\n]+' % " | ".join('"%s"' % w for w in words)
    one = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["unclear"]}, "why": {"type": "string"}},
           "required": ["verdict", "why"], "additionalProperties": False}
    arms = {"none": {},
            "json_schema": {"response_format": {"type": "json_object", "schema": schema}},
            "json_schema_oai": {"response_format": {"type": "json_schema", "json_schema": {"name": "bearing", "strict": True, "schema": schema}}},
            "grammar_gbnf": {"grammar": gbnf},
            "forced_single_enum": {"response_format": {"type": "json_object", "schema": one}}}
    res = {}
    for lane, port in (("hot", 11433), ("26B", 11442)):
        server = "http://127.0.0.1:%d" % port
        try:
            with urllib.request.urlopen(server + "/props", timeout=30) as r:
                props = json.loads(r.read())
        except Exception as exc:
            res[lane] = {"error": str(exc)}
            continue
        res[lane] = {"model": Path(props.get("model_path", "")).name, "build": props.get("build_info"), "arms": {}}
        for name, extra in arms.items():
            reps = []
            for k in range(3):
                body = {"messages": [{"role": "system", "content": system if name != "none" or True else ""},
                                     {"role": "user", "content": user}],
                        "temperature": 0.2, "seed": 5952 + k, "max_tokens": MAX_TOKENS, "cache_prompt": False}
                if lane == "hot":
                    body["chat_template_kwargs"] = {"enable_thinking": False}
                body.update(extra)
                t0 = time.time()
                try:
                    r = post("/v1/chat/completions", body, server)
                except Exception as exc:
                    reps.append({"error": str(exc)[:200]})
                    continue
                dt = time.time() - t0
                txt = r["choices"][0]["message"].get("content") or ""
                tm = r.get("timings") or {}
                row = {"seconds": round(dt, 2), "completion_tokens": r["usage"]["completion_tokens"],
                       "tok_per_s_wall": round(r["usage"]["completion_tokens"] / dt, 2),
                       "tok_per_s_server": round(tm.get("predicted_per_second", 0), 2), "prompt_ms": round(tm.get("prompt_ms", 0)),
                       "head": txt[:160]}
                if name.startswith("json") or name.startswith("forced"):
                    try:
                        o = json.loads(txt)
                        row["parses"] = True
                        row["in_enum"] = o.get("verdict") in (words if name != "forced_single_enum" else ["unclear"])
                    except Exception:
                        row["parses"], row["in_enum"] = False, False
                elif name == "grammar_gbnf":
                    row["parses"] = bool(re.fullmatch(r"verdict: (%s)\nwhy: [^\n]+" % "|".join(words), txt))
                else:
                    pr, err = parse_r(txt, reg)
                    row["parses"] = pr is not None
                reps.append(row)
            res[lane]["arms"][name] = reps
            print(lane, name, [(x.get("tok_per_s_server"), x.get("parses"), x.get("in_enum")) if "error" not in x else x["error"] for x in reps], flush=True)
    (OUT / "p0b.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, args = sys.argv[1], sys.argv[2:]
    {"hardneg": hardneg, "dump": dump, "run": lambda: run(args[0], args[1], int(args[2]) if len(args) > 2 else 5909),
     "second": lambda: second(args[0], args[1]), "measure": measure, "p0b": p0b}[cmd]()
