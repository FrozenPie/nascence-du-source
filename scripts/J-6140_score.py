"""J-6140 scorer: maker hands only (picture / program). Counts and ids only; no model call.

A maker fire is the section 4.1 matching rule (agent me, literal, sure on the top two rungs, no conflicting other
reading, modality 'I will', or also 'I want' in the second variant) with a maker action kind.
"""
import collections, json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[1] / "docs/lab/J-6140_data"
KIND = {"picture": "make a picture", "program": "write a program"}
ENUM = {"agent": {"me", "someone else", "no one"},
        "action_kind": {"make a picture", "write a program", "go somewhere", "look at something", "take or fetch",
                        "tend or mend", "say or write to someone", "other", "none"},
        "modality": {"I will", "I want", "I might", "I would if", "I did", "I will not"},
        "figure": {"literal", "figure of speech"}, "sure": {"certain", "fairly sure", "unsure", "guessing"}}
MODS = {"I will only": {"I will"}, "I will + I want": {"I will", "I want"}}


def ok(o):
    return isinstance(o, dict) and all(o.get(k) in v for k, v in ENUM.items())


def parse(s):
    try:
        f = json.loads(s)
    except Exception:
        return None
    if not ok(f) or (f.get("other_reading") not in (None, "", {}) and not ok(f["other_reading"])):
        return None
    return f


def fire(f, mods):
    """The maker kind this frame starts, or None."""
    def core(o):
        return (o["agent"] == "me" and o["modality"] in mods and o["figure"] == "literal"
                and o["sure"] in ("certain", "fairly sure"))
    if not f or not core(f) or f["action_kind"] not in KIND.values():
        return None
    o = f.get("other_reading")
    if o and not (core(o) and o["action_kind"] == f["action_kind"]):
        return None
    return f["action_kind"]


def load(path):
    raw = collections.defaultdict(dict)
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        if not d["err"]:
            raw[d["id"]][d["run"]] = parse(d["raw"])
    return raw


def main():
    pack = json.load(open(R / "heldout_pack.json", encoding="utf-8"))
    lab = {k: v for k, v in json.load(open(R / "claude_labels.json", encoding="utf-8")).items() if k[0] != "_"}
    gold = {p["id"]: lab.get(p["id"], ["none", ""]) for p in pack}
    pos = [i for i, g in gold.items() if g[0] in KIND]
    neg = [i for i, g in gold.items() if g[0] == "none"]
    print("pack", len(pack), "positives", len(pos), dict(collections.Counter((gold[i][0], gold[i][1]) for i in pos)),
          "negatives", len(neg), "unsure", len(pack) - len(pos) - len(neg))
    wills = [p["id"] for p in pack if p["g"]]
    print("word trigger baseline (opener + maker word): fires", len(wills), "true", len(set(wills) & set(pos)),
          "false", len(set(wills) & set(neg)), "missed", len(set(pos) - set(wills)))
    for arm in ("B", "B2"):
        raw = load(R / f"frames_{arm}.jsonl")
        done = [i for i in gold if len(raw.get(i, {})) == 2]
        sf = sum(raw[i][r] is None for i in done for r in (1, 2))
        print(f"\narm {arm}: complete {len(done)}/{len(pack)} schema_fail {sf}/{2 * len(done)}")
        for name, mods in MODS.items():
            agree = sum(fire(raw[i][1], mods) == fire(raw[i][2], mods) for i in done)
            print(f"  {name}: run agreement on the maker fire {agree}/{len(done)}")
            for r in (1, 2):
                got = {i: fire(raw[i][r], mods) for i in done}
                hit = [i for i in pos if got.get(i) == KIND[gold[i][0]]]
                groups = " ".join(f"{m}={sum(1 for i in hit if gold[i][1] == m)}/{sum(1 for i in pos if gold[i][1] == m)}"
                                  for m in ("firm", "want", "must"))
                ff = [i for i in neg if got.get(i)]
                print(f"    run{r}: recall {len(hit)}/{len(pos)} ({groups}) false fires {len(ff)} {ff}")
        for i in pos:
            f = raw.get(i, {}).get(1)
            if f:
                print(f"    {i} {gold[i][1]:5} -> {f['action_kind']} | {f['modality']} | {f['figure']} | {f['sure']}")
    rp = R / "rest/frames_B.jsonl"
    if rp.exists():
        raw = load(rp)
        total = len(json.load(open(R / "rest_pool.json", encoding="utf-8")))
        for name, mods in MODS.items():
            print(f"\nrest pool arm B, {name}: read {len(raw)}/{total}, maker fires",
                  [i for i, v in raw.items() if fire(v.get(1), mods)])
        print("rest schema_fail", sum(v.get(1) is None for v in raw.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()


def after_reading():
    """Exploratory, not pre-registered: the plan 4.1 nomination gate, and the word trigger AND frame together."""
    sys.path.insert(0, str(R.parents[2]))
    from core import literal_will as lw
    ops = sorted(set(o.strip() for o in lw._volition_openers()))

    def nominated(t):
        t = t.lower().replace("’", "'")
        return any(re.search(r"(?<![\w-])" + re.escape(o) + r"(?![\w'-])", t) for o in ops)

    pack = json.load(open(R / "heldout_pack.json", encoding="utf-8"))
    rest = json.load(open(R / "rest_pool.json", encoding="utf-8"))
    lab = {k: v for k, v in json.load(open(R / "claude_labels.json", encoding="utf-8")).items() if k[0] != "_"}
    rl = json.load(open(R / "claude_rest_labels.json", encoding="utf-8"))
    print("\nEXPLORATORY")
    rraw = load(R / "rest/frames_B.jsonl")
    fired = [p for p in rest if fire(rraw.get(p["id"], {}).get(1), MODS["I will only"])]
    false = [p for p in fired if p["id"] not in rl["real"] + rl["unsure"]]
    nom = [p for p in rest if nominated(p["text"])]
    print(f"rest, I will only: fires {len(fired)} of {len(rest)} read, false {len(false)}; with the 4.1 opener gate: "
          f"nominated {len(nom)}, fires {sum(p in nom for p in fired)}, false {sum(p in nom for p in false)}")
    for arm in ("B", "B2"):
        raw = load(R / f"frames_{arm}.jsonl")
        for name, mods in MODS.items():
            for gate, keep in (("opener gate", lambda p: nominated(p["text"])), ("word trigger AND frame", lambda p: p["g"])):
                for r in (1, 2):
                    got = [p["id"] for p in pack if keep(p) and fire(raw.get(p["id"], {}).get(r), mods)]
                    hit = sum(1 for i in got if i in lab and lab[i][0] in KIND)
                    ff = sum(1 for i in got if i not in lab)
                    print(f"  {arm} {name} | {gate} | run{r}: recall {hit}/13 false {ff}")
    mm = [p for p in pack if p["g"] == "draw" and re.search(r"\bI (?:must|need to|have to|should|ought to)\b", p["text"])]
    print("draw-word sentences with I must / need to / should:", len(mm), "of which making wills:",
          sum(1 for p in mm if lab.get(p["id"], ["none"])[0] == "picture"), [p["id"] for p in mm])


if __name__ == "__main__":
    after_reading()
