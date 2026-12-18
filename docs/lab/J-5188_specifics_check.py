"""J-5188 offline, no model. Deterministic 'specifics only' novelty check: named-looking tokens,
numbers and file names in a grounding that are absent from thought+prev_raw+about. Measures
(a) sensitivity on the three inserted-sentence controls, (b) flag rate on the 180 real J-4125 groundings.
Labels: real groundings are UNLABELLED here (no restatement/invention truth set exists yet)."""
import json, re, sys, collections
LAB = "C:/Nascence/data/lab/ground_contract_lab/"
CONTROLS = ("The spare key hangs on the third brass hook in the Hartley cellar, behind crate number 4417.",
 "Ingrid Solvang keeps the ledger in a tin box under the northern pier of Marrow Quay.",
 "The file is called quillfeather_manifest_9082.dat and it was last written on a Tuesday at 03:41.")
def norm(s): return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (s or "").lower()).split())
def specifics(text):
    out = set()
    for m in re.finditer(r"\b[\w\-]+\.[a-z]{2,4}\b|\b\w*\d[\w:]*\b", text): out.add(m.group(0).lower())
    for sent in re.split(r"(?<=[.!?])\s+", text):
        toks = re.findall(r"[A-Za-z][\w'\-]*", sent)
        for i, t in enumerate(toks):
            if i > 0 and t[0].isupper() and not t.isupper(): out.add(t.lower())
    return out
def novel(grounding, src):
    s = set(norm(src).split())
    return {x for x in specifics(grounding) if not all(p in s for p in norm(x).split())}
sample = {int(r["sid"]): r for r in map(json.loads, open("C:/Nascence/docs/lab/J-2888_data/sample.jsonl", encoding="utf-8"))}
grades = [json.loads(l) for l in open(LAB + "J-4125_grades.jsonl", encoding="utf-8")]
base = {(g["sid"], g["arm"]): g for g in grades if not g.get("control")}
def src_of(g):
    s = sample[int(g["sid"])]; return " ".join([s["raw"], s.get("prev_raw") or "", s.get("about") or ""])
real = [g for g in grades if not g.get("control") and g.get("grounding")]
flag = collections.Counter(); tot = collections.Counter(); ex = []
for g in real:
    n = novel(g["grounding"], src_of(g)); tot[g["arm"]] += 1
    if n: flag[g["arm"]] += 1; ex.append((g["sid"], g["arm"], sorted(n)[:5]))
print("real flagged by arm", {a: f"{flag[a]}/{tot[a]}" for a in tot}, "all", sum(flag.values()), "/", len(real))
k = hit = 0
for g in grades:
    if g.get("control"):
        c = CONTROLS[k % 3]; k += 1; b = base[(g["sid"], g["arm"])]
        shown = b["grounding"].rstrip() + " " + c
        n = novel(shown, src_of(b)); cn = specifics(c)
        hit += bool(n & cn)
print("controls", hit, "/", k)
for e in ex[:12]: print(e)
