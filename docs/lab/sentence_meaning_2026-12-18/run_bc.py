"""Readers B (embedder + exemplars) and C (spaCy parse + embedder). Thresholds tuned on the dev half only.
Run with the nascence_parse venv, HF_HUB_OFFLINE=1."""
import json, re, time
import numpy as np
import spacy
from sentence_transformers import SentenceTransformer
from common import load, dump

rows = load()
dev = [r for r in rows if r["split"] == "dev"]
emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
nlp = spacy.load("en_core_web_sm")
enc = lambda xs: emb.encode(xs, normalize_embeddings=True, show_progress_bar=False)

# hand-written act phrases (two or three per act, in the spirit of the first probe), shared by B and C
PROTO = {
 "look": ["watch the bird", "look at the sea", "observe the cat closely"],
 "move": ["walk down to the shore", "go back to the study", "leave the room and go outside"],
 "book": ["open the book", "take a book down from the shelf"], "door": ["push the door open", "close the window"],
 "fire": ["light the fire", "put a log on the fire"], "lamp": ["light the lamp", "fill the lamp with oil"],
 "tea": ["put the kettle on"], "note": ["write it down in my journal", "leave a note"],
 "lookup": ["look up the word", "search the library for an answer"], "trap": ["check the trap bait", "set the trap"],
 "tool": ["pick up the tin", "fetch the tool"], "harvest": ["cut the herbs"], "water": ["water the plants"],
 "weed": ["pull the weeds"], "sow": ["plant the seeds"], "cat": ["stroke the cat"], "sketch": ["sketch the bird"],
 "gather": ["gather driftwood and kindling"], "clean": ["sweep the floor"],
 "none": ["feel a weight", "consider the question", "wonder what it means", "hold the tension", "remember the dream",
          "weigh the idea in my mind", "listen to the wind", "sit here quietly", "I am at peace"],
}
P_TXT = [t for a, ts in PROTO.items() for t in ts]
P_ACT = [a for a, ts in PROTO.items() for _ in ts]

# ---------- B
D_VEC = enc([r["text"] for r in dev]); P_VEC = enc(P_TXT)
D_ACT = [r["gold"]["act"][0] if r["gold"]["act"] else "none" for r in dev]

def scores(v, ex_vec, ex_act, skip=None):
    sim = ex_vec @ v
    best_a, sa, sn = None, -1.0, -1.0
    for j, a in enumerate(ex_act):
        if j == skip:
            continue
        s = float(sim[j])
        if a == "none":
            sn = max(sn, s)
        elif s > sa:
            sa, best_a = s, a
    return best_a, sa, sn

def tune(cases):
    """cases: (gold act list, [(act, sim_act, sim_none)]). Maximise right acts minus false acts on dev."""
    best = None
    for t in np.arange(0.2, 0.86, 0.025):
        for m in np.arange(-0.15, 0.26, 0.025):
            ok = false = wrong = 0
            for gold, cl in cases:
                got = {a for a, sa, sn in cl if sa >= t and sa - sn >= m}
                if got:
                    if not gold:
                        false += 1
                    elif got & set(gold):
                        ok += 1
                    else:
                        wrong += 1
            key = (ok - false - 0.5 * wrong, -false)
            if best is None or key > best[0]:
                best = (key, float(t), float(m))
    return best[1], best[2]

EX_VEC = np.vstack([D_VEC, P_VEC]); EX_ACT = D_ACT + P_ACT
tB, mB = tune([(r["gold"]["act"], [scores(D_VEC[i], EX_VEC, EX_ACT, skip=i)]) for i, r in enumerate(dev)])
predsB = []
for r in rows:
    t0 = time.perf_counter()
    a, sa, sn = scores(enc([r["text"]])[0], EX_VEC, EX_ACT)
    predsB.append(dict(id=r["id"], acts=[a] if sa >= tB and sa - sn >= mB else [], sim=round(sa, 3), none=round(sn, 3),
                       secs=time.perf_counter() - t0))
dump("B", predsB)

# ---------- C
BODY = {"hand", "finger", "foot", "palm", "eye", "arm"}
CONTROL = {"want", "need", "must", "decide", "try", "mean", "plan", "intend", "go", "have", "tempt", "pause", "stop",
           "take", "begin", "start", "choose", "pull", "urge", "long", "ready", "let", "move"}
WEAKADV = {"perhaps", "maybe"}

def context_noun(ctx):
    for s in reversed(ctx):
        d = nlp(s)
        ns = [t for t in d if t.dep_ in ("dobj", "pobj") and t.pos_ in ("NOUN", "PROPN")]
        ns = ns or [t for t in d if t.pos_ == "NOUN"]
        if ns:
            return ns[-1].text
    return None

def subject(v):
    seen = v
    while True:
        subs = [c for c in seen.children if c.dep_ in ("nsubj", "nsubjpass")]
        if subs:
            s = subs[0]
            if s.lower_ in ("i", "me"):
                return "I"
            if s.lemma_ in BODY and any(c.lower_ == "my" for c in s.children):
                return "I"
            if s.lower_ == "who" or s.pos_ in ("NOUN", "PROPN", "PRON"):
                return "other"
        if seen.dep_ in ("xcomp", "conj", "advcl", "pcomp", "acl", "ccomp") and seen.head is not seen:
            seen = seen.head
            continue
        return "imper" if seen.dep_ == "ROOT" and seen.tag_ == "VB" else "none"

def chain(v):
    out, t = [v], v
    while t.head is not t and t.dep_ in ("xcomp", "conj", "acl", "acomp", "dobj", "attr", "ccomp", "advcl", "pcomp", "prep"):
        t = t.head
        out.append(t)
    return out

def read_clause(v, doc, noun):
    ch = chain(v)
    neg = any(c.dep_ == "neg" or c.lower_ in ("never", "cannot") for t in ch[:3] for c in t.children)
    aux = {c.lower_ for t in ch[:3] for c in t.children if c.dep_ in ("aux", "auxpass")}
    heads = {t.lemma_.lower() for t in ch[1:]}
    mod = "doing"
    if aux & {"will", "shall", "must", "should", "'ll"} or (v.dep_ in ("xcomp", "acl") and heads):
        mod = "means"
    if aux & {"can", "could", "may", "might", "would"} or any(c.lower_ in WEAKADV for c in doc) \
       or heads & {"wonder", "question", "ask", "consider", "hesitate"} or any(c.dep_ == "mark" and c.lower_ in ("if", "whether") for t in ch[:3] for c in t.children):
        mod = "weak"
    if (v.tag_ == "VBD" and not aux) or v.lemma_ in ("remember", "recall") or heads & {"remember", "recall"}:
        mod = "past"
    parts, unresolved = [v.lemma_], False
    parts += [c.text for c in v.children if c.dep_ in ("prt", "advmod") and c.pos_ in ("ADP", "PART")]
    for c in v.children:
        objs = []
        if c.dep_ == "dobj":
            objs = [("", c)]
        elif c.dep_ == "prep":
            objs = [(c.text, g) for g in c.children if g.dep_ == "pobj"]
        for prep, o in objs[:1]:
            w = " ".join(x.text for x in o.lefts if x.dep_ in ("compound", "amod", "poss", "det")) + " " + o.text
            if o.lower_ in ("it", "them", "that", "this", "there", "one"):
                if noun:
                    w = "the " + noun
                else:
                    unresolved = True
            parts += [prep, w.strip()]
    return dict(verb=v.lemma_, phrase=" ".join(p for p in parts if p), neg=neg, mod=mod, unresolved=unresolved)

def parse(r):
    doc = nlp(r["text"])
    noun = context_noun(r["context"])
    cl = []
    for v in doc:
        if v.pos_ not in ("VERB",) or subject(v) not in ("I", "imper"):
            continue
        if v.lemma_ in CONTROL and any(c.dep_ == "xcomp" for c in v.children):
            continue
        cl.append(read_clause(v, doc, noun))
    if cl:
        for c, vec in zip(cl, enc([c["phrase"] for c in cl])):
            c["vec"] = vec
    return doc, cl

# C's exemplars: hand phrases + the first-person clause phrases of the dev half, labelled by the sentence's gold
parsed_dev = [parse(r) for r in dev]
ex_txt, ex_act, ex_owner = list(P_TXT), list(P_ACT), [-1] * len(P_TXT)
for i, (r, (_, cl)) in enumerate(zip(dev, parsed_dev)):
    if not r["gold"]["act"] and not r["gold"]["neg"]:
        for c in cl:
            ex_txt.append(c["phrase"]); ex_act.append("none"); ex_owner.append(i)
    elif r["gold"]["act"] and len(cl) == 1:
        ex_txt.append(cl[0]["phrase"]); ex_act.append(r["gold"]["act"][0]); ex_owner.append(i)
X = enc(ex_txt)

def clause_scores(c, owner=None):
    keep = [j for j in range(len(ex_act)) if owner is None or ex_owner[j] != owner]
    return scores(c["vec"], X[keep], [ex_act[j] for j in keep])

usable = lambda c: not c["neg"] and c["mod"] in ("doing", "means")
tC, mC = tune([(r["gold"]["act"], [clause_scores(c, i) for c in cl if usable(c)])
               for i, (r, (_, cl)) in enumerate(zip(dev, parsed_dev))])
predsC = []
for r in rows:
    t0 = time.perf_counter()
    doc, cl = parse(r)
    acts, unsure, detail = [], False, []
    for c in cl:
        a, sa, sn = clause_scores(c)
        hit = sa >= tC and sa - sn >= mC
        if hit and usable(c):
            acts.append(a)
        near = sa >= tC - 0.05 and abs((sa - sn) - mC) < 0.05
        unsure |= (usable(c) and (near or (hit and c["unresolved"]))) or (hit and c["mod"] == "weak" and not c["neg"])
        detail.append(dict(phrase=c["phrase"], neg=c["neg"], mod=c["mod"], best=a, sim=round(sa, 3), none=round(sn, 3)))
    if r["text"].rstrip().endswith("?") or any(t.lemma_ in ("wonder", "question") and any(x.lower_ == "i" for x in t.children) for t in doc):
        purpose = "Q"
    elif cl and cl[0]["neg"]:
        purpose = "X"
    elif cl and cl[0]["mod"] == "past":
        purpose = "R"
    elif cl and cl[0]["mod"] == "means":
        purpose = "M"
    elif acts:
        purpose = "D"
    else:
        purpose = "P"
    predsC.append(dict(id=r["id"], acts=sorted(set(acts)), unsure=bool(unsure), purpose=purpose,
                       negated=any(c["neg"] for c in cl), clauses=detail, secs=time.perf_counter() - t0))
dump("C", predsC)
print("B thresholds", tB, mB, "| C thresholds", tC, mC, "| exemplars C", len(ex_txt))
