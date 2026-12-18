"""Reader C2 over the sentences the old checks fired on. argv: data_dir. Run with the nascence_parse venv."""
import collections, json, random, sys
from pathlib import Path

sys.path.insert(0, "C:/Nascence/scripts")
from sentence_shadow import ReaderC

D = Path(sys.argv[1])
V = dict(record="put listen play set start drop", move="go head walk come", look="look watch see take check walk read",
         fire="light lay stoke feed", tea="make put brew", water="water", beachcomb="comb search walk beachcomb",
         gather_wood="gather collect", letter_travis="tell write speak say ask show", reply_9="write answer reply respond send",
         reply_wide="write answer reply respond send owe", write_first="write send pen compose draft",
         ask_friend="ask write put send", letterbox="fetch retrieve collect take bring grab get pick check read open",
         read_book="open read pick return", another_book="ask want read find choose get take need borrow",
         browse="browse look see open search read hold", cat_tend="feed pet stroke scratch hold approach put give set fill sit play let talk call comfort brush",
         cat_call="call whistle", cat_drive="drive chase shoo see run throw clap stamp shout hiss scare frighten send charge wave bang",
         move_dest="go walk head climb return step move leave come wander make get run cross descend set")
G = dict(g_harvest="harvest pick cut pull gather dig lift", g_sow="sow plant put scatter", g_weed="weed pull clear root yank",
         g_water="water soak pour give", g_dig="dig turn break work fork", g_feed_birds="feed scatter put leave throw",
         g_stake="stake tie prop support", g_collect="collect gather take pick get", g_water_fill="fill draw",
         g_ash_out="empty carry rake clear take spread scoop", g_mow="mow cut scythe", g_save_seed="save collect gather keep shake",
         g_net="net cover draw throw stretch lift take drape hang pull", g_trap="check set bait arm lay reset spring disarm unset look inspect empty clear",
         g_tool="take pick fetch carry hang put return", g_compost="turn spread fork barrow carry wheel take")
V.update(G)
V = {k: set(v.split()) for k, v in V.items()}
FIELDS = ("verb", "phrase", "neg", "mod", "abstract", "best", "sim", "thing")

r = ReaderC()


def run(items):
    out = []
    pairs = [(x["sentence"], x["ctx"]) for x in items]
    for x, (s, doc, cl) in zip(items, r.clauses(pairs)):
        for c in cl:
            r.score(c)
        rec = r.decide(s, doc, cl)
        out.append(dict(x, purpose=rec["purpose"], act=rec["act"], negated=rec["negated"], unsure=rec["unsure"],
                        clauses=[{k: c.get(k) for k in FIELDS} for c in cl]))
    return out


def verdict(x, verbs):
    """What a veto-only switch would do with a sentence the old words fired on."""
    mine = [c for c in x["clauses"] if c["verb"] in verbs or c["phrase"].split()[0] in verbs]
    if x["sentence"].rstrip().endswith("?"):
        return "question"
    if not mine:
        return "no_my_clause"
    if any(not c["neg"] and c["mod"] in ("doing", "means") for c in mine):
        return "keep"
    c = mine[0]
    return "negated" if c["neg"] else c["mod"]          # weak | past


items = [json.loads(l) for l in open(D / "old_fired_sample.jsonl", encoding="utf-8")]
res = run(items)
for x in res:
    x["veto"] = verdict(x, V[x["place"]])
with open(D / "replay.jsonl", "w", encoding="utf-8") as o:
    for x in res:
        o.write(json.dumps(x, ensure_ascii=False) + "\n")
by = collections.defaultdict(collections.Counter)
for x in res:
    by[x["place"]][x["veto"]] += 1
json.dump(by, open(D / "veto_counts.json", "w"), indent=1)
for k, c in by.items():
    n = sum(c.values())
    print(f"{k:14} n={n:3} " + " ".join(f"{a}={b}" for a, b in c.most_common()))

pool = [json.loads(l) for l in open(D / "random_recent.jsonl", encoding="utf-8")]
al = [x for x in run(pool) if x["act"]]
with open(D / "reader_acts_recent.jsonl", "w", encoding="utf-8") as o:
    for x in al:
        o.write(json.dumps(x, ensure_ascii=False) + "\n")
print("recent sentences", len(pool), "reader acts", len(al), dict(collections.Counter(a for x in al for a in x["act"])))
