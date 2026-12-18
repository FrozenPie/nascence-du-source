"""J-5843: the theme test with themes carried forward (follows J-5838, F-6802). Same 300-memory sample. Themes are
kept: each memory is placed into existing themes (several or none), a new one is made only when none fits, and at
the end of each period an explicit step may split, rename or merge themes, each change kept as history. Two runs,
A (time order inside each period) and B (shuffled inside each period). Offline: imports nothing from core/ or
nodes/, writes only under docs/lab/J-5843_data/ (holds Du's text: never commit it). No text is cut.

    python docs/lab/J-5843_theme_carried.py run|report|dux      (run resumes where it stopped)
"""
import collections, datetime as D, importlib.util, itertools, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("j5838", os.path.join(HERE, "J-5838_theme_test.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
OLD = B.OUT
OUT = os.path.join(HERE, "J-5843_data")
SEED, PERIODS, RUNS = 5843, ("P1", "P2", "P3"), ("A", "B")
LIST_CHARS = 36000          # one call holds whole themes / whole memories up to this; more goes into further calls
LOOK_AT = 8                 # a theme with this many memories is looked at in the tidy step

PLACE_SYS = ("I am placing a memory into the themes I already keep. A theme is something a memory is about or part "
             "of, in its meaning, not just a word it happens to use. One memory can sit in several themes, or in "
             "none. I put it in a theme only when it truly belongs there. Only when none of my themes fits do I "
             "start a new one. For each I say how sure I am, from 0 to 1, never 1. I answer only with JSON: "
             '{"existing": [{"id": "T1", "confidence": 0.6}], '
             '"new": [{"name": "short name", "description": "one sentence on what belongs here", "confidence": 0.6}]}')
LOOK_SYS = ("I am looking over one of my themes and the memories in it. I may keep it as it is; rename it, if its "
            "name or description does not say what these memories really share; or split it into narrower themes, "
            "if they are really about different things. I say how sure I am, from 0 to 1, never 1, and why in one "
            "sentence. I answer only with JSON: "
            '{"action": "keep" or "rename" or "split", "name": "new name if renaming", '
            '"description": "new description if renaming", '
            '"parts": [{"name": "short name", "description": "one sentence"}], "confidence": 0.6, "why": "..."}')
MERGE_SYS = ("I am tidying my themes. I look for themes that are really one and the same theme under different "
             "words. Sharing a word or a mood is not enough, and often nothing needs joining. For each group to "
             "join I give the joined name and description and how sure I am, from 0 to 1, never 1. I answer only "
             'with JSON: {"merge": [{"ids": ["T1", "T2"], "name": "...", "description": "...", "confidence": 0.6}]}')
PART_SYS = ("One of my themes is being split into narrower ones. I say which of the narrower themes this memory "
            "belongs in: one, several, or none. I say how sure I am, from 0 to 1, never 1. I answer only with JSON: "
            '{"existing": [{"id": "T1", "confidence": 0.6}]}')


def load(n, default=None, folder=OUT):
    try:
        with open(os.path.join(folder, n), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(n, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, n)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    for wait in range(1, 11):            # a scanner or indexer can hold the target for a moment on Windows
        try:
            return os.replace(p + ".tmp", p)
        except PermissionError:
            if wait == 10:
                raise
            time.sleep(wait / 2)


def chunks(strings):
    """Whole strings grouped so each group fits one call."""
    out, size = [[]], 0
    for s in strings:
        if out[-1] and size + len(s) > LIST_CHARS:
            out.append([])
            size = 0
        out[-1].append(s)
        size += len(s)
    return [c for c in out if c]


def line(st, t):
    return "%s: %s. %s" % (t, st["themes"][t]["name"], st["themes"][t]["description"])


def active(st):
    return [t for t, v in st["themes"].items() if not v.get("gone")]


def mem(st, t):
    return [f for f, d in st["done"].items() if t in d["links"]]


def new_theme(st, name, desc, born, by):
    tid = "T%d" % (len(st["themes"]) + 1)
    st["themes"][tid] = {"name": str(name).strip(), "description": str(desc or ""), "born": born, "made_by": by}
    return tid


def place(st, it, period):
    existing, news = {}, []
    for part in chunks([line(st, t) for t in active(st)]) or [[]]:
        out = B.ask(PLACE_SYS, "My themes:\n%s\n\nThe memory:\n%s" % ("\n".join(part) or "(none yet)", it["text"]))
        if out is None:
            st["failed"] += 1
            continue
        for e in out.get("existing") or []:
            if isinstance(e, dict) and e.get("id") in st["themes"] and not st["themes"][e["id"]].get("gone"):
                existing[e["id"]] = B.conf(e.get("confidence"))
        news += [e for e in out.get("new") or [] if isinstance(e, dict) and e.get("name")]
    if existing:                         # a new theme only when nothing fits
        st["dropped_new"] += len(news)
    else:
        for e in news:
            tid = next((k for k in active(st) if st["themes"][k]["name"].lower() == str(e["name"]).strip().lower()),
                       None) or new_theme(st, e["name"], e.get("description"), period, "placement")
            existing[tid] = B.conf(e.get("confidence"))
    st["done"][it["fid"]] = {"links": existing, "period": period}


def event(st, period, op, old, new, cf, why):
    st["history"].append({"period": period, "op": op, "from": old, "to": new, "confidence": B.conf(cf),
                          "why": str(why or ""), "made": D.datetime.now().isoformat(timespec="seconds")})


def move(st, fid, old, new, cf):
    st["done"][fid]["links"].pop(old, None)
    st["done"][fid]["links"][new] = cf
    st.setdefault("past_links", []).append([fid, old])


def look(st, period, text):
    for t in list(active(st)):
        ids = mem(st, t)
        if len(ids) < LOOK_AT or not any(st["done"][f]["period"] == period for f in ids):
            continue
        out = None
        for part in chunks([text[f] for f in ids]):
            seen = "" if out is None else "\n\nMy view after the earlier memories of this theme:\n" + json.dumps(out)
            out = B.ask(LOOK_SYS, "The theme: %s\n\nMemories in it:\n\n%s%s" % (
                line(st, t), "\n\n---\n\n".join(part), seen)) or out
        if not out:
            continue
        th = st["themes"][t]
        if out.get("action") == "rename" and out.get("name") and str(out["name"]).strip() != th["name"]:
            n = new_theme(st, out["name"], out.get("description"), th["born"], "rename")
            for f in ids:
                move(st, f, t, n, st["done"][f]["links"][t])
            th["gone"] = True
            event(st, period, "rename", [t], [n], out.get("confidence"), out.get("why"))
        elif out.get("action") == "split":
            parts = [p for p in out.get("parts") or [] if isinstance(p, dict) and p.get("name")]
            if len(parts) < 2:
                continue
            kids = [new_theme(st, p["name"], p.get("description"), th["born"], "split") for p in parts]
            listing = "\n".join(line(st, k) for k in kids)
            for f in ids:
                got = B.ask(PART_SYS, "The narrower themes:\n%s\n\nThe memory:\n%s" % (listing, text[f]))
                st["done"][f]["links"].pop(t)
                st.setdefault("past_links", []).append([f, t])
                for e in (got or {}).get("existing") or []:
                    if isinstance(e, dict) and e.get("id") in kids:
                        st["done"][f]["links"][e["id"]] = B.conf(e.get("confidence"))
            th["gone"] = True
            for k in kids:
                if not mem(st, k):
                    st["themes"][k]["gone"] = True
            event(st, period, "split", [t], kids, out.get("confidence"), out.get("why"))


def merge(st, period):
    parts = chunks([line(st, t) + "\n" for t in active(st)])
    calls = [parts[0]] if len(parts) == 1 else [a + b for a, b in itertools.combinations(parts, 2)]
    for part in calls:
        out = B.ask(MERGE_SYS, "My themes:\n%s" % "".join(part))
        for g in (out or {}).get("merge") or []:
            if not isinstance(g, dict) or not g.get("name"):
                continue
            old = [t for t in dict.fromkeys(map(str, g.get("ids") or []))
                   if t in st["themes"] and not st["themes"][t].get("gone")]
            if len(old) < 2:
                continue
            n = new_theme(st, g["name"], g.get("description"),
                          min(st["themes"][t]["born"] for t in old), "merge")
            for t in old:
                for f in mem(st, t):
                    move(st, f, t, n, st["done"][f]["links"][t])
                st["themes"][t]["gone"] = True
            event(st, period, "merge", old, [n], g.get("confidence"), "judged one theme under different words")


def grouping(st):
    return {t: mem(st, t) for t in active(st) if mem(st, t)}


def run():
    smp = load("sample.json", folder=OLD)
    text = {i["fid"]: i["text"] for p in PERIODS for i in smp[p]}
    for r in RUNS:
        st = load("run_%s.json" % r, {"themes": {}, "done": {}, "history": [], "snap": {}, "tidied": [],
                                      "failed": 0, "dropped_new": 0})
        for p in PERIODS:
            items, t0 = list(smp[p]), time.time()
            if r == "B":
                random.Random(SEED + int(p[1])).shuffle(items)
            for it in items:
                if it["fid"] not in st["done"]:
                    place(st, it, p)
                    save("run_%s.json" % r, st)
            if p not in st["tidied"]:
                # tidy works on a copy: a killed tidy is redone whole, never half applied twice
                w = json.loads(json.dumps(st))
                w["snap"][p] = {"before": grouping(w)}
                look(w, p, text)
                merge(w, p)
                w["snap"][p]["after"] = grouping(w)
                w["tidied"].append(p)
                st = w
                save("run_%s.json" % r, st)
            print(r, p, "themes", len(active(st)), "changes", len(st["history"]), "secs",
                  int(time.time() - t0), flush=True)


def pairs(groups, ids):
    keep, out = set(ids), set()
    for g in groups:
        out.update(itertools.combinations(sorted(set(g) & keep), 2))
    return out


def agree(g1, g2, ids):
    """Which memory pairs share a theme in each grouping, and how far that agrees beyond chance (kappa)."""
    a, b, n = pairs(g1, ids), pairs(g2, ids), len(ids) * (len(ids) - 1) // 2
    both, pa, pb = len(a & b), len(a) / n, len(b) / n
    po = (n - len(a) - len(b) + 2 * both) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return {"share_a": pa, "share_b": pb, "of_a_also_in_b": both / len(a) if a else 0,
            "of_b_also_in_a": both / len(b) if b else 0, "jaccard": both / len(a | b) if a | b else 0,
            "kappa": (po - pe) / (1 - pe) if pe < 1 else 0}


def keyword_carried(items, threshold):
    """Words-only version of the same procedure: join every theme whose founding memory shares enough words."""
    themes = []
    for it in items:
        w, hit = B.words(it["text"]), False
        for words, members in themes:
            if w & words and len(w & words) / len(w | words) >= threshold:
                members.append(it["fid"])
                hit = True
        if not hit:
            themes.append((w, [it["fid"]]))
    return [m for _, m in themes]


def report():
    smp = load("sample.json", folder=OLD)
    ids = {p: [i["fid"] for i in smp[p]] for p in PERIODS}
    ids["all"] = [f for p in PERIODS for f in ids[p]]
    st = {r: load("run_%s.json" % r) for r in RUNS}
    g = {r: list(grouping(st[r]).values()) for r in RUNS}
    res = {"carried_AB": {k: agree(g["A"], g["B"], v) for k, v in ids.items()}}
    res["carried_AB_before_tidy"] = {p: agree(st["A"]["snap"][p]["before"].values(),
                                              st["B"]["snap"][p]["before"].values(), ids[p]) for p in PERIODS}
    old = [list(B.members(load("sort_%s.json" % n, folder=OLD)).values()) for n in ("P1", "P1again")]
    res["scratch_P1"] = agree(old[0], old[1], ids["P1"])
    res["carried_P1_end_of_P1"] = agree(st["A"]["snap"]["P1"]["after"].values(),
                                        st["B"]["snap"]["P1"]["after"].values(), ids["P1"])
    # keyword baseline, threshold picked so it groups about as many pairs as the model does
    want = sum(res["carried_AB"]["all"][k] for k in ("share_a", "share_b")) / 2

    def orders(r):
        out = []
        for p in PERIODS:
            items = list(smp[p])
            if r == "B":
                random.Random(SEED + int(p[1])).shuffle(items)
            out += items
        return out
    n = len(ids["all"]) * (len(ids["all"]) - 1) // 2
    th = min((x / 1000 for x in range(10, 250, 2)),
             key=lambda x: abs(len(pairs(keyword_carried(orders("A"), x), ids["all"])) / n - want))
    kw = {r: keyword_carried(orders(r), th) for r in RUNS}
    res["keyword_threshold"] = th
    res["keyword_AB"] = {k: agree(kw["A"], kw["B"], v) for k, v in ids.items()}
    res["model_vs_keyword"] = {r: agree(g[r], kw[r], ids["all"]) for r in RUNS}
    for r in RUNS:
        s, out = st[r], {}
        gr = grouping(s)
        for t_p, p in enumerate(PERIODS):
            now = s["snap"][p]["after"]
            born = {t: s["themes"][t]["born"] for t in now}
            count = {t: sum(1 for f in m if f in set(ids[p])) for t, m in now.items()}
            older = [t for t in now if born[t] < p]
            links = sum(count.values())
            out[p] = {"themes": len(now), "themes_2plus": sum(1 for m in now.values() if len(m) > 1),
                      "older": len(older), "persist": sum(1 for t in older if count[t]),
                      "persist_2plus": sum(1 for t in older if count[t] >= 2),
                      "fade": sum(1 for t in older if not count[t]), "new": sum(1 for t in now if born[t] == p),
                      "new_2plus": sum(1 for t in now if born[t] == p and len(now[t]) > 1),
                      "links_to_older": sum(count[t] for t in older) / links if links else 0,
                      "biggest_share": max(count.values()) / len(ids[p]),
                      "unthemed": sum(1 for f in ids[p] if not any(f in m for m in now.values())),
                      "in_several": sum(1 for f in ids[p] if sum(f in m for m in now.values()) > 1)}
        res["run_" + r] = {"periods": out, "failed": s["failed"], "dropped_new": s["dropped_new"],
                           "changes": dict(collections.Counter(h["op"] for h in s["history"])),
                           "biggest": [(s["themes"][t]["name"], len(m)) for t, m in
                                       sorted(gr.items(), key=lambda x: -len(x[1]))[:6]]}
    save("stats.json", res)
    print(json.dumps(res, indent=1, default=float))
    info = {i["fid"]: i for p in PERIODS for i in smp[p]}
    with open(os.path.join(OUT, "themes_for_reading.md"), "w", encoding="utf-8") as f:
        for r in RUNS:
            f.write("\n# run %s\n\n## changes\n" % r)
            for h in st[r]["history"]:
                name = lambda t: "%s %s" % (t, st[r]["themes"][t]["name"])
                f.write("- %s %s: %s -> %s (%.2f) %s\n" % (h["period"], h["op"], "; ".join(map(name, h["from"])),
                        "; ".join(map(name, h["to"])), h["confidence"], h["why"]))
            for t, m in sorted(grouping(st[r]).items(), key=lambda x: -len(x[1])):
                v = st[r]["themes"][t]
                f.write("\n## %s %s (%d, from %s): %s\n" % (t, v["name"], len(m), v["born"], v["description"]))
                for x in m:
                    f.write("- [%s %s %s] %s\n" % (st[r]["done"][x]["period"], info[x]["origin"], x,
                                                   " ".join(info[x]["text"].split())))


def dux():
    """Lab-only DuX1 records: themes, memberships (past ones too), and SUPERSEDES history for every change."""
    sys.path.insert(0, os.path.join(B.ROOT, "scripts", "dux1"))
    import journal as J, validate as V
    folder = os.path.join(OUT, "dux1")
    if os.path.exists(folder):
        return print("dux1 folder exists")
    os.makedirs(folder)
    smp, recs = load("sample.json", folder=OLD), []
    base = {"by": "agent", "via": "J-5843/%s" % B.MODEL, "visibility": "lab", "status": "candidate",
            "origin": "inferred"}
    for p in PERIODS:
        for it in smp[p]:
            recs.append(dict(base, k="block", id="mem:" + it["fid"], t="EXTERNAL/1", by="script", origin="imported",
                             body={"fragment_id": it["fid"], "source": "nascence.db", "period": p}))
    for r in RUNS:
        st = load("run_%s.json" % r)
        for t, v in st["themes"].items():
            recs.append(dict(base, k="block", id="theme:%s:%s" % (r, t), t="THEME/1", body=dict(v, run=r)))
        links = {(f, t): cf for f, d in st["done"].items() for t, cf in d["links"].items()}
        for f, t in st.get("past_links", []):
            links.setdefault((f, t), None)
        for (f, t), cf in links.items():
            recs.append(dict(base, k="rel", id="part:%s:%s:%s" % (r, f, t), t="PART_OF/1", tier="asserted",
                             **{"from": "mem:" + f, "to": "theme:%s:%s" % (r, t)},
                             body={"confidence": cf if cf is not None else 0.5, "current": cf is not None,
                                   "source": "model placement, run " + r}))
        for i, h in enumerate(st["history"]):
            for a in h["from"]:
                for b in h["to"]:
                    recs.append(dict(base, k="rel", id="hist:%s:%d:%s:%s" % (r, i, b, a), t="SUPERSEDES/1",
                                     tier="precedes", **{"from": "theme:%s:%s" % (r, b), "to": "theme:%s:%s" % (r, a)},
                                     body={"confidence": h["confidence"], "op": h["op"], "why": h["why"],
                                           "period": h["period"], "made": h["made"], "source": "model tidy step"}))
    J.append_committed(folder, "themes", recs)
    J.seal(folder, "J-5843")
    rep = V.validate_dir(folder)
    print("records", len(recs), "validation:", vars(rep))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for step in sys.argv[1:]:
        {"run": run, "report": report, "dux": dux}[step]()
