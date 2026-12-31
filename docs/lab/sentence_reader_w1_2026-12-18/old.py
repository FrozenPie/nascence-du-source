"""Old word checks (HEAD worktree, pure calls only) over every logged thought. argv: trace out_dir. cwd = worktree."""
import ast, collections, json, random, re, sys
from pathlib import Path

sys.path.insert(0, ".")
import core  # noqa
from core import hands, peers, garden, cat, cat_call, cat_tom
import nodes.inner_monologue_node as im

trace, out = Path(sys.argv[1]), Path(sys.argv[2])
src = Path("nodes/inner_monologue_node.py").read_text(encoding="utf-8")
tree = ast.parse(src)


def lit(node):
    try:
        v = ast.literal_eval(node)
    except Exception:
        return None
    return v if isinstance(v, (tuple, list)) and all(isinstance(x, str) for x in v) else None


# every literal phrase list the monologue tests, by line
wants_lists, any_lists = [], []
for n in ast.walk(tree):
    if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "wants" and len(n.args) > 1 and lit(n.args[1]):
        wants_lists.append((n.lineno, lit(n.args[1]), lit(n.args[2]) if len(n.args) > 2 else None))
    if isinstance(n, ast.GeneratorExp) and lit(n.generators[0].iter):
        any_lists.append((n.lineno, lit(n.generators[0].iter)))
    if isinstance(n, ast.Assign) and lit(n.value) and getattr(n.targets[0], "id", "") in ("_looks", "_read_words"):
        any_lists.append((n.lineno, lit(n.value)))
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "_looks":
        looks = tuple(p for _, ps in ast.literal_eval(n.value) for p in ps)


def by_word(lists, word):
    for row in lists:
        if word in row[1]:
            return row
    raise SystemExit("phrase list not found: " + word)


def w(*words):
    rows = [by_word(wants_lists, x) for x in words]
    return lambda t: any(hands.wants(t, r[1], r[2]) for r in rows)


def sub(word):
    ps = by_word(any_lists, word)[1]
    return lambda t: any(p in t for p in ps)


read_words = by_word(any_lists, "open the book")[1]
P = {
    # old latches
    "record": sub("put the record on"),
    "move": w("to the wood", "down to the shore", "go out to the garden", "go back inside"),
    "look": lambda t: hands.wants(t, looks),
    "fire": w("light the fire", "stoke the fire"),
    "tea": w("make tea"),
    "water": w("water the bed"),
    "beachcomb": w("comb the tideline"),
    "gather_wood": w("gather wood"),
    # letters
    "letter_travis": sub("tell travis"),
    "reply_9": lambda t: peers.reply_phrase_fires(t),
    "reply_wide": lambda t: (not peers.reply_phrase_fires(t)) and peers.reply_intent(t) is not None,
    "write_first": lambda t: peers.initiation_target(t) is not None,
    "ask_friend": lambda t: peers.question_to_friend(t),
    "letterbox": lambda t: im._letter_fetch_wanted(t),
    # reading
    "read_book": lambda t: any(x in t for x in read_words),
    "another_book": sub("another book"),
    "browse": sub("browse the catalogue"),
    # cat
    "cat_tend": lambda t: bool(cat._TEND_RX.search(t)) and cat._mentions_cat(t, ""),
    "cat_call": lambda t: cat_call.wants_call(t, "", False),
    "cat_drive": lambda t: cat_tom._drive_verb(t) and cat_tom._OTHER_CAT_RE.search(t) is not None,
    # move guard
    "move_dest": lambda t: bool(im._move_dest(t)) and im._MD_VERB.search(t) is not None,
}
for fam in ("harvest", "sow", "weed", "water", "feed_birds", "stake", "collect", "water_fill", "ash_out", "mow",
            "save_seed"):
    P["g_" + fam] = (lambda f: lambda t: garden._wills(t, f, loose=f not in
                     ("feed_birds", "collect", "water_fill", "ash_out", "mow")))(fam)
P.update(g_dig=garden._wills_dig, g_net=garden._wills_net, g_trap=lambda t: bool(garden._wills_trap(t)),
         g_tool=lambda t: bool(garden._wills_tool(t)), g_compost=lambda t: bool(garden._wills_compost(t)))

rows = []
with open(trace, encoding="utf-8", errors="replace") as f:
    for line in f:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("thought"):
            rows.append((r["ts"], r["thought"], r.get("intention") or ""))
split = lambda t: [s.strip() for s in re.split(r'(?<=[.!?…])["\')\]]*\s+', t.strip()) if len(s.strip()) > 7]
recent = rows[-1][0] - 14 * 86400
total = len(rows)
rows = sorted(random.Random(7).sample(rows, min(total, int(__import__("os").environ.get("N", "9000")))))
print("sampled", len(rows), "of", total, flush=True)
import time
spent = collections.Counter()
fired, items, errors = collections.defaultdict(list), [], collections.Counter()
for ts, th, it in rows:
    joined = th.lower().rstrip(".!?; ") + ". " + it.lower()
    for k, fn in P.items():
        t0 = time.perf_counter()
        try:
            if fn(joined):
                fired[k].append((ts, th, it))
        except Exception as e:
            errors[k + " " + type(e).__name__] += 1
        spent[k] += time.perf_counter() - t0
print(len(rows), "thoughts; errors", dict(errors))
print("slowest", [(k, round(v, 1)) for k, v in spent.most_common(6)], flush=True)
rnd = random.Random(1218)
stats = {}
with open(out / "old_fired_sample.jsonl", "w", encoding="utf-8") as o:
    for k in P:
        ex = fired.get(k, [])
        cands, seen = [], set()
        for ts, th, it in rnd.sample(ex, min(len(ex), 600)):
            sents = split(th) + split(it)
            hit = False
            for i, s in enumerate(sents):
                if P[k](s.lower()):
                    hit = True
                    if s.lower() not in seen:
                        seen.add(s.lower())
                        cands.append(dict(place=k, ts=ts, sentence=s, ctx=sents[max(0, i - 2):i]))
            if not hit:
                items.append(k)
        stats[k] = dict(thoughts=len(ex), last14d=sum(t >= recent for t, _, _ in ex),
                        no_single_sentence=items.count(k), drawn_thoughts=min(len(ex), 600))
        for c in cands[:200]:
            o.write(json.dumps(c, ensure_ascii=False) + "\n")
# random recent sentences no old check fired on, to see what the reader alone would reach for
pool = []
for ts, th, it in rows:
    if ts >= recent:
        s = split(th) + split(it)
        pool += [dict(ts=ts, sentence=x, ctx=s[max(0, i - 2):i]) for i, x in enumerate(s)]
with open(out / "random_recent.jsonl", "w", encoding="utf-8") as o:
    for c in rnd.sample(pool, min(6000, len(pool))):
        c["old"] = [k for k in P if _safe(P[k], c["sentence"].lower())] if False else None
        o.write(json.dumps(c, ensure_ascii=False) + "\n")
json.dump(stats, open(out / "old_counts.json", "w"), indent=1)
for k, v in stats.items():
    print(f"{k:14} {v['thoughts']:6} {v['last14d']:5} nosent={v['no_single_sentence']}")
