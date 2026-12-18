"""J-5838 theme test (D-1398). Offline lab: Du's model sorts a sample of his memories into themes, period by period,
and the same model says which later themes are the same as earlier ones. Reads data/memory/nascence.db with
mode=ro, imports nothing from core/ or nodes/ (so no live store, telemetry or log is written), posts straight to
the hot lane, writes only under docs/lab/J-5838_data/ (holds Du's text: never commit it).

    python docs/lab/J-5838_theme_test.py sample|sort|match|report|dux     (each step resumes where it stopped)
"""
import collections, datetime as D, itertools, json, os, random, re, sqlite3, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "lab", "J-5838_data")
DB = "file:" + ROOT.replace("\\", "/") + "/data/memory/nascence.db?mode=ro"
URL, MODEL, CTX, SEED = "http://127.0.0.1:11433/api/chat", "qwen3.5:9b", 24576, 5838
PERIODS = {"P1": ("2026-11-02", "2026-11-16"), "P2": ("2026-11-16", "2026-11-30"), "P3": ("2026-11-30", "2026-12-10")}
QUOTA = {"inner_thought": 36, "reading": 16, "study": 12, "action": 10, "active_imagination": 10, "lived": 8, "dream": 8}
RUNS = ("P1", "P2", "P3", "P1again")          # P1again: same items, other order: the noise floor

SORT_SYS = ("I am sorting my own memories into themes. A theme is something a memory is about or part of, in its "
            "meaning, not just a word it happens to use. One memory can sit in several themes. I use a theme I "
            "already have when it truly fits, and I start a new one when none does. There is no limit on how many. "
            "For each theme I say how sure I am, from 0 to 1, never 1. I answer only with JSON: "
            '{"existing": [{"id": "T1", "confidence": 0.6}], '
            '"new": [{"name": "short name", "description": "one sentence on what belongs here", "confidence": 0.6}]}')
MATCH_SYS = ("I am comparing themes I made from my memories at two different times. I am given one later theme and "
             "all my earlier themes. I name every earlier theme that is really the same theme as the later one, or "
             "a part of it, or contains it. Sharing a word or a mood is not enough. If none is, I say none. I say "
             'how sure I am, from 0 to 1, never 1. I answer only with JSON: {"same": [{"id": "T1", "confidence": 0.6}]}')


def path(n):
    return os.path.join(OUT, n)


def load(n, default=None):
    try:
        with open(path(n), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(n, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(path(n + ".tmp"), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(path(n + ".tmp"), path(n))


def ask(system, user):
    for temp in (0.2, 0.5, 0.8):
        body = {"model": MODEL, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "think": False, "stream": False, "format": "json", "keep_alive": "2h",
                "options": {"temperature": temp, "num_predict": 1500, "num_ctx": CTX}}
        req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
        if data.get("prompt_eval_count", 0) + 1500 > CTX:
            raise RuntimeError("prompt does not fit the window whole")
        try:
            out = json.loads(data["message"]["content"])
            if isinstance(out, dict):
                return out
        except ValueError:
            pass
    return None


def conf(v):
    try:
        return min(max(float(v), 0.0), 0.95)
    except (TypeError, ValueError):
        return 0.5


def sample():
    if load("sample.json"):
        return print("sample exists")
    c, rng, out = sqlite3.connect(DB, uri=True), random.Random(SEED), {}
    for p, (a, b) in PERIODS.items():
        ta, tb = (D.datetime.fromisoformat(x).timestamp() for x in (a, b))
        items = []
        for origin, n in QUOTA.items():
            rows = c.execute("select fragment_id, content, timestamp from memory_fragments where origin=? and "
                             "timestamp>=? and timestamp<? order by fragment_id", (origin, ta, tb)).fetchall()
            seen, uniq = set(), []
            for r in rows:
                if r[1] not in seen:
                    seen.add(r[1])
                    uniq.append(r)
            items += [{"fid": f, "origin": origin, "t": t, "text": x, "pool": len(uniq)}
                      for f, x, t in rng.sample(uniq, min(n, len(uniq)))]
        items.sort(key=lambda i: i["t"])
        out[p] = items
        print(p, len(items), "chars", sum(len(i["text"]) for i in items), "pool", sum(
            {i["origin"]: i["pool"] for i in items}.values()))
    save("sample.json", out)


def sort():
    smp = load("sample.json")
    for run in RUNS:
        items = list(smp[run[:2]])
        if run == "P1again":
            random.Random(SEED + 1).shuffle(items)
        st = load("sort_%s.json" % run, {"themes": {}, "done": {}})
        t0 = time.time()
        for it in items:
            if it["fid"] in st["done"]:
                continue
            have = "\n".join("%s: %s. %s" % (k, v["name"], v["description"]) for k, v in st["themes"].items())
            out = ask(SORT_SYS, "My themes so far:\n%s\n\nThe memory:\n%s" % (have or "(none yet)", it["text"]))
            if out is None:
                st["done"][it["fid"]] = {"failed": True, "links": {}}
            else:
                links = {}
                for e in out.get("existing") or []:
                    if isinstance(e, dict) and e.get("id") in st["themes"]:
                        links[e["id"]] = conf(e.get("confidence"))
                for e in out.get("new") or []:
                    if isinstance(e, dict) and e.get("name"):
                        name = str(e["name"]).strip()
                        tid = next((k for k, v in st["themes"].items() if v["name"].lower() == name.lower()), None)
                        if tid is None:
                            tid = "T%d" % (len(st["themes"]) + 1)
                            st["themes"][tid] = {"name": name, "description": str(e.get("description") or "")}
                        links[tid] = conf(e.get("confidence"))
                st["done"][it["fid"]] = {"links": links}
            save("sort_%s.json" % run, st)
        print(run, "items", len(st["done"]), "themes", len(st["themes"]), "secs", int(time.time() - t0), flush=True)


def members(st):
    m = collections.defaultdict(list)
    for fid, d in st["done"].items():
        for t in d["links"]:
            m[t].append(fid)
    return m


def real(run):
    """Themes holding two or more memories: a theme of one is only that memory's label."""
    st = load("sort_%s.json" % run)
    return {t: (st["themes"][t], f) for t, f in members(st).items() if len(f) >= 2}


PAIRS = (("P1", "P1again"), ("P1", "P2"), ("P2", "P3"), ("P1", "P3"))


def match():
    res = load("match.json", {})
    for a, b in PAIRS:
        early, late = real(a), real(b)
        have = "\n".join("%s: %s. %s" % (k, v[0]["name"], v[0]["description"]) for k, v in early.items())
        got = res.setdefault(a + ">" + b, {})
        for t, (th, _) in late.items():
            if t in got:
                continue
            out = ask(MATCH_SYS, "My earlier themes:\n%s\n\nThe later theme:\n%s. %s" % (
                have, th["name"], th["description"]))
            got[t] = {e["id"]: conf(e.get("confidence")) for e in (out or {}).get("same") or []
                      if isinstance(e, dict) and e.get("id") in early}
            save("match.json", res)
        print(a, ">", b, "matched", len(got), flush=True)


STOP = set("""about after again against also always another anything around because been before being below between
both cannot could does doing down during each even ever every feel feels felt first from have having here himself
herself into itself just like made make makes many more most much must myself need never nothing only other over
same should since some something still such than that their them then there these they thing things think this
those through time under until upon very want was were what when where whether which while will with within
without would your yours i'm it's don't""".split())


def words(text):
    return {w for w in re.findall(r"[a-z']{4,}", text.lower()) if w not in STOP}


def piles(items):
    """Keyword-only piles: a pile is a word, holding every memory that uses it (2 up to 30% of the period)."""
    p = collections.defaultdict(set)
    for it in items:
        for w in words(it["text"]):
            p[w].add(it["fid"])
    return {w: s for w, s in p.items() if 2 <= len(s) <= 0.3 * len(items)}


def jac(a, b):
    return len(a & b) / len(a | b)


def coherence(groups, vec):
    vals = []
    for g in groups:
        pr = [float(vec[x] @ vec[y]) for x, y in itertools.combinations([f for f in g if f in vec], 2)]
        if pr:
            vals.append(sum(pr) / len(pr))
    return sum(vals) / len(vals) if vals else None


def stats():
    import numpy as np
    smp, c, rng = load("sample.json"), sqlite3.connect(DB, uri=True), random.Random(SEED)
    res = {"runs": {}, "pairs": {}}
    for run in RUNS:
        items = smp[run[:2]]
        st, r = load("sort_%s.json" % run), real(run)
        vec = {}
        for it in items:
            b = c.execute("select embedding from memory_fragments where fragment_id=?", (it["fid"],)).fetchone()
            if b and b[0]:
                v = np.frombuffer(b[0], dtype=np.float32)
                vec[it["fid"]] = v / (np.linalg.norm(v) or 1)
        groups = [set(f) for _, f in r.values()]
        ids = [i["fid"] for i in items]
        shuf = [set(rng.sample(ids, len(g))) for _ in range(200) for g in groups]
        kw = piles(items)
        best = lambda g: max((jac(g, s) for s in kw.values()), default=0)
        big = sorted(kw.values(), key=len, reverse=True)
        kwg = [s for s in big if len(s) >= 2][:len(groups)]
        n_links = [len(d["links"]) for d in st["done"].values()]
        res["runs"][run] = {
            "items": len(items), "failed": sum(1 for d in st["done"].values() if d.get("failed")),
            "themes_all": len(st["themes"]), "themes_2plus": len(r),
            "links": sum(n_links), "items_in_several": sum(1 for n in n_links if n > 1),
            "biggest": max((len(g) for g in groups), default=0), "vectors": len(vec),
            "coh_model": coherence(groups, vec), "coh_shuffled": coherence(shuf, vec),
            "coh_keyword": coherence(kwg, vec),
            "kw_overlap_model": sum(map(best, groups)) / len(groups),
            "kw_overlap_shuffled": sum(map(best, shuf)) / len(shuf),
            "themes_that_are_a_keyword_pile": sum(1 for g in groups if best(g) >= 0.6)}
    match_ = load("match.json")
    for a, b in PAIRS:
        early, late, m = real(a), real(b), match_[a + ">" + b]
        fwd = {t: [u for u, s in m.items() if t in s] for t in early}
        fate = {}
        for t, partners in fwd.items():
            if not partners:
                fate[t] = "fade"
            elif len(partners) > 1:
                fate[t] = "split"
            else:
                fate[t] = "merge" if len(m[partners[0]]) > 1 else "persist"
        res["pairs"][a + ">" + b] = {"early": len(early), "late": len(late), "fate": dict(collections.Counter(
            fate.values())), "late_new": sum(1 for s in m.values() if not s), "per_theme": fate, "partners": fwd}
    return res


def report():
    res = stats()
    save("stats.json", res)
    for k, v in res["runs"].items():
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
    for k, v in res["pairs"].items():
        print(k, v["early"], v["late"], v["fate"], "new", v["late_new"])
    smp = load("sample.json")
    with open(path("themes_for_reading.md"), "w", encoding="utf-8") as f:
        for run in RUNS:
            text = {i["fid"]: i for i in smp[run[:2]]}
            f.write("\n# %s\n" % run)
            for t, (th, fids) in sorted(real(run).items(), key=lambda x: -len(x[1][1])):
                f.write("\n## %s %s (%d): %s\n" % (t, th["name"], len(fids), th["description"]))
                for x in fids:
                    f.write("- [%s %s] %s\n" % (text[x]["origin"], x, " ".join(text[x]["text"].split())))


def dux():
    """The themes as DuX1 records, lab only: theme blocks, memory blocks, PART_OF links with source and confidence."""
    sys.path.insert(0, os.path.join(ROOT, "scripts", "dux1"))
    import journal as J, validate as V
    folder = path("dux1")
    if os.path.exists(folder):
        return print("dux1 folder exists")
    os.makedirs(folder)
    smp, match_ = load("sample.json"), load("match.json")
    recs, now = [], D.datetime.now().isoformat(timespec="seconds")
    base = {"by": "agent", "via": "J-5838/%s" % MODEL, "visibility": "lab", "status": "candidate", "origin": "inferred"}
    for p, items in smp.items():
        for it in items:
            recs.append(dict(base, k="block", id="mem:" + it["fid"], t="EXTERNAL/1", by="script", origin="imported",
                             body={"fragment_id": it["fid"], "source": "nascence.db", "period": p}))
    for run in RUNS:
        st = load("sort_%s.json" % run)
        for t, th in st["themes"].items():
            recs.append(dict(base, k="block", id="theme:%s:%s" % (run, t), t="THEME/1",
                             body=dict(th, run=run, made=now)))
        for fid, d in st["done"].items():
            for t, cf in d["links"].items():
                recs.append(dict(base, k="rel", id="part:%s:%s:%s" % (run, fid, t), t="PART_OF/1",
                                 tier="asserted", **{"from": "mem:" + fid, "to": "theme:%s:%s" % (run, t)},
                                 body={"confidence": cf, "source": "model sort, run " + run}))
    for pair, m in match_.items():
        a, b = pair.split(">")
        for late, same in m.items():
            for early, cf in same.items():
                recs.append(dict(base, k="rel", id="same:%s:%s:%s" % (pair, early, late), t="CORRESPONDENCE_WITH/1",
                                 tier="asserted", **{"from": "theme:%s:%s" % (a, early),
                                                     "to": "theme:%s:%s" % (b, late)},
                                 body={"confidence": cf, "source": "model match " + pair}))
    J.append_committed(folder, "themes", recs)
    J.seal(folder, "J-5838")
    rep = V.validate_dir(folder)
    print("records", len(recs), "validation:", getattr(rep, "errors", None) or getattr(rep, "findings", None) or vars(rep))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for step in sys.argv[1:]:
        {"sample": sample, "sort": sort, "match": match, "report": report, "dux": dux}[step]()
