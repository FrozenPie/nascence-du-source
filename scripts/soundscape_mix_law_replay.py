"""J-6702: replay candidate masking laws over data/soundscape_mix_shadow.jsonl (offline, read only).

Rows carry keys and audibility, not the six-axis points. Two point sources are replayed:
  registry  the fixed coords() of each key
  string    the constructed sidecar string (what mix() itself reads), at the presence age rebuilt from the rows'
            own timestamps (600 s gap = new presence). APPROXIMATE for events that had a real fire stamp
            (sound_string_shadow._event_elapsed) and across restarts.
The "current" form prints how closely each source reproduces the logged law verdicts. A key under the audible
floor counts as law-masked only if it was over the floor on its own; otherwise it is "faint" (its own string is
quiet or over). The cap of 4 cannot move either. Reader measures come from soundscape_mix_shadow_read.evaluate().
No model calls, writes nothing. Usage: python scripts/soundscape_mix_law_replay.py --log PATH --sidecar PATH [--all]
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core import soundscape as S                      # noqa: E402
from core import sound_string_shadow as SS            # noqa: E402
import soundscape_mix_shadow_read as R                # noqa: E402


def _d(a, b):
    return math.sqrt(sum((a[x] - b[x]) ** 2 for x in S._AXES))


# Each form: masking level that masker i puts on masked j, from (energy_i, distance).
FORMS = {
    "current E_i-d":        lambda e, d: e - d,
    "wider E_i-0.85d":      lambda e, d: e - 0.85 * d,
    "wider E_i-0.8d":       lambda e, d: e - 0.8 * d,
    "wider E_i-0.75d":      lambda e, d: e - 0.75 * d,
    "wider E_i-0.6d":       lambda e, d: e - 0.6 * d,
    "wider E_i-0.5d":       lambda e, d: e - 0.5 * d,
    "gauss s=0.3":          lambda e, d: e * math.exp(-(d / 0.3) ** 2),
    "gauss s=0.4":          lambda e, d: e * math.exp(-(d / 0.4) ** 2),
    "gauss s=0.5":          lambda e, d: e * math.exp(-(d / 0.5) ** 2),
}


def string_points(rows: list[dict], sidecar: dict) -> list[dict]:
    """Per row, key -> point, the way _mix_points builds it (minus real fire stamps)."""
    first, last, out = {}, {}, []
    for r in rows:
        now, pts = r["ts"], {}
        for k in r["keys"]:
            if k not in first or now - last[k] > 600.0:
                first[k] = now
            last[k] = now
            e = sidecar.get(k)
            p = SS.point_on_string(e, max(0.0, now - first[k]))[0] if e else S.coords(k)
            if p:
                pts[k] = p
        out.append(pts)
    return out


def replay(row: dict, form, pts_all: dict) -> dict:
    """One row under one form. Law-masked = over the audible floor on its own and under it after masking; a key
    under the floor on its own ("faint") is counted apart."""
    pts = {k: pts_all[k] for k in row["keys"] if k in pts_all}
    aud, law, faint, partial = {}, [], [], []
    for j, pj in pts.items():
        m = max([form(pi["energy"], _d(pi, pj)) for i, pi in pts.items() if i != j] + [0.0])
        a = max(0.0, pj["energy"] - m)
        aud[j] = a
        if a < S.MIX_AUDIBLE_MIN:
            (law if pj["energy"] >= S.MIX_AUDIBLE_MIN else faint).append(j)
        elif m > 0:
            partial.append(j)
    ok = sorted((k for k, a in aud.items() if a >= S.MIX_AUDIBLE_MIN), key=lambda k: (-aud[k], k))
    audible, crowded = ok[:S.MIX_MAX_AUDIBLE], ok[S.MIX_MAX_AUDIBLE:]
    comp = None
    if audible:
        w = sum(aud[k] for k in audible)
        comp = {x: sum(aud[k] * pts[k][x] for k in audible) / w for x in S._AXES}
    return {"ts": row["ts"], "place": row["place"], "keys": row["keys"], "n_active": len(pts),
            "n_audible": len(audible), "masked": [k for k in pts if k not in audible], "crowded": crowded,
            "composite": comp, "_law": law, "_faint": faint, "_partial": partial}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(R.DEFAULT_LOG))
    ap.add_argument("--sidecar", default=str(SS._SIDECAR))
    ap.add_argument("--all", action="store_true", help="include rows from before the cap of 4")
    a = ap.parse_args()
    rows = R.load(Path(a.log))
    if not a.all:
        rows = [r for r in rows if "max_audible" in r]
    keys = {k for r in rows for k in r["keys"]}
    reg = {k: S.coords(k) for k in keys if S.coords(k)}
    sidecar = json.loads(Path(a.sidecar).read_text(encoding="utf-8"))
    act = sum(len(r["keys"]) for r in rows)
    print(f"core={S.__file__}\nrows={len(rows)} active_entries={act} keys={len(keys)} "
          f"unregistered={sorted(keys - set(reg))} no_string={sorted(keys - set(sidecar))}")

    logged_law = {(i, k) for i, r in enumerate(rows) for k in set(r["masked"]) - set(r.get("crowded", []))}
    sources = {"registry": [reg] * len(rows), "string": string_points(rows, sidecar)}
    for src, name, form in [(src, n, f) for src in sources for n, f in FORMS.items()]:
        out = [replay(r, form, p) for r, p in zip(rows, sources[src])]
        law = sum(len(o["_law"]) for o in out)
        faint = sum(len(o["_faint"]) for o in out)
        partial = sum(len(o["_partial"]) for o in out)
        ev = R.evaluate(out)
        # reader-definition law share (faint included), per place and overall
        print(f"\n== [{src}] {name}: law_share={law / act:.4f} faint_unmasked={faint / act:.4f} "
              f"reader_law_share={ev['law_masked_share']} partly_reduced={partial / act:.4f}")
        print(f"   masked_share={ev['masked_share']} crowded={ev['crowded_share']} audible_p90={ev['n_audible_p90']} "
              f"tick={ev['tick_step_median']} place={ev['place_step_median']}")
        by = collections.defaultdict(lambda: [0, 0])
        for o in out:
            by[o["place"]][0] += len(o["_law"])
            by[o["place"]][1] += o["n_active"]
        print("   by place (something masks it): " + " ".join(f"{p}={n / d:.3f}" for p, (n, d) in sorted(by.items()) if d))
        top = collections.Counter(k for o in out for k in o["_law"])
        tot = collections.Counter(k for o in out for k in o["keys"])
        print("   top law-masked (share of its rows): " + " ".join(f"{k}={n}({n / tot[k]:.2f})" for k, n in top.most_common(8)))
        print(f"   keys masked in >=90% of their rows: {sorted(k for k, n in top.items() if n / tot[k] >= 0.9)}")
        if name.startswith("current"):
            got = {(i, k) for i, o in enumerate(out) for k in o["_law"] + o["_faint"]}
            print(f"   reproduction of logged law verdicts: logged={len(logged_law)} replay={len(got)} "
                  f"both={len(got & logged_law)}")


if __name__ == "__main__":
    main()
