"""Reader for data/transport_cause_shadow.jsonl (J-4382, D-0854, strings Phase 2 / D-0375; J-6537, D-1646).
Usage: python scripts/transport_cause_shadow_read.py [--log PATH] [--since TS] [--json]
  --since TS   read only rows at or after TS (epoch seconds, or ISO like 2026-12-25T09:00:00+00:00; an ISO
               time with no offset is read as UTC). Use the first boot that loaded the code under test.
Metrics: would-fire counts cause vs per-place (pass: cause <= per-place); would_fired_share per scoring over ticks
(D-0375 defeater >90%); one-event identity for multi-place causes (pass: 100%); cause lines silent while
cross-sections fire (kill: cause never fires in the window while its places do).
J-6537 (F-7772): place_fires counts LEVELS (a place line counts on every tick it is over threshold) while a
cause line is consumed the first time it fires, so cause_fires counts EDGES. place_fire_edges counts a place
would-fire only when it starts a run for one line and kind (the line/kind did not would-fire on the tick
before). The silent list holds only causes that were out of cold start on a row where a place fired, when the
row says so (cause_cold, written from J-6537 on); rows without the field count as before."""
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "data" / "transport_cause_shadow.jsonl"


def parse_since(s):
    """Epoch seconds or ISO time -> epoch float. None stays None."""
    if s is None or s == "":
        return None
    try:
        return float(s)
    except (TypeError, ValueError):
        pass
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.timestamp()


def read(path, since=None):
    ticks = causes = cause_fire = place_fire = place_edges = 0
    tick_cause_any = tick_place_any = 0
    multi = multi_ok = 0
    per = {}   # cause -> [cause_fires, place_fires, place_fires on rows where the cause was not known cold]
    edges_by_kind = {}
    prev_firing, cur_firing = set(), set()   # (line_id, kind) that would fire on the last / the current tick
    t0 = t1 = None
    if not Path(path).exists():
        return {"rows": 0, "verdict": "NO-DATA"}
    for line in open(path, encoding="utf-8"):
        try:
            r = json.loads(line)
        except Exception:
            continue
        ts = r.get("ts")
        if since is not None and (ts is None or ts < since):
            continue
        t0 = ts if t0 is None else min(t0, ts or t0); t1 = ts if t1 is None else max(t1, ts or t1)
        if r.get("type") == "tick":
            ticks += 1; tick_cause_any += bool(r.get("cause_any")); tick_place_any += bool(r.get("place_any"))
            prev_firing, cur_firing = cur_firing, set()   # the tick row closes its tick (cause rows come first)
        elif r.get("type") == "cause":
            causes += 1
            pf = 0
            for p in r.get("places", []):
                if not p.get("place_would_fire"):
                    continue
                pf += 1
                key = (p.get("line_id"), p.get("kind"))
                if key not in prev_firing and key not in cur_firing:
                    place_edges += 1
                    edges_by_kind[key[1]] = edges_by_kind.get(key[1], 0) + 1
                cur_firing.add(key)
            cf = 1 if r.get("cause_would_fire") else 0
            cause_fire += cf; place_fire += pf
            d = per.setdefault(r["cause_id"], [0, 0, 0]); d[0] += cf; d[1] += pf
            if r.get("cause_cold") is not True:   # False = warm; absent = an older row that cannot say
                d[2] += pf
            if r.get("n_places", 0) > 1:
                multi += 1
                if len(r.get("event_ids", [])) == 1 and all(p.get("line_id") for p in r.get("places", [])):
                    multi_ok += 1
    silent = sorted(c for c, (cf, pf, wpf) in per.items() if cf == 0 and wpf > 0)
    silent_cold = sorted(c for c, (cf, pf, wpf) in per.items() if cf == 0 and pf > 0 and wpf == 0)
    span_days = ((t1 - t0) / 86400.0) if t0 is not None and t1 is not None else 0.0
    out = {"rows": ticks + causes, "ticks": ticks, "span_days": round(span_days, 2), "since": since,
           "cause_fires": cause_fire, "place_fires": place_fire,
           "place_fire_edges": place_edges, "place_fire_edges_by_kind": edges_by_kind,
           "cause_le_place": cause_fire <= place_fire,
           "cause_le_place_edges": cause_fire <= place_edges,
           "would_fired_share_cause": round(tick_cause_any / ticks, 3) if ticks else None,
           "would_fired_share_place": round(tick_place_any / ticks, 3) if ticks else None,
           "multi_place_rows": multi, "one_event_identity": round(multi_ok / multi, 3) if multi else None,
           "causes_silent_while_places_fire": silent[:20], "n_silent": len(silent),
           "n_silent_cold_only": len(silent_cold)}
    flags = []
    if cause_fire > place_fire: flags.append("KILL: cause fires more than per-place")
    if cause_fire > place_edges: flags.append("DEFEATER: cause fires exceed place fire edges (D-1646)")
    if (out["would_fired_share_cause"] or 0) > 0.9: flags.append("DEFEATER: would_fired_share cause > 90%")
    if multi and multi_ok != multi: flags.append("DEFEATER: one-event identity < 100%")
    if silent and span_days >= 7: flags.append("DEFEATER: cause line out of cold start silent 7d while places fire")
    out["flags"] = flags
    out["verdict"] = "NO-DATA" if not ticks else ("FAIL" if flags else ("PASS" if span_days >= 7 else "PASS-SO-FAR (<7d)"))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(DEFAULT))
    ap.add_argument("--since", default=None, help="epoch seconds or ISO time; rows before it are skipped")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = read(a.log, parse_since(a.since))
    print(json.dumps(res, indent=None if a.json else 2))
