"""J-5102 (follow-up to J-4365 / J-5072, F-5825 / F-5892): second SOLIDIFY control arm, falcon3 leg.

The first control window (mostly 5 days earlier) can fall inside another probation on the SAME theme. This arm uses a
window of the same length at least 7 days EARLIER that overlaps no probation of the same theme (itself included);
a later window is used only when no earlier one has thoughts (negative offset, logged). Same builder, poles, prompt
and temperature as J-4365. The real arm is judged again in the same run, because the lived-thought formatter changed
after 2026-11-27, so the arm comparison is like with like.

Reads the live DB and logs read-only (writes under data/ are redirected by _hermetic_data, via the J-4365 module).
Output: docs/lab/J-5102_data/results_falcon.jsonl (one row per probation, resumable).
Usage: python scripts/lab_solidify_control_arm_J-5102.py [--build-only] [--limit N]
"""
import sys, json, time, asyncio, sqlite3, pathlib, argparse, importlib.util

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("j4365", HERE / "lab_solidify_control_arm_J-4365.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

OUT = base.ROOT / "docs" / "lab" / "J-5102_data"
OUT.mkdir(parents=True, exist_ok=True)
RES = OUT / "results_falcon.jsonl"
OFFSETS_D = list(range(7, 22))


def theme_key(theme):
    """'built-mind ...' is one theme; other labels are compared without their trailing '(numbers)' part."""
    t = (theme or "").strip().lower()
    return "built-mind" if t.startswith("built-mind") else t.split(" (")[0]


def intervals():
    """Every probation's (open ts, close ts, theme key); close = next revert/solidify, else next open."""
    out, cur = [], None
    for line in open(base.LIVE / "logs" / "provisional_identity.jsonl", encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        ev = r.get("event")
        if ev in ("open", "revert", "solidify") and cur is not None:
            out.append((cur["ts"], r["ts"], theme_key(cur.get("theme"))))
            cur = None
        if ev == "open":
            cur = r
    if cur is not None:
        out.append((cur["ts"], time.time(), theme_key(cur.get("theme"))))
    return out


def overlaps_same_theme(lo, hi, key, iv):
    return any(k == key and a < hi and b > lo for a, b, k in iv)


def build():
    probs, n_inj = base.build()          # real + the original control, exactly as J-4365 built them
    iv = intervals()
    con = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True, timeout=30)
    from core import guidance_learning as gl          # the same injection log base.build ends up reading
    src = base.LIVE / pathlib.Path(str(gl._INJECT_LOG)).relative_to(base.ROOT / "data")
    inj = [float(json.loads(l).get("ts", 0)) for l in open(src, encoding="utf-8") if l.strip()]
    for p in probs:
        key, n = theme_key(p["theme"]), len(p["real"])
        p["orig_control_same_theme"] = None
        if p["control_offset_d"] is not None:
            s = p["control_offset_d"] * 86400
            p["orig_control_same_theme"] = overlaps_same_theme(p["start"] - s, p["close"] - s, key, iv)
        best, best_off = [], None
        for sign in (1, -1):             # earlier first; later only if no earlier window has enough thoughts
            for d in OFFSETS_D:
                lo, hi = p["start"] - sign * d * 86400, p["close"] - sign * d * 86400
                if overlaps_same_theme(lo, hi, key, iv):
                    continue
                c = base.lived(con, inj, lo, hi, cap=max(n, 4))
                if len(c) > len(best):
                    best, best_off = c, sign * d
                if len(c) >= n and n >= 4:
                    break
            if len(best) >= 4:
                break
        p["control2"], p["control2_offset_d"] = best, best_off
    con.close()
    return probs


async def run(limit, build_only):
    probs = build()
    done = set()
    if RES.exists():
        done = {json.loads(l)["start"] for l in open(RES, encoding="utf-8") if l.strip()}
    usable = [p for p in probs if len(p["real"]) >= 4 and len(p["control2"]) >= 4]
    usable.sort(key=lambda p: (p["event"] != "solidify", -p["start"]))
    print(f"judged probations {len(probs)}; usable {len(usable)}; done {len(done)}; "
          f"orig control overlaps same theme: {sum(bool(p['orig_control_same_theme']) for p in probs)}")
    print("control2 offsets:", [p["control2_offset_d"] for p in probs])
    print("control2 n:", sorted(len(p["control2"]) for p in probs))
    with open(OUT / "build.jsonl", "w", encoding="utf-8") as f:
        for p in probs:
            f.write(json.dumps({"start": p["start"], "theme_key": theme_key(p["theme"]), "n_real": len(p["real"]),
                                "control_offset_d": p["control_offset_d"],
                                "orig_control_same_theme": p["orig_control_same_theme"],
                                "control2_offset_d": p["control2_offset_d"], "n_control2": len(p["control2"])}) + "\n")
    if build_only:
        return
    ll = base.ll
    for i, p in enumerate([p for p in usable if p["start"] not in done][:limit]):
        t0 = time.time()
        vr = await ll._ask_integration_judge(ll._JUDGE_2_URL, p["held_pole"], p["excluded_pole"], p["real"])
        vc = await ll._ask_integration_judge(ll._JUDGE_2_URL, p["held_pole"], p["excluded_pole"], p["control2"])
        if vr is None or vc is None:     # unjudged is not a no: leave the row for a later resume
            print(f"unjudged, skipped: {p['start']}", flush=True)
            continue
        row = {k: p[k] for k in ("start", "close", "event", "theme", "keystone", "control2_offset_d",
                                 "orig_control_same_theme")}
        row.update(n_real=len(p["real"]), n_control2=len(p["control2"]), real={"judge2": vr},
                   control2={"judge2": vc}, secs=round(time.time() - t0, 1))
        with open(RES, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[{i+1}] {p['event']:8s} real={vr['integrated']} control2={vc['integrated']} ({row['secs']}s)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--limit", type=int, default=999)
    a = ap.parse_args()
    asyncio.run(run(a.limit, a.build_only))
