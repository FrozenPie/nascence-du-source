"""J-4617: second-season + Sumner Head check of the T1 lunitidal tide (core/tide_lunitidal.py), and the
spring/neap ordering miss (F-5427). Read-only analysis: imports core.tide_lunitidal and core.heavens, writes nothing.

Data (public, LINZ tide predictions 2026, CSV, fetched 2026-12-02):
  https://static.charts.linz.govt.nz/tide-tables/maj-ports/csv/Lyttelton%202026.csv   (port 107)
  https://static.charts.linz.govt.nz/tide-tables/maj-ports/csv/Sumner%20Head%202026.csv (port 370)
Times are local: January = NZDT (UTC+13), July = NZST (UTC+12). Heights in metres above chart datum, 0.1 m steps.
The January Lyttelton rows reproduce every one of the 18 rows J-4331 keyed into scripts/tide_t1_check.py.

Parts:
  A. Sumner Head minus Lyttelton: high-water time offset and height ratio, both seasons.
  B. T1 with the shipped constants (LAG_H, R_S2 untouched, fitted on Jan/Feb only): timing on every HW of January
     and of July at both ports, and the pre-registered 10-HW two-season check (5 from J-4331's own held-out set,
     5 July HWs picked by a fixed calendar rule before any model number was looked at: first HW of days 3, 9, 15,
     21, 27).
  C. Ordering: concordance of T1's peak level against published HW height, over all pairs >= 0.2 m apart.
     Then which astronomical term explains published HW height: S2 phase (spring/neap), moon distance (perigee,
     the N2 line), or diurnal inequality (moon declination, K1/O1). Fitted on one season, scored on the other.

Run:  python scripts/tide_t1_check_J-4617.py
"""
import datetime as dt
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import core  # noqa: E402
from core import heavens as HV  # noqa: E402
from core import tide_lunitidal as T  # noqa: E402
from core import world_place as WP  # noqa: E402

import numpy as np  # noqa: E402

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


def feats(t_peak):
    """Astronomical terms at the model's high water: S2 phase, perigee factor, diurnal (declination) terms."""
    tt = t_peak - T.LAG_H * 3600.0
    lam, beta, dist, ra, dec, gast, sun_lam, sr = HV._moon_core(tt)
    ha_m, ha_s = T._hour_angles(tt)
    s2 = math.cos(2.0 * ha_s)                       # +1 when sun and moon semidiurnal align at HW (springs)
    peri = (384400.0 / dist) ** 3 - 1.0             # tide-raising force vs mean distance (N2 / perigee)
    d = math.radians(dec)
    lat = math.radians(WP.SITE_LAT)
    # diurnal inequality: the equilibrium diurnal term is sin(2 lat) sin(2 dec) cos(HA); cos(HA) is +1 / -1 on the two
    # daily high waters. Free phase via cos and sin parts.
    di_c = math.sin(2.0 * lat) * math.sin(2.0 * d) * math.cos(ha_m)
    di_s = math.sin(2.0 * lat) * math.sin(2.0 * d) * math.sin(ha_m)
    return s2, peri, di_c, di_s


def main():
    assert os.path.normcase(os.path.abspath(core.__file__)).startswith(
        os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))))
    lyt = {"jan": parse(LYT_JAN, 1, 13), "jul": parse(LYT_JUL, 7, 12)}
    smn = {"jan": parse(SUM_JAN, 1, 13), "jul": parse(SUM_JUL, 7, 12)}

    print("== A. Sumner Head minus Lyttelton (LINZ predictions, same events paired in order) ==")
    for s in ("jan", "jul"):
        a, b = lyt[s], smn[s]
        assert len(a) == len(b) and all(x[2] == y[2] for x, y in zip(a, b))
        for kind, flag in (("HW", True), ("LW", False)):
            dts = [(y[0] - x[0]) / 60.0 for x, y in zip(a, b) if x[2] is flag]
            dh = [y[1] - x[1] for x, y in zip(a, b) if x[2] is flag]
            print("  %s %s n=%d  time diff mean %+.1f min (min %+.0f, max %+.0f)  height diff mean %+.2f m"
                  % (s, kind, len(dts), np.mean(dts), min(dts), max(dts), np.mean(dh)))
        rl = np.mean([x[1] for x in highs(a)]) - np.mean([x[1] for x in a if not x[2]])
        rs = np.mean([x[1] for x in highs(b)]) - np.mean([x[1] for x in b if not x[2]])
        print("  %s mean range Lyttelton %.2f m, Sumner Head %.2f m, ratio %.3f" % (s, rl, rs, rs / rl))

    print("\n== B. T1 timing, shipped constants LAG_H=%.2f R_S2=%.2f (fitted Jan/Feb Lyttelton only) ==" % (T.LAG_H, T.R_S2))
    peak = {}
    for port, data in (("Lyttelton", lyt), ("SumnerHead", smn)):
        for s in ("jan", "jul"):
            hw = highs(data[s])
            errs = []
            for r in hw:
                tp = T.high_water_near(r[0], 3.0)
                peak[(port, s, r[0])] = tp
                errs.append((tp - r[0]) / 60.0)
            e = np.array(errs)
            print("  %-10s %s n=%d  mean %+.1f min  mean|err| %.1f  max|err| %.0f  within45 %d/%d  over60 %d"
                  % (port, s, len(e), e.mean(), np.abs(e).mean(), np.abs(e).max(), int((np.abs(e) <= 45).sum()), len(e),
                     int((np.abs(e) > 60).sum())))

    print("\n  Pre-registered 10-HW two-season check (45 min on 9 of 10; stop if >60 on >3):")
    jan_keys = [(3, "17:10"), (9, "10:11"), (14, "02:03"), (17, "16:38"), (28, "00:32")]   # from J-4331's held-out CHECK
    jul_days = (3, 9, 15, 21, 27)                                                          # first HW of each, fixed rule
    for port, data in (("Lyttelton", lyt), ("SumnerHead", smn)):
        chosen = []
        if port == "Lyttelton":
            chosen += [r for r in highs(data["jan"]) if (r[3], r[4]) in jan_keys]
        else:  # same tides at Sumner Head: the HW nearest in time to each Lyttelton one
            for lr in [r for r in highs(lyt["jan"]) if (r[3], r[4]) in jan_keys]:
                chosen.append(min(highs(data["jan"]), key=lambda r: abs(r[0] - lr[0])))
        for d in jul_days:
            chosen.append([r for r in highs(data["jul"]) if r[3] == d][0])
        errs = []
        for r in chosen:
            s = "jan" if dt.datetime.fromtimestamp(r[0], dt.timezone.utc).month in (12, 1) else "jul"
            e = (peak[(port, s, r[0])] - r[0]) / 60.0
            errs.append(e)
        k, n = conc([(r[1], T.level(r[0] + e * 60.0)) for r, e in zip(chosen, errs)])
        w45 = sum(abs(e) <= 45 for e in errs); o60 = sum(abs(e) > 60 for e in errs)
        print("  %-10s errs(min) %s" % (port, " ".join("%+.0f" % e for e in errs)))
        print("  %-10s within45 %d/10, over60 %d/10, order %d/%d pairs  -> timing %s, ordering %s"
              % (port, w45, o60, k, n, "PASS" if w45 >= 9 else ("STOP" if o60 > 3 else "FAIL"), "PASS" if k == n else "FAIL"))

    print("\n== C. Ordering: T1 peak level vs published HW height, all pairs >= 0.2 m apart ==")
    X = {}
    for port, data in (("Lyttelton", lyt), ("SumnerHead", smn)):
        for s in ("jan", "jul"):
            hw = highs(data[s])
            pr = [(r[1], T.level(peak[(port, s, r[0])])) for r in hw]
            k, n = conc(pr)
            hh = np.array([p[0] for p in pr]); ll = np.array([p[1] for p in pr])
            print("  %-10s %s  T1 concordant %d/%d (%.0f%%)  pearson r %.2f" % (port, s, k, n, 100.0 * k / n, np.corrcoef(hh, ll)[0, 1]))
            F = np.array([feats(peak[(port, s, r[0])]) for r in hw])
            X[(port, s)] = (hh, F)
    names = ["S2 phase (spring/neap)", "perigee (dist^-3)", "diurnal cos", "diurnal sin"]
    print("\n  Single-term correlation with published HW height (pearson r):")
    for key, (hh, F) in X.items():
        print("  %-10s %s  " % key + "  ".join("%s %+.2f" % (nm.split(" ")[0], np.corrcoef(hh, F[:, i])[0, 1]) for i, nm in enumerate(names)))

    print("\n  Linear fit of HW height on term sets; fitted on one season, scored on the other (concordant pairs):")
    sets = {"S2 only (=T1 shape)": [0], "S2+perigee": [0, 1], "S2+diurnal": [0, 2, 3], "perigee+diurnal": [1, 2, 3],
            "S2+perigee+diurnal": [0, 1, 2, 3]}
    for port in ("Lyttelton", "SumnerHead"):
        for nm, cols in sets.items():
            line = []
            for fit_s, test_s in (("jan", "jul"), ("jul", "jan")):
                hf, Ff = X[(port, fit_s)]; ht, Ft = X[(port, test_s)]
                A = np.c_[np.ones(len(hf)), Ff[:, cols]]
                coef, *_ = np.linalg.lstsq(A, hf, rcond=None)
                pred = np.c_[np.ones(len(ht)), Ft[:, cols]] @ coef
                k, n = conc(list(zip(ht, pred)))
                rms = float(np.sqrt(np.mean((pred - ht) ** 2)))
                line.append("fit %s->%s %d/%d (%.0f%%) rms %.2f m" % (fit_s, test_s, k, n, 100.0 * k / n, rms))
            print("  %-10s %-20s %s" % (port, nm, " | ".join(line)))
        # pooled coefficients, for the size of each term in metres
        hh = np.r_[X[(port, "jan")][0], X[(port, "jul")][0]]; F = np.r_[X[(port, "jan")][1], X[(port, "jul")][1]]
        coef, *_ = np.linalg.lstsq(np.c_[np.ones(len(hh)), F], hh, rcond=None)
        span = [coef[i + 1] * (F[:, i].max() - F[:, i].min()) for i in range(4)]
        print("  %-10s pooled coef: base %.2f  S2 %+.3f  perigee %+.3f  di_cos %+.3f  di_sin %+.3f   (swing over data, m: S2 %.2f, perigee %.2f, diurnal ~%.2f)"
              % (port, coef[0], coef[1], coef[2], coef[3], coef[4], abs(span[0]), abs(span[1]), math.hypot(span[2], span[3])))

    print("\n== D. Share of high waters at or above candidate king-tide levels (T1 as shipped, 2026 whole year, 1 HW scan) ==")
    t0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc).timestamp()
    lv = np.array([T.level(t0 + i * 600.0) for i in range(365 * 144)])
    for th in (0.90, 0.92, 0.95, 0.97, 0.98, 0.99):
        print("  level >= %.2f : %.2f%% of the year" % (th, 100.0 * float((lv >= th).mean())))
    print("  level <= 0.20 : %.2f%% of the year ; max %.3f min %.3f" % (100.0 * float((lv <= 0.2).mean()), lv.max(), lv.min()))


if __name__ == "__main__":
    main()
