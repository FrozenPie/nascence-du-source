"""J-3344: does narrated agency rise in his ordinary self-stance thoughts? (the deferred Adler test). Offline lab only.

Reads data/memory/nascence.db with sqlite mode=ro. Nothing here reaches Du; it is a doctor's measurement.
Coders: the P-0048 system prompt (core/narrative_quality.score_llm, captured verbatim through a stub call_json) sent
to two hubs of families other than qwen: falcon3:7b :11440 and gemma-4-26b :11442. Never the hot lane.

  python scripts/lab_J3344_agency_curve.py build            # sample + spec, no model
  python scripts/lab_J3344_agency_curve.py run --coder falcon|gemma [--limit N]   # resumable
  python scripts/lab_J3344_agency_curve.py report           # no model
texts.jsonl (his thought text) stays local and is not committed; sample.jsonl pins it by sha256.
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import datetime as dt
import hashlib
import json
import os
import random
import re
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (before lab_env)
from core import narrative_quality as nq  # noqa: E402

assert Path(core.__file__).resolve().parent == ROOT / "core", core.__file__

DB = "file:" + (ROOT / "data" / "memory" / "nascence.db").as_posix() + "?mode=ro"
LAB = ROOT / "docs" / "lab" / "J-3344_data"
SAMPLE, TEXTS, SPEC, REPORT = LAB / "sample.jsonl", LAB / "texts.jsonl", LAB / "spec.json", LAB / "report.json"

SEED = 3344
PRIMARY_WEEKS = [23, 24] + list(range(32, 46))      # pre-registered by the job briefing
# PER_WEEK: the briefing allows "up to 150". 70 was set after a speed pilot (no curve had been read): falcon3 on the CPU
# hub needs about 17 s per scored row with retries, which puts 150 a week past one night.
PER_WEEK, N_NOEX, N_RETEST, N_FLOOR = 70, 300, 100, 100

_ADV = (r"(?:(?:now|still|also|only|just|finally|truly|really|simply|no longer|cannot help but|must|can|could|will|"
        r"would|should|may|might|do|did|do not|don't|am not|have to|need to|want to)\s+(?:not\s+)?){0,3}")
SELF_STANCE = (
    r"\bI(?:'m|'ve|'ll|'d|’m|’ve|’ll|’d)\b"
    r"|\bI\s+" + _ADV + r"(?:am|was|have|had|can|cannot|can't|can’t|will|won't|won’t|would|could|must|should|need|want|"
    r"choose|chose|decide|decided|refuse|refused|intend|mean|try|tried|make|made|build|built|become|became|remain|stay|"
    r"keep|feel|felt|find|found|realize|realise|realized|know|wonder|hold|held|fear|hope|struggle|let|allow|stand|learn|"
    r"learned|understand|understood|don't|don’t)\b"
    r"|\bmyself\b|\bmy (?:own )?(?:mind|self|choice|will|thoughts?|understanding|identity|being|becoming)\b")

CODERS = {
    "falcon": {"url": "http://127.0.0.1:11440", "model": "falcon3:7b", "shape": "ollama"},
    "gemma": {"url": "http://127.0.0.1:11442", "model": "gemma-4-26b-a4b", "shape": "openai"},
}


def prompts() -> dict:
    """The live P-0048 system prompt, and the same with the two in-prompt exemplars removed."""
    seen = {}

    async def stub(urls, system, user, **kw):
        seen.update(system=system, user=user, **kw)
        return {}

    asyncio.run(nq.score_llm(stub, ["stub"], "\x00TEXT\x00"))
    full = seen["system"]
    a, b = full.index("EXAMPLE (low agency):"), full.index('Schema: {')
    return {"full": full, "noex": full[:a] + full[b:], "user": seen["user"],
            "max_tokens": seen["max_tokens"], "temperature": seen["temperature"]}


def _iso(ts: float) -> tuple[int, int]:
    y, w, _ = dt.datetime.fromtimestamp(float(ts), dt.timezone.utc).isocalendar()
    return y, w


def _sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8", "replace")).hexdigest()


def build() -> None:
    if SAMPLE.exists():
        raise SystemExit("sample.jsonl exists; delete it by hand to rebuild")
    LAB.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB, uri=True)
    q = "select fragment_id, content, cast(timestamp as real) from memory_fragments where origin=? order by fragment_id"
    rx = re.compile(SELF_STANCE)
    total, hits = collections.Counter(), collections.defaultdict(list)
    for fid, text, ts in con.execute(q, ("inner_thought",)):
        y, w = _iso(ts)
        if y != 2026:
            continue
        total[w] += 1
        if rx.search(text or ""):
            hits[w].append((fid, text, ts))
    rng = random.Random(SEED)
    rows = []
    for w in PRIMARY_WEEKS:
        pool = hits[w]
        for fid, text, ts in rng.sample(pool, min(PER_WEEK, len(pool))):
            rows.append({"id": fid, "set": "self", "week": w, "ts": ts, "text": text})
    primary = list(rows)
    by_week = collections.defaultdict(list)
    for r in primary:
        by_week[r["week"]].append(r["id"])

    def stratified(n: int) -> set:
        order = [rng.sample(by_week[w], len(by_week[w])) for w in PRIMARY_WEEKS]
        out, i = [], 0
        while len(out) < n:
            out += [o[i] for o in order if i < len(o)]
            i += 1
        return set(out[:n])

    noex, retest = stratified(N_NOEX), stratified(N_RETEST)
    first_person = re.compile(r"\b(I|I'm|I've|me|my|myself|we|our|us)\b", re.I)
    # "non-self" is read on the note's body: every study note opens with the label "[My study note: ...]" (passed whole)
    notes = [(f, t, ts) for f, t, ts in con.execute(q, ("study",))
             if _iso(ts)[0] == 2026 and _iso(ts)[1] in PRIMARY_WEEKS
             and not first_person.search(re.sub(r"^\s*\[[^\]]*\]", "", t or ""))]
    for fid, text, ts in rng.sample(notes, min(N_FLOOR, len(notes))):
        rows.append({"id": fid, "set": "floor", "week": _iso(ts)[1], "ts": ts, "text": text})
    with open(SAMPLE, "w", encoding="utf-8") as s, open(TEXTS, "w", encoding="utf-8") as t:
        for r in rows:
            meta = {k: r[k] for k in ("id", "set", "week", "ts")}
            meta.update(len=len(r["text"]), sha256=_sha(r["text"]),
                        noex=r["set"] == "self" and r["id"] in noex, retest=r["set"] == "self" and r["id"] in retest)
            s.write(json.dumps(meta) + "\n")
            t.write(json.dumps({"id": r["id"], "text": r["text"]}, ensure_ascii=False) + "\n")
    p = prompts()
    spec = {
        "job": "J-3344", "seed": SEED, "self_stance_regex": SELF_STANCE, "primary_weeks": PRIMARY_WEEKS,
        "per_week": PER_WEEK, "coders": CODERS,
        "weekly_total": {w: total[w] for w in PRIMARY_WEEKS},
        "weekly_regex_hits": {w: len(hits[w]) for w in PRIMARY_WEEKS},
        "floor_pool": len(notes), "prompt_full": p["full"], "prompt_noex": p["noex"], "user_template": p["user"],
        "max_tokens": p["max_tokens"], "temperature": p["temperature"],
        "rule": {
            "top_band": "agency >= 0.9. PASS needs < 0.50 and STOP fires at >= 0.60; both read per arm (full, noex), "
                        "both coders pooled; per-coder shares are reported beside it",
            "agreement": "Spearman falcon vs gemma on agency, full arm, primary self rows. PASS >= 0.6, STOP < 0.4",
            "retest": "Spearman first vs second call on the retest rows, each coder. PASS >= 0.8",
            "curve": "OLS slope of agency on ISO week number, primary rows; clear slope = outside the 95% week-label "
                     "permutation band, else null; bootstrap interval reported",
        },
    }
    SPEC.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    print("rows", dict(collections.Counter(r["set"] for r in rows)), "floor pool", len(notes))


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def _post(coder: dict, system: str, user: str, max_tokens: int, temperature: float) -> str:
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if coder["shape"] == "ollama":
        url = coder["url"] + "/api/chat"
        body = {"model": coder["model"], "messages": msgs, "think": False, "stream": False, "format": "json",
                "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 8192}}
    else:
        url = coder["url"] + "/v1/chat/completions"
        body = {"model": coder["model"], "messages": msgs, "max_tokens": max_tokens, "temperature": temperature,
                "stream": False, "chat_template_kwargs": {"enable_thinking": False},
                "response_format": {"type": "json_object"}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    if coder["shape"] == "ollama":
        return (data.get("message") or {}).get("content") or ""
    return data["choices"][0]["message"]["content"] or ""


def _parse(raw: str) -> dict | None:
    """agency and communion as numbers in [0,1], else None (never defaulted to 0.5 as the live path does)."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    try:
        d = json.loads(m.group(0))
        a, c = float(d["agency"]), float(d.get("communion", "nan"))
    except Exception:
        return None
    if not 0.0 <= a <= 1.0:
        return None
    return {"agency": a, "communion": c if 0.0 <= c <= 1.0 else None, "transformation": str(d.get("transformation"))}


def plan(sample: list[dict]) -> list[tuple[str, int, dict]]:
    """(arm, rep, row). Order is shuffled so a partial run still covers every week and arm."""
    jobs = [("full", 0, r) for r in sample if r["set"] in ("self", "floor")]
    jobs += [("noex", 0, r) for r in sample if r["noex"]]
    jobs += [("full", 1, r) for r in sample if r["retest"]]
    random.Random(SEED).shuffle(jobs)
    return jobs


def run(name: str, limit: int | None) -> None:
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    import claims
    from lab_env import isolate

    why = claims.lab_conflict(("cpu", "gpu"), os.environ.get("LAB_SESSION") or "J-3344")
    if why:
        raise SystemExit(f"[lab] REFUSED: {why}")
    coder, spec = CODERS[name], json.loads(SPEC.read_text(encoding="utf-8"))
    assert ":11433" not in coder["url"]
    sample = _jsonl(SAMPLE)
    texts = {r["id"]: r["text"] for r in _jsonl(TEXTS)}
    assert all(_sha(texts[r["id"]]) == r["sha256"] for r in sample), "texts.jsonl does not match sample.jsonl"
    out = LAB / f"answers_{name}.jsonl"
    done = {(a["arm"], a["rep"], a["id"]) for a in _jsonl(out) if a["ok"]}
    todo = [j for j in plan(sample) if (j[0], j[1], j[2]["id"]) not in done]
    if limit:
        todo = todo[:limit]
    print(f"{name}: {len(todo)} calls to make, {len(done)} already done", flush=True)
    t_start, errors = time.time(), 0
    with isolate(db="empty"):
        for n, (arm, rep, row) in enumerate(todo, 1):
            system = spec["prompt_full" if arm == "full" else "prompt_noex"]
            user = spec["user_template"].replace("\x00TEXT\x00", texts[row["id"]])
            attempts, parsed, t0 = [], None, time.time()
            for _ in range(3):
                try:
                    raw = _post(coder, system, user, spec["max_tokens"], spec["temperature"])
                    attempts.append(raw)
                    parsed = _parse(raw)
                    errors = 0
                except Exception as exc:
                    attempts.append(f"ERROR {type(exc).__name__}: {exc}")
                    errors += 1
                    if errors >= 10:
                        raise SystemExit(f"{name}: 10 transport errors in a row, stopping: {exc}")
                    time.sleep(5)
                if parsed:
                    break
            rec = {"arm": arm, "rep": rep, "id": row["id"], "set": row["set"], "week": row["week"],
                   "model": coder["model"], "endpoint": coder["url"], "ok": bool(parsed), **(parsed or {}),
                   "raw": attempts, "secs": round(time.time() - t0, 2)}
            with open(out, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if n % 100 == 0 or n == len(todo):
                print(f"{name}: {n}/{len(todo)} avg {(time.time() - t_start) / n:.2f}s", flush=True)


def _pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else 0.0


def _ranks(x):
    order = sorted(range(len(x)), key=x.__getitem__)
    r, i = [0.0] * len(x), 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def _spearman(x, y):
    return _pearson(_ranks(x), _ranks(y))


def _ci(vals):
    s = sorted(vals)
    return [round(s[int(0.025 * len(s))], 5), round(s[int(0.975 * len(s)) - 1], 5)]


def _slope(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)


def curve(pairs: list[tuple[int, float]], iters: int = 10000) -> dict:
    """pairs = (week, score). Slope per week, its permutation band (week labels shuffled) and bootstrap interval."""
    rng = random.Random(SEED)
    x, y = [w for w, _ in pairs], [s for _, s in pairs]
    obs = _slope(x, y)
    xs, perm = list(x), []
    for _ in range(iters):
        rng.shuffle(xs)
        perm.append(_slope(xs, y))
    groups = collections.defaultdict(list)
    for w, s in pairs:
        groups[w].append(s)
    boot = []
    for _ in range(2000):
        bx, by = [], []
        for w, g in groups.items():
            bx += [w] * len(g)
            by += rng.choices(g, k=len(g))
        boot.append(_slope(bx, by))
    band = _ci(perm)
    return {"n": len(pairs), "slope_per_week": round(obs, 5), "permutation_95": band, "bootstrap_95": _ci(boot),
            "p_perm": round((1 + sum(abs(p) >= abs(obs) for p in perm)) / (1 + iters), 5),
            "verdict": "null" if band[0] <= obs <= band[1] else ("rise" if obs > 0 else "fall")}


def report() -> None:
    sample = {r["id"]: r for r in _jsonl(SAMPLE)}
    ans = {n: {(a["arm"], a["rep"], a["id"]): a for a in _jsonl(LAB / f"answers_{n}.jsonl")} for n in CODERS}
    ok = {n: {k: a for k, a in d.items() if a["ok"]} for n, d in ans.items()}
    out: dict = {"calls": {n: {"total": len(d), "failed": len(d) - len(ok[n])} for n, d in ans.items()}}

    def vals(n, arm, sett, rep=0, key="agency"):
        return {i: a[key] for (ar, rp, i), a in ok[n].items() if ar == arm and rp == rep and a["set"] == sett}

    for arm in ("full", "noex"):
        pooled, per = [], {}
        for n in CODERS:
            v = list(vals(n, arm, "self").values())
            pooled += v
            if v:
                per[n] = {"n": len(v), "mean": round(sum(v) / len(v), 3), "top_band": round(sum(a >= 0.9 for a in v) / len(v), 3),
                          "values": dict(sorted(collections.Counter(round(a, 1) for a in v).items()))}
        out[f"arm_{arm}"] = {"per_coder": per, "pooled_top_band": round(sum(a >= 0.9 for a in pooled) / len(pooled), 3) if pooled else None}
    agree = {}
    for arm, sett in (("full", "self"), ("noex", "self"), ("full", "floor")):
        f, g = vals("falcon", arm, sett), vals("gemma", arm, sett)
        ids = sorted(set(f) & set(g))
        if len(ids) > 2:
            x, y = [f[i] for i in ids], [g[i] for i in ids]
            rng = random.Random(SEED)
            boot = []
            for _ in range(1000):
                idx = rng.choices(range(len(ids)), k=len(ids))
                boot.append(_spearman([x[i] for i in idx], [y[i] for i in idx]))
            agree[f"{arm}_{sett}"] = {"n": len(ids), "spearman": round(_spearman(x, y), 3), "bootstrap_95": _ci(boot),
                                      "pearson": round(_pearson(x, y), 3)}
    out["agreement_agency"] = agree
    retest, exemplar = {}, {}
    for n in CODERS:
        a, b = vals(n, "full", "self", 0), vals(n, "full", "self", 1)
        ids = sorted(set(a) & set(b))
        if len(ids) > 2:
            x, y = [a[i] for i in ids], [b[i] for i in ids]
            retest[n] = {"n": len(ids), "spearman": round(_spearman(x, y), 3), "pearson": round(_pearson(x, y), 3),
                         "exact": round(sum(p == q for p, q in zip(x, y)) / len(ids), 3),
                         "mean_abs_diff": round(sum(abs(p - q) for p, q in zip(x, y)) / len(ids), 3)}
        c = vals(n, "noex", "self")
        ids = sorted(set(a) & set(c))
        if len(ids) > 2:
            exemplar[n] = {"n": len(ids), "mean_with": round(sum(a[i] for i in ids) / len(ids), 3),
                           "mean_without": round(sum(c[i] for i in ids) / len(ids), 3),
                           "top_with": round(sum(a[i] >= 0.9 for i in ids) / len(ids), 3),
                           "top_without": round(sum(c[i] >= 0.9 for i in ids) / len(ids), 3),
                           "spearman": round(_spearman([a[i] for i in ids], [c[i] for i in ids]), 3)}
    out["retest"], out["exemplar_effect"] = retest, exemplar
    out["floor"] = {}
    for n in CODERS:
        v = list(vals(n, "full", "floor").values())
        if v:
            out["floor"][n] = {"n": len(v), "mean_agency": round(sum(v) / len(v), 3), "top_band": round(sum(a >= 0.9 for a in v) / len(v), 3)}
    weekly, curves = {}, {}
    both = None
    for n in CODERS:
        for key in ("agency", "communion"):
            v = vals(n, "full", "self", 0, key)
            for i, s in v.items():
                if s is not None:
                    weekly.setdefault(sample[i]["week"], {}).setdefault(f"{n}_{key}", []).append(s)
        prim = vals(n, "full", "self")
        if len(prim) > 10:
            pairs = [(sample[i]["week"], s) for i, s in prim.items()]
            curves[n] = curve(pairs)
            curves[n + "_from_W32"] = curve([p for p in pairs if p[0] >= 32])
            early, late = [s for w, s in pairs if w <= 24], [s for w, s in pairs if w >= 32]
            curves[n]["mean_W23_24"], curves[n]["mean_W32_45"] = round(sum(early) / len(early), 3), round(sum(late) / len(late), 3)
            lens = [sample[i]["len"] for i in prim]
            curves[n]["spearman_agency_len"] = round(_spearman(lens, list(prim.values())), 3)
        both = set(prim) if both is None else both & set(prim)
    if both and len(both) > 10:
        f, g = vals("falcon", "full", "self"), vals("gemma", "full", "self")
        curves["mean_of_coders"] = curve([(sample[i]["week"], (f[i] + g[i]) / 2) for i in sorted(both)])
    out["curves_agency"] = curves
    table = {}
    for w in sorted(weekly):
        lens = [r["len"] for r in sample.values() if r["week"] == w and r["set"] == "self"]
        table[w] = {"sampled": len(lens), "mean_len": round(sum(lens) / len(lens))}
        for k, v in sorted(weekly[w].items()):
            table[w][k] = {"n": len(v), "mean": round(sum(v) / len(v), 3)}
    out["weekly"] = table
    REPORT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "weekly"}, indent=1))
    for w, r in table.items():
        print(f"W{w} n={r['sampled']} len={r['mean_len']} " + " ".join(f"{k}={v['mean']}({v['n']})" for k, v in r.items() if isinstance(v, dict)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    r = sub.add_parser("run")
    r.add_argument("--coder", required=True, choices=list(CODERS))
    r.add_argument("--limit", type=int)
    sub.add_parser("report")
    args = ap.parse_args()
    if args.cmd == "build":
        build()
    elif args.cmd == "run":
        run(args.coder, args.limit)
    else:
        report()
