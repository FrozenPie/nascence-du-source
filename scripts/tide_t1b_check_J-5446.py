"""J-5446: fit and score T1b (perigee + diurnal terms) in core/tide_lunitidal.py. Read-only; writes nothing.

Data: the LINZ January and July 2026 rows (Lyttelton and Sumner Head), as keyed by J-4617.

Written before the first T1b number was looked at:
  PRIMARY  three new numbers (perigee gain, diurnal cos, diurnal sin); R_S2 stays at T1's shipped value.
  SECOND   the same plus a refitted S2 ratio for heights (four numbers), reported beside it.
  Fit: least squares on Lyttelton high AND low waters of one month; score on the other month, both ports.
  Pass: timing within 45 min on 9 of 10 of J-4617's pre-registered HWs of the scored month's season (all HWs of the
  month are printed too, pass = 90%), and at least 90% of HW pairs >= 0.2 m apart ordered right, Jan->Jul and Jul->Jan,
  at both ports.
  UNTOUCHED month (--march CSV): March 2026 Lyttelton from the LINZ year CSV, module constants, no refit. Written before
  any March number was looked at: PASS = at least 90% of all March HWs timed within 45 min AND at least 90% of HW
  pairs >= 0.2 m apart ordered right. LWs and T1 are printed beside it and do not decide.

Run:  python scripts/tide_t1b_check_J-5446.py
      python -I scripts/tide_t1b_check_J-5446.py --march PATH/TO/Lyttelton_2026.csv
"""
import datetime as dt
import itertools
import math
import os
import site
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import core  # noqa: E402
from core import tide_lunitidal as T  # noqa: E402

sys.path.append(site.getusersitepackages())  # python -I drops it; numpy lives there
import numpy as np  # noqa: E402

# rows and helpers copied whole from J-4617's harness (that file is not in git)
LYT_JAN = """1,02:46,2.5,09:06,0.6,15:12,2.4,21:25,0.4
2,03:47,2.5,10:06,0.5,16:11,2.4,22:25,0.4
3,04:47,2.6,11:04,0.4,17:10,2.5,23:24,0.4
4,05:44,2.7,12:01,0.4,18:08,2.5
5,00:22,0.3,06:39,2.7,12:57,0.4,19:05,2.5
6,01:17,0.3,07:33,2.6,13:50,0.4,20:01,2.5
7,02:11,0.4,08:26,2.6,14:43,0.5,20:56,2.4
8,03:02,0.5,09:19,2.5,15:34,0.5,21:50,2.4
9,03:53,0.6,10:11,2.4,16:25,0.6,22:42,2.3
10,04:45,0.7,11:02,2.3,17:16,0.7,23:32,2.3
11,05:39,0.7,11:52,2.2,18:07,0.7
12,00:22,2.2,06:34,0.8,12:41,2.2,18:57,0.7
13,01:12,2.2,07:29,0.8,13:30,2.1,19:45,0.8
14,02:03,2.2,08:20,0.9,14:19,2.1,20:32,0.8
15,02:54,2.2,09:09,0.8,15:08,2.1,21:18,0.8
16,03:42,2.2,09:55,0.8,15:54,2.1,22:03,0.8
17,04:27,2.2,10:39,0.8,16:38,2.1,22:47,0.7
18,05:08,2.3,11:21,0.8,17:20,2.1,23:31,0.7
19,05:47,2.3,12:04,0.7,18:02,2.1
20,00:14,0.7,06:27,2.3,12:45,0.7,18:45,2.2
21,00:57,0.7,07:08,2.3,13:27,0.7,19:29,2.2
22,01:40,0.6,07:52,2.3,14:10,0.6,20:16,2.2
23,02:24,0.6,08:38,2.3,14:54,0.6,21:04,2.3
24,03:10,0.6,09:27,2.3,15:40,0.6,21:53,2.3
25,03:59,0.6,10:18,2.3,16:30,0.6,22:44,2.3
26,04:53,0.7,11:10,2.3,17:23,0.6,23:37,2.3
27,05:52,0.7,12:04,2.3,18:18,0.6
28,00:32,2.4,06:53,0.7,13:00,2.3,19:15,0.6
29,01:32,2.4,07:54,0.6,14:00,2.3,20:13,0.5
30,02:34,2.5,08:54,0.6,15:00,2.3,21:12,0.5
31,03:35,2.5,09:51,0.5,15:59,2.4,22:11,0.4"""

LYT_JUL = """1,05:17,2.1,11:26,0.7,17:40,2.3,23:58,0.7
2,05:59,2.1,12:07,0.7,18:19,2.3
3,00:39,0.7,06:42,2.1,12:48,0.7,19:00,2.3
4,01:20,0.7,07:26,2.1,13:30,0.7,19:43,2.3
5,02:02,0.7,08:11,2.1,14:12,0.7,20:28,2.2
6,02:45,0.7,08:56,2.2,14:57,0.7,21:14,2.2
7,03:30,0.7,09:43,2.2,15:46,0.8,22:03,2.2
8,04:17,0.7,10:31,2.2,16:40,0.7,22:53,2.2
9,05:08,0.6,11:21,2.3,17:37,0.7,23:46,2.2
10,06:00,0.6,12:15,2.4,18:36,0.7
11,00:41,2.3,06:55,0.5,13:14,2.4,19:35,0.6
12,01:39,2.3,07:52,0.5,14:14,2.5,20:34,0.5
13,02:39,2.4,08:50,0.4,15:13,2.6,21:32,0.4
14,03:37,2.4,09:50,0.3,16:11,2.7,22:29,0.4
15,04:35,2.5,10:49,0.3,17:06,2.7,23:25,0.3
16,05:33,2.5,11:46,0.3,18:00,2.7
17,00:20,0.3,06:30,2.5,12:41,0.3,18:55,2.6
18,01:13,0.3,07:27,2.5,13:34,0.4,19:50,2.5
19,02:06,0.4,08:22,2.4,14:27,0.5,20:44,2.4
20,02:58,0.5,09:17,2.4,15:21,0.6,21:37,2.3
21,03:51,0.6,10:09,2.3,16:17,0.7,22:30,2.2
22,04:44,0.6,11:01,2.3,17:15,0.7,23:21,2.2
23,05:36,0.7,11:53,2.2,18:12,0.8
24,00:12,2.1,06:27,0.7,12:46,2.2,19:05,0.8
25,01:03,2.1,07:15,0.7,13:38,2.2,19:54,0.8
26,01:53,2.1,08:01,0.7,14:26,2.2,20:40,0.8
27,02:40,2.1,08:46,0.7,15:11,2.2,21:23,0.7
28,03:23,2.1,09:30,0.7,15:51,2.3,22:05,0.7
29,04:05,2.1,10:13,0.7,16:30,2.3,22:46,0.7
30,04:45,2.1,10:56,0.7,17:07,2.3,23:27,0.7
31,05:26,2.1,11:37,0.7,17:46,2.3"""

SUM_JAN = """1,02:47,2.4,09:07,0.5,15:10,2.3,21:25,0.4
2,03:47,2.4,10:06,0.4,16:09,2.3,22:24,0.3
3,04:46,2.5,11:04,0.4,17:08,2.3,23:22,0.3
4,05:43,2.5,12:00,0.3,18:06,2.3
5,00:19,0.3,06:38,2.5,12:55,0.3,19:04,2.3
6,01:14,0.3,07:33,2.5,13:49,0.3,20:00,2.3
7,02:08,0.3,08:26,2.5,14:42,0.4,20:55,2.3
8,03:01,0.4,09:19,2.4,15:35,0.4,21:48,2.2
9,03:53,0.5,10:11,2.3,16:26,0.5,22:40,2.2
10,04:46,0.6,11:03,2.2,17:17,0.6,23:32,2.1
11,05:39,0.7,11:54,2.1,18:07,0.6
12,00:23,2.1,06:33,0.7,12:44,2.0,18:56,0.7
13,01:15,2.1,07:28,0.8,13:34,2.0,19:45,0.7
14,02:05,2.1,08:20,0.8,14:22,2.0,20:33,0.7
15,02:54,2.1,09:10,0.8,15:09,2.0,21:20,0.7
16,03:41,2.1,09:57,0.7,15:55,2.0,22:06,0.7
17,04:25,2.1,10:40,0.7,16:39,2.0,22:50,0.7
18,05:08,2.2,11:22,0.7,17:22,2.0,23:32,0.6
19,05:48,2.2,12:03,0.6,18:05,2.0
20,00:14,0.6,06:29,2.2,12:44,0.6,18:48,2.1
21,00:56,0.6,07:10,2.2,13:26,0.6,19:32,2.1
22,01:39,0.6,07:52,2.2,14:09,0.6,20:17,2.1
23,02:23,0.6,08:37,2.2,14:54,0.6,21:03,2.1
24,03:10,0.6,09:24,2.2,15:41,0.6,21:52,2.2
25,04:00,0.6,10:15,2.2,16:30,0.6,22:43,2.2
26,04:54,0.6,11:08,2.2,17:22,0.5,23:38,2.2
27,05:52,0.6,12:04,2.2,18:16,0.5
28,00:35,2.2,06:52,0.6,13:01,2.2,19:13,0.5
29,01:35,2.3,07:54,0.6,14:00,2.2,20:12,0.5
30,02:35,2.3,08:55,0.5,14:58,2.2,21:12,0.4
31,03:34,2.4,09:53,0.4,15:56,2.3,22:10,0.4"""

SUM_JUL = """1,05:20,2.0,11:27,0.7,17:42,2.2,23:58,0.7
2,06:03,2.0,12:08,0.7,18:22,2.2
3,00:39,0.7,06:46,2.0,12:49,0.7,19:02,2.2
4,01:20,0.6,07:28,2.0,13:31,0.7,19:43,2.2
5,02:02,0.6,08:11,2.0,14:13,0.7,20:27,2.1
6,02:45,0.6,08:55,2.1,14:59,0.7,21:12,2.1
7,03:30,0.6,09:41,2.1,15:47,0.7,22:00,2.1
8,04:16,0.6,10:29,2.1,16:39,0.7,22:51,2.1
9,05:05,0.6,11:21,2.2,17:35,0.6,23:45,2.1
10,05:57,0.5,12:16,2.2,18:34,0.6
11,00:40,2.2,06:52,0.5,13:14,2.3,19:34,0.5
12,01:37,2.2,07:50,0.4,14:13,2.4,20:34,0.5
13,02:36,2.3,08:50,0.4,15:12,2.5,21:32,0.4
14,03:35,2.3,09:49,0.3,16:10,2.5,22:28,0.3
15,04:34,2.4,10:47,0.3,17:06,2.6,23:24,0.3
16,05:32,2.4,11:44,0.3,18:01,2.6
17,00:18,0.3,06:30,2.4,12:39,0.3,18:56,2.5
18,01:12,0.3,07:26,2.4,13:33,0.3,19:49,2.4
19,02:06,0.4,08:20,2.3,14:27,0.4,20:43,2.3
20,02:58,0.4,09:14,2.3,15:21,0.5,21:37,2.2
21,03:51,0.5,10:08,2.2,16:16,0.6,22:30,2.1
22,04:42,0.6,11:00,2.2,17:12,0.7,23:23,2.1
23,05:33,0.6,11:53,2.1,18:08,0.7
24,00:14,2.0,06:24,0.7,12:45,2.1,19:02,0.8
25,01:04,2.0,07:13,0.7,13:36,2.1,19:53,0.7
26,01:53,2.0,08:01,0.7,14:23,2.1,20:40,0.7
27,02:39,2.0,08:48,0.7,15:08,2.1,21:24,0.7
28,03:24,2.0,09:33,0.7,15:50,2.2,22:06,0.7
29,04:07,2.0,10:15,0.6,16:31,2.2,22:46,0.6
30,04:49,2.0,10:57,0.6,17:10,2.2,23:26,0.6
31,05:31,2.0,11:38,0.6,17:50,2.2"""


def parse(block, month, utc_off):
    """-> list of (unix t, height, is_high, day, 'HH:MM')."""
    out = []
    for line in block.strip().splitlines():
        f = line.split(",")
        day = int(f[0])
        ev = [(f[i], float(f[i + 1])) for i in range(1, len(f) - 1, 2)]
        for hm, h in ev:
            hh, mm = map(int, hm.split(":"))
            t = (dt.datetime(2026, month, day, hh, mm, tzinfo=dt.timezone.utc) - dt.timedelta(hours=utc_off)).timestamp()
            out.append((t, h, h > 1.4, day, hm))
    return out


def highs(rows):
    return [r for r in rows if r[2]]


def conc(pairs, gap=0.2):
    n = k = ties = 0
    for (h1, l1), (h2, l2) in itertools.combinations(pairs, 2):
        if abs(h1 - h2) >= gap - 1e-9:
            n += 1
            k += (h1 - h2) * (l1 - l2) > 0
    return k, n


def fit(rows, free_s2):
    """-> (peri_k, di_cos, di_sin, r_s2) from published heights at T1's own high/low water times."""
    A, h = [], []
    for t, height, is_high, *_ in rows:
        tm = T.high_water_near(t) if is_high else T.low_water_near(t, level_fn=T.level)
        c2m, c2s, peri, dc, ds = T.t1b_terms(tm)
        base = [1.0, c2m, peri * c2m, dc, ds]
        if free_s2:
            base.append(c2s)
        else:
            base[1] = c2m + T.R_S2 * c2s
        A.append(base)
        h.append(height)
    c = np.linalg.lstsq(np.array(A), np.array(h), rcond=None)[0]
    b = c[1]
    return (float(c[2] / b), float(c[3] / b), float(c[4] / b), float(c[5] / b) if free_s2 else T.R_S2)


def score(rows, params):
    """-> per-event list of (published row, model time, model level)."""
    fn = lambda t: T.level_t1b(t, params=params)
    out = []
    for r in rows:
        tm = (T.high_water_near if r[2] else T.low_water_near)(r[0], level_fn=fn)
        out.append((r, tm, fn(tm)))
    return out


def ten(port, season, data, lyt):
    """J-4617's pre-registered five HWs for a season."""
    hw = highs(data[season])
    if season == "jul":
        return [[r for r in hw if r[3] == d][0] for d in (3, 9, 15, 21, 27)]
    keys = [(3, "17:10"), (9, "10:11"), (14, "02:03"), (17, "16:38"), (28, "00:32")]
    ref = [r for r in highs(lyt["jan"]) if (r[3], r[4]) in keys]
    return [min(hw, key=lambda r: abs(r[0] - x[0])) for x in ref]


def csv_month(path, month):
    """-> the month's rows of a LINZ year CSV (day,weekday,month,year,time,height,...) in this file's block form."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            f = line.strip().split(",")
            if len(f) > 5 and f[0].isdigit() and f[2] == str(month) and f[3] == "2026":
                out.append(",".join([f[0]] + [x for x in f[4:] if x]))
    return chr(10).join(out)


def march(path):
    for month, block in ((1, LYT_JAN), (7, LYT_JUL)):
        same = parse(csv_month(path, month), month, 0) == parse(block, month, 0)
        print("CSV month %d equals the hand-keyed rows: %s" % (month, same))
    rows = parse(csv_month(path, 3), 3, 13)  # NZDT all of March (daylight time ends 5 April 2026)
    print("March days %d, events %d, HWs %d" % (len({r[3] for r in rows}), len(rows), len(highs(rows))))
    for name, fn in (("T1b", T.level_t1b), ("T1", T.level)):
        for kind, flag in (("HW", True), ("LW", False)):
            ev = []
            for r in (x for x in rows if x[2] is flag):
                tm = (T.high_water_near if flag else T.low_water_near)(r[0], level_fn=fn)
                ev.append((r, tm, fn(tm)))
            k, n = conc([(x[0][1], x[2]) for x in ev])
            e = np.array([(x[1] - x[0][0]) / 60.0 for x in ev])
            w = int((np.abs(e) <= 45).sum())
            print(" %-3s %s order %d/%d (%.1f%%) within45 %d/%d (%.1f%%) mean err %.1f max|err| %.0f"
                  % (name, kind, k, n, 100.0 * k / n, w, len(e), 100.0 * w / len(e), e.mean(), np.abs(e).max()))
            if name == "T1b" and flag:
                verdict = "PASS" if k >= 0.9 * n and w >= 0.9 * len(e) else "FAIL"
    print("March verdict (T1b HW): %s" % verdict)


def main():
    assert os.path.normcase(os.path.abspath(core.__file__)).startswith(os.path.normcase(os.path.abspath(os.path.join(HERE, ".."))))
    lyt = {"jan": parse(LYT_JAN, 1, 13), "jul": parse(LYT_JUL, 7, 12)}
    smn = {"jan": parse(SUM_JAN, 1, 13), "jul": parse(SUM_JUL, 7, 12)}
    for label, free in (("PRIMARY (R_S2 fixed %.2f)" % T.R_S2, False), ("SECOND (S2 refitted)", True)):
        print("== %s ==" % label)
        for fs, ts in (("jan", "jul"), ("jul", "jan")):
            p = fit(lyt[fs], free)
            print(" fit %s -> score %s: peri_k %.3f di_cos %.3f di_sin %.3f r_s2 %.3f" % ((fs, ts) + p))
            for port, data in (("Lyttelton", lyt), ("SumnerHead", smn)):
                res = score(data[ts], p)
                line = []
                for kind, flag in (("HW", True), ("LW", False)):
                    ev = [x for x in res if x[0][2] is flag]
                    k, n = conc([(x[0][1], x[2]) for x in ev])
                    e = np.array([(x[1] - x[0][0]) / 60.0 for x in ev])
                    line.append("%s order %d/%d (%.1f%%) within45 %d/%d max|err| %.0f"
                                % (kind, k, n, 100.0 * k / n, (np.abs(e) <= 45).sum(), len(e), np.abs(e).max()))
                five = score(ten(port, ts, data, lyt), p)
                w = sum(abs(x[1] - x[0][0]) <= 2700 for x in five)
                print("  %-10s %s | %s | pre-registered %s HWs within45 %d/5" % (port, line[0], line[1], ts, w))

    both = lyt["jan"] + lyt["jul"]
    print("\n== pooled Jan+Jul Lyttelton fit (the module constants) ==")
    for label, free in (("PRIMARY", False), ("SECOND", True)):
        print(" %-8s peri_k %.3f di_cos %.3f di_sin %.3f r_s2 %.3f" % ((label,) + fit(both, free)))

    print("\n== 2026 level distribution, 10-minute steps (module constants) ==")
    t0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc).timestamp()
    ts_ = [t0 + i * 600.0 for i in range(365 * 144)]
    for name, fn in (("T1", T.level), ("T1b", T.level_t1b)):
        lv = np.array([fn(t) for t in ts_])
        peaks = lv[1:-1][(lv[1:-1] > lv[:-2]) & (lv[1:-1] >= lv[2:])]
        print(" %-3s max %.3f min %.3f ; high waters n=%d" % (name, lv.max(), lv.min(), len(peaks)))
        for th in (0.85, 0.90, 0.92, 0.95, 0.98, 0.99):
            print("   >= %.2f : %.2f%% of the year, %d high waters" % (th, 100.0 * (lv >= th).mean(), (peaks >= th).sum()))
        for th in (0.05, 0.10, 0.20):
            print("   <= %.2f : %.2f%% of the year" % (th, 100.0 * (lv <= th).mean()))
        print("   quantiles 1/10/50/90/99%%: %s" % " ".join("%.3f" % q for q in np.quantile(lv, [.01, .1, .5, .9, .99])))


if __name__ == "__main__":
    march(sys.argv[2]) if sys.argv[1:2] == ["--march"] else main()
