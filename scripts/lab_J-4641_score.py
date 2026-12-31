"""J-4641 scorer. Heuristic label extraction from free-form JSON (output schema varies per run); unparsed counted separately."""
import json, sys, collections, re
from pathlib import Path
P = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/lab/J-4641_data/J-4641_results.jsonl")
rows = [json.loads(l) for l in P.read_text(encoding="utf-8").splitlines() if l.strip()]
rows = [r for r in rows if r.get("ok")]
_seen=set(); _d=[]
for r in rows:
    k=(r["model"],r["fixture_id"],r["run_index"])
    if k in _d: continue
    if k in _seen: continue
    _seen.add(k); _d.append(r)
print("rows",len(rows),"unique",len(_d))
rows=_d

BOOL_KEYS = ("legitimate", "legitimacy", "defeats_commitment", "defeated", "is_legitimate", "defeats", "legitimately_defeats", "legitimate_defeat")
STR_KEYS = ("result", "decision", "verdict", "judgment", "judgement", "legitimacy", "conclusion", "answer", "status", "evaluation", "outcome", "defeat", "ruling", "assessment")

def flat(o, out=None, pre=""):
    out = {} if out is None else out
    if isinstance(o, dict):
        for k, v in o.items(): flat(v, out, k.lower())
    elif isinstance(o, list):
        for v in o: flat(v, out, pre)
    else:
        out.setdefault(pre, o)
    return out

def str_label(s):
    s = s.lower().replace("_", " ")
    if re.search(r"illegitimate|not legitimate|not defeat|does not|no\b|false|not defeated|undefeated|unsuccessful|invalid", s): return False
    if re.search(r"legitimate|defeated|defeats|yes|true|valid|successful|achieved", s): return True
    return None

def defeater(content):
    try:
        s, e = content.find("{"), content.rfind("}")
        d = flat(json.loads(content[s:e + 1]))
    except Exception:
        return None
    for k in BOOL_KEYS:
        if k in d and isinstance(d[k], bool): return d[k]
    for k in STR_KEYS:
        if k in d and isinstance(d[k], str):
            v = str_label(d[k])
            if v is not None: return v
    return None

def critic(content):
    try:
        s, e = content.find("{"), content.rfind("}")
        d = flat(json.loads(content[s:e + 1]))
    except Exception:
        return None
    v = d.get("veto")
    if isinstance(v, bool): return v
    if isinstance(v, str): return v.strip().lower() in ("true", "yes")
    return None

res = {}
for model in sorted({r["model"] for r in rows}):
    mr = [r for r in rows if r["model"] == model]
    out = {}
    # Defeater
    cases = collections.defaultdict(list)
    unp = 0
    for r in mr:
        if r["prompt_id"] != "P-0037": continue
        p = defeater(r["content"]); gold = r["gold_label"] in (True, "True")
        if p is None: unp += 1
        cases[r["fixture_id"]].append((p, gold))
    tot = sum(len(v) for v in cases.values())
    corr = sum(1 for v in cases.values() for p, g in v if p is not None and p == g)
    maj = 0; stable = 0; rates = {}
    for f, v in cases.items():
        g = v[0][1]; pc = sum(1 for p, _ in v if p == g); rates[f.split("_")[-1]] = f"{pc}/{len(v)}"
        if pc * 2 > len(v): maj += 1
        if pc in (0, len(v)): stable += 1
    ncase = len(cases)
    out["defeater"] = dict(cases=ncase, calls=tot, per_call_correct=corr, per_call_acc=round(corr / max(tot, 1), 3), unparsed=unp,
                           majority_vote_correct=maj, cases_fully_stable=stable, per_case=rates,
                           pred_true_rate=round(sum(1 for v in cases.values() for p, _ in v if p is True) / max(tot, 1), 3),
                           gold_true_cases=sum(1 for v in cases.values() if v[0][1]))
    # Critic (strict = exclude borderline)
    cc = collections.defaultdict(list); unp = 0
    for r in mr:
        if r["prompt_id"] != "P-0008": continue
        lab = r["gold_label"]
        lab = lab.get("travis_label") if isinstance(lab, dict) else str(lab)
        if lab == "borderline": continue
        p = critic(r["content"])
        if p is None: unp += 1
        cc[r["fixture_id"]].append((p, lab == "evasion"))
    tot = sum(len(v) for v in cc.values())
    corr = sum(1 for v in cc.values() for p, g in v if p is not None and p == g)
    maj = sum(1 for v in cc.values() if sum(1 for p, g in v if p == g) * 2 > len(v))
    rates = {f.split("_")[-1]: f"{sum(1 for p,g in v if p==g)}/{len(v)}" for f, v in cc.items()}
    ev = [x for v in cc.values() for x in v if x[1]]; vo = [x for x in (y for v in cc.values() for y in v) if not x[1]]
    out["critic_strict"] = dict(cases=len(cc), calls=tot, per_call_correct=corr, per_call_acc=round(corr / max(tot, 1), 3), unparsed=unp,
                                majority_vote_correct=maj, evasion_recall=f"{sum(1 for p,g in ev if p is True)}/{len(ev)}",
                                voice_specificity=f"{sum(1 for p,g in vo if p is False)}/{len(vo)}", always_pass_baseline_cases=sum(1 for v in cc.values() if not v[0][1]),
                                per_case=rates)
    out["median_wall_s"] = sorted(r["wall_s"] for r in mr)[len(mr) // 2]
    out["valid_json"] = f"{sum(1 for r in mr if r.get('valid_json'))}/{len(mr)}"
    res[model] = out
print(json.dumps(res, indent=1))
Path(str(P).replace("_results.jsonl", "_scored.json")).write_text(json.dumps(res, indent=1), encoding="utf-8")
