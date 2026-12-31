"""J-5354 (D-1164): offline replay of recorded cat ticks with the study door forced SHUT, through the real
cat_hole Phase 1 hooks. Reads the ledgers under --data (read only); writes only beside this file.

Run from a git worktree, so `core` and its data/ paths are never the live ones:
    python docs/lab/cat_hole_replay/replay.py --data C:/Nascence/data

Limits: the record was made with the door open and is not re-simulated (a refused crossing does not hold her
for the next row). Wind is not recorded, so draught is read calm. can_get_in and leave_route are asked on
every outdoor / indoor tick, so their counts are upper bounds, not call frequencies.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True


def _fence(event: str, args: tuple) -> None:
    """Refuse any database open and any file write outside OUT."""
    if event == "sqlite3.connect":
        raise PermissionError(f"replay: no database access ({args[0]})")
    paths: tuple = ()
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        mode, flags = args[1], args[2] or 0
        if (mode and set(mode) & set("wax+")) or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
            paths = (args[0],)
    elif event in ("os.remove", "os.mkdir"):
        paths = (args[0],)
    elif event == "os.rename":
        paths = (args[0], args[1])
    for p in paths:
        full = Path(os.fsdecode(p)).resolve()
        if full != OUT and OUT not in full.parents and str(full).lower() not in ("nul", "\\\\.\\nul"):
            if event == "os.mkdir" and full in OUT.parents:
                continue
            raise PermissionError(f"replay: write outside the lab dir refused ({full})")


def _rows(path: Path, bad: collections.Counter) -> list[dict]:
    out = []
    for line in path.read_bytes().split(b"\n"):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            bad[path.name] += 1
    return out


class _Clock:
    now = 0.0

    def time(self) -> float:
        return self.now


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    data = Path(ap.parse_args().data)

    from core import cat, cat_ears, cat_hole, cat_tom, sensorium, study_life

    sys.addaudithook(_fence)
    log = OUT / "would_have.jsonl"
    if log.exists():
        log.unlink()
    clock = _Clock()
    cat_hole.time = clock                    # row ts and the 300 s throttle follow the recorded clock
    cat_hole._LOG = log
    cat_hole.ROTATE_BYTES = 10 ** 9
    cat_hole._FLAGS = OUT / "no_flags.json"  # absent: cat_hole_live False
    study_life.door_open = lambda: False
    study_life._st = lambda: {"door_open": False, "window_open": False}
    sensorium.state.clear()
    sensorium.state.update({"wind": "calm", "location": "study"})

    bad: collections.Counter = collections.Counter()
    asked: collections.Counter = collections.Counter()
    written: collections.Counter = collections.Counter()
    real_row = cat_hole.shadow_row

    def counting_row(kind: str, **fields) -> bool:
        key = f"{kind}:{fields['via']}" if "via" in fields else kind
        asked[key] += 1
        ok = real_row(kind, **fields)
        written[key] += int(ok)
        return ok

    cat_hole.shadow_row = counting_row

    ticks = [r for r in _rows(data / "cat_loop_ledger.jsonl", bad) if r.get("kind") == "publish"]
    reacts = [r for r in _rows(data / "cat_reactions.jsonl", bad) if r.get("kind") == "reaction"]
    toms = [r for r in _rows(data / "cat_tom_ledger.jsonl", bad) if r.get("kind") == "hides"]
    events = sorted([(r["ts"], "tick", r) for r in ticks] + [(r["ts"], "react", r) for r in reacts]
                    + [(r["ts"], "tom_hides", r) for r in toms], key=lambda e: e[0])

    indoor = cat._INDOOR_SPOTS
    stats: collections.Counter = collections.Counter()
    crossings: list[tuple[float, str, str]] = []   # (ts, from, to) at the tick gate
    prev: str | None = None
    raw: str | None = None                          # J-5688: the previous tick, legs included
    for ts, src, r in events:
        clock.now = ts
        if src == "tick":
            tup = r["tuple"]
            loc, act = str(tup.get("location") or ""), str(tup.get("activity") or "")
            was, raw = raw, loc
            if loc == "in_transit" and was in indoor:
                stats["legs_started_from_indoors"] += 1      # shut door: _depart now refuses these
            if was == "in_transit" and loc in indoor:
                stats["legs_landed_indoors"] += 1
                cat.state = {"location": loc, "activity": act}
                cat._hold_shut_landing(ts)                   # J-5688: the landing's own check
                stats[f"leg_landing_after_fix={cat.state['location']}"] += 1
            if loc == "in_transit":
                stats["ticks_in_transit_skipped"] += 1
                continue
            stats["ticks"] += 1
            stats["recorded_had_enough"] += int(act == "had_enough")
            study_life.draught()
            cat.state = {"location": loc, "activity": act}
            if loc in indoor:
                stats["indoor_ticks"] += 1
                stats[f"leave_route={cat._leave_route()}"] += 1
            else:
                cat._can_get_in(loc)
            if act == "live_mouse":
                stats["recorded_live_mouse"] += 1
                cat_hole.note_live_mouse(False, ts)
            if prev is not None and (prev in indoor) != (loc in indoor):
                if loc in ("gone", "away_hunting"):
                    if prev in indoor:
                        stats["indoor_exit_to_gone_or_hunting_gate_skips"] += 1
                        cat.state = {"location": loc, "activity": act}
                        cat._hold_unseen_exit(prev)     # J-5663: the tick's own check for these exits
                        stats[f"unseen_exit_after_fix={cat.state['location']}"] += 1
                else:
                    crossings.append((ts, prev, loc))
                    cat_hole.gap_crossing(dict(cat.state), ts)
            prev = loc
        elif src == "react":
            cue = str(r.get("cue") or "")
            before, to = (r.get("before") or {}).get("loc"), (r.get("to") or {}).get("loc")
            may_cross = (cue in ("hard_wind", "tom", "dawn_chorus") or r.get("response") in ("comes to the gate", "inspects"))
            if may_cross and before and to and before != "in_transit" and (before in cat_ears._INDOORS) != (to in cat_ears._INDOORS):
                stats["reaction_wall_crossings"] += 1
                cat.state = {"location": before, "activity": (r.get("before") or {}).get("act"), "mood": ""}
                done = cat_ears._begin(cat.state, ts, "replay", cue, to, str((r.get("to") or {}).get("act")), "")
                stats[f"reaction_result={(done.get('to') or {}).get('act')}"] += 1
        else:
            stats["recorded_tom_hides"] += 1
            cat_tom._gap_way()               # the call cat_tom._settle_fight makes when the door is shut

    # Second pass, flag forced ON in this process only: where does a gap crossing actually leave her?
    cat_hole.shadow_row = lambda kind, **f: False
    cat_hole.cat_hole_live = lambda: True
    moved: collections.Counter = collections.Counter()
    for ts, src_loc, dest in crossings:
        st = {"location": dest}
        cat_hole.gap_crossing(st, ts)
        way = "out" if src_loc in indoor else "in"
        moved[f"{way}: {dest} -> {st['location'] if st['location'] == dest else 'a hidden indoor spot'}"] += 1
    probe = {}
    for dest in ("wood", "shore", "in_transit", *sorted(set(cat.HIDDEN_SPOTS) - cat._HIDDEN_INDOORS)):
        st = {"location": dest}
        cat_hole.quiet_arrival(st, 0.0)
        probe[dest] = "kept" if st["location"] == dest else "moved indoors"

    summary = {
        "job": "J-5354+J-5688", "first_ts": events[0][0], "last_ts": events[-1][0],
        "stats": dict(sorted(stats.items())), "hook_calls": dict(sorted(asked.items())),
        "rows_written": dict(sorted(written.items())), "rows_total": sum(written.values()),
        "tick_gate_crossings": len(crossings), "live_pass": dict(sorted(moved.items())),
        "quiet_arrival_probe": probe, "unreadable_lines": dict(bad),
        "indoor_sets_differ": sorted(set(cat_ears._INDOORS) ^ set(indoor)),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
