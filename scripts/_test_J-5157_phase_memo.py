"""scripts/_test_J-5157_phase_memo.py (J-5157, F-5984): the day phase and each row's "today" factor are now worked
out once per distinct clock value in core/life.py instead of on every activity() call. This test proves the
answers did not change.

What it compares, for every registered life row at every one of its places, at every 5 minutes of a full day in
five months (midsummer, autumn, midwinter, spring, and the December of the build):
  1. life.activity() with the memo ON against the memo OFF (the OFF path is the code as it was before J-5157);
  2. life._phase() with the memo ON against a direct world_clock.daylight() call;
  3. life._day_factor() with the memo ON against a literal copy of the pre-J-5157 arithmetic.
It also checks that the one-entry phase memo never hands back the answer for a different clock value (A, B, A),
that it follows a change of the sky mode switch, and that the memo really saves the calls it is meant to save.

Reads only. A write under any data/ folder is refused by an audit hook, so the test cannot touch Du's live stores
from whichever tree it is run in. Run: python scripts/_test_J-5157_phase_memo.py
"""
import os
import sys
import time
import random
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── no write under a data/ folder, live or this tree's own ─────────────────────────────────────────────────
_GUARDED = [os.path.normcase(str(ROOT / "data")), os.path.normcase(r"C:\Nascence\data")]
_REFUSED: list = []
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC


def _under_data(p) -> bool:
    try:
        if isinstance(p, int):
            return False
        if isinstance(p, bytes):
            p = p.decode("utf-8", "replace")
        n = os.path.normcase(os.path.abspath(os.fspath(p)))
    except Exception:
        return False
    return any(n == g or n.startswith(g + os.sep) for g in _GUARDED)


def _hook(event, args):
    if event == "open":
        mode, flags = args[1], args[2]
        w = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and bool(flags & _WRITE_FLAGS))
        if w and _under_data(args[0]):
            _REFUSED.append(str(args[0]))
            raise PermissionError("J-5157 test: write under data/ refused: %s" % args[0])
    elif event in ("os.rename", "os.replace", "os.remove", "os.mkdir", "os.truncate", "sqlite3.connect"):
        if any(_under_data(a) for a in args[:2] if a is not None):
            _REFUSED.append(str(args[0]))
            raise PermissionError("J-5157 test: %s under data/ refused" % event)


sys.addaudithook(_hook)

import core  # noqa: E402
assert pathlib.Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import life, world_clock, world_place  # noqa: E402

FAILS: list = []


def check(ok: bool, label: str) -> None:
    print(("PASS  " if ok else "FAIL  ") + label)
    if not ok:
        FAILS.append(label)


def _old_day_factor(key: str, place: str, now: float, days_about: float = 1.0) -> float:
    """Literal copy of core/life.py _day_factor as it stood before J-5157."""
    lt = time.localtime(now)
    day_id = lt.tm_yday - (1 if lt.tm_hour < 12 else 0)
    rng = random.Random(f"life:{key}:{place}:{lt.tm_year}:{day_id}")
    if days_about < 1.0 and rng.random() >= days_about:
        return 0.0
    return 0.55 + 0.7 * rng.random()


def _set_memo(on: bool) -> None:
    life._MEMO_ON = on
    life._PHASE_MEMO = None
    life._DAY_FACTOR_MEMO.clear()


life._ensure_builtin()
ROWS = dict(life._ROWS)
PAIRS = [(k, r, p) for k, r in ROWS.items() for p in (r.get("places") or {})]
check(len(PAIRS) > 50, f"life rows registered: {len(ROWS)} rows, {len(PAIRS)} row-place pairs")

# five days, every 5 minutes from local midnight to the next midnight (289 ticks each, both ends included)
DAYS = [(2026, 1, 15), (2026, 4, 15), (2026, 7, 15), (2026, 10, 15), (2026, 12, 2)]
TICKS = []
for (y, m, d) in DAYS:
    base = time.mktime((y, m, d, 0, 0, 0, 0, 0, -1))
    TICKS += [base + 300.0 * i + 0.37 for i in range(289)]

_real_time = time.time
_real_mode, _real_cut = world_place.SKY_MODE, world_place.SKY_CUTOVER_TS


def sweep(mode: str | None) -> tuple[int, int, int, set, int]:
    """One pass over every tick and pair. Returns (compared, activity mismatches, phase mismatches, phases seen,
    nonzero activities). The wall clock is held at each tick's own time, so the parts of activity() that read the
    wall clock themselves (the tide gate, some rows' scale functions) see the same instant in both passes."""
    if mode is not None:
        world_place.SKY_MODE, world_place.SKY_CUTOVER_TS = mode, 0.0
    compared = bad_act = bad_phase = nonzero = 0
    phases: set = set()
    first_bad = None
    try:
        for now in TICKS:
            time.time = lambda _n=now: _n
            _set_memo(False)
            off = [life.activity(r, p, now) for (_k, r, p) in PAIRS]
            ref_phase = world_clock.daylight(now)
            _set_memo(True)
            on = [life.activity(r, p, now) for (_k, r, p) in PAIRS]
            on2 = [life.activity(r, p, now) for (_k, r, p) in PAIRS]      # warm memo, asked again
            ph = life._phase(now)
            phases.add(ph)
            if ph != ref_phase:
                bad_phase += 1
            for i, (k, _r, p) in enumerate(PAIRS):
                compared += 1
                if off[i] > 0.0:
                    nonzero += 1
                if not (off[i] == on[i] == on2[i]) or type(off[i]) is not type(on[i]):
                    bad_act += 1
                    first_bad = first_bad or (k, p, time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), off[i], on[i], on2[i])
    finally:
        time.time = _real_time
        world_place.SKY_MODE, world_place.SKY_CUTOVER_TS = _real_mode, _real_cut
    if first_bad:
        print("      first mismatch:", first_bad)
    return compared, bad_act, bad_phase, phases, nonzero


t0 = time.perf_counter()
for label, mode in (("sky mode as configured (%s)" % _real_mode, None), ("sky mode live", "live"), ("sky mode shadow", "shadow")):
    n, bad_a, bad_p, phases, nonzero = sweep(mode)
    check(bad_a == 0, f"{label}: activity() identical with the memo on and off, {n} comparisons over {len(TICKS)} ticks ({nonzero} nonzero)")
    check(bad_p == 0, f"{label}: _phase() equals world_clock.daylight() at every tick")
    check(phases >= {"night", "dawn", "day", "dusk"}, f"{label}: the sweep crossed night, dawn, day and dusk (saw {sorted(phases)})")
    check(nonzero > 1000, f"{label}: the comparison is not vacuous ({nonzero} nonzero activities)")
print("      sweeps took %.1f s" % (time.perf_counter() - t0))

# ── the day factor, memo on, against the literal old arithmetic (every pair, every tick, two days_about values) ──
_set_memo(True)
bad = n = 0
for now in TICKS[::6]:                                   # every 30 minutes: crosses the noon day_id step on each day
    for (k, r, p) in PAIRS:
        for da in (life._days_about(r, p), 0.4):
            n += 1
            a = life._day_factor(k, p, now, da)
            b = life._day_factor(k, p, now, da)
            if not (a == b == _old_day_factor(k, p, now, da)):
                bad += 1
check(bad == 0, f"_day_factor() memo equals the pre-J-5157 arithmetic exactly ({n} comparisons)")
check(0 < len(life._DAY_FACTOR_MEMO) <= 4097, f"_day_factor memo is bounded ({len(life._DAY_FACTOR_MEMO)} entries)")

# ── the one-entry phase memo never serves another clock value's answer ──────────────────────────────────────
_set_memo(True)
day = time.mktime((2026, 12, 2, 0, 0, 0, 0, 0, -1))
noon, midnight = day + 12.5 * 3600, day + 0.5 * 3600
seq = [noon, midnight, noon, noon, midnight, midnight + 1.0, noon - 1.0]
check(all(life._phase(t) == world_clock.daylight(t) for t in seq), "phase memo: A, B, A, A, B and neighbours each get their own answer")
check(life._phase(noon) != life._phase(midnight), "phase memo: noon and midnight differ")

# ── it follows the sky mode switch (a memo keyed on the clock alone would go stale here) ────────────────────
try:
    answers = []
    for t in TICKS[::3]:
        for mode in ("shadow", "live", "shadow"):
            world_place.SKY_MODE, world_place.SKY_CUTOVER_TS = mode, 0.0
            answers.append(life._phase(t) == world_clock.daylight(t))
    check(all(answers), f"phase memo follows the sky mode switch ({len(answers)} checks)")
finally:
    world_place.SKY_MODE, world_place.SKY_CUTOVER_TS = _real_mode, _real_cut

# ── and it does save the work: one daylight computation per tick, not one per row ──────────────────────────
calls = {"n": 0}
_dl = world_clock.daylight


def _counting(t=None):
    calls["n"] += 1
    return _dl(t)


world_clock.daylight = _counting
try:
    now = noon
    _set_memo(False)
    calls["n"] = 0
    for (_k, r, p) in PAIRS:
        life.activity(r, p, now)
    n_off = calls["n"]
    _set_memo(True)
    calls["n"] = 0
    for (_k, r, p) in PAIRS:
        life.activity(r, p, now)
    n_on = calls["n"]
finally:
    world_clock.daylight = _dl
check(n_on == 1 and n_off > 50, f"daylight computations for one tick of {len(PAIRS)} activity calls: {n_off} before, {n_on} after")

_set_memo(True)
check(life._MEMO_ON is True, "memo left ON at exit")
if _REFUSED:
    print("note: %d write attempts under data/ were refused (first: %s)" % (len(_REFUSED), _REFUSED[0]))
print()
print("ALL PASS" if not FAILS else "FAILED: %d" % len(FAILS))
sys.exit(1 if FAILS else 0)
