r"""Pre-registered dossier follow-through scorer (J-3453).

Bar: docs/audits/dossier_followthrough_prereg_2026-11-07.md section 1 (frozen before this was run).
Read-only over C:\Users\USER\.claude\projects\C--Nascence transcripts and data/mcp_usage_log.jsonl.
Writes only the two files named on the command line (default: data/dossier_followthrough/prereg_<date>.txt/.json).

  python scripts/dossier_followthrough_prereg.py [--out-dir DIR] [--transcripts DIR] [--log FILE] [--cache FILE]

--cache pickles the scanned events so a re-score does not re-read 300+ MB of transcripts.
"""
import os, sys, re, json, argparse, collections, datetime as dt, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r'C:/UDMS'
ap = argparse.ArgumentParser()
ap.add_argument("--transcripts", default=r"C:\Users\USER\.claude\projects\C--Nascence")
ap.add_argument("--log", default=os.path.join(ROOT, "data", "mcp_usage_log.jsonl"))
ap.add_argument("--out-dir", default=os.path.join(ROOT, "data", "dossier_followthrough"))
ap.add_argument("--tag", default=dt.date.today().isoformat())
ap.add_argument("--cache", default=None)
ap.add_argument("--perms", type=int, default=2000)
ap.add_argument("--unif", type=int, default=300)
ap.add_argument("--seed", type=int, default=20261107)
ARGS = ap.parse_args() if __name__ == "__main__" else ap.parse_args([])

EDIT = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
READ = {"Read"}
WT = [re.compile(r"^c:/nascence/\.claude/worktrees/[^/]+/", re.I), re.compile(r"^c:/wt/[^/]+/", re.I)]
ABS = re.compile(r"^([a-z]:/|/)", re.I)
W30 = dt.timedelta(minutes=30)
MIN_N = 30
Z_BAR = 3.0
HUB_NS = (6, 12)
VARIANTS = ["V0", "V1", "V2", "V3", "V4", "V5", "V6"]
VDESC = {"V0": "as served", "V1": "first 5 as served", "V2": "top 5 by pmi_bits",
         "V3": "6 hubs removed", "V4": "12 hubs removed",
         "V5": "6 hubs removed, top 5 by pmi", "V6": "12 hubs removed, top 5 by pmi"}


def norm(p):
    p = p.replace("\\", "/")
    for rx in WT:
        p = rx.sub("c:/nascence/", p, count=1) if rx.match(p) else p
    p = re.sub(r"^c:/nascence/", "", p, flags=re.I)
    if ABS.match(p):
        return None
    return p.lower()


def pts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)


def scan(D):
    """-> files {fid: (session, group)}, events [(fid, kind, ts, path)], calls [(fid, ts, spec)]"""
    files, events, calls = {}, [], []
    nfiles = 0
    newest = 0.0
    for root, _, fs in os.walk(D):
        for f in fs:
            if not f.endswith(".jsonl"):
                continue
            fp = os.path.join(root, f)
            nfiles += 1
            newest = max(newest, os.path.getmtime(fp))
            rel = os.path.relpath(fp, D)
            parts = rel.split(os.sep)
            sess = parts[0][:-6] if len(parts) == 1 else parts[0]
            group = "main" if len(parts) == 1 else ("reviewer" if "workflows" in parts else "fixer")
            files[fp] = (sess, group)
            with open(fp, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"tool_use"' not in line:
                        continue
                    try:
                        r = json.loads(line)
                    except Exception:
                        continue
                    ts = r.get("timestamp")
                    if not ts:
                        continue
                    m = r.get("message")
                    c = m.get("content") if isinstance(m, dict) else None
                    if not isinstance(c, list):
                        continue
                    for b in c:
                        if not (isinstance(b, dict) and b.get("type") == "tool_use"):
                            continue
                        n = b.get("name", "")
                        inp = b.get("input") or {}
                        if not isinstance(inp, dict):
                            continue
                        if n.endswith("udms_get_change_dossier"):
                            calls.append((fp, pts(ts), inp.get("target_spec", "")))
                        elif n in EDIT and isinstance(inp.get("file_path"), str):
                            p = norm(inp["file_path"])
                            if p:
                                events.append((fp, "edit", pts(ts), p))
                        elif n in READ and isinstance(inp.get("file_path"), str):
                            p = norm(inp["file_path"])
                            if p:
                                events.append((fp, "read", pts(ts), p))
    return files, events, calls, nfiles, newest


def load_log(path):
    byspec = collections.defaultdict(list)
    for l in open(path, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        if r["tool"] != "udms_get_change_dossier":
            continue
        tg = []
        for i, t in enumerate(r["result"].get("investigation_targets") or []):
            e = norm(t["entity"]) if ABS.match(t["entity"].replace("\\", "/")) is None else None
            if e is None:
                continue
            pm = t.get("pmi_bits")
            tg.append((e, float(pm) if isinstance(pm, (int, float)) else float("-inf"), i))
        byspec[r["arguments"].get("target_spec")].append((dt.datetime.fromisoformat(r["ts"]).replace(tzinfo=None), tg))
    return byspec


def variant_list(tg, v, hubs6, hubs12):
    """tg: [(entity, pmi, served_index)] -> tuple of entities for variant v"""
    if v in ("V3", "V5"):
        tg = [x for x in tg if x[0] not in hubs6]
    elif v in ("V4", "V6"):
        tg = [x for x in tg if x[0] not in hubs12]
    if v == "V1":
        tg = sorted(tg, key=lambda x: x[2])[:5]
    elif v in ("V2", "V5", "V6"):
        tg = sorted(tg, key=lambda x: (-x[1], x[2]))[:5]
    return tuple(x[0] for x in tg)


def main():
    A = ARGS
    if A.cache and os.path.exists(A.cache):
        files, events, calls, nfiles, newest = pickle.load(open(A.cache, "rb"))
    else:
        files, events, calls, nfiles, newest = scan(A.transcripts)
        if A.cache:
            pickle.dump((files, events, calls, nfiles, newest), open(A.cache, "wb"))
    byspec = load_log(A.log)
    out = []
    P = out.append
    P(f"# dossier_followthrough_prereg.py run {dt.datetime.now().isoformat(timespec='seconds')} (bar: docs/audits/dossier_followthrough_prereg_2026-11-07.md section 1)")
    P(f"transcript files: {nfiles}  newest mtime: {dt.datetime.fromtimestamp(newest).isoformat(timespec='seconds')}  "
      f"repo-relative events: reads {sum(1 for e in events if e[1]=='read')}, edits {sum(1 for e in events if e[1]=='edit')}  "
      f"dossier calls in transcripts: {len(calls)}  log rows: {sum(len(v) for v in byspec.values())}")
    # clock offset
    offs = collections.Counter()
    for fp, t, spec in calls:
        if len(byspec.get(spec, [])) == 1:
            offs[round((t - byspec[spec][0][0]).total_seconds() / 3600)] += 1
    off = offs.most_common(1)[0][0] if offs else 0
    P(f"log-vs-transcript offset: {off:+d} h (votes {dict(offs.most_common(3))})")
    # events per file, sorted
    byfile = collections.defaultdict(list)
    bysess = collections.defaultdict(list)
    for fp, k, t, p in events:
        byfile[fp].append((t, k, p))
        bysess[files[fp][0]].append((t, k, p))
    for d in (byfile, bysess):
        for k in d:
            d[k].sort()
    # calls -> rows
    rows = []
    for fp, t, spec in calls:
        c = byspec.get(spec)
        if not c:
            continue
        tg = min(c, key=lambda x: abs((t - x[0]).total_seconds() - off * 3600))[1]
        sess, group = files[fp]
        own = norm(spec.split(":")[0]) if not re.match(r"^[a-z]:[\\/]", spec, re.I) else norm(spec)
        rows.append(dict(fp=fp, t=t, sess=sess, group=group, own=own, tg=tg))
    P(f"calls matched to logged lists: {len(rows)}  by group: {dict(collections.Counter(r['group'] for r in rows))}  "
      f"distinct sessions: {len({r['sess'] for r in rows})}")
    # hubs by slot frequency (outcome-blind)
    slots = collections.Counter(x[0] for r in rows for x in r["tg"])
    tot = sum(slots.values())
    ranked = [e for e, _ in slots.most_common()]
    hubs6, hubs12 = set(ranked[:6]), set(ranked[:12])
    P(f"served slots: {tot}  distinct entities: {len(slots)}")
    P("hubs by slot count: " + ", ".join(f"{e} {100*slots[e]/tot:.1f}%" for e in ranked[:12]))
    P(f"top-6 share {100*sum(slots[e] for e in ranked[:6])/tot:.1f}%  top-12 share {100*sum(slots[e] for e in ranked[:12])/tot:.1f}%")
    # outcome sets per call
    for r in rows:
        fe = byfile[r["fp"]]
        se = bysess[r["sess"]]
        for kind in ("read", "edit"):
            r[("W30", kind)] = {p for (ts, k, p) in fe if k == kind and r["t"] < ts <= r["t"] + W30}
            r[("FILE", kind)] = {p for (ts, k, p) in fe if k == kind and ts > r["t"]}
            r[("SESS", kind)] = {p for (ts, k, p) in se if k == kind and ts > r["t"]}
    universe = {kind: sorted({p for (_, k, _, p) in [(a, b, c, d) for (a, b, c, d) in events] if k == kind}) for kind in ("read", "edit")}
    P(f"uniform universe: {len(universe['read'])} repo files read, {len(universe['edit'])} edited")
    for r in rows:
        for v in VARIANTS:
            r[v] = variant_list(r["tg"], v, hubs6, hubs12)
    rng = np.random.default_rng(A.seed)
    rng2 = np.random.default_rng(A.seed + 1)
    results = []

    def cell(R, v, kind, win, own_excl, robust=False):
        """returns dict for one cell"""
        el = []
        for r in R:
            O = set(r[(win, kind)])
            if own_excl:
                O.discard(r["own"])
            L = r[v]
            if O and L:
                el.append((r, set(L), O))
        n = len(el)
        res = dict(n=n, sessions=len({x[0]["sess"] for x in el}))
        if n < 2:
            return res
        # incidence: files -> index
        idx = {}
        for _, L, O in el:
            for p in L | O:
                idx.setdefault(p, len(idx))
        Lm = np.zeros((n, len(idx)), dtype=np.float32)
        Om = np.zeros((n, len(idx)), dtype=np.float32)
        for i, (_, L, O) in enumerate(el):
            for p in L:
                Lm[i, idx[p]] = 1
            for p in O:
                Om[i, idx[p]] = 1
        cnt = Om @ Lm.T                       # cnt[i,j] = |O_i & L_j|
        ln = Lm.sum(1)                        # |L_j|
        prec = cnt / ln[None, :]
        hit = (cnt > 0).astype(np.float32)
        ar = np.arange(n)
        for name, M in (("prec", prec), ("hit", hit)):
            obs = float(M[ar, ar].mean())
            nul = np.empty(A.perms)
            for s in range(A.perms):
                nul[s] = M[ar, rng.permutation(n)].mean()
            sd = float(nul.std())
            res[name] = dict(obs=obs, roll=float(nul.mean()), z=(obs - float(nul.mean())) / sd if sd > 1e-12 else float("nan"),
                             p=(1 + int((nul >= obs - 1e-12).sum())) / (1 + A.perms))
        # uniform null (hypergeometric: random same-length list from the universe)
        U = universe[kind]
        N = len(U)
        us = {"prec": [], "hit": []}
        mO = np.array([len(O) for _, _, O in el])      # O subset of universe by construction
        kL = ln.astype(int)
        for _ in range(A.unif):
            h = rng.hypergeometric(mO, N - mO, kL)
            us["prec"].append(float((h / kL).mean()))
            us["hit"].append(float((h > 0).mean()))
        for name in ("prec", "hit"):
            a = np.array(us[name])
            sd = float(a.std())
            res[name]["unif"] = float(a.mean())
            res[name]["unif_z"] = (res[name]["obs"] - float(a.mean())) / sd if sd > 1e-12 else float("nan")
        res["mean_len"] = float(ln.mean())
        if robust:
            # POST-HOC robustness (added after the pre-registered run; own rng so primary numbers are unchanged)
            sess = np.array([x[0]["sess"] for x in el])
            ex = prec[ar, ar] - (prec.sum(1) - prec[ar, ar]) / (n - 1)      # per-call excess over its mean roll score
            us_ = sorted(set(sess))
            grp = {s_: np.where(sess == s_)[0] for s_ in us_}
            bs = np.empty(A.perms)
            for b in range(A.perms):
                pick = rng2.integers(0, len(us_), len(us_))
                idxs = np.concatenate([grp[us_[k]] for k in pick])
                bs[b] = ex[idxs].mean()
            res["boot"] = dict(mean_excess=float(ex.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)),
                               frac_pos=float((bs > 0).mean()))
            # within-session roll: lists permuted only among calls of the same session (sessions with >=2 eligible calls)
            blocks = [g for g in grp.values() if len(g) >= 2]
            if blocks:
                ids = np.concatenate(blocks)
                obs_w = float(prec[ids, ids].mean())
                nw = np.empty(A.perms)
                for b in range(A.perms):
                    tot_ = 0.0
                    for g in blocks:
                        tot_ += prec[g, rng2.permutation(g)].sum()
                    nw[b] = tot_ / len(ids)
                sd = float(nw.std())
                res["wsroll"] = dict(n=int(len(ids)), sessions=len(blocks), obs=obs_w, roll=float(nw.mean()),
                                     z=(obs_w - float(nw.mean())) / sd if sd > 1e-12 else float("nan"))
        return res

    groups = {"main": [r for r in rows if r["group"] == "main"],
              "reviewer": [r for r in rows if r["group"] == "reviewer"],
              "fixer": [r for r in rows if r["group"] == "fixer"],
              "all": rows}

    def fmt(c):
        if "prec" not in c:
            return f"n={c['n']} (too few)"
        pr, hi = c["prec"], c["hit"]
        return (f"n={c['n']:>3} s={c['sessions']:>2} L={c['mean_len']:4.1f} | prec {100*pr['obs']:5.2f}% roll {100*pr['roll']:5.2f}% z={pr['z']:+5.1f} p={pr['p']:.3f} "
                f"unif {100*pr['unif']:5.2f}% z={pr['unif_z']:+6.1f} | hit {100*hi['obs']:5.1f}% roll {100*hi['roll']:5.1f}% z={hi['z']:+5.1f}")

    # primary table: W30, own excluded, every group x variant x kind
    for win, own_excl, title in (("W30", True, "PRIMARY: W30 window (same transcript, 30 min), own target file excluded"),
                                 ("W30", False, "SECONDARY: W30 window, own target file kept in (first-pass definition)"),
                                 ("FILE", True, "SECONDARY: same transcript, no time limit, own file excluded"),
                                 ("SESS", True, "SECONDARY: whole top-level session, no time limit, own file excluded"),
                                 ("SESS", False, "SECONDARY: whole session, own file kept in (first-pass definition)")):
        P("")
        P(f"## {title}")
        for g, R in groups.items():
            if not R:
                continue
            for v in VARIANTS:
                for kind in ("read", "edit"):
                    c = cell(R, v, kind, win, own_excl)
                    results.append(dict(win=win, own_excl=own_excl, group=g, variant=v, kind=kind, **c))
                    P(f"[{g:8}] {v} {kind:4}s {fmt(c)}   ({VDESC[v]})")
            P("")
    # own-file diagnostic (why the first pass's own-file-kept definition is biased against the served list)
    own_in_own = sum(1 for r in rows if r["own"] in set(x[0] for x in r["tg"])) / len(rows)
    own_in_other = np.mean([np.mean([r["own"] in set(x[0] for x in q["tg"]) for q in rows if q is not r]) for r in rows])
    P("")
    P(f"## DIAGNOSTIC: own-target file in the call's own served list: {100*own_in_own:.1f}% of calls; in a different call's list: {100*own_in_other:.1f}% on average")
    P("")
    P("## ROBUSTNESS (POST-HOC, not part of the pre-registered criterion): W30, own excluded, V0..V6")
    P("excess = mean over calls of (own-list precision - that call's mean precision under every other eligible list); CI = bootstrap over SESSIONS (2000);")
    P("ws-roll = lists permuted only among calls of the same session (sessions with >=2 eligible calls).")
    for g, R in groups.items():
        for v in VARIANTS:
            for kind in ("read", "edit"):
                c = cell(R, v, kind, "W30", True, robust=True)
                b, w = c.get("boot"), c.get("wsroll")
                if b:
                    line = f"[{g:8}] {v} {kind:4}s n={c['n']:>3} s={c['sessions']:>2} excess {100*b['mean_excess']:+5.2f}pp CI[{100*b['lo']:+5.2f},{100*b['hi']:+5.2f}] P(>0)={b['frac_pos']:.3f}"
                    if w:
                        line += f" | ws-roll n={w['n']} s={w['sessions']} prec {100*w['obs']:5.2f}% vs {100*w['roll']:5.2f}% z={w['z']:+5.1f}"
                    else:
                        line += " | ws-roll: no session with >=2 eligible calls"
                    P(line)
                    results.append(dict(win="W30", own_excl=True, group=g, variant=v, kind=kind, robust=True, boot=b, wsroll=w, n=c["n"]))
        P("")
    # verdict (W30, own excluded)
    def get(g, v, kind):
        for x in results:
            if x["win"] == "W30" and x["own_excl"] and x["group"] == g and x["variant"] == v and x["kind"] == kind:
                return x
    def clears(g, v):
        zs = []
        for kind in ("read", "edit"):
            c = get(g, v, kind)
            if not c or "prec" not in c or c["n"] < MIN_N:
                return False, None
            pr = c["prec"]
            if not (pr["z"] >= Z_BAR and pr["obs"] > pr["roll"]):
                return False, [get(g, v, k)["prec"]["z"] if "prec" in (get(g, v, k) or {}) else None for k in ("read", "edit")]
            zs.append(pr["z"])
        return True, zs
    scorable_main = all(get("main", "V0", k) and "prec" in get("main", "V0", k) and get("main", "V0", k)["n"] >= MIN_N for k in ("read", "edit"))
    vg = "main" if scorable_main else "all"
    P("")
    P("## VERDICT (rule from section 1.7)")
    P(f"main group scorable at W30 (n>=30 reads and edits for V0): {scorable_main}  -> verdict-bearing group: {vg}")
    cl = {}
    for v in VARIANTS:
        ok, zs = clears(vg, v)
        cl[v] = (ok, zs)
        P(f"{vg} {v} ({VDESC[v]}): clears={ok}  z(prec) reads/edits = {zs}")
    json.dump(dict(header=out[:8], verdict_group=vg, clears={v: cl[v][0] for v in cl}, results=results),
              open(os.path.join(A.out_dir, f"prereg_{A.tag}.json"), "w"), indent=1, default=str)
    open(os.path.join(A.out_dir, f"prereg_{A.tag}.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
