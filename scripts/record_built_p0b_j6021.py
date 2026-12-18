"""J-6021: follow-up to J-5952 (record-built prompts P0). 26B second reader on the 35 hand labels, and a wording
change for the false "against" answers.

Lab only. Reads data/ read-only through the J-5952 helpers (which use the J-5909 ones); writes only under
docs/lab/J-6021_data/. Texts go into every prompt whole. Rows are appended as they arrive and a rerun resumes.
Subcommands: run {hot|26b}, measure.
"""
import collections, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import record_built_p0_j5952 as P

OUT = ROOT / "docs" / "lab" / "J-6021_data"
SERVERS = {"hot": "http://127.0.0.1:11433", "26b": "http://127.0.0.1:11442"}

OLD_AGAINST = P.GLOSS["against"]
NEW_AGAINST = ("A and B cannot both be right about the same thing: A says something about the very subject, time and "
               "case that B speaks of, and it denies what B claims. If the clash only shows after a step I add myself "
               "(a different time, place, object or emphasis, or something I infer that A would imply), it is not against")

# Planted positives: the reverse of a claim the hand read marked "supports", so the true answer is "against".
# S39 is left out (its passage speaks of a different century from its claim).
PLANTED = {
    "S96": "Blackstone quoted the text of King Solomon faithfully as Hale gave it, altering nothing, and nothing in it was bent to justify the severity of crown-lawyers",
    "S32": "The value of a laborer's day is determined by the nominal wage paid in money, whatever quantity of food that wage can purchase",
    "S114": "In late 14th century England the 'poorer sort' did not eat beef, pork, mutton or veal, because a day's wage was far too small to buy such meat",
    "S109": "The starving man has no right at all to take food, drink, or clothing from another; the law of nature grants no such right and self-preservation is no ground for one",
    "S105": "Poverty in England is an inevitable condition of humanity, and the Government is in no way at fault for the misery of the people",
    "HN10": "Civil society is founded on no principle that lets the indigent demand anything from the more opulent part of the community; what they receive is voluntary charity and never a right",
    "HN12": "Extreme necessity gives a man no licence to take another's goods; temporal possessions remain private property however great the need",
}
# Linked pairs the hot lane answered "against" in J-5952 (R run 1) that carry no hand label.
AGAINST_EXTRA = ["S14", "S34", "S35", "S61", "S74", "S79", "S104"]
# Second read of the J-5952 "against" pairs, by Claude (Sonnet 5.5) in this job, NOT blind (the model answers were
# on screen) and from the passages' relevant sentences for most of them. real / not / contested.
SECOND_READ_AGAINST = {"S14": "not", "S22": "not", "S39": "not", "S104": "not", "S114": "not",
                       "S79": "real", "S35": "real", "S61": "contested", "S34": "contested", "S74": "contested"}


def items():
    H = P.N.hypotheses()
    out = {}
    for p in P.all_pairs():
        out[p["pid"]] = (P.N.arrival_text(p["a"]), H[p["h"]]["q"])
    for pid, text in PLANTED.items():
        out["N" + pid] = (out[pid][0], text)
    return out


def one(lane, wording, seed, pid, passage, hyp, reg):
    P.GLOSS["against"] = {"old": OLD_AGAINST, "new": NEW_AGAINST}[wording]
    system, user = P.render_prompt(reg, {"body": {"text": passage}}, {"body": {"text": hyp}})
    body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.2, "seed": seed, "max_tokens": P.MAX_TOKENS,
            "chat_template_kwargs": {"enable_thinking": False}}
    if lane == "26b":
        words = P.vocabulary(reg)
        body["response_format"] = {"type": "json_object", "schema": {
            "type": "object", "properties": {"verdict": {"type": "string", "enum": words}, "why": {"type": "string"}},
            "required": ["verdict", "why"], "additionalProperties": False}}
    t0 = time.time()
    res = P.post("/v1/chat/completions", body, SERVERS[lane])
    ch = res["choices"][0]
    raw = ch["message"].get("content") or ""
    row = {"pid": pid, "lane": lane, "wording": wording, "seed": seed, "seconds": round(time.time() - t0, 3),
           "finish": ch.get("finish_reason"), "usage": res.get("usage"), "raw": raw}
    if lane == "26b":
        try:
            o = json.loads(raw)
            assert o["verdict"] in P.vocabulary(reg) and str(o["why"]).strip()
            row.update(verdict=o["verdict"], why=o["why"])
        except Exception as exc:
            row["parse_error"] = "%s: %s" % (type(exc).__name__, exc)
    else:
        parsed, err = P.parse_r(raw, reg)
        row.update(parsed or {"parse_error": err})
    return row


def plan(lane):
    """Ordered list of (wording, seed, pids). The first block is the one the job asks for first."""
    hand = list(P.hand())
    planted = ["N" + k for k in PLANTED]
    everything = [p["pid"] for p in P.all_pairs()]
    if lane == "26b":
        return [("old", 5909, hand), ("new", 5909, hand), ("old", 5909, AGAINST_EXTRA + planted),
                ("new", 5909, AGAINST_EXTRA + planted), ("old", 5910, hand), ("new", 5910, hand)]
    return [("old", 5909, planted), ("old", 5910, planted), ("new", 5909, planted + everything),
            ("new", 5910, planted + everything)]


def run(lane):
    OUT.mkdir(parents=True, exist_ok=True)
    reg = P.registry()
    texts = items()
    with P.urllib.request.urlopen(SERVERS[lane] + "/props", timeout=30) as r:
        model = Path(json.loads(r.read())["model_path"]).name
    for wording, seed, pids in plan(lane):
        f = OUT / ("raw_%s_%s_%d.jsonl" % (lane, wording, seed))
        done = {r["pid"] for r in P.N.jl(f)} if f.exists() else set()
        for pid in pids:
            if pid in done:
                continue
            row = one(lane, wording, seed, pid, *texts[pid], reg)
            row["model"] = model
            with open(f, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(wording, seed, pid, row["seconds"], row.get("verdict") or row.get("parse_error"), flush=True)


def cls(row):
    return P.COARSE[row.get("verdict") or "unreadable"]


def measure():
    hand = P.hand()
    runs = {}
    for f in sorted(OUT.glob("raw_*.jsonl")):
        runs[f.stem[4:]] = {r["pid"]: r for r in P.N.jl(f)}
    for tag in ("r1", "r2"):
        src = ROOT / "docs" / "lab" / "J-5952_data" / ("raw_R_%s.jsonl" % tag)
        runs["hot_old_J5952_%s" % tag] = {r["pid"]: r for r in P.N.jl(src)}
    linked = [p["pid"] for p in P.all_pairs() if p["pid"].startswith("S") and not p["control"]]
    control = [p["pid"] for p in P.all_pairs() if p["control"]]
    out = {"hand_n": len(hand), "runs": {}, "agreement_on_35": {}}
    for k, rows in runs.items():
        lab = [p for p in hand if p in rows]
        m = {"rows": len(rows), "parse_errors": sum(1 for r in rows.values() if "parse_error" in r),
             "finish_length": sum(1 for r in rows.values() if r.get("finish") == "length"),
             "sec_mean": round(sum(r["seconds"] for r in rows.values() if "seconds" in r) / max(1, len(rows)), 2),
             "hand_n": len(lab),
             "exact_vs_hand": sum(1 for p in lab if cls(rows[p]) == P.COARSE[hand[p]]),
             "bears_vs_hand": sum(1 for p in lab if (cls(rows[p]) in "SAP") == (P.COARSE[hand[p]] in "SAP")),
             "dist_on_35": dict(collections.Counter(cls(rows[p]) for p in lab)),
             "against_on_35": sorted(p for p in lab if cls(rows[p]) == "A")}
        pl = ["N" + i for i in PLANTED if "N" + i in rows]
        if pl:
            m["planted_against_caught"] = "%d/%d" % (sum(1 for p in pl if cls(rows[p]) == "A"), len(pl))
            m["planted_classes"] = {p: cls(rows[p]) for p in pl}
        have = [p for p in linked if p in rows]
        if len(have) == len(linked):
            m["linked_dist"] = dict(collections.Counter(cls(rows[p]) for p in have))
            m["linked_against"] = [p for p in have if cls(rows[p]) == "A"]
            m["control_N"] = "%d/%d" % (sum(1 for p in control if cls(rows[p]) == "N"), len(control))
        sr = [p for p in SECOND_READ_AGAINST if p in rows]
        m["second_read_against"] = {v: "%d/%d" % (sum(1 for p in sr if SECOND_READ_AGAINST[p] == v and cls(rows[p]) == "A"),
                                                  sum(1 for p in sr if SECOND_READ_AGAINST[p] == v))
                                    for v in ("real", "contested", "not")}
        out["runs"][k] = m
    keys = sorted(runs)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            c = [p for p in hand if p in runs[a] and p in runs[b]]
            if c:
                out["agreement_on_35"]["%s|%s" % (a, b)] = "%d/%d exact, %d/%d bears" % (
                    sum(1 for p in c if cls(runs[a][p]) == cls(runs[b][p])), len(c),
                    sum(1 for p in c if (cls(runs[a][p]) in "SAP") == (cls(runs[b][p]) in "SAP")), len(c))
    (OUT / "measures.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "run":
        sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
        import core.memory.store  # noqa: F401  (core before lab_env)
        from lab_env import isolate
        with isolate(db="empty"):
            run(args[0])
    else:
        measure()
