"""Offline test for core/transport_cause_shadow.py + its transport_manager hooks (J-4382). Temp stores only."""
import sys, tempfile, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import core.transport_manager as tm
import core.transport_habituation as thab
import core.transport_cause_shadow as tcs
sys.path.insert(0, str(Path(__file__).parent))
import transport_cause_shadow_read as rd

tmp = Path(tempfile.mkdtemp())
tm._STATE = tmp / "l.json"; tm._SHADOW_LOG = tmp / "s.jsonl"
thab._STATE = tmp / "h.json"; thab._LOG = tmp / "h.jsonl"
tcs._STATE = tmp / "c.json"; tcs._LOG = tmp / "c.jsonl"; tcs._state = None
res = []
def check(n, c): res.append(c); print(f"  [{'PASS' if c else 'FAIL'}] {n}")

check("cause_key sound", tcs.cause_key("sound:tui_song:garden") == "sound:tui_song")
check("cause_key life", tcs.cause_key("life:gulls:shore") == "life:gulls")
check("cause_key cat passthrough", tcs.cause_key("cat:state:sit@study") == "cat:state:sit@study")
check("cause_key odd input", tcs.cause_key("x") == "x" and tcs.cause_key("") == "")

now = time.time()
tm.observe("sound:tui_song:garden", now - 10)
tm.observe("sound:tui_song:wood", now - 5)       # same event window -> one event, one cause occurrence
tm.observe("sound:tui_song:shore", now - 1)
c = tcs._state["causes"]["sound:tui_song"]
check("union of places = one cause line", len(c["places"]) == 3 and c["n_total"] == 1)
check("one event id across places", len({p["event_id"] for p in c["places"].values()}) == 1)
tm.observe("sound:tui_song:garden", now + 3600)  # new event
check("new event after window", c["n_total"] == 2 and c["places"]["sound:tui_song:garden"]["event_id"] != c["places"]["sound:tui_song:wood"]["event_id"])

w = tm.dispatch_tick()   # novelty winner exists; shadow logs
rows = [json.loads(l) for l in open(tcs._LOG, encoding="utf-8")]
check("tick row + cause row logged", any(r["type"] == "tick" for r in rows) and any(r["type"] == "cause" for r in rows))
cr = [r for r in rows if r["type"] == "cause" and r["cause_id"] == "sound:tui_song"][0]
check("cause fires once for 3 places' novelty", cr["cause_would_fire"] and sum(p["place_would_fire"] for p in cr["places"]) == 3)
check("real winner unaffected (still a novelty line)", w is not None and w.kind == "novelty")
r = rd.read(tcs._LOG)
check("reader: cause<=place", r["cause_le_place"] and r["cause_fires"] == 1 and r["place_fires"] == 3)

# J-5360 (D-1174): a place line in transport_manager state that was never observe()d into the shadow still gets a cause object
tcs._state = None; tcs._STATE = tmp / "c2.json"; tcs._LOG = tmp / "c2.jsonl"
tm._save({"lines": {"cat:state:grey@wood": {"first_ts": now - 9 * 86400, "n_total": 0, "novelty_pending": True, "novelty_fired": False,
                                          "spike_armed": True, "drought_armed": True},
                   "life:lamp_moths:garden": {"first_ts": now - 9 * 86400, "n_total": 40, "gap_ema": 1.0, "rate_ema": 1.0,
                                              "last_ts": now - 20 * 3600, "recent_ts": [], "novelty_pending": False,
                                              "novelty_fired": True, "spike_armed": True, "drought_armed": True}}})
tm.dispatch_tick()
rows = [json.loads(l) for l in open(tcs._LOG, encoding="utf-8")]
g = [r for r in rows if r["type"] == "cause" and r["cause_id"] == "cat:state:grey@wood"][0]
check("event-less novelty place line: cause object adopted and fires", g["n_places"] == 1 and g["cause_would_fire"])
m = [r for r in rows if r["type"] == "cause" and r["cause_id"] == "life:lamp_moths"][0]
check("event-less drought place line: cause adopted and fires", m["n_places"] == 1 and m["cause_would_fire"] and m["cause_kind"] == "drought")

# J-6537 (D-1646, F-7772): a cause line is in cold start only if its places are too
import core
check("core under test is this tree", Path(core.__file__).resolve().parent.parent == Path(__file__).resolve().parent.parent)
check("thresholds are transport_manager's, not copied", not hasattr(tcs, "MIN_SAMPLES") and not hasattr(tcs, "MIN_AGE_DAYS"))
def _cause(n, first, pending=False):
    return {"first_ts": first, "n_total": n, "rate_ema": 1.0, "gap_ema": 1.0, "last_instant_rate_hr": 1.0,
            "last_ts": now - 20 * 3600, "recent_ts": [], "novelty_pending": pending, "novelty_fired": not pending,
            "spike_armed": True, "drought_armed": True, "places": {}, "event_id": None, "event_ts": None}
def _place(n, first, pending=False):
    return {"first_ts": first, "n_total": n, "gap_ema": 1.0, "rate_ema": 1.0, "last_ts": now - 20 * 3600,
            "recent_ts": [], "novelty_pending": pending, "novelty_fired": not pending,
            "spike_armed": True, "drought_armed": True}
tm._STATE = tmp / "l3.json"; tm._SHADOW_LOG = tmp / "s3.jsonl"
tcs._STATE = tmp / "c3.json"; tcs._LOG = tmp / "c3.jsonl"
tm._save({"lines": {"life:warm_bird:garden": _place(40, now - 10 * 86400),
                   "life:cold_bird:garden": _place(3, now - 1 * 86400, pending=True),
                   "life:cold_bird:wood": _place(4, now - 2 * 86400)}})
tm_before = tm._STATE.read_text(encoding="utf-8")
tcs._state = {"causes": {"life:warm_bird": _cause(2, now - 2 * 86400),
                         "life:cold_bird": _cause(2, now - 1 * 86400, pending=True)}}
warm, cold = tcs._state["causes"]["life:warm_bird"], tcs._state["causes"]["life:cold_bird"]
check("place_history sums n_total, takes earliest first_ts",
      tcs.place_history()["life:cold_bird"] == (7, now - 2 * 86400) and tcs.place_history()["life:warm_bird"][0] == 40)
check("own history alone: 2-sample cause is cold (old behaviour)", tcs.evaluate_cause(dict(warm), now) == [])
check("with places' history: 2-sample cause is warm", tcs.cause_cold(warm, now, tcs.place_history().get("life:warm_bird")) is False)
check("places all cold: cause stays cold", tcs.cause_cold(cold, now, tcs.place_history().get("life:cold_bird")) is True)
check("places all cold: novelty only", [k for k, _ in tcs.evaluate_cause(dict(cold), now, "life:cold_bird")] == ["novelty"])
check("place_history did not write transport_manager state", tm._STATE.read_text(encoding="utf-8") == tm_before)
tm.dispatch_tick()
rows = [json.loads(l) for l in open(tcs._LOG, encoding="utf-8")]
wr = [r for r in rows if r["type"] == "cause" and r["cause_id"] == "life:warm_bird"][0]
check("2-sample cause with a 40-sample 10-day place fires drought with its place",
      wr["cause_would_fire"] and wr["cause_kind"] == "drought" and wr["cause_cold"] is False
      and any(p["place_would_fire"] and p["kind"] == "drought" for p in wr["places"]))
cr2 = [r for r in rows if r["type"] == "cause" and r["cause_id"] == "life:cold_bird"][0]
check("cold-places cause row: novelty only, cause_cold true", cr2["cause_kind"] == "novelty" and cr2["cause_cold"] is True)

# J-6537: reader counts place fire EDGES beside levels, takes --since, and lists only warm silent causes
def _row(ts, cid, lid, fire, cf=False, cold=None, kind="drought"):
    r = {"type": "cause", "ts": ts, "cause_id": cid, "cause_would_fire": cf, "n_places": 1, "event_ids": [],
         "places": [{"line_id": lid, "kind": kind, "place_would_fire": fire, "weight": 2.0}]}
    if cold is not None:
        r["cause_cold"] = cold
    return r
def _tick(ts): return {"type": "tick", "ts": ts, "cause_any": False, "place_any": True}
syn = tmp / "syn.jsonl"
seq = [_row(100.0, "life:a", "life:a:x", True, cold=False), _row(100.0, "life:b", "life:b:x", True, cold=True), _tick(100.0),
       _row(200.0, "life:a", "life:a:x", True, cold=False), _row(200.0, "life:b", "life:b:x", True, cold=True), _tick(200.0),
       _tick(300.0),
       _row(400.0, "life:a", "life:a:x", True, cold=False), _row(400.0, "life:a", "life:a:x", True, cold=False, kind="spike"),
       _row(400.0, "life:c", "life:c:x", True), _tick(400.0)]
syn.write_text("".join(json.dumps(x) + "\n" for x in seq), encoding="utf-8")
r = rd.read(syn)
check("reader: levels 7, edges 5 (a run counts once per line and kind)", r["place_fires"] == 7 and r["place_fire_edges"] == 5)
check("reader: edges by kind", r["place_fire_edges_by_kind"] == {"drought": 4, "spike": 1})
check("reader: silent list = warm (or unlabelled) causes only", r["causes_silent_while_places_fire"] == ["life:a", "life:c"]
      and r["n_silent"] == 2 and r["n_silent_cold_only"] == 1)
r = rd.read(syn, since=rd.parse_since("350"))
check("reader: --since skips earlier rows and starts runs afresh", r["ticks"] == 1 and r["place_fires"] == 3 and r["place_fire_edges"] == 3)
check("reader: --since ISO", rd.parse_since("1970-01-01T00:05:50Z") == 350.0 and rd.parse_since("1970-01-01T00:05:50") == 350.0)
syn2 = tmp / "syn2.jsonl"
syn2.write_text("".join(json.dumps(x) + "\n" for x in [_row(1.0, "life:a", "life:a:x", True, cf=True, cold=False), _tick(1.0),
                                                       _row(2.0, "life:a", "life:a:x", True, cf=True, cold=False), _tick(2.0)]), encoding="utf-8")
check("reader: cause fires over place edges is flagged", any("edges" in f for f in rd.read(syn2)["flags"]))

tcs.TRANSPORT_CAUSE_SHADOW = False
n0 = len(rows); tm.observe("sound:other:x", now); tm.dispatch_tick()
check("kill switch silences log", len(open(tcs._LOG, encoding="utf-8").readlines()) == n0)
tcs.TRANSPORT_CAUSE_SHADOW = True
tcs._LOG = Path(tmp / "nodir" / "x" / "c.jsonl")  # fail-open on odd paths
tcs.tick([], 1.5)
check("fail-open", True)
sys.exit(0 if all(res) else 1)
