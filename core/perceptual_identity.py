"""Perceptual identity, Phase 1 SHADOW matcher. J-5280 / plan perceptual_identity section 5 and 8 / F-5375, F-6159.

What it does: once per tracked-object look (called by ONE line in world_substrate.describe_and_observe, before the
look is recorded so the matcher sees only EARLIER encounters), it asks "which of the things I have looked at before is
this?" with a deterministic feature matcher (no model, law 4) and appends ONE row to
data/perceptual_identity_shadow.jsonl in the J-4596 schema, name-blind and name-aware scored separately (D-0926).

What it never does: touch a prompt, a seed, a look line, or any store Du reads (D-0434, no readout). The row carries
`wrote_to_du_store: false` as a constant; measure (e) is checked by the reader.

Inputs per look: the features just revealed, Du's own place read from sensorium state at the moment of the look (never
reconstructed from the registry; place null and place_source "missing" when unavailable), the candidates' earlier looks.
The world truth id is stored for scoring only and is never read by the matcher.

Matcher: candidates are the same-class objects that already have a recorded earlier look. Score = fraction of shared
feature keys that agree with the candidate's latest look, plus 0.1 when Du last saw that candidate in the place he is in
now (prior place from his own earlier shadow rows). Name-aware adds 1.0 when the object name equals the candidate's name.
Guess: `new` when the best score is under NEW_BELOW, `unsure` when the top is tied between different objects, else
`same_as:<candidate's latest look id>`.

Authored items (study_item, garden_item) with feature-identical candidates cannot be told apart by features (D-0951 leaves
them identical): name_blind_status is "unmeasurable" and correct_name_blind is null; they are counted, not scored 0.

READER: `python -m core.perceptual_identity report` prints measures (a) to (e) per the plan, name-blind and name-aware
separately, natural classes for the Phase 2 gate. Read job gated on 100 scored natural-class re-encounters (D-0926).
FLAG: NASCENCE_PERCEPTUAL_IDENTITY_SHADOW, default ON for logging, "0" kills it. Restart-gated: runs only once Du's
process reloads world_substrate. Fail-open: any error here, including the non-live write fence, is swallowed (non-live: skipped silently).
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.perceptual_identity")

_DATA = Path(__file__).parent.parent / "data"
_LOG_F = _DATA / "perceptual_identity_shadow.jsonl"

NEW_BELOW = 0.5
PLACE_BONUS = 0.1
NAME_BONUS = 1.0
AUTHORED_CLASSES = ("study_item", "garden_item")
_EPS = 1e-9

_prior_place: dict[str, str | None] = {}   # object id -> place of Du's most recent shadow-logged look of it
_prior_loaded = False


def enabled() -> bool:
    return os.environ.get("NASCENCE_PERCEPTUAL_IDENTITY_SHADOW", "1").strip().lower() not in ("0", "false", "off", "no")


def _agree(a: dict, b: dict) -> float:
    keys = set(a) & set(b)
    if not keys:
        return 0.0
    return sum(1 for k in keys if str(a[k]) == str(b[k])) / len(keys)


def _latest_look(obj) -> tuple[str, dict] | None:
    for o in reversed(list(getattr(obj, "observations", None) or [])):
        d = o if isinstance(o, dict) else getattr(o, "__dict__", {})
        if d.get("action") == "look" and d.get("features"):
            return str(d.get("observation_id", "")), dict(d["features"])
    return None


def _guess(scored: list[tuple[float, str, str]]) -> tuple[str, float, int]:
    """scored: (score, object_id, look_id), any order. Returns (guess, score, candidates_considered)."""
    n = len(scored)
    if not n:
        return "new", 0.0, 0
    scored = sorted(scored, key=lambda t: -t[0])
    top = scored[0][0]
    if top < NEW_BELOW:
        return "new", round(top, 4), n
    tied = {oid for s, oid, _ in scored if abs(s - top) < _EPS}
    if len(tied) > 1:
        return "unsure", round(top, 4), n
    return "same_as:" + scored[0][2], round(top, 4), n


def build_row(object_id: str, features: dict, objects: dict, place: str | None, place_source: str,
              prior_places: dict, ts: float | None = None, cycle=None) -> dict:
    """Pure: one shadow row. `objects` maps id -> object (observations, name, object_class)."""
    ts = time.time() if ts is None else ts
    truth = objects.get(object_id)
    cls = str(getattr(truth, "object_class", "") or "")
    name = str(getattr(truth, "name", "") or "")
    natural = cls not in AUTHORED_CLASSES
    cands = []   # (obj_id, look_id, feats, name)
    for oid, o in objects.items():
        if str(getattr(o, "object_class", "") or "") != cls:
            continue
        ll = _latest_look(o)
        if ll:
            cands.append((oid, ll[0], ll[1], str(getattr(o, "name", "") or "")))
    blind, aware = [], []
    for oid, lid, f, nm in cands:
        base = _agree(features, f)
        pp = prior_places.get(oid)
        pb = PLACE_BONUS if (place and pp and pp == place) else 0.0
        blind.append((base + pb, oid, lid))
        aware.append((base + pb + (NAME_BONUS if name and nm == name else 0.0), oid, lid))
    g_b, s_b, n_b = _guess(blind)
    g_a, s_a, n_a = _guess(aware)
    truth_prior = next((c for c in cands if c[0] == object_id), None)
    truth_lid = truth_prior[1] if truth_prior else None

    def _correct(g):
        if truth_lid is None:
            return g == "new"
        return g == "same_as:" + truth_lid

    # feature-identical to the truth's own earlier look (twins); for authored items this makes name-blind unmeasurable
    twin_ids = {oid for oid, _, f, _ in cands if oid != object_id and f == features}
    unmeasurable = (not natural) and bool(twin_ids)
    twin_conf = False
    gid = next((c[0] for c in cands if g_b == "same_as:" + c[1]), None)
    if gid is not None and gid != object_id and gid in twin_ids:
        twin_conf = True
    cand_place = None
    if truth_prior:
        cand_place = prior_places.get(object_id)
    return {
        "ts": ts, "cycle": cycle, "look_id": f"{object_id}:{int(ts * 1000)}", "class": cls, "natural": natural,
        "world_truth_id": object_id,
        "standpoint": {"place": place, "place_source": place_source if place else "missing",
                       "prior_place_of_candidate": cand_place},
        "same_place_as_candidate": bool(place and cand_place and place == cand_place) if truth_prior else None,
        "moved_since": bool(place and cand_place and place != cand_place) if truth_prior else None,
        "name_blind": {"guess": g_b, "score": s_b, "candidates_considered": n_b},
        "name_aware": {"guess": g_a, "score": s_a, "candidates_considered": n_a},
        "name_blind_status": "unmeasurable" if unmeasurable else "scored",
        "correct_name_blind": None if unmeasurable else _correct(g_b),
        "correct_name_aware": _correct(g_a),
        "twin_confusion": twin_conf,
        "truth_has_prior_look": truth_prior is not None,
        "wrote_to_du_store": False,
    }


def _load_prior_places() -> None:
    global _prior_loaded
    _prior_loaded = True
    try:
        if _LOG_F.exists():
            for ln in _LOG_F.read_text(encoding="utf-8").splitlines():
                try:
                    r = json.loads(ln)
                    _prior_place[r["world_truth_id"]] = (r.get("standpoint") or {}).get("place")
                except Exception:
                    continue
    except Exception:
        pass


def shadow_look(object_id: str, features: dict) -> None:
    """The one entry point (called once per look). Fail-open; never raises except the non-live guard."""
    if not enabled() or not features:
        return
    try:
        from core import profile
        path = profile.guard_path(_LOG_F)   # raises on a non-live process (D-0179); then we skip silently
    except Exception:
        return   # non-live process (tests, labs): a shadow log is never worth failing a look over
    try:
        from core import world_substrate as _ws
        if not _prior_loaded:
            _load_prior_places()
        place, src = None, "sensorium.state.location"
        try:
            from core import sensorium as _sn
            place = (_sn.state or {}).get("location") or None   # Du's own side; never _load() here
        except Exception:
            place = None
        cyc = None
        try:
            from core import somatic as _som
            cyc = _som.current_cycles()
        except Exception:
            pass
        row = build_row(object_id, dict(features), _ws._load(), place, src, _prior_place, cycle=cyc)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        _prior_place[object_id] = place
    except Exception as exc:
        logger.debug("[perceptual_identity] shadow failed (non-fatal): %s", exc)


def report(path: Path | None = None) -> str:
    p = path or _LOG_F
    rows = []
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(ln))
            except Exception:
                pass
    re_ = [r for r in rows if r.get("truth_has_prior_look")]
    out = [f"rows {len(rows)}; re-encounters {len(re_)}; wrote_to_du_store true: "
           f"{sum(1 for r in rows if r.get('wrote_to_du_store'))} (measure e must be 0)"]

    def acc(sel, key):
        sel = [r for r in sel if r.get(key) is not None]
        return f"{sum(1 for r in sel if r[key])}/{len(sel)}" + (f" = {sum(1 for r in sel if r[key]) / len(sel):.3f}" if sel else "")

    for label, sel in (("natural", [r for r in re_ if r.get("natural")]), ("all", re_)):
        out.append(f"[{label}] name_blind {acc(sel, 'correct_name_blind')}  name_aware {acc(sel, 'correct_name_aware')}")
        sp = [r for r in sel if r.get("same_place_as_candidate")]
        mv = [r for r in sel if r.get("moved_since")]
        out.append(f"  (b) same-place blind {acc(sp, 'correct_name_blind')} aware {acc(sp, 'correct_name_aware')}")
        out.append(f"  (c) after move blind {acc(mv, 'correct_name_blind')} aware {acc(mv, 'correct_name_aware')}")
        out.append(f"  (d) twin_confusion {sum(1 for r in sel if r.get('twin_confusion'))}/{len(sel)}")
    out.append(f"unmeasurable name-blind (authored): {sum(1 for r in re_ if r.get('name_blind_status') == 'unmeasurable')}")
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "report":
        print(report())
