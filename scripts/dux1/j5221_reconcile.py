"""J-5221: moment-key reconciliation over the SAME pairs. Read-only on COPIES (argument = folder holding copies of nascence.db(+wal,shm) and
moments.jsonl). No core import, no model call, stored vectors only. Writes docs/lab/J-5221_data/reconcile_result.json and prints counts only.
Pair sets (moment side = a moments.jsonl row, fragment side = a memory_fragments row):
  OWN    fragment.own_moment_ts  -> moment with that exact ts (round 3, as Phase 0c)       (16,207 expected)
  MTS    fragment.moment_ts      -> moment with that exact ts                              (28,947 expected)
  PREFIX the J-5203 prefix-join matched pairs (rule re-implemented exactly as scripts/dux1/j5209_candlayer.py)  (77,799 expected)
Usage: python j5221_reconcile.py W"""
import bisect, collections, json, os, re, sqlite3, sys, unicodedata
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
W = sys.argv[1]
FLOOR, CUT, TIME_AGREE = 20, 220, 120.0


def norm(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\s+", " ", s).strip()


# ---------------- load
mts, mth, memb, mlevel, mval = [], [], [], [], []
with open(os.path.join(W, "moments.jsonl"), encoding="utf-8", newline="") as f:
    for l in f:
        d = json.loads(l)
        mts.append(d["ts"]); mth.append(d.get("thought", "") or "")
        e = d.get("emb"); memb.append(np.asarray(e, dtype=np.float32) if e else None)
        mlevel.append(d.get("level")); mval.append((d.get("affect") or {}).get("valence"))
c = sqlite3.connect("file:%s?mode=ro" % os.path.join(W, "nascence.db").replace("\\", "/"), uri=True)
fid, fts, fct, fori, femb, fown, fmts, flevel, fval = [], [], [], [], [], [], [], [], []
for a, b, cc, o, e, own, mt, lv, va in c.execute(
        "select f.fragment_id,f.timestamp,f.content,f.origin,f.embedding,fc.own_moment_ts,fc.moment_ts,fc.level,fc.valence "
        "from memory_fragments f left join fragment_context fc using(fragment_id)"):
    fid.append(a); fts.append(b); fct.append(cc or ""); fori.append(o)
    femb.append(np.frombuffer(e, dtype=np.float32) if e else None); fown.append(own); fmts.append(mt); flevel.append(lv); fval.append(va)
c.close()
NM, NF = len(mts), len(fid)
mn = [norm(t) for t in mth]; fn = [norm(t) for t in fct]
mraw = [len(t) for t in mth]
by_ts = collections.defaultdict(list)
for i, t in enumerate(mts):
    by_ts[round(t, 3)].append(i)
R = {"moments": NM, "fragments": NF}

# ---------------- pair sets
def keyed_pairs(col):
    out = []; unresolved = 0
    for k in range(NF):
        v = col[k]
        if v is None:
            continue
        idx = by_ts.get(round(v, 3))
        if idx and len(idx) == 1:
            out.append((k, idx[0]))
        else:
            unresolved += 1
    return out, unresolved


OWN, own_unres = keyed_pairs(fown)
MTS, mts_unres = keyed_pairs(fmts)
R["OWN_pairs"] = len(OWN); R["OWN_unresolved"] = own_unres
R["MTS_pairs"] = len(MTS); R["MTS_unresolved"] = mts_unres
R["OWN_distinct_moments"] = len({m for _, m in OWN}); R["OWN_distinct_fragments"] = len({k for k, _ in OWN})
R["MTS_distinct_moments"] = len({m for _, m in MTS}); R["MTS_distinct_fragments"] = len({k for k, _ in MTS})

# prefix join (J-5203 rule, as j5209_candlayer.py)
idxf = collections.defaultdict(list)
for k, t in enumerate(fn):
    if len(t) >= FLOOR:
        idxf[t[:FLOOR]].append(k)
cand = {}
for i, m in enumerate(mn):
    if len(m) < FLOOR:
        continue
    cut = mraw[i] == CUT
    cand[i] = [k for k in idxf.get(m[:FLOOR], ()) if fn[k] == m or (cut and fn[k].startswith(m))]
claim = collections.Counter(k for v in cand.values() for k in v)
mclass = {}; PREFIX = []
for i in range(NM):
    if len(mn[i]) < FLOOR:
        mclass[i] = "below_floor"; continue
    v = cand[i]
    if not v: mclass[i] = "no_match"
    elif len(v) > 1: mclass[i] = "ambig_forward"
    elif claim[v[0]] > 1: mclass[i] = "ambig_reverse"
    elif abs(fts[v[0]] - mts[i]) > TIME_AGREE: mclass[i] = "time_conflict"
    else:
        mclass[i] = "matched"; PREFIX.append((v[0], i))
R["PREFIX_classes_all_moments"] = dict(collections.Counter(mclass.values()))
R["PREFIX_pairs"] = len(PREFIX)
own_set = set(OWN)
PREFIX_own = [p for p in PREFIX if p in own_set]
PREFIX_beyond = [p for p in PREFIX if p not in own_set]
R["PREFIX_pairs_also_in_OWN"] = len(PREFIX_own); R["PREFIX_pairs_beyond_OWN"] = len(PREFIX_beyond)
own_frag_to_m = dict(OWN)
R["PREFIX_beyond_whose_fragment_has_an_own_key_to_ANOTHER_moment"] = sum(1 for k, i in PREFIX_beyond if k in own_frag_to_m and own_frag_to_m[k] != i)
R["PREFIX_pairs_whose_fragment_has_own_key_to_another_moment_all"] = sum(1 for k, i in PREFIX if k in own_frag_to_m and own_frag_to_m[k] != i)

# ---------------- per-pair flags
mdupe = collections.Counter(mn[i] for i in range(NM) if len(mn[i]) >= FLOOR)
fdupe = collections.Counter(fn[k] for k in range(NF) if len(fn[k]) >= FLOOR)
mhead = collections.Counter(mn[i][:FLOOR] for i in range(NM) if len(mn[i]) >= FLOOR)


def cmpvec(a, b):
    if a is None or b is None or a.shape != b.shape:
        return "missing"
    return "bit" if np.array_equal(a, b) else "diff"


def text_class(k, i):
    t, f = mth[i], fct[k]
    if t.strip() == f.strip(): return "1_strict_equal(strip)"
    if mn[i] == fn[k]: return "2_equal_after_whitespace_normalisation_only"
    if fn[k].startswith(mn[i]):
        return "3_true_prefix_raw_len_220" if mraw[i] == CUT else "4_true_prefix_raw_len_not_220"
    return "5_neither_equal_nor_prefix"


def tabulate(name, pairs):
    n = len(pairs)
    T = collections.Counter(); E = collections.Counter(); X = collections.Counter(); J5209 = collections.Counter()
    cos = []; gaps = []; lvl_eq = lvl_n = val_eq = val_n = 0
    dup = collections.Counter(); origin = collections.Counter()
    for k, i in pairs:
        tc = text_class(k, i); ev = cmpvec(memb[i], femb[k])
        T[tc] += 1; E[ev] += 1; X[(tc, ev)] += 1
        origin[fori[k]] += 1
        # J-5209 text test: norm equal, or moment text >= 20 chars and fragment starts with it (no 220 check)
        J5209["pass_equal" if fn[k] == mn[i] else ("pass_prefix_only" if (len(mn[i]) >= FLOOR and fn[k].startswith(mn[i])) else "fail")] += 1
        if ev == "diff":
            a, b = memb[i], femb[k]
            cos.append(float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)))
        gaps.append(abs(fts[k] - mts[i]))
        if flevel[k] is not None and mlevel[i] is not None:
            lvl_n += 1; lvl_eq += int(abs(flevel[k] - mlevel[i]) < 1e-6)
        if fval[k] is not None and mval[i] is not None:
            val_n += 1; val_eq += int(abs(fval[k] - mval[i]) < 1e-6)
        if mdupe.get(mn[i], 0) > 1: dup["moment_text_shared_by_2plus_moments"] += 1
        if fdupe.get(fn[k], 0) > 1: dup["fragment_text_shared_by_2plus_fragments"] += 1
        if len(mn[i]) >= FLOOR and mhead[mn[i][:FLOOR]] > 1: dup["moment_first20_shared_by_2plus_moments"] += 1
        if len(mn[i]) < FLOOR: dup["moment_text_below_20_chars"] += 1
        if mraw[i] == CUT: dup["moment_raw_len_exactly_220"] += 1
        if mclass[i] != "matched": dup["prefix_rule_class_" + mclass[i]] += 1
    g = np.array(gaps) if gaps else np.zeros(1)
    return {"pairs": n,
            "text_class": dict(sorted(T.items())), "embedding": dict(E), "text_class_x_embedding": {"%s|%s" % kk: v for kk, v in sorted(X.items())},
            "J5209_text_test": dict(J5209),
            "non_bit_identical_cosine": ({"n": len(cos), "median": float(np.median(cos)), "p01": float(np.percentile(cos, 1)), "min": float(min(cos)), "max": float(max(cos))} if cos else None),
            "fragment_ts_minus_moment_ts_abs_gap_s": {"median": float(np.median(g)), "p95": float(np.percentile(g, 95)), "max": float(g.max())},
            "level_equal_fragment_context_vs_moment": [lvl_eq, lvl_n], "valence_equal_fragment_context_vs_moment": [val_eq, val_n],
            "ambiguity_flags": dict(dup), "origins_top": origin.most_common(6)}


R["table_OWN"] = tabulate("OWN", OWN)
R["table_MTS"] = tabulate("MTS", MTS)
R["table_PREFIX_all"] = tabulate("PREFIX", PREFIX)
R["table_PREFIX_also_OWN"] = tabulate("PREFIX_own", PREFIX_own)
R["table_PREFIX_beyond_OWN"] = tabulate("PREFIX_beyond", PREFIX_beyond)
# MTS pairs restricted to fragments that have no own key (the moment_ts-only fragments)
MTS_only = [(k, i) for k, i in MTS if k not in own_frag_to_m]
R["table_MTS_fragments_without_own_key"] = tabulate("MTS_only", MTS_only)

# control: level/valence coincidence for random moment-fragment pairs (seeded), same pair count as OWN
rng = np.random.default_rng(5221)
ctrl = [(k, int(rng.integers(0, NM))) for k, _ in OWN]
lv = sum(1 for k, i in ctrl if flevel[k] is not None and mlevel[i] is not None and abs(flevel[k] - mlevel[i]) < 1e-6)
lvn = sum(1 for k, i in ctrl if flevel[k] is not None and mlevel[i] is not None)
vv = sum(1 for k, i in ctrl if fval[k] is not None and mval[i] is not None and abs(fval[k] - mval[i]) < 1e-6)
vvn = sum(1 for k, i in ctrl if fval[k] is not None and mval[i] is not None)
R["control_random_pairs_same_fragments"] = {"level_equal": [lv, lvn], "valence_equal": [vv, vvn]}

# ordering check: for fragments with both keys, is the moment_ts moment the immediately preceding moments.jsonl row of the own moment?
both = [(k, own_frag_to_m[k], i) for k, i in MTS if k in own_frag_to_m]
pred = collections.Counter()
for k, mo, mm in both:
    d = mo - mm
    pred["moment_ts_is_immediately_previous_row" if d == 1 else ("same_row" if d == 0 else ("earlier_by_%s" % ("2_to_5" if 2 <= d <= 5 else ("6_plus" if d > 5 else "later"))))] += 1
R["ordering_both_keys"] = {"fragments_with_both_keys_resolved": len(both), **dict(pred)}
# ts gap between previous row and own moment when both keys exist
gp = [mts[mo] - mts[mm] for _, mo, mm in both]
if gp:
    R["ordering_both_keys"]["own_minus_moment_ts_s_median"] = float(np.median(gp)); R["ordering_both_keys"]["own_minus_moment_ts_s_p95"] = float(np.percentile(gp, 95))

# own-key moments vs the prefix rule's classes (does the key resolve cases the text rule leaves standalone?)
oc = collections.Counter(); resolved_amb = 0
for k, i in OWN:
    oc[mclass[i]] += 1
R["OWN_moments_by_prefix_rule_class"] = dict(oc)
# for OWN moments the text rule calls ambiguous: key fragment is among candidates?
amb_in_cands = sum(1 for k, i in OWN if mclass[i] in ("ambig_forward", "ambig_reverse") and k in cand.get(i, []))
R["OWN_ambiguous_by_text_rule_where_key_fragment_is_a_candidate"] = [amb_in_cands, oc.get("ambig_forward", 0) + oc.get("ambig_reverse", 0)]
# the OWN pairs that fail the text test altogether, by origin
bad = [(k, i) for k, i in OWN if text_class(k, i).startswith("5_")]
R["OWN_text_class5_neither"] = {"n": len(bad), "origins": dict(collections.Counter(fori[k] for k, _ in bad))}

# how the 32% falls out: strict equality share among OWN by fragment length bucket
bk = collections.Counter(); bke = collections.Counter()
for k, i in OWN:
    L = len(fn[k]); b = "<=220" if L <= CUT else ">220"
    bk[b] += 1; bke[(b, text_class(k, i)[:1])] += 1
R["OWN_by_fragment_norm_length"] = {"count": dict(bk), "text_class_digit": {"%s|%s" % kk: v for kk, v in bke.items()}}
ws = sum(1 for k, i in OWN if re.search(r"\s{2,}|[\n\r\t]", fct[k]))
R["OWN_fragments_with_newline_tab_or_double_space"] = ws

# all-moment ambiguity universe
R["moments_text_shared_by_2plus_moments(>=20ch)"] = sum(v for v in mdupe.values() if v > 1)
R["fragments_text_shared_by_2plus_fragments(>=20ch)"] = sum(v for v in fdupe.values() if v > 1)
R["moments_raw_len_220"] = sum(1 for x in mraw if x == CUT)
R["moments_220_with_2plus_candidate_fragments_extending_it"] = sum(1 for i, v in cand.items() if mraw[i] == CUT and len(v) > 1)

os.makedirs(os.path.join("docs", "lab", "J-5221_data"), exist_ok=True)
json.dump(R, open(os.path.join("docs", "lab", "J-5221_data", "reconcile_result.json"), "w"), indent=1, default=str)
S = {k: v for k, v in R.items() if not k.startswith("table_")}
print(json.dumps(S, indent=1, default=str))
for t in [k for k in R if k.startswith("table_")]:
    x = R[t]
    print(t, x["pairs"], x["text_class"], x["embedding"], x["J5209_text_test"])
