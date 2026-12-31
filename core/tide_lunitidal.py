"""
Nascence -- T1 lunitidal tide (J-4331, Sumner Phase 2 T1; design docs/reviews/sumner_sky_tide_weather_design_J-3264.md s3).

A station-anchored M2 + S2 tide driven by the REAL lunar and solar hour angles at the site (heavens._moon_core,
Meeus), instead of world_clock's free-running 12.42 h sine. Spring and neap EMERGE from the two arguments
aligning (new/full moon) or opposing (quarters); no separate spring factor is needed.

    x_M(t) = cos(2 * HA_moon(t - lag))            lunar semi-diurnal, period 12.42 h
    x_S(t) = cos(2 * HA_sun (t - lag))            solar semi-diurnal, period 12.00 h
    level  = 0.5 + 0.5 * (x_M + r * x_S) / (1 + r)    in [0, 1]; 1.0 only at spring high water

Two numbers per port: `LAG_H` (lunitidal lag, hours, shifts the whole curve) and `R_S2` (S2/M2 amplitude ratio).
They are FITTED on a small calibration set and CHECKED on held-out published high-water times by
scripts/tide_t1_check.py (data: LINZ published Lyttelton tide predictions, public data, D-0667). See that script
for the numbers and the error it measured. Constants are for LYTTELTON predictions; no Sumner offset is applied
(LINZ's Sumner offset was not located), so the measured error includes that.

STATUS: WIRED, SWITCHED OFF (J-4617). world_clock.tide() reads level_repinned() only when world_place.TIDE_MODE is
"live" and t is at or after TIDE_CUTOVER_TS. Pure, deterministic, stateless; world_clock falls back to the old sine.

T1b (J-5446, F-6382): level_t1b() adds what moves high-water HEIGHT on this coast, on top of T1's timing and lag:
    lunar term   (1 + PERI_K * ((384400 / distance_km)^3 - 1)) * cos(2 HA_moon)
    diurnal      sin(2 lat) sin(2 dec) * (DI_COS cos HA_moon + DI_SIN sin HA_moon)     (a free-phase cosine)
Fitted and scored by scripts/tide_t1b_check_J-5446.py. level() is unchanged.
"""
from __future__ import annotations

import bisect
import math

LAG_H = 4.25     # hours; PROVISIONAL fit on 8 LINZ Lyttelton HWs (Jan-Feb 2026), see scripts/tide_t1_check.py
R_S2 = 0.20      # S2/M2 ratio; PROVISIONAL (fit on calibration height ordering)
# T1b numbers: pooled Jan+Jul 2026 Lyttelton fit with the S2 ratio refitted (J-5446). March 2026 (not used in
# the fit) passed afterwards: 60/60 HWs within 45 min, 98.7% of HW pairs ordered right. T1's R_S2 above stays as it was for level().
PERI_K = 1.094
DI_COS = -0.112
DI_SIN = -0.049
R_S2_T1B = 0.052


def _hour_angles(t: float) -> tuple[float, float]:
    """(moon hour angle, sun hour angle) in radians at the site longitude, at unix time t."""
    from core import heavens as _hv
    from core import world_place as _wp
    lam, _beta, _dist, ra, _dec, gast, sun_lam, _sr = _hv._moon_core(t)
    # sun right ascension from its apparent ecliptic longitude (obliquity ~23.44 deg, ample for a tide clock)
    eps = math.radians(23.44)
    sl = math.radians(sun_lam)
    sun_ra = math.degrees(math.atan2(math.cos(eps) * math.sin(sl), math.cos(sl))) % 360.0
    ha_m = math.radians((gast + _wp.SITE_LON - ra) % 360.0)
    ha_s = math.radians((gast + _wp.SITE_LON - sun_ra) % 360.0)
    return ha_m, ha_s


def level(t: float, lag_h: float | None = None, r_s2: float | None = None) -> float:
    """Tide level in [0, 1] at unix time t (0 = lowest astronomical, 1 = highest)."""
    lag = LAG_H if lag_h is None else lag_h
    r = R_S2 if r_s2 is None else r_s2
    ha_m, ha_s = _hour_angles(t - lag * 3600.0)
    return 0.5 + 0.5 * (math.cos(2.0 * ha_m) + r * math.cos(2.0 * ha_s)) / (1.0 + r)


def t1b_terms(t: float, lag_h: float | None = None) -> tuple[float, float, float, float, float]:
    """(cos 2HA_moon, cos 2HA_sun, perigee excess, diurnal cos, diurnal sin) at unix time t, lag applied."""
    from core import heavens as _hv
    from core import world_place as _wp
    tt = t - (LAG_H if lag_h is None else lag_h) * 3600.0
    ha_m, ha_s = _hour_angles(tt)
    _lam, _beta, dist, _ra, dec, *_rest = _hv._moon_core(tt)
    d = math.sin(2.0 * math.radians(_wp.SITE_LAT)) * math.sin(2.0 * math.radians(dec))
    return (math.cos(2.0 * ha_m), math.cos(2.0 * ha_s), (384400.0 / dist) ** 3 - 1.0,
            d * math.cos(ha_m), d * math.sin(ha_m))


def level_t1b(t: float, lag_h: float | None = None,
              params: tuple[float, float, float, float] | None = None) -> float:
    """T1b tide level in [0, 1]; params = (PERI_K, DI_COS, DI_SIN, S2 ratio). 1.0 is the model's ceiling."""
    k, dc_k, ds_k, r = (PERI_K, DI_COS, DI_SIN, R_S2_T1B) if params is None else params
    c2m, c2s, peri, dc, ds = t1b_terms(t, lag_h)
    x = (1.0 + k * peri) * c2m + r * c2s + dc_k * dc + ds_k * ds
    # ceiling: closest perigee (356400 km) and greatest lunar declination (28.7 deg) with every term aligned
    top = (1.0 + abs(k) * ((384400.0 / 356400.0) ** 3 - 1.0) + abs(r)
           + math.hypot(dc_k, ds_k) * math.sin(math.radians(2.0 * 28.7)))
    return min(1.0, max(0.0, 0.5 + 0.5 * x / top))


# RE-PIN (J-4617, D-1260). The shore's thresholds (0.2..0.92, zone max_level, the waterline's y) were authored
# against the old sine's level distribution. level_repinned() maps T1b monotonically onto that distribution, so each
# threshold keeps the share of time it had, and heights keep T1b's order and timing. Knots are matching quantiles,
# 2027-2030 at 20 minute steps (T1b level -> old sine level).
_PIN_T1B = (0.0, 0.0438, 0.0534, 0.0633, 0.0778, 0.099, 0.1198, 0.135, 0.1567, 0.1753, 0.2028, 0.2275, 0.259,
            0.2985, 0.344, 0.3936, 0.4462, 0.5002, 0.5538, 0.6059, 0.6552, 0.7001, 0.7395, 0.7705, 0.7977, 0.8267,
            0.8446, 0.8669, 0.8834, 0.9045, 0.9281, 0.9419, 0.9554, 0.9669, 1.0)
_PIN_OLD = (0.0, 0.001, 0.002, 0.004, 0.007, 0.014, 0.025, 0.034, 0.05, 0.066, 0.095, 0.129, 0.175, 0.229, 0.291,
            0.358, 0.428, 0.5, 0.572, 0.643, 0.709, 0.771, 0.825, 0.871, 0.905, 0.934, 0.949, 0.966, 0.976, 0.986,
            0.994, 0.996, 0.998, 0.999, 1.0)
# The king-tide line on the re-pinned scale: reached about 0.9 percent of the year (D-1260's rate).
KING_LEVEL = 0.994


def repin(x: float) -> float:
    """A T1b level on the old sine's scale (monotone, piecewise linear)."""
    i = min(max(bisect.bisect_right(_PIN_T1B, x), 1), len(_PIN_T1B) - 1)
    a, b, c, d = _PIN_T1B[i - 1], _PIN_T1B[i], _PIN_OLD[i - 1], _PIN_OLD[i]
    return min(1.0, max(0.0, c + (d - c) * (x - a) / (b - a)))


def level_repinned(t: float) -> tuple[float, bool]:
    """(level on the shore's scale, rising) at unix time t."""
    now = level_t1b(t)
    return repin(now), level_t1b(t + 300.0) > now


def low_water_near(t: float, window_h: float = 3.0, level_fn=None) -> float:
    """Unix time of the lowest level_fn within +-window_h of t (1-minute scan)."""
    fn = level if level_fn is None else level_fn
    n = int(window_h * 60)
    return min((t + i * 60.0 for i in range(-n, n + 1)), key=fn)


def high_water_near(t: float, window_h: float = 3.0, lag_h: float | None = None, r_s2: float | None = None,
                    level_fn=None) -> float:
    """Unix time of the model's highest level within +-window_h of t (1-minute scan). level_fn overrides T1."""
    best_t, best_l = t, -1.0
    n = int(window_h * 60)
    for i in range(-n, n + 1):
        tt = t + i * 60.0
        lv = level(tt, lag_h, r_s2) if level_fn is None else level_fn(tt)
        if lv > best_l:
            best_t, best_l = tt, lv
    return best_t
