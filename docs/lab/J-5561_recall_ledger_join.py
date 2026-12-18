"""J-5561 offline recall ledger joiner (memory_as_a_service 10.1/10.2). Read-only: no writer, no recall change.
Reads co_recall_ledger, memory_service_shadow, recall_served_log; for the one-prompt question also
logs/follow_line_shadow, idle_prompt_samples and memory.db (mode=ro). Usage: python this.py [days=7]"""
import json, re, sys, sqlite3, collections, itertools

D = "C:/Nascence/data/"
DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 7


def rows(name):
    with open(D + name, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except Exception:
                pass


co = list(rows("co_recall_ledger.jsonl"))
END = max(r["ts"] for r in co)
T = END - DAYS * 86400


def recent(it):
    return [r for r in it if float(r.get("ts") or 0) >= T]


co = recent(co)
shadow = recent(rows("memory_service_shadow.jsonl"))
served = recent(rows("recall_served_log.jsonl"))

# --- 1. per route
R = collections.defaultdict(collections.Counter)
for r in co:
    c = R[r.get("source") or "(none)"]
    c["events"] += 1
    c["with_ids"] += bool(r.get("ids"))
    c["ids"] += len(r.get("ids") or [])
    c["ids_cut_at_8"] += r.get("n_ids", 0) > len(r.get("ids") or [])
    c["verdict"] += r.get("developed") is not None
for r in shadow:
    if r.get("kind") == "coupling_ride":
        c = R[r.get("stop")]
        c["rides"] += 1
        c["cue_hash"] += bool((r.get("value") or {}).get("cue_hash"))
    elif r.get("kind") == "service_usage":
        R[r.get("source")]["usage_rows"] += 1
for r in served:
    c = R["hot:" + str(r.get("path"))]
    c["events"] += 1
    c["with_ids"] += bool(r.get("fragments"))
    c["ids"] += len(r.get("fragments") or [])
cols = ["events", "with_ids", "ids", "ids_cut_at_8", "rides", "cue_hash", "usage_rows", "verdict"]
print(f"window {DAYS:g}d to ts {END:.0f}")
print("route".ljust(22) + "".join(c.rjust(13) for c in cols))
for k in sorted(R, key=lambda k: -R[k]["events"]):
    print(k.ljust(22) + "".join(str(R[k][c]).rjust(13) for c in cols))

# --- 2. repeats of an id between two live rows of one tick_id (idle routes)
ticks = collections.defaultdict(list)
for r in co:
    if r.get("ids") and r.get("tick_id") and not str(r.get("source")).endswith("_shadow"):
        ticks[r["tick_id"]].append(r)
pairs, gaps, repeated = collections.Counter(), collections.defaultdict(list), set()
for v in ticks.values():
    for a, b in itertools.combinations(v, 2):
        both = set(a["ids"]) & set(b["ids"])
        if both:
            k = tuple(sorted((a["source"], b["source"])))
            pairs[k] += len(both)
            gaps[k].append(abs(a["ts"] - b["ts"]))
            repeated |= both
print("\nrepeats inside a tick_id (route pair, shared id count over row pairs, median/max seconds apart)")
for k, n in pairs.most_common():
    g = sorted(gaps[k])
    print(f"  {k[0]} + {k[1]}: {n} ids, {len(g)} row pairs, {g[len(g)//2]:.0f}s / {g[-1]:.0f}s")


# --- 3a. one follow return: same fragment under stop 1 grounds and stop 4 connections
def norm(s):
    return " ".join((s or "").lower().split())


ret = [r for r in recent(rows("logs/follow_line_shadow.jsonl")) if r.get("kind") == "would_return"]
n_over = n_shown = n_twice = 0
for r in ret:
    c = r.get("cargo") or {}
    g = {x.get("fragment_id") for x in c.get("grounds") or []}
    both = [x for x in (c.get("connections") or {}).get("know") or [] if x.get("fragment_id") in g]
    if not both:
        continue
    n_over += 1
    head, sep, touch = norm(r.get("return_text")).partition("it touches:")
    in_touch = [x for x in both if sep and norm(x.get("text"))[:50] in touch]
    n_shown += bool(in_touch)
    n_twice += any(norm(x.get("text"))[:50] in head for x in in_touch)
print(f"\nfollow returns {len(ret)}: grounds/know share an id {n_over}; shared one in 'It touches' {n_shown}; "
      f"its opening also in the grounds part of the same text {n_twice}")

# --- 3b. sampled idle prompts: a repeated id's text printed twice in one assembly
con = sqlite3.connect(f"file:{D}memory/nascence.db?mode=ro", uri=True)
texts = []
for fid in repeated:
    row = con.execute("select content from memory_fragments where fragment_id=?", (fid,)).fetchone()
    t = norm(row[0]) if row else ""
    t = re.sub(r"^\[from '.*?'\]\s*", "", t)   # the book header is shared by every chunk of a book
    if len(t) >= 80:
        texts.append((t[:60], t[-60:]))
samples = recent({**r, "ts": float(r.get("ts") or 0)} for r in rows("idle_prompt_samples.jsonl"))
seen_once = seen_twice = 0
for s in samples:
    p = s.get("parts")
    p = norm(" ".join(map(str, p))) if isinstance(p, list) else norm(p)
    n = max((max(p.count(a), p.count(b)) for a, b in texts), default=0)
    seen_once += n >= 1
    seen_twice += n >= 2
print(f"sampled idle prompts {len(samples)}: carry a repeated-id text {seen_once}, carry one twice {seen_twice} "
      f"(matched on first/last 60 chars of {len(texts)} fragments; a mid-text sentence would be missed)")
