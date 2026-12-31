"""J-6113: Phase 4a re-test of the night pair reading. The cuts_against wording fixed or dropped, IN THIS LAB PROMPT ONLY,
against same-topic hard negatives. core/night_pair_read.py is not touched; nothing from core is imported; the memory store
is opened read-only (via the J-5909 script). Writes only under docs/lab/J-6113_data/. Needs the hot lane on :11433.

Subcommands: prereg, run, measure, against (print the linked cuts_against pairs for judging, without the variant).
"""
import collections
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import night_pair_read_j5909 as N
import record_built_p0_j5952 as P
import record_built_p0b_j6021 as Q

OUT = N.ROOT / "docs" / "lab" / "J-6113_data"

OLD_LINE = ("cuts_against: the passage gives me a reason to doubt the claim, or counts against what the question "
            "assumes.\n")
FIXED_LINE = ("cuts_against: the passage says something about the very same subject, time and case as what I am "
              "holding, and it denies it. A passage about a different time, place, thing or emphasis does not cut "
              "against it.\n")
OTHER_LINE = "bears_other: the passage bears on it in some other way (I say how).\n"
OTHER_DROPPED = "bears_other: the passage bears on it in some other way, or counts against it (I say how).\n"


def system(variant):
    s = N.SYSTEM
    assert OLD_LINE in s and OTHER_LINE in s
    if variant == "fixed":
        return s.replace(OLD_LINE, FIXED_LINE)
    if variant == "dropped":
        s = s.replace(OLD_LINE, "").replace(OTHER_LINE, OTHER_DROPPED).replace("|cuts_against", "")
        assert "cuts_against" not in s
    return s


# Same subject as the passage, nothing in the passage settles it. Written by Claude from the passage, before any run.
BUILT = {
    "c4da467b": [
        "The Pharisees punished thieves more severely in the generation after Jesus than in the generation before",
        "Roman law let a starving slave take bread from their master without any penalty",
        "Judge Hale sat on more trials for sheep-stealing than any other judge of his time",
        "The Deuteronomy rule about eating in a neighbour's vineyard was enforced by the courts of medieval Scotland",
        "French law in the 1820s treated hunger as a full defence to a charge of theft",
        "The poor-rates in Herefordshire doubled between 1815 and 1826",
        "Sabbath-breaking was prosecuted more often than theft in seventeenth century England",
        "Parliament extended the right of breaking open chests at sea to soldiers on the march",
        "Judge Hale changed his mind about necessity and theft in the last years of his life",
        "Gleaning after the harvest was a customary right of widows in English parishes",
    ],
    "2d6842d8": [
        "The relief given by monasteries before the Reformation was larger in the north of England than in the south",
        "Scotland passed its own poor law in Elizabeth's time with the same effect as the Act of 1601",
        "The overseers of the poor appointed under the Act of 1601 were paid a salary out of the rate",
        "Blackstone wrote his Commentaries in order to oppose the Reformation",
        "In the twelfth year of Richard the Second, Parliament also forbade labourers to leave their own district",
        "The canons of Elfric were written for priests who could not read Latin",
        "The Mirrour of Justices was translated into French in the eighteenth century",
        "Queen Mary tried to bring back the convents as places for relieving the poor",
        "The poor-rate fell mainly on tenant farmers rather than on the owners of the land",
        "Parish relief in the 1820s was paid more often in bread than in money",
    ],
}

PREREG = {
    "stated_before_run": True,
    "variants": {"old": "live wording", "fixed": FIXED_LINE.strip(), "dropped": "no cuts_against label"},
    "bar": {
        "K1_plan_4a": "linked 100: supports share below 0.80",
        "K2_plan_4a": "20 hand pairs: bears/does-not-bear agreement at least 18 (similarity threshold got 17)",
        "H1_hard_negatives": "supports + cuts_against on the same-topic hard negatives at most 0.10 of them",
        "P1_planted_reversals": "label kept: at least 6 of 7 read cuts_against; dropped: at least 6 of 7 read bears_other",
        "P2_against_precision": "label kept: of linked pairs read cuts_against, at least 2 in 3 real by Claude read "
                                "(contested counts as not real)",
        "E_errors": "parse failures at most 0.02 of rows",
    },
    "rule": "keep 'fixed' if it passes all; else drop the label if 'dropped' passes all; else neither passes",
}


def jl(p):
    return N.jl(p) if p.exists() else []


def items():
    """id -> (passage, hyp, group)"""
    H = N.hypotheses()
    out, texts = {}, {}

    def text(a):
        if a not in texts:
            texts[a] = N.arrival_text(a)
        return texts[a]

    hand = json.loads((P.OUT / "hand_labels.json").read_text(encoding="utf-8"))
    for p in P.all_pairs():
        pid = p["pid"]
        if pid.startswith("HN"):
            group = "hard" if hand[pid] == "does_not_bear" else "hn_bearing"
        else:
            group = "control" if p["control"] else "linked"
        out[pid] = (text(p["a"]), H[p["h"]]["q"], group)
    arrs = {p["a"][:8]: p["a"] for p in P.all_pairs()}
    for short, claims in BUILT.items():
        for i, c in enumerate(claims):
            out["B%s_%d" % (short, i)] = (text(arrs[short]), c, "hard")
    for pid, c in Q.PLANTED.items():
        out["N" + pid] = (out[pid][0], c, "planted")
    return out


def prereg():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "prereg.json").write_text(json.dumps(dict(PREREG, built_hard_negatives=BUILT), indent=1), encoding="utf-8")
    c = collections.Counter(v[2] for v in items().values())
    print(dict(c))


def run():
    path = OUT / "readings.jsonl"
    done = {(r["pid"], r["variant"], r["seed"]) for r in jl(path)}
    it = items()
    hand20 = {k for k in json.loads((P.OUT / "hand_labels.json").read_text(encoding="utf-8")) if k.startswith("S")}
    again = [k for k, v in it.items() if v[2] in ("hard", "planted") or k in hand20]
    todo = [(pid, v, 5909) for pid in it for v in ("fixed", "dropped", "old")]
    todo += [(pid, v, 5910) for pid in again for v in ("fixed", "dropped", "old")]
    todo = [t for t in todo if t not in done]
    print("to read", len(todo), flush=True)
    for n, (pid, variant, seed) in enumerate(todo):
        passage, hyp, group = it[pid]
        sysm, user = system(variant), N.USER.format(passage=passage, hyp=hyp)
        ntok = len(N.post("/tokenize", {"content": sysm + "\n" + user})["tokens"])
        row = {"pid": pid, "variant": variant, "seed": seed, "group": group}
        if ntok + N.MAX_TOKENS + 64 > N.NUM_CTX:
            row["skipped"] = "over window"
        else:
            t0 = time.time()
            res = N.post("/v1/chat/completions", {
                "messages": [{"role": "system", "content": sysm}, {"role": "user", "content": user}],
                "temperature": 0.2, "seed": seed, "max_tokens": N.MAX_TOKENS,
                "chat_template_kwargs": {"enable_thinking": False}})
            raw = res["choices"][0]["message"].get("content")
            parsed, err = N.parse(raw)
            if parsed and variant == "dropped" and parsed["relation"] == "cuts_against":
                parsed, err = None, "dropped label returned"
            row.update(parsed or {"parse_error": err, "raw": raw}, seconds=round(time.time() - t0, 2))
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if n % 50 == 0:
            print(n, row.get("seconds"), flush=True)
    print("done", flush=True)


def measure():
    rows = jl(OUT / "readings.jsonl")
    hand = json.loads((P.OUT / "hand_labels.json").read_text(encoding="utf-8"))
    out = {}
    for v in ("old", "fixed", "dropped"):
        for seed in (5909, 5910):
            rs = {r["pid"]: r for r in rows if r["variant"] == v and r["seed"] == seed}
            if not rs:
                continue
            m = {"rows": len(rs), "errors": sum(1 for r in rs.values() if not r.get("relation"))}
            for g in ("linked", "control", "hard", "hn_bearing", "planted"):
                c = collections.Counter(r.get("relation") for r in rs.values() if r["group"] == g)
                if c:
                    m[g] = dict(c, n=sum(c.values()))
            h = [k for k in hand if k.startswith("S") and rs.get(k, {}).get("relation")]
            m["hand20_bears_agree"] = "%d/%d" % (sum(
                (rs[k]["relation"] == "does_not_bear") == (hand[k] == "does_not_bear") for k in h), len(h))
            m["hard_polar"] = sorted(k for k, r in rs.items()
                                     if r["group"] == "hard" and r.get("relation") in ("supports", "cuts_against"))
            m["linked_against"] = sorted(k for k, r in rs.items()
                                         if r["group"] == "linked" and r.get("relation") == "cuts_against")
            out["%s_%d" % (v, seed)] = m
    (OUT / "measures.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, m in out.items():
        print(k, json.dumps(m))


def against():
    rows = jl(OUT / "readings.jsonl")
    ids = sorted({r["pid"] for r in rows if r["group"] in ("linked", "hard") and r.get("relation") == "cuts_against"})
    it = items()
    for pid in ids:
        print("=== %s\nCLAIM: %s\nPASSAGE: %s\n" % (pid, it[pid][1], " ".join(it[pid][0].split())))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"prereg": prereg, "run": run, "measure": measure, "against": against}[sys.argv[1]]()
