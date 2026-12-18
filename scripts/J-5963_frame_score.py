"""J-5963 F0 scorer: apply the 4.1 matching rule by script. Prints counts only."""
import json, pathlib, collections, sys
OUT = pathlib.Path("C:/Nascence/docs/lab/J-5963_data")
pack = {p["id"]: p for p in json.load(open(OUT / "test_pack.json", encoding="utf-8"))}
raw = collections.defaultdict(dict)
RAW = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "frames_raw.jsonl"
for l in open(RAW, encoding="utf-8"):
    d = json.loads(l); raw[d["id"]][d["run"]] = d
KINDS = {"make a picture", "write a program", "go somewhere", "look at something", "take or fetch", "tend or mend", "say or write to someone", "other", "none"}
ENUM = {"agent": {"me", "someone else", "no one"}, "action_kind": KINDS,
        "modality": {"I will", "I want", "I might", "I would if", "I did", "I will not"},
        "figure": {"literal", "figure of speech"}, "sure": {"certain", "fairly sure", "unsure", "guessing"}}
def parse(s):
    try:
        f = json.loads(s)
    except Exception:
        return None
    if not isinstance(f, dict): return None
    def ok(o):
        return isinstance(o, dict) and all(o.get(k) in v for k, v in ENUM.items()) and isinstance(o.get("action", ""), str)
    if not ok(f): return None
    o = f.get("other_reading")
    if o not in (None, "", {}) and not ok(o): return None
    return f
def fires(f, kinds=None, ungated_want=False):
    mods = {"I will"} | ({"I want"} if ungated_want else set())
    def core(o):
        return o["agent"] == "me" and o["modality"] in mods and o["figure"] == "literal" and o["sure"] in ("certain", "fairly sure")
    if not core(f): return False
    if kinds is not None and f["action_kind"] not in kinds: return False
    o = f.get("other_reading")
    if o and not (core(o) and o["action_kind"] == f["action_kind"]): return False
    return True
def sig(f, anyk=True):
    if f is None: return None
    return (fires(f), fires(f, {"make a picture"}), fires(f, {"write a program"}))
def block(name, ids, truth=None):
    n = len(ids); sf = 0; fr = {1: [], 2: []}
    for i in ids:
        for r in (1, 2):
            f = parse(raw[i][r]["raw"]) if r in raw[i] else None
            fr[r].append(f); sf += f is None
    runs = n * 2
    agree = sum(1 for a, b in zip(fr[1], fr[2]) if sig(a) == sig(b) and sig(a) is not None)
    kagree = sum(1 for a, b in zip(fr[1], fr[2]) if a and b and a["action_kind"] == b["action_kind"])
    print(f"[{name}] n={n} schema_fail={sf}/{runs} ({sf/runs:.1%}) fire-decision agreement={agree}/{n} ({agree/n:.1%}) kind agreement={kagree}/{n}")
    return fr
done = [i for i in pack if i in raw and len(raw[i]) == 2]
print("sentences complete:", len(done), "of", len(pack))
lab = [i for i in done if pack[i]["set"] == "labelled"]
for tag, flt in (("all47", lambda i: True), ("model15", lambda i: pack[i]["model_labelled"]), ("other32", lambda i: not pack[i]["model_labelled"])):
    ids = [i for i in lab if flt(i)]
    if not ids: continue
    fr = block(f"labelled {tag}", ids)
    for variant, uw in (("I will only", False), ("I will + I want", True)):
        for r in (1, 2):
            right = ff = miss = 0
            for i, f in zip(ids, fr[r]):
                fi = bool(f) and fires(f, None, uw) and f["action_kind"] != "none"
                right += fi == pack[i]["deed"]; ff += fi and not pack[i]["deed"]; miss += (not fi) and pack[i]["deed"]
            print(f"   {variant} run{r}: right {right}/{len(ids)} ({right/len(ids):.1%}) false fires {ff} missed deeds {miss}")
neg = [i for i in done if pack[i]["set"] == "negative"]
if neg:
    fr = block("negatives40", neg)
    for r in (1, 2):
        for nm, k in (("any hand", None), ("maker hands", {"make a picture", "write a program"})):
            print(f"   run{r} {nm}: false fires {sum(1 for f in fr[r] if f and fires(f, k) and (k or f['action_kind']!='none'))}/{len(neg)}")
for sid in ("hermit",):
    if sid in done:
        for r in (1, 2):
            f = parse(raw[sid][r]["raw"]); print("hermit run", r, "maker drawing fire:", bool(f) and fires(f, {"make a picture"}), "kind:", f and f["action_kind"])
dr = [i for i in done if pack[i]["set"] == "drawing_family"]
if dr:
    fr = block("drawing_family", dr)
    for r in (1, 2):
        c = collections.Counter(); m = 0
        for i, f in zip(dr, fr[r]):
            if f: c[f["action_kind"]] += 1; m += fires(f, {"make a picture"})
        print(f"   run{r} drawing-hand fires {m}/{len(dr)}; kinds {dict(c)}")
    dv = [i for i in dr if pack[i]["draw_verb"]]
    print("   draw-verb sentences:", len(dv))
lat = [d["s"] for v in raw.values() for d in v.values()]
print("mean latency s", round(sum(lat)/len(lat), 1))
