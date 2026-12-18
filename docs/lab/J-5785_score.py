"""J-5785: falcon arms scoreboard (whole-claim run voice_whole.jsonl against the first run voice.jsonl)."""
import json, sys, collections
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).parent / "J-5785_data"
load = lambda f: {(r["arm"], r["n"]): r for r in map(json.loads, (D / f).read_text(encoding="utf-8").splitlines())}
new, old = load("voice_whole.jsonl"), load("voice.jsonl")
for arm in ("real", "control"):
    print(arm, dict(collections.Counter(new[arm, n]["out"].get("answer") for n in range(40))))
pair = [(new["real", n]["panel"], new["real", n]["out"].get("answer")) for n in range(40)]
print("agree with panel", sum(p == a for p, a in pair if a != "cannot_tell"), "of", sum(a != "cannot_tell" for _, a in pair),
      "| panel no->yes", sum(p == "no" and a == "yes" for p, a in pair), "yes->no", sum(p == "yes" and a == "no" for p, a in pair))
nos = [n for n in range(40) if new["real", n]["out"].get("answer") == "no"]
onos = [n for n in range(40) if old["real", n]["out"].get("answer") == "no"]
print("real nos", nos, "\nfirst run nos", onos)
print("new or changed-reason nos", [n for n in nos if old["real", n]["out"] != new["real", n]["out"]])


def followup():
    """Uptake of each reason's own words (words absent from the prompt without it), and arm distance vs seed noise."""
    import re, itertools
    P = {(p["n"], p["ctx"], p["arm"]): p for p in json.loads((D / "followup_prompts.json").read_text(encoding="utf-8"))}
    R = {(r["n"], r["ctx"], r["arm"], r["rep"]): r for r in map(json.loads, (D / "followup.jsonl").read_text(encoding="utf-8").splitlines())}
    W = lambda t: {w for w in re.findall(r"[a-z]{5,}", (t or "").lower())}
    T = lambda k: " ".join(str(R[k]["out"].get(f, "")) for f in ("thought", "state", "done_when"))
    ns = sorted({k[0] for k in P})
    for ctx in ("full", "alone"):
        up = collections.defaultdict(list)
        for n in ns:
            base = W(P[n, ctx, "bare"]["user"])
            mine, theirs = W(P[n, ctx, "real"]["reason"]) - base, W(P[n, ctx, "unrelated"]["reason"]) - base
            for arm in ("real", "unrelated", "bare"):
                for rep in range(3):
                    out = W(T((n, ctx, arm, rep)))
                    up[arm, "real-reason words"].append(len(out & mine))
                    up[arm, "other-reason words"].append(len(out & theirs))
        print(ctx, {f"{a}|{b}": round(sum(v) / len(v), 2) for (a, b), v in sorted(up.items())})
        J = lambda a, b: len(W(a) & W(b)) / max(1, len(W(a) | W(b)))
        dist = collections.defaultdict(list)
        for n in ns:
            for a, b in itertools.combinations_with_replacement(("real", "unrelated", "bare"), 2):
                for i in range(3):
                    for j in range(3):
                        if a != b or i < j:
                            dist[a + "~" + b].append(J(T((n, ctx, a, i)), T((n, ctx, b, j))))
        print(ctx, "word overlap", {k: round(sum(v) / len(v), 3) for k, v in dist.items()})
        for arm in ("real", "unrelated", "bare"):
            o = [R[n, ctx, arm, i]["out"] for n in ns for i in range(3)]
            print(ctx, arm, "settled", dict(collections.Counter(str(x.get("settled", "")) for x in o)),
                  "unresolved", sum(bool(x.get("unresolved")) for x in o), "of", len(o))


if (D / "followup.jsonl").exists():
    followup()


def blind():
    """Claude's blind grade of 192 outputs (all 'alone', rep 0 of 'full'; arm hidden while grading).
    K = says what was found does not (fully) answer it; P = says it does settle/confirm it; else neither."""
    k = json.loads((D / "blind_key.json").read_text())
    K = [11, 30, 33, 34, 37, 40, 45, 53, 74, 94, 96, 100, 103, 110, 117, 120, 123, 125, 134, 135, 140, 142, 147,
         163, 165, 166, 186, 191]
    P = [15, 43, 78, 150, 172, 174, 175]
    tab = collections.defaultdict(collections.Counter)
    for i, (n, ctx, arm, rep) in ((int(a), b) for a, b in k.items()):
        tab[ctx, arm]["K" if i in K else "P" if i in P else "-"] += 1
    for key in sorted(tab):
        print("blind", key, dict(tab[key]), "of", sum(tab[key].values()))


if (D / "blind_key.json").exists():
    blind()
