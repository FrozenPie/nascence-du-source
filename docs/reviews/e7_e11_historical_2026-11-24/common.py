"""Shared helpers for E7-E11 (read-only on data/). Run with plain `python` from C:/Nascence."""
import json, re, math, random, bisect, datetime, collections, sys
import numpy as np
from scipy import sparse
sys.stdout.reconfigure(encoding="utf-8")
CUT = datetime.datetime(2026, 9, 29).timestamp()      # regime change (act rate median 58% -> 24.8%)
STOP = set("""about above after again against also always among another around because been before being between both
but cannot could does doing done down during each either else even ever every from further have having here herself himself
into itself just keep know like made make many more most much must myself never only otherather over perhaps rather really
same should since some something such than that their them then there these they this those though through thus under until
upon very want were what when where whether which while whom will with within without would your yourself yours still
feel feels felt seems seem think thought thing things almost already might maybe once onto out off ones own can how why who
whose its it's let's the and for are not you was had has did she her his him our""".split())
def stem(w):
    for suf in ("ing", "ed", "es", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 4: return w[:-len(suf)]
    if w.endswith("s") and len(w) > 4: return w[:-1]
    return w
def toks(text):
    return [stem(w) for w in re.findall(r"[a-z]{4,}", (text or "").lower()) if w not in STOP]
def load_hands():
    H = [json.loads(l) for l in open("data/hands_trace.jsonl", encoding="utf-8") if l.strip()]
    H.sort(key=lambda r: r["ts"]); return H
def regime(ts): return "post" if ts >= CUT else "pre"
def boot_ci(x, n=2000, seed=1, stat=np.mean):
    x = np.asarray(x, float); rng = np.random.default_rng(seed)
    if len(x) == 0: return (float("nan"),) * 2
    d = np.sort([stat(x[rng.integers(0, len(x), len(x))]) for _ in range(n)])
    return d[int(.025 * n)], d[int(.975 * n)]
def sents(text): return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text or "") if s.strip()]
def build_vocab(thought_tok_lists, max_df=0.03, min_df=2):
    N = len(thought_tok_lists); df = collections.Counter(t for tl in thought_tok_lists for t in set(tl))
    voc = {t: i for i, (t, c) in enumerate(sorted((t, c) for t, c in df.items() if min_df <= c <= max_df * N))}
    idf = np.zeros(len(voc))
    for t, i in voc.items(): idf[i] = math.log(N / df[t])
    return voc, idf
