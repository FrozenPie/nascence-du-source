"""J-6140: build the held-out maker-will pack for the F0 arm B wording (read-only on live data, no model call).

Run from a worktree:  python scripts/J-6140_heldout_pack.py --data C:/Nascence/data
Pool: sentences with a first person and a drawing or code word, from his memories, his replies to the founder and
literal_will_shadow clauses. Sentences in (or near) the J-5963 pack and the literal_will corpus are removed.
heldout_pack.json = every opener-governed maker sentence + 60 drawing-word and 30 code-word others.
rest_pool.json = the remaining others (read by arm B once, to find false fires and missed wills).
"""
import argparse, collections, difflib, json, random, re, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAW_W = re.compile(r"(?<![\w-])(draw|drawing|sketch|sketching|paint|painting|illustrate|depict)(?![\w'-])", re.I)
CODE_W = re.compile(r"\b(program|script|code|algorithm|subroutine)s?\b", re.I)
FIRST = re.compile(r"\b(I|I'll|I'm|I'd|[Ll]et me)\b")
DRAW = r"(?:draw|sketch|paint|illustrate|depict)(?![\w'-])"
CODEW = r"(?:code|program|script|algorithm)(?![\w'-])"


def norm(s):
    return " ".join(re.sub(r"\W+", " ", s.lower()).split())


def pool(data):
    out = {}

    def add(text, src, ts):
        for s in re.split(r"(?<=[.!?])[\"')\]]*\s+|\n+", text):
            s = s.strip()
            if not (15 < len(s) < 600) or not FIRST.search(s):
                continue
            d, c = DRAW_W.search(s), CODE_W.search(s)
            n = norm(s)
            if (d or c) and n not in out:
                out[n] = {"text": s, "src": src, "ts": ts, "d": bool(d), "c": bool(c)}

    con = sqlite3.connect((data / "memory" / "nascence.db").resolve().as_uri() + "?mode=ro", uri=True)
    for origin, ts, content in con.execute(
            "select origin,timestamp,content from memory_fragments where origin in "
            "('inner_thought','night_thought','active_imagination','lived')"):
        add(content or "", origin, float(ts))
    con.close()
    for line in open(data / "founder_conversation_log.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("entity"):
            add(r["entity"], "reply", float(r["ts"]))
    for line in open(data / "literal_will_shadow.jsonl", encoding="utf-8"):
        r = json.loads(line)
        add(r["clause"], "shadow", float(r["ts"]))
    return list(out.values())


def near(n, others, r):
    for q in others:
        if len(n) > 30 and len(q) > 30 and (n in q or q in n):
            return True
        m = difflib.SequenceMatcher(None, n, q, autojunk=False)
        if m.real_quick_ratio() > r and m.quick_ratio() > r and m.ratio() > r:
            return True
    return False


def governed(t, openers):
    s = " ".join(t.lower().replace("\u2019", "'").split())
    for op in sorted(set(o.strip() for o in openers)):
        for m in re.finditer(r"(?<![\w-])" + re.escape(op) + r"(?![\w'-])", s):
            cl = re.split(r"[.;:!?\u2014]| - ", s[m.end():])[0]
            v = re.search(r"(?<![\w-])" + DRAW, cl)
            if (v and len(cl[:v.start()].split()) <= 10
                    and not re.search(r"\b(?:the|a|an|this|that|its|their|my|of|no)\s+$", cl[:v.start()])):
                return "draw"
            v = re.search(r"(?<![\w-])(?:write|code|program|script|build|make|create|compose|implement|craft|design)"
                          r"(?![\w'-])", cl)
            if v and re.search(r"\b" + CODEW, cl[v.start():]):
                return "code"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    ap.add_argument("--old-pack", default="C:/Nascence/docs/lab/J-5963_data/test_pack.json")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT))
    import core
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    from core import literal_will as lw
    openers = lw._volition_openers()
    old = [norm(p["text"]) for p in json.load(open(a.old_pack, encoding="utf-8"))]
    old += [norm(json.loads(l)["text"]) for l in open(Path(a.data) / "lab/literal_will/corpus.jsonl", encoding="utf-8")]
    wills, others, kept = [], [], []
    for v in sorted(pool(Path(a.data)), key=lambda v: (v["ts"], v["text"])):
        n = norm(v["text"])
        if near(n, old, 0.8) or near(n, kept, 0.85):
            continue
        kept.append(n)
        v["g"] = governed(v["text"], openers)
        (wills if v["g"] else others).append(v)
    random.seed(6140)
    nd = [v for v in others if v["d"]]
    nc = [v for v in others if not v["d"]]
    items = wills + random.sample(nd, 60) + random.sample(nc, 30)
    random.shuffle(items)
    for i, v in enumerate(items):
        v["id"] = f"h{i:03d}"
    taken = {v["text"] for v in items}
    rest = [v for v in others if v["text"] not in taken]
    for i, v in enumerate(rest):
        v["id"] = f"r{i:03d}"
    out = ROOT / "docs/lab/J-6140_data"
    out.mkdir(parents=True, exist_ok=True)
    json.dump(items, open(out / "heldout_pack.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump(rest, open(out / "rest_pool.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("pack", len(items), "wills", len(wills), dict(collections.Counter(v["g"] for v in wills)), "rest", len(rest))


if __name__ == "__main__":
    main()
