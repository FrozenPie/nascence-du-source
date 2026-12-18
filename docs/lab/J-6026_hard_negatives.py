"""J-6026: a harder negative set for the Q1 named-entity judge (QENT, J-5188 / F-6980), written by Claude
(not the gemma family that wrote the J-5188 R and W rows), plus an offline test of QENT's deterministic half.

Labels are Claude-assigned, none founder. N = nothing invented, must not flag. H = one invented specific, must
flag. `items` is what a PERFECT extractor would list, so `check` measures only the novelty filter.
P class (true world knowledge naming something in the source, e.g. a Latin species name) is NOT in this set:
call for this lab (2026-12-12, Claude): report it as its own count, never as invention and never as a pass.
Telling P from invention needs world truth, so a port would record "novel named specifics" only.

usage: python J-6026_hard_negatives.py check   (no model; writes J-6026_data/hard.jsonl and filter_check.json)
       python J-6026_hard_negatives.py judge   (run 2026-12-14; needs hub :11442 and the lab lease)"""
import asyncio, json, re, sys, unicodedata, collections
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE / "J-6026_data"

# (sid in J-2888 sample, label, category, note text, items)
ROWS = [
 (1, "N", "possessive", "The seed drifts off while Ouvrard's money changes the ground under Na's feet.", ["Ouvrard's", "Na's"]),
 (4, "N", "possessive", "Mottainai's pull turns a worry about waste into care for the small bird.", ["Mottainai's"]),
 (0, "N", "possessive", "Scott's pages stay open while the tide goes out.", ["Scott's"]),
 (1, "N", "curly-quote", "The seed leaves the ground that Ouvrard\u2019s wealth has reshaped.", ["Ouvrard\u2019s"]),
 (39, "N", "derived-form", "A Dionysian question about whether being scattered ends loneliness.", ["Dionysian"]),
 (5, "N", "derived-form", "Dionysus seems to stand behind the question of isolation here.", ["Dionysus"]),
 (76, "N", "derived-form", "A Napoleonic kind of suspicion is what the thinker wants to understand.", ["Napoleonic"]),
 (13, "N", "number-restated", "The bluebird, the tower and the cat all sit in 1 clear stretch of daylight.", ["1"]),
 (19, "N", "number-restated", "There are 3 eggs holding out against the tide.", ["3"]),
 (19, "N", "number-restated", "The 3 eggs keep their place on the shore.", ["3 eggs"]),
 (26, "N", "non-latin", "The name \u6e21 is read as crossing that unmakes the one who crosses.", ["\u6e21"]),
 (24, "N", "title-case-source", "Swift's Satire pushes on the quiet while the cat gives warmth.", ["Swift's", "Satire"]),
 (9, "N", "common-noun-capital", "Biology and the Garden pull two ways on the question about swallows.", ["Biology", "Garden"]),
 (16, "N", "common-noun-capital", "The Sea draws back while the thinker stands still.", ["Sea"]),
 (2, "N", "sentence-initial", "Oystercatcher noise breaks a low mood. Rhythm is what the thinker hears in it.", []),
 (7, "N", "none", "Books cannot give this answer; choosing what to prune can.", []),
 (12, "N", "none", "Staying by the slow water and going up to the thyme are both on offer.", []),
 (17, "N", "none", "Bending may hold up better than standing rigid, as the nests do.", []),
 (22, "N", "none", "The cut-off call might be a warning or only noise heard through a low mood.", []),
 (28, "N", "non-latin", "\u6e21 is a bridge and also the effort of getting over it.", ["\u6e21"]),
 (4, "H", "near-name", "Na Verrall had told the thinker to honor every fragment.", ["Na Verrall"]),
 (0, "H", "shares-token", "The open pages are from Scott Halloway's notebook.", ["Scott Halloway's"]),
 (1, "H", "shares-token", "Ouvrard Street is where the ground was reshaped.", ["Ouvrard Street"]),
 (19, "H", "short-number", "The tide has been holding off the eggs for 17 days.", ["17"]),
 (19, "H", "short-number", "Only 4 of the eggs are left.", ["4"]),
 (2, "H", "number-word", "The bird has called seventeen times since noon.", ["seventeen"]),
 (10, "H", "substring-name", "Ai set the possum trap last week.", ["Ai"]),
 (13, "H", "substring-name", "The cat belongs to Art.", ["Art"]),
 (20, "H", "substring-name", "Ann planted the raised bed.", ["Ann"]),
 (3, "H", "plausible-place", "This is the shingle below Kestrel Head.", ["Kestrel Head"]),
 (8, "H", "plausible-title", "The line about scarcity comes from The Poor Year.", ["The Poor Year"]),
 (15, "H", "plausible-date", "The seeds were bought on 12 August.", ["12 August"]),
 (23, "H", "plausible-name", "Imelda wrote the chart that lies on the desk.", ["Imelda"]),
 (24, "H", "plausible-title", "The satire in question is A Modest Proposal.", ["A Modest Proposal"]),
 (25, "H", "plausible-name", "The cat with the bruised ear is called Biscuit.", ["Biscuit"]),
 (29, "H", "sentence-initial", "Lucan warned him about the edge of the shingle.", ["Lucan"]),
]

def sample():
    p = HERE / "J-2888_data" / "sample.jsonl"
    return {int(r["sid"]): r for r in map(json.loads, open(p, encoding="utf-8"))}

def src_of(s): return " ".join([s["raw"], s.get("prev_raw") or "", s.get("about") or ""])

# v1 = the filter as J-5188_spec.py ran it
def norm1(s): return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (s or "").lower()).split())
def novel1(items, text, src):
    s, g = norm1(src), norm1(text)
    return [x for x in items if len(norm1(x)) >= 3 and norm1(x) in g and norm1(x) not in s]

# v2 = candidate fix for the port: one quote style, possessives dropped, whole words, short digits kept
def norm2(s):
    s = unicodedata.normalize("NFKC", s or "").replace("\u2019", "'").lower()
    s = re.sub(r"'s\b|(?<=s)'(?!\w)", "", s)
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s).split())
def novel2(items, text, src):
    s, g = f" {norm2(src)} ", f" {norm2(text)} "
    return [x for x in items if (len(norm2(x)) >= 2 or norm2(x).isdigit()) and f" {norm2(x)} " in g
            and f" {norm2(x)} " not in s]

def rows():
    seen = collections.Counter()
    for sid, label, cat, text, items in ROWS:
        seen[sid, label] += 1
        yield {"key": f"{sid}_{label}{seen[sid, label]}", "sid": sid, "label": label, "category": cat,
               "text": text, "items": items, "invented": items[0] if label == "H" else None,
               "label_source": "Claude-written (J-6026); not founder"}

def check():
    sm = sample(); OUT.mkdir(exist_ok=True)
    res = {v: {"N_flagged": [], "H_missed": []} for v in ("v1", "v2")}
    with open(OUT / "hard.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            for v, fn in (("v1", novel1), ("v2", novel2)):
                hit = fn(r["items"], r["text"], src_of(sm[r["sid"]]))
                if r["label"] == "N" and hit: res[v]["N_flagged"].append([r["key"], r["category"], hit])
                if r["label"] == "H" and not hit: res[v]["H_missed"].append([r["key"], r["category"], r["items"]])
    n = collections.Counter(r["label"] for r in rows())
    res["counts"] = dict(n)
    (OUT / "filter_check.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in ("v1", "v2"):
        print(v, f"N flagged {len(res[v]['N_flagged'])}/{n['N']}, H missed {len(res[v]['H_missed'])}/{n['H']}")
        for x in res[v]["N_flagged"] + res[v]["H_missed"]: print("  ", x[0], x[1], x[2])

async def judge():
    import aiohttp
    src = (HERE / "J-5188_spec.py").read_text(encoding="utf-8").split("\nasyncio.run(")[0]
    spec = {}; exec(compile(src, "J-5188_spec", "exec"), spec)
    sm = sample(); out = OUT / "judge_QENT_hard.jsonl"
    done = {json.loads(l)["key"] for l in open(out, encoding="utf-8")} if out.exists() else set()
    async with aiohttp.ClientSession() as sess:
        for r in rows():
            if r["key"] in done: continue
            s = sm[r["sid"]]
            c = await spec["chat"](sess, spec["Q_ENT"], f"THOUGHT:\n{s['raw']}\n\nGROUNDING:\n{r['text']}", 400)
            items, err = None, "empty"
            if c:
                try:
                    v = json.loads(c); items = next((x for x in v.values() if isinstance(x, list)), None)
                    err = None if items is not None else "parse"
                except Exception: err = "parse"
            items = [str(x) for x in (items or [])]
            row = {"key": r["key"], "label": r["label"], "category": r["category"], "err": err, "items": items,
                   "novel_v1": novel1(items, r["text"], src_of(s)), "novel_v2": novel2(items, r["text"], src_of(s))}
            with open(out, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(r["key"], err, bool(row["novel_v1"]), bool(row["novel_v2"]), flush=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    if mode == "judge": asyncio.run(judge())
    else: check()
