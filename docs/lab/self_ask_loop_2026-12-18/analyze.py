import json, re, collections

R = [json.loads(l) for l in open("C:/Nascence/docs/lab/self_ask_loop_2026-12-18/runs.jsonl", encoding="utf-8")]
MOVE_LOOK = {"move", "look", "observe"}
rows = []
for r in R:
    T = r["turns"]
    first = next((t["turn"] for t in T if MOVE_LOOK & set(t["acted"])), None)
    anyhand = next((t["turn"] for t in T if t["acted"] or t["heard"]), None)
    place = "wood" if r["topic"] == "tin" else "study"
    reach = next((t["turn"] for t in T if t["world"]["loc"] == place), None) if r["topic"] == "tin" else None
    if r["topic"] == "tin":
        fetched = next((t["turn"] for t in T if t["world"]["tin"]["carried"]), None)
        done = next((t["turn"] for t in T if "sow" in t["garden_deeds"] or any(d and ("feed" in d or "scatter" in d) for d in t["garden_deeds"])), None)
        seen = next((t["turn"] for t in T if t["world"]["loc"] == "wood" and any(re.search(r"\btin\b", h) for h in t["heard"])), None)
    else:
        fetched = next((t["turn"] for t in T if "lamp_fill" in t["study_deeds"]), None)
        done = next((t["turn"] for t in T if t["world"]["lamp_lit"]), None)
        seen = next((t["turn"] for t in T if any(re.search(r"\boil\b", h) and t["turn"] for h in t["heard"])), None)
    locs = [t["world"]["loc"] for t in T]
    rows.append(dict(run=r["run"], cell=(r["topic"], r["world"], r["arm"]), first=first, anyhand=anyhand, reach=reach,
                     moved=any(t["from"] != t["world"]["loc"] for t in T), fetched=fetched, done=done, seen=seen,
                     locs=locs, acts=[(t["data"].get("act") or {}).get("kind") for t in T],
                     deeds=T[-1]["study_deeds"] + T[-1]["garden_deeds"],
                     fams=sorted({f for t in T for f in t["acted"]}),
                     err=sum(len(t["errors"]) for t in T), empty=sum(not t["data"].get("thought") for t in T),
                     asks=sum("I asked myself:" in t["user"] for t in T), turns=len(T)))

cells = collections.defaultdict(list)
for x in rows:
    cells[x["cell"]].append(x)
for c in sorted(cells):
    v = cells[c]
    def n(k): return sum(1 for x in v if x[k])
    print(c, "n=", len(v), "movelook", n("first"), sorted(x["first"] for x in v if x["first"]), "moved", n("moved"),
          "reach", n("reach"), "fetched", n("fetched"), "done", n("done"), "nohand", sum(1 for x in v if not x["anyhand"]))
    print("   fams", collections.Counter(f for x in v for f in x["fams"]), "acts", collections.Counter(a for x in v for a in x["acts"]))
    print("   dests", collections.Counter(l for x in v for l in set(x["locs"])), "deeds", collections.Counter(d for x in v for d in x["deeds"]),
          "err", sum(x["err"] for x in v), "empty", sum(x["empty"] for x in v), "asks", sum(x["asks"] for x in v))
print(json.dumps([{k: x[k] for k in ("run", "cell", "first", "reach", "fetched", "done", "fams")} for x in rows if x["first"] or x["done"] or x["fetched"]], default=str))
