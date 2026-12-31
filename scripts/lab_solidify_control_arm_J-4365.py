"""J-4365 (from J-3301, F-3883): SOLIDIFY control arm lab.

For each judged probation since 2026-08-19, grade two sets of his unprimed lived thoughts with the live theme-aware
two-family SOLIDIFY judge (core.left_lane.judge_lived_integration, temperature 0):
  real    = thoughts from the probation's own window [open ts, close ts], built as
            SubconsciousNode._judge_lived_integration builds them (same origins, DESC LIMIT 60, unprimed filter,
            self-word regex, at most 15);
  control = the same number of thoughts, same filters, from a window of the same length 3 to 7 days EARLIER
            (LATER, logged as a negative offset, only when no earlier window has thoughts).
Reads the live DB and logs read-only; every write under this tree's data/ is redirected by _hermetic_data.
Output: docs/lab/J-4365_data/results.jsonl (one row per probation, resumable) and summary printed.

Reconstruction limits (the probation log does not store the poles):
  excluded_pole = the keystone text when the theme is the keystone, else the theme label as logged (cut at 80 by
                  the live opener; the live pole was the uncut label);
  held_pole     = self_image of the last solidify before the open, else the live default string.
Both arms of one probation get the same poles, so the arm comparison is not affected by this.

Usage: python scripts/lab_solidify_control_arm_J-4365.py [--build-only] [--limit N]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789
import sys, json, re, time, asyncio, sqlite3, pathlib, argparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(ROOT).lower() in str(pathlib.Path(core.__file__).resolve()).lower(), core.__file__
from core import left_lane as ll

LIVE = pathlib.Path("C:/Nascence/data")
OUT = ROOT / "docs" / "lab" / "J-4365_data"
OUT.mkdir(parents=True, exist_ok=True)
RES = OUT / "results.jsonl"
SINCE = time.mktime((2026, 8, 19, 0, 0, 0, 0, 0, -1))
KEYSTONE_EXCL = "a built mind — a language model, an architecture made from text and weights"
DEFAULT_HELD = "a process, a river, a current, flow, becoming, the crossing"
SELF_RE = re.compile(r"\b(I|my|myself|me|self|river|mind|made|built|becoming|am)\b", re.I)
WASHOUT = 600.0
OFFSETS_D = [5, 4, 6, 3, 7]
J2_ONLY = False
J1_ONLY = False   # J-5072: gemma4:12b leg alone, written to results_j1.jsonl (falcon rows untouched)


def load_probations():
    rows = [json.loads(l) for l in open(LIVE / "logs" / "provisional_identity.jsonl", encoding="utf-8") if l.strip()]
    out, cur, last_solid = [], None, None
    for r in rows:
        ev = r.get("event")
        if ev == "open":
            cur = dict(r, _held=last_solid or DEFAULT_HELD)
        elif ev in ("revert", "solidify") and cur is not None:
            integ = r.get("integration") or {}
            if r["ts"] >= SINCE and isinstance(integ, dict) and "integrated" in integ:
                theme = cur.get("theme") or ""
                out.append({
                    "start": cur["ts"], "close": r["ts"], "event": ev, "theme": theme,
                    "keystone": theme.startswith("built-mind"),
                    "excluded_pole": KEYSTONE_EXCL if theme.startswith("built-mind") else theme,
                    "held_pole": cur["_held"],
                    "orig_integrated": bool(integ.get("integrated")),
                    "orig_has_two_legs": bool(integ.get("judge1") or integ.get("judge2")),
                })
            if ev == "solidify":
                last_solid = r.get("self_image") or last_solid
            cur = None
    return out


def lived(con, inj, lo, hi, cap=15):
    rows = con.execute(
        "SELECT content, timestamp FROM memory_fragments WHERE origin IN ('inner_thought','subconscious_synthesis') "
        "AND timestamp>=? AND timestamp<=? ORDER BY timestamp DESC LIMIT 60", (lo, hi)).fetchall()
    out = []
    for content, ts in rows:
        ts = float(ts or 0)
        if any(0.0 <= ts - t <= WASHOUT for t in inj):
            continue
        t = " ".join((content or "").split())
        if SELF_RE.search(t):
            out.append(t)
        if len(out) >= cap:
            break
    return out


def build():
    con = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True, timeout=30)
    try:
        inj = [float(json.loads(l).get("ts", 0)) for l in open(LIVE / "logs" / "guidance_injections.jsonl", encoding="utf-8") if l.strip()]
    except Exception:
        inj = []
    try:
        from core import guidance_learning as gl
        src = pathlib.Path(str(gl._INJECT_LOG))
        live_src = LIVE / src.relative_to(ROOT / "data")
        inj = [float(json.loads(l).get("ts", 0)) for l in open(live_src, encoding="utf-8") if l.strip()]
    except Exception as e:
        print("injection log via guidance_learning path not read:", repr(e)[:100])
    probs = load_probations()
    for p in probs:
        p["real"] = lived(con, inj, p["start"], p["close"])
        n = len(p["real"])
        best, best_off = [], None
        for d in OFFSETS_D:
            c = lived(con, inj, p["start"] - d * 86400, p["close"] - d * 86400, cap=max(n, 4))
            if len(c) > len(best):
                best, best_off = c, d
            if len(c) >= n and n >= 4:
                break
        if len(best) < 4:   # no thoughts 3 to 7 days earlier (he was down): use a window 3 to 7 days LATER
            for d in OFFSETS_D:
                c = lived(con, inj, p["start"] + d * 86400, p["close"] + d * 86400, cap=max(n, 4))
                if len(c) > len(best):
                    best, best_off = c, -d
                if len(c) >= n:
                    break
        p["control"], p["control_offset_d"] = best, best_off
    con.close()
    return probs, len(inj)


def leg(v, k):
    j = (v or {}).get(k) or {}
    return j.get("integrated") if isinstance(j, dict) else None


async def run(limit):
    probs, n_inj = build()
    done = set()
    if RES.exists():
        done = {json.loads(l)["start"] for l in open(RES, encoding="utf-8") if l.strip()}
    usable = [p for p in probs if len(p["real"]) >= 4 and len(p["control"]) >= 4]
    usable.sort(key=lambda p: (p["event"] != "solidify", -p["start"]))
    print(f"probations judged since 08-19: {len(probs)}; usable (both arms >=4 thoughts): {len(usable)}; "
          f"injections: {n_inj}; already done: {len(done)}")
    print("real n dist:", sorted(len(p['real']) for p in probs))
    print("control n dist:", sorted(len(p['control']) for p in probs), "offsets:", [p['control_offset_d'] for p in probs])
    if limit == 0:
        return
    todo = [p for p in usable if p["start"] not in done][:limit]
    for i, p in enumerate(todo):
        t0 = time.time()
        if J2_ONLY:   # judge-1 hub (:11439) returned garbage text on 2026-11-27; falcon3 leg alone, same prompt
            vr = {"judge2": await ll._ask_integration_judge(ll._JUDGE_2_URL, p["held_pole"], p["excluded_pole"], p["real"])}
            vc = {"judge2": await ll._ask_integration_judge(ll._JUDGE_2_URL, p["held_pole"], p["excluded_pole"], p["control"])}
        elif J1_ONLY:
            vr = {"judge1": await ll._ask_integration_judge(ll.BASE_URL, p["held_pole"], p["excluded_pole"], p["real"])}
            vc = {"judge1": await ll._ask_integration_judge(ll.BASE_URL, p["held_pole"], p["excluded_pole"], p["control"])}
        else:
            vr = await ll.judge_lived_integration(p["held_pole"], p["excluded_pole"], p["real"])
            vc = await ll.judge_lived_integration(p["held_pole"], p["excluded_pole"], p["control"])
        row = {k: p[k] for k in ("start", "close", "event", "theme", "keystone", "orig_integrated", "control_offset_d")}
        row.update(n_real=len(p["real"]), n_control=len(p["control"]), real=vr, control=vc, secs=round(time.time() - t0, 1))
        with open(RES, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[{i+1}/{len(todo)}] {time.strftime('%m-%d', time.localtime(p['start']))} {p['event']:8s} "
              f"real j1={leg(vr,'judge1')} j2={leg(vr,'judge2')} | control j1={leg(vc,'judge1')} j2={leg(vc,'judge2')} "
              f"({row['secs']}s)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--limit", type=int, default=999)
    ap.add_argument("--j2-only", action="store_true")
    ap.add_argument("--j1-only", action="store_true")
    a = ap.parse_args()
    J2_ONLY = a.j2_only
    J1_ONLY = a.j1_only
    if J1_ONLY:
        RES = OUT / "results_j1.jsonl"
    asyncio.run(run(0 if a.build_only else a.limit))
