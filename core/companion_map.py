"""
Nascence - the composer's map (J-5971, plan docs/staged/travis_in_the_world.md slice C).

PURE FUNCTIONS, no tk, no model, no write to anything Du reads. The map is the FOUNDER's tool: where Du is and
where Travis is, and a click that walks Travis to a place. Nothing here, and never Du's position, goes into a prompt
or a store Du reads (D-0434, no readout). The composer calls these to draw and to hit-test a click.

Places and routes are the ones the sim holds: the four-place chain study - garden - wood - shore
(core/companion_body._CHAIN == core/companion._CHAIN; the legs and their seconds are core/locomotion.EDGES, the
same pace Du walks). The drawn layout is schematic (a path down the hill), not the shore-frame metres of
core/sensorium.py:371, which only place a SOUND source and would draw the chain as a sliver.

  layout(w, h)              place -> (x, y, radius) on a canvas
  hit_test(lay, x, y)       the place under a click, or None
  walk_plan(frm, to, secs)  the legs of a walk: [(from, to, secs), ...]
  walk_duration(frm, to, secs)  total seconds, proportional to the legs walked
  marker_pos(lay, ...)      where to draw Travis: on a place, or part-way along the leg he is on
  read_du_place / read_travis  read-only reads of the existing state files
"""
from __future__ import annotations

import json
from pathlib import Path

CHAIN = ["study", "garden", "wood", "shore"]
LABEL = {"study": "Cottage", "garden": "Garden", "wood": "Wood", "shore": "Shore"}
# the same seconds as core/locomotion.EDGES (dry weather); used when no live leg-seconds function is given
DEFAULT_LEG_SECS = {("study", "garden"): 20.0, ("garden", "study"): 20.0, ("garden", "wood"): 70.0,
                    ("wood", "garden"): 85.0, ("wood", "shore"): 70.0, ("shore", "wood"): 90.0}

_DATA = Path(__file__).resolve().parent.parent / "data"
# normalised positions down a zig-zag path; (x, y) in 0..1
_NORM = {"study": (0.30, 0.12), "garden": (0.68, 0.37), "wood": (0.32, 0.63), "shore": (0.70, 0.88)}


def layout(width: float, height: float, margin: float = 36.0) -> dict:
    """place -> (x, y, radius), inside `margin` pixels of the edge."""
    w, h = max(1.0, width - 2 * margin), max(1.0, height - 2 * margin)
    r = max(10.0, min(w, h) * 0.075)
    return {p: (margin + nx * w, margin + ny * h, r) for p, (nx, ny) in _NORM.items()}


def hit_test(lay: dict, x: float, y: float, slack: float = 8.0) -> str | None:
    """The place whose disc (plus `slack` pixels) holds the click; the nearest if two overlap."""
    best, best_d = None, None
    for p, (px, py, r) in lay.items():
        d = ((x - px) ** 2 + (y - py) ** 2) ** 0.5
        if d <= r + slack and (best_d is None or d < best_d):
            best, best_d = p, d
    return best


def walk_plan(frm: str, to: str, leg_secs=None) -> list:
    """[(from, to, secs)] one leg per step along the chain; [] if already there or either place is unknown.
    `leg_secs(a, b)` is the live, weather-stretched leg time; default is the dry EDGES seconds."""
    if frm not in CHAIN or to not in CHAIN or frm == to:
        return []
    i, j = CHAIN.index(frm), CHAIN.index(to)
    step = 1 if j > i else -1
    legs = []
    while i != j:
        a, b = CHAIN[i], CHAIN[i + step]
        s = float(leg_secs(a, b)) if leg_secs else DEFAULT_LEG_SECS[(a, b)]
        legs.append((a, b, s))
        i += step
    return legs


def walk_duration(frm: str, to: str, leg_secs=None) -> float:
    return sum(s for _a, _b, s in walk_plan(frm, to, leg_secs))


def marker_pos(lay: dict, at: str, walk: dict | None = None, now: float = 0.0) -> tuple:
    """(x, y) to draw Travis. `walk` is the state's walk dict {"legs": [{"from","to","t0","at"}]}: while a leg is
    under way he is drawn that fraction of the way along it, otherwise on `at`."""
    base = lay.get(at) or lay["study"]
    for leg in (walk or {}).get("legs") or []:
        t0, t1 = float(leg["t0"]), float(leg["at"])
        if t0 <= now < t1 and leg["from"] in lay and leg["to"] in lay:
            f = (now - t0) / max(1e-6, t1 - t0)
            ax, ay, _ = lay[leg["from"]]
            bx, by, _ = lay[leg["to"]]
            return (ax + (bx - ax) * f, ay + (by - ay) * f)
    return (base[0], base[1])


def effective(state: dict, now: float) -> tuple:
    """(place he has reached, place he is walking to or None) from a companion_state dict, as of `now` (the file
    only changes when Du's process advances the walk, so legs already past count as done)."""
    from core import companion_body as _cb
    at = _cb.place(state)
    w = state.get("walk") or {}
    legs = [l for l in (w.get("legs") or []) if float(l["at"]) > now]
    done = [l for l in (w.get("legs") or []) if float(l["at"]) <= now]
    if done:
        at = done[-1]["to"]
    return at, (w.get("to") if legs else None), ({"legs": legs} if legs else None)


def _read(path: Path) -> dict:
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def read_du_place(path: Path | None = None) -> str | None:
    """Du's place from the existing state file (read-only; it lags the live value by up to ~2 minutes)."""
    p = _read(path or _DATA / "room_state.json").get("location")
    return p if p in CHAIN else None


def read_travis(path: Path | None = None) -> dict:
    """Travis's companion state (read-only): the dict companion_body.place()/strength() read."""
    return _read(path or _DATA / "companion_state.json")


def status_text(du: str | None, travis_at: str, walking_to: str | None, strength: float, body_on: bool) -> str:
    t = f"Travis: {LABEL.get(travis_at, travis_at)}" + (f" -> {LABEL.get(walking_to, walking_to)}" if walking_to else "")
    if body_on:
        t += f" ({int(round(strength * 100))}%)"
    return f"Du: {LABEL.get(du, '?')}   |   {t}"
