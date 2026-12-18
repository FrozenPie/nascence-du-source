"""J-3328 analyse: reads docs/lab/J-3328_data/votes_whole.jsonl (+ pairs.json, whole answers from nascence.db mode=ro),
writes docs/lab/J-3328_data/analysis_whole.json. analysis.json / calls.jsonl are the older pass on cut answers."""
from __future__ import annotations
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
import json, random, re, statistics as st
from t5_control_arm_judge import D, KEYS, load_pairs, open_work, votes_by_key

ENV = re.compile(r"\b(?:tides?|wind|rain|fire|shore|garden|air|light|shadows?|stones?|sea|river|birds?|grass|sky|embers?|surroundings?|environment|hearth|mud|water|waves?|salt|cold|warm|smell|sound|window|breeze|moss|clay|leaves|trees?|ground|earth|sun|moon|dusk|dawn|rhythm)\b", re.I)


def boot(xs, n=10000):
    if not xs:
        return None
    rng = random.Random(1)
    m = sorted(sum(rng.choices(xs, k=len(xs))) / len(xs) for _ in range(n))
    return [round(m[int(.025 * n)], 3), round(m[int(.975 * n)], 3)]


def rate(xs):
    return round(sum(xs) / len(xs), 3) if xs else None


def main():
    seq, first = load_pairs()
    out = {}
    for key in KEYS:
        v = votes_by_key(key)
        unresolved = sum(1 for _ in open_work(seq, key))
        for kind in ("real", "null"):
            pairs = [p for p in seq if p["kind"] == kind]
            both = flips = 0
            stable, falcon_pref, longer, xrate = [], [], [], []
            for p in pairs:
                f = [v.get((p["id"], o, "falcon3")) for o in (0, 1)]
                if None in f or f[0]["v"] is None or f[1]["v"] is None:
                    continue
                both += 1
                xrate += [int(f[0]["v"]), int(f[1]["v"])]
                if f[0]["v"] == f[1]["v"]:
                    continue
                flips += 1
                anchor = int(f[0]["v"] == f[0]["x_is_rec"])  # 1: the anchor ('rec') arm preferred in both orders
                falcon_pref.append(anchor)
                la, lc = len(p["rec"]["a"]), len(p["ctl"]["a"])
                if la != lc:
                    longer.append(int((la > lc) == bool(anchor)))
                m = [v.get((p["id"], o, "mixtral")) for o in (0, 1)]
                if None not in m and m[0]["v"] == f[0]["v"] and m[1]["v"] == f[1]["v"]:
                    stable.append(anchor)
            out[f"{kind}:{key}"] = {
                "pairs": len(pairs), "falcon_both_orders": both, "falcon_position_free": flips,
                "stable_two_seat": len(stable), "pref_for_anchor": rate(stable), "ci95": boot(stable),
                "falcon_X_chosen_rate": rate(xrate),
                "falcon_only_pref_for_anchor_NOT_REGISTERED": rate(falcon_pref), "falcon_only_ci95": boot(falcon_pref),
                "falcon_only_prefers_longer": rate(longer)}
        out[f"unresolved_mixtral_calls:{key}"] = unresolved
    for kind in ("real", "null"):
        pairs = [p for p in seq if p["kind"] == kind]
        sec = {}
        for name, fn in (("env_words", lambda s: len(ENV.findall(s["a"]))), ("length_chars", lambda s: len(s["a"])),
                         ("env_words_first350_as_J3179", lambda s: s["env"]),
                         ("opener_shared", lambda s: int(s["opener_shared"])),
                         ("cos_prev20_first350", lambda s: s["cos_prev20"])):
            d = [fn(p["rec"]) - fn(p["ctl"]) for p in pairs
                 if not (name.startswith("cos") and (p["rec"][name[:10]] is None or p["ctl"][name[:10]] is None))]
            sec[name] = {"n": len(d), "mean_delta_anchor_minus_partner": round(st.mean(d), 4), "ci95": boot(d)}
        sec["pairs_sharing_opener"] = sum(p["rec"]["opener"] == p["ctl"]["opener"] for p in pairs)
        out[f"secondary:{kind}"] = sec
    json.dump(out, open(D / "analysis_whole.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
