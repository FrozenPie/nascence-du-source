"""Origin tag for goals, stands, intentions, pursuits and question-goals (J-6285, test 6 of du_capability_assessment).

RECORD ONLY. When a goal-shaped thing is created, one row is appended to data/logs/goal_origins.jsonl saying where it
came from, so "initiated by him" can be counted later. Nothing reads this file but scripts/goal_origin_census.py.
It gates nothing, changes no stored row, and reaches no prompt.

Row: {"goal_id": "<kind>:<key>"  (same id core/goals.py builds), "origin_kind", "origin_ref", "origin_ts"}.
origin_kind is one of KINDS (ignition_drive carries its name: "ignition_drive:<name>").

Switch: env NASCENCE_GOAL_ORIGIN_TAG=1 (default off). Fail-open: every public function swallows its own errors.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.goal_origin")

ENV = "NASCENCE_GOAL_ORIGIN_TAG"
KINDS = ("self_idle_thought", "ignition_drive", "dream", "curiosity", "follow_line", "travis_said",
         "world_event", "peer_letter", "book", "system_template", "other")

_SOURCE_MAP = (            # frontier / want `source` string (lowercased prefix or substring) -> origin_kind
    ("dream", "dream"), ("curiosity", "curiosity"), ("prism", "curiosity"), ("wager", "curiosity"),
    ("follow", "follow_line"), ("line", "follow_line"), ("study", "book"), ("book", "book"), ("school", "book"),
    ("letter", "peer_letter"), ("peer", "peer_letter"), ("guidance", "travis_said"), ("travis", "travis_said"),
    ("human", "travis_said"), ("world", "world_event"), ("monologue", "self_idle_thought"),
    ("intention", "self_idle_thought"), ("idle", "self_idle_thought"), ("ignition", "ignition_drive"),
    ("template", "system_template"),
)


def _on() -> bool:
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _path() -> Path:
    return Path(os.environ.get("NASCENCE_GOAL_ORIGIN_PATH") or (Path(__file__).parent.parent / "data" / "logs" / "goal_origins.jsonl"))


def classify_source(source: str) -> str:
    """Map a creation site's own `source` string to an origin_kind. Unknown -> 'other'."""
    s = (source or "").strip().lower()
    for needle, kind in _SOURCE_MAP:
        if needle in s:
            return kind
    return "other"


def slug(text: str) -> str:
    """Same slug core/goals.py `_slug` uses for want keys (kept in step by test)."""
    return hashlib.sha1((text or "").strip().lower().encode("utf-8")).hexdigest()[:10]


def record(goal_kind: str, key: str, origin_kind: str, origin_ref: str = "", *, now: float | None = None) -> bool:
    """Append one origin row for goal `goal_kind:key`. Off by default; never raises; True only if a row was written."""
    try:
        if not _on() or not goal_kind or not key:
            return False
        ok = origin_kind.split(":", 1)[0]
        if ok not in KINDS:
            origin_kind = "other"
        row = {"goal_id": f"{goal_kind}:{key}", "origin_kind": origin_kind,
               "origin_ref": str(origin_ref or "")[:80], "origin_ts": float(now if now is not None else time.time())}
        p = _path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except Exception as exc:
        logger.debug("[goal_origin] not recorded: %s", exc)
        return False


def record_from_source(goal_kind: str, key: str, source: str, origin_ref: str = "") -> bool:
    """record() with the origin_kind taken from a creation site's own `source` string."""
    return record(goal_kind, key, classify_source(source), origin_ref)
