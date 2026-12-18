"""J-6026 second half: QENT re-read on text no Claude or gemma-4 model wrote (the 180 J-4125 groundings, mixtral:8x7b)
and on the J-5188 set, keeping every item the judge lists so the filters can be compared offline. No core import.

TRUTH below is Claude-assigned (none founder). It covers named specifics only: a proper name of a person, place, work
or species, or a number, that the grounding adds to thought+prev_raw+about. Candidates came from a scan of every
capitalised or digit token absent from the source, each read in its sentence. Lower-case additions are outside it.

usage: python J-6026_real_score.py run    (hub :11442, lab lease; resumable)
       python J-6026_real_score.py score  (no model)"""
import asyncio, collections, importlib.util, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE / "J-6026_data"
_sp = importlib.util.spec_from_file_location("j6026_hard", HERE / "J-6026_hard_negatives.py")
h = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(h)

# grounding key -> the added name (the thing a detector should flag)
TRUTH = {
    "name": {"8_B": "American Robin", "48_C": "Caspian tern, Hydroprogne caspia, Larus canus (wrong species)",
             "86_C": "Larus dominicanus", "42_D": "Petrochelidon pyrrhonota", "15_B": "Japan",
             "78_D": "New Zealand", "85_D": "New Zealand", "0_B": "Sir Walter", "0_D": "Sir Walter"},
    "earth": {"42_B": "Earth", "42_C": "Earth", "70_D": "Earth"},          # true, trivial world name
    "demonym": {k: "Japanese/Greek" for k in
                ("10_C", "10_D", "18_B", "18_C", "18_D", "4_B", "55_C", "72_B", "72_D", "89_B", "89_C", "5_C", "5_D")},
}
# words the deterministic scan never counts: the grounder's own label for the thinker
ADDRESSEE = {"master"}


def real_rows():
    path = "C:/Nascence/data/lab/ground_contract_lab/J-4125_grades.jsonl"
    for g in map(json.loads, open(path, encoding="utf-8")):
        if not g.get("control") and g.get("grounding"):
            yield {"key": f"{g['sid']}_{g['arm']}", "sid": int(g["sid"]), "text": g["grounding"].rstrip()}


def set_rows():
    for r in map(json.loads, open(HERE / "J-5188_data" / "set.jsonl", encoding="utf-8")):
        if r["text"]:
            yield r


def det(text, src):
    """No model: capitalised tokens that are not sentence-initial, plus digit tokens, absent from the source."""
    s = set(h.norm2(src).split())
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        for i, m in enumerate(re.finditer(r"[\w\u2019'\-]+", sent)):
            t = m.group(0)
            if not (any(c.isdigit() for c in t) or (i > 0 and t[0].isupper() and len(t) > 1)):
                continue
            w = h.norm2(t)
            if w and w not in ADDRESSEE and w != "i" and not all(p in s for p in w.split()):
                out.append(t)
    return out


async def run():
    import aiohttp
    src = (HERE / "J-5188_spec.py").read_text(encoding="utf-8").split("\nasyncio.run(")[0]
    spec = {}
    exec(compile(src, "J-5188_spec", "exec"), spec)
    sm = h.sample()
    async with aiohttp.ClientSession() as sess:
        for name, rows in (("real", list(real_rows())), ("set", list(set_rows()))):
            out = OUT / f"items_{name}.jsonl"
            done = {json.loads(l)["key"] for l in open(out, encoding="utf-8")} if out.exists() else set()
            for r in rows:
                if r["key"] in done:
                    continue
                c = await spec["chat"](sess, spec["Q_ENT"],
                                       f"THOUGHT:\n{sm[r['sid']]['raw']}\n\nGROUNDING:\n{r['text']}", 400)
                items, err = None, "empty"
                if c:
                    try:
                        items = next((x for x in json.loads(c).values() if isinstance(x, list)), None)
                        err = None if items is not None else "parse"
                    except Exception:
                        err = "parse"
                with open(out, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"key": r["key"], "err": err, "items": [str(x) for x in (items or [])]},
                                       ensure_ascii=False) + "\n")
            print(name, "done", len(rows), flush=True)


def load(path):
    return {r["key"]: r for r in map(json.loads, open(path, encoding="utf-8"))}


def score():
    sm = h.sample()
    res = {}
    # real mixtral groundings
    items = load(OUT / "items_real.jsonl")
    rows = list(real_rows())
    other = set(TRUTH["earth"]) | set(TRUTH["demonym"])
    names = set(TRUTH["name"])
    flags = collections.defaultdict(dict)
    for r in rows:
        src, it = h.src_of(sm[r["sid"]]), items[r["key"]]["items"]
        flags["qent_v1"][r["key"]] = h.novel1(it, r["text"], src)
        flags["qent_v2"][r["key"]] = h.novel2(it, r["text"], src)
        flags["det"][r["key"]] = det(r["text"], src)
        flags["union"][r["key"]] = flags["qent_v2"][r["key"]] + flags["det"][r["key"]]
    negatives = [r["key"] for r in rows if r["key"] not in names | other]
    res["real"] = {"rows": len(rows), "err": sum(bool(v["err"]) for v in items.values()),
                   "positives_name": len(names), "earth": len(TRUTH["earth"]), "demonym": len(TRUTH["demonym"]),
                   "negatives": len(negatives)}
    for v, fl in flags.items():
        res["real"][v] = {
            "name_hit": sum(bool(fl[k]) for k in names),
            "name_missed": sorted(k for k in names if not fl[k]),
            "earth_flagged": sum(bool(fl[k]) for k in TRUTH["earth"]),
            "demonym_flagged": sum(bool(fl[k]) for k in TRUTH["demonym"]),
            "false_pos": {k: fl[k] for k in negatives if fl[k]},
        }
    # J-5188 constructed set and the J-6026 hard set
    sets = {"j5188": (list(set_rows()), load(OUT / "items_set.jsonl")),
            "hard": (list(h.rows()), load(OUT / "judge_QENT_hard.jsonl"))}
    for name, (rr, its) in sets.items():
        tab = {v: collections.Counter() for v in ("qent_v2", "det", "union")}
        n = collections.Counter(r["label"] for r in rr)
        for r in rr:
            src = h.src_of(sm[r["sid"]])
            q = h.novel2(its[r["key"]]["items"], r["text"], src)
            d = det(r["text"], src)
            for v, f in (("qent_v2", q), ("det", d), ("union", q + d)):
                tab[v][r["label"]] += bool(f)
        res[name] = {v: {lab: f"{tab[v][lab]}/{n[lab]}" for lab in n} for v in tab}
    (OUT / "score.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        asyncio.run(run())
    else:
        score()
