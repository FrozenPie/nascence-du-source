"""J-4617: the real-moon tide switch. Off == the old sine; on == re-pinned T1b with D-1260's king rate. Pure, no data."""
import datetime as dt
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from core import tide_lunitidal as T, world_clock as W, world_objects as O, world_place as P  # noqa: E402

t0 = dt.datetime(2032, 1, 1, tzinfo=dt.timezone.utc).timestamp()     # a year outside the knot span
ts = [t0 + i * 1800.0 for i in range(365 * 48)]
assert P.TIDE_MODE == "live" and P.tide_live(t0)                     # J-5709: on since 2026-12-12
assert not P.tide_live(P.TIDE_CUTOVER_TS - 1.0)                      # older moments keep the sine
P.TIDE_MODE, P.TIDE_CUTOVER_TS = "shadow", 4102444800.0              # baseline for the off/on comparison below
O.KING_TIDE_GATE_ENABLED = False                                     # this test is the tide switch, gate apart
assert not O.king_tide_heard()
old = [W.tide(t) for t in ts]
for t, d in zip(ts[::97], old[::97]):                                # off: the sine, restated
    ang = 2 * math.pi * (t % W._TIDE_PERIOD_S) / W._TIDE_PERIOD_S
    assert d["level"] == round(0.5 + (0.4 + 0.1 * W._spring_factor(t)) * math.sin(ang), 3)

P.TIDE_MODE = "live"
assert W.tide(t0) == old[0]                                          # mode alone (cutover 2100) changes nothing
P.TIDE_CUTOVER_TS = t0
new = [W.tide(t) for t in ts]
assert new[0]["level"] == round(T.repin(T.level_t1b(t0)), 3)
share = lambda rows, f: sum(map(f, rows)) / len(rows)
for th in (0.2, 0.35, 0.45, 0.5, 0.6, 0.8, 0.92):                    # each shore threshold keeps its share
    a, b = (share(r, lambda d: d["level"] < th) for r in (old, new))
    print("below %.2f: sine %.3f real %.3f" % (th, a, b))
    assert abs(a - b) < 0.015, th
king = share(list(zip(ts, new)), lambda x: O.king_tide_now(x[0], x[1]["level"]))
print("king share %.4f" % king)
assert 0.004 < king < 0.01
assert [T.repin(i / 1000) for i in range(1001)] == sorted(T.repin(i / 1000) for i in range(1001))
print("rising agrees with the next step: %.3f" % (sum((new[i + 1]["level"] > new[i]["level"]) == new[i]["rising"]
                                                     for i in range(len(new) - 1)) / (len(new) - 1)))
print("ALL OK")
