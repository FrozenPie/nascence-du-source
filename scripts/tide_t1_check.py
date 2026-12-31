"""J-4331: fit + pre-registered check of the T1 lunitidal tide against LINZ published Lyttelton high-water times.
Data: LINZ 'Lyttelton 2026' tide tables (static.charts.linz.govt.nz, N.Z. Daylight Time, Jan/Feb 2026), public.
Pre-registered (J-3295 / design s3): within 45 min on 9 of 10 held-out HWs; stop if >60 min on >3 of 10;
spring/neap order must be right. Calibration set is disjoint from the check set.
Run:  python scripts/tide_t1_check.py
"""
import datetime as dt
import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from core import tide_lunitidal as T  # noqa: E402

NZDT = 13
# (date, HH:MM NZDT, published height m)
CALIB = [("2026-01-01", "02:46", 2.5), ("2026-01-04", "05:44", 2.7), ("2026-01-12", "12:41", 2.2), ("2026-01-19", "05:47", 2.3),
         ("2026-01-22", "07:52", 2.3), ("2026-01-30", "02:34", 2.5), ("2026-02-10", "12:04", 2.1), ("2026-02-05", "07:59", 2.5)]
CHECK = [("2026-01-03", "17:10", 2.5), ("2026-01-09", "10:11", 2.4), ("2026-01-11", "11:52", 2.2), ("2026-01-14", "02:03", 2.2),
         ("2026-01-17", "16:38", 2.1), ("2026-01-28", "00:32", 2.4), ("2026-01-31", "15:59", 2.4), ("2026-02-01", "04:32", 2.6),
         ("2026-02-02", "17:50", 2.4), ("2026-02-16", "04:31", 2.3)]


def ts(d, hm):
    y, m, dd = map(int, d.split("-")); h, mi = map(int, hm.split(":"))
    return (dt.datetime(y, m, dd, h, mi, tzinfo=dt.timezone.utc) - dt.timedelta(hours=NZDT)).timestamp()


def err_min(row, lag, r):
    t = ts(row[0], row[1])
    return (T.high_water_near(t, 3.0, lag, r) - t) / 60.0


def main():
    # lag from timing (r only weakly moves timing), then r from spring/neap height ordering on the calibration set
    def conc(rows, lag, r):
        pr = [(c[2], T.level(ts(c[0], c[1]) + err_min(c, lag, r) * 60.0, lag, r)) for c in rows]
        n = k = 0
        for (h1, l1), (h2, l2) in itertools.combinations(pr, 2):
            if abs(h1 - h2) >= 0.2:
                n += 1; k += (h1 - h2) * (l1 - l2) > 0
        return k, n
    lag = min((x * 0.25 for x in range(0, 50)),
              key=lambda g: sum(abs(err_min(c, g, 0.3)) for c in CALIB))
    best = min((((-conc(CALIB, lag, r)[0], sum(abs(err_min(c, lag, r)) for c in CALIB)), lag, r)
                for r in (0.2, 0.3, 0.4, 0.5, 0.6)), key=lambda x: x[0])
    sc, lag, r = best
    print("fit on", len(CALIB), "calibration HWs: lag_h=%.2f r_s2=%.2f (calib concordant %d, sum abs err %.0f min)" % (lag, r, -sc[0], sc[1]))
    errs = [err_min(c, lag, r) for c in CHECK]
    for c, e in zip(CHECK, errs):
        print(c[0], c[1], "err %+.0f min" % e)
    within45 = sum(abs(e) <= 45 for e in errs); over60 = sum(abs(e) > 60 for e in errs)
    print("within 45: %d/10 ; over 60: %d/10" % (within45, over60))
    # spring/neap order: model peak level at the published HW vs published height
    pairs = [(c[2], T.level(ts(c[0], c[1]) + err_min(c, lag, r) * 60.0, lag, r)) for c in CHECK]
    conc = tot = 0
    for (h1, l1), (h2, l2) in itertools.combinations(pairs, 2):
        if abs(h1 - h2) >= 0.2:
            tot += 1; conc += (h1 - h2) * (l1 - l2) > 0
    print("spring/neap order: %d/%d pairs (height gap>=0.2 m) concordant" % (conc, tot))
    print("PASS" if within45 >= 9 and conc == tot else ("STOP->T2" if over60 > 3 else "FAIL (between)"))


if __name__ == "__main__":
    main()
