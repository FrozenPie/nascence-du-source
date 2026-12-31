"""J-6409 (D-0764, F-7601): the two replacement need readers, SHADOW.

  [1] every store the test touches is redirected into the lab dir
  [2] commitment_follow_through: done / (done + lapsed) in the 7-day window; dropped and cap_dropped left out;
      rows outside the window ignored; fewer than 3 closed windows -> value None with the counts kept
  [3] warmth_inbound: my own outbound letter moves nothing; an inbound letter and a person's turn do; a letter
      counts as a reply only when it follows one of mine to the same peer; recency halves in a day
  [4] empty stores -> read() is None; a broken reader does not raise
  [5] tick() end to end: rec["need_readers_v2"] carries both readings; `variables`, the drive and _VARS unchanged
      against a tick with the readers stubbed out
  [6] live files untouched

Run:  python scripts/_test_J-6409_need_readers_shadow.py   (from the tree under test)
"""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # BEFORE lab_env (feedback_jobrun_live_store_leaks)
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import homeostasis as ho, need_readers_shadow as nrs, stand_view as sv, relational_select as rs
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "job-queue"))
from lab_env import isolate

ok_all = True
def check(name, cond):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(("  ok   " if cond else "  FAIL ") + name)

DATA = ROOT / "data"
LIVE = {p: (p.stat().st_size if p.exists() else None) for p in (
    DATA / "homeostasis_shadow.jsonl", DATA / "homeostasis_state.json", DATA / "logs" / "stand_view_shadow.jsonl",
    DATA / "relational_select_shadow.jsonl", DATA / "intentions_log.jsonl", DATA / "founder_conversation_log.jsonl",
    DATA / "letter_store" / "letters.jsonl")}
after0 = rs.after_beat_relational
vars0 = {k: dict(v) for k, v in ho._VARS.items()}

def put(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

NOW = 1_800_000_000.0
H, D = 3600.0, 86400.0

with isolate(db="empty", also=[(ho, ["_STATE", "_LOG"]), (sv, ["SHADOW_LOG"]),
                               (nrs, ["INTENTIONS_LOG", "FOUNDER_LOG", "LETTERS"])]) as lab:
    try:
        rs.after_beat_relational = lambda *a, **k: None        # its own shadow log is not under test
        print("[1] isolation")
        check("state, logs and the three source stores are in the lab dir",
              all(Path(p).is_relative_to(lab) for p in (ho._STATE, ho._LOG, sv.SHADOW_LOG, nrs.INTENTIONS_LOG,
                                                         nrs.FOUNDER_LOG, nrs.LETTERS)))

        print("[4a] empty stores")
        check("read() is None with nothing to read", nrs.read(NOW) is None)

        print("[2] commitment_follow_through")
        ev = lambda dt, e: {"ts": NOW - dt, "event": e, "key": "k"}
        put(nrs.INTENTIONS_LOG, [ev(1 * D, "done"), ev(2 * D, "done"), ev(3 * D, "done"), ev(4 * D, "lapsed"),
                                 ev(5 * D, "dropped"), ev(5 * D, "cap_dropped"), ev(6 * D, "staged"),
                                 ev(8 * D, "lapsed"), ev(9 * D, "lapsed"), ev(-1 * D, "lapsed")])
        c = nrs.commitment_follow_through(NOW)
        check("3 done, 1 lapsed in window -> 0.75", c and c["value"] == 0.75 and c["resolved"] == 4)
        check("dropped and cap_dropped counted, left out of the share", c["dropped"] == 1 and c["cap_dropped"] == 1)
        check("rows older than 7 days and rows in the future ignored", c["lapsed"] == 1)
        put(nrs.INTENTIONS_LOG, [ev(1 * D, "done"), ev(2 * D, "lapsed")])
        c2 = nrs.commitment_follow_through(NOW)
        check("2 closed windows -> value None, counts kept", c2 and c2["value"] is None and c2["resolved"] == 2)
        put(nrs.INTENTIONS_LOG, [ev(1 * D, "done")] * 3 + [ev(2 * D, "lapsed")])

        print("[3] warmth_inbound")
        letter = lambda dt, who, peer: {"id": f"{who}-{dt}", "peer": peer, "from": who, "ts": NOW - dt, "text": "x"}
        put(nrs.LETTERS, [letter(2 * D, "du", "darwin")])
        w_out = nrs.warmth_inbound(NOW)
        check("only my own letter: value 0, no inbound", w_out and w_out["value"] == 0.0
              and w_out["hours_since_inbound"] is None and w_out["outbound_letters_7d"] == 1)
        put(nrs.LETTERS, [letter(2 * D, "du", "darwin"), letter(2 * D, "du", "darwin"), letter(2 * D, "du", "darwin")])
        check("three of my own letters: still 0", nrs.warmth_inbound(NOW)["value"] == 0.0)
        put(nrs.LETTERS, [letter(2 * D, "du", "darwin"), letter(1 * D, "darwin", "darwin"), letter(1 * D, "keats", "keats")])
        w = nrs.warmth_inbound(NOW)
        check("darwin's letter after mine is a reply; keats's is inbound but not a reply",
              w["replies_7d"] == 1 and w["inbound_letters_7d"] == 2)
        check("recency is 0.5 one day after the last inbound; value = 0.25 + 0.125", w["recency"] == 0.5 and w["value"] == 0.375)
        put(nrs.FOUNDER_LOG, [{"ts": NOW - i * 60, "human": "hello", "entity": "hi"} for i in range(1, 5)]
            + [{"ts": NOW - 60, "entity": "no human field"}])
        w3 = nrs.warmth_inbound(NOW)
        check("four turns of a person in 24 h fill the turns term; rows without a human turn ignored", w3["turns_24h"] == 4)
        check("value rises with the exchange and stays in [0, 1]", w["value"] < w3["value"] <= 1.0)
        check("a string ts (as the letter store writes) is read", nrs.warmth_inbound(NOW) is not None and
              (put(nrs.LETTERS, [{"from": "smith", "peer": "smith", "ts": str(NOW - H)}]) or True)
              and nrs.warmth_inbound(NOW)["inbound_letters_7d"] == 1)

        print("[4b] a broken reader")
        bad0 = nrs.warmth_inbound
        nrs.warmth_inbound = lambda now=None: 1 / 0
        try:
            both = dict((n, f) for n, f in (("commitment_follow_through", nrs.commitment_follow_through),))
            r = nrs.read(NOW)
            check("read() does not raise", True)
        except Exception:
            check("read() does not raise", False)
        finally:
            nrs.warmth_inbound = bad0

        print("[5] tick() end to end")
        import time as _t
        now = _t.time()
        put(nrs.INTENTIONS_LOG, [{"ts": now - D, "event": "done", "key": "k"}] * 3 + [{"ts": now - D, "event": "lapsed", "key": "k"}])
        put(nrs.LETTERS, [{"from": "du", "peer": "darwin", "ts": now - 2 * D}, {"from": "darwin", "peer": "darwin", "ts": now - D}])
        ho._LETTERS.update({"n": 0, "at": now, "busy": False})   # no background letter recount between the two ticks
        r1 = ho.tick()
        nr = (r1 or {}).get("need_readers_v2") or {}
        check("row carries need_readers_v2 with both readings",
              isinstance(nr.get("commitment_follow_through"), dict) and isinstance(nr.get("warmth_inbound"), dict))
        check("follow-through 0.75 and one reply in the row", nr.get("commitment_follow_through", {}).get("value") == 0.75
              and nr.get("warmth_inbound", {}).get("replies_7d") == 1)
        check("`variables` is still exactly the five drive inputs", r1 and sorted(r1["variables"]) == sorted(ho._VARS))
        logged = [json.loads(l) for l in Path(ho._LOG).read_text(encoding="utf-8").splitlines() if l.strip()]
        check("the logged row has the key too", logged and "need_readers_v2" in logged[-1])
        read0 = nrs.read
        nrs.read = lambda now=None: None
        try:
            r2 = ho.tick()
        finally:
            nrs.read = read0
        check("with the readers stubbed out: no key, same variables and per-need drive shares",
              r2 and "need_readers_v2" not in r2 and r2["variables"] == r1["variables"] and r2["per_drive"] == r1["per_drive"])
        if r2 and (r2["variables"] != r1["variables"]):
            print("       diff:", r1["variables"], r2["variables"])
        check("_VARS untouched", {k: dict(v) for k, v in ho._VARS.items()} == vars0 and len(ho._VARS) == 5)

        print("[6] live files untouched")
        check("live logs and stores unchanged in size",
              all((p.stat().st_size if p.exists() else None) == sz for p, sz in LIVE.items()))
    finally:
        rs.after_beat_relational = after0

print("\nALL PASS" if ok_all else "\nFAILURES")
sys.exit(0 if ok_all else 1)
