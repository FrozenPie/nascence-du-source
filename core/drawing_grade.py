"""J-5734 / drawing hand 1e (docs/staged/drawing_hand.md "GRADING"; D-0955): the FOUNDER-SIDE grading row.

Once the eye has described a finished picture, a grader of a different model family than the drawer (qwen3.5:9b) compares
the subject and manner words with that description and one row (mode "grade") is appended to data/drawing_log.jsonl:
subject_present / manner_followed / surprising, with both texts kept so the founder can read a disagreement.

NEVER REACHES DU. Nothing reads these rows into a prompt, a scene or the lesson. A one-model description judged by a second
model is a noisy instrument (F-5498), not a fact about the picture.

FLAG  NASCENCE_DRAWING_GRADE   unset/0 = OFF (default): nothing is read, called or written.
                               shadow = log the would-be request, call no model.  1/on/live = ask the grader.
  NASCENCE_DRAWING_GRADE_SEAT  grader URL; default the gemma4:12b CPU hub :11439 (not the hot lane, no failover: a chain
                               could land on the drawer's own family).
It runs in the image worker process after the eye (core/image_engine.run_next), so it needs NASCENCE_EYE live as well.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from core import profile
from core import dreamer_engine as _dreamer
from core.text_clip import clip_field

_DATA = Path(__file__).parent.parent / "data"
_ART = _DATA / "art"
_LOG = _DATA / "drawing_log.jsonl"

DEFAULT_SEAT = _dreamer.judge1_url()      # D-1463: the 26B on :11442, or gemma4:12b :11439
OTHER_SEAT = "http://127.0.0.1:11440"     # falcon3:7b: used when the grader above is the model that did the looking
DRAWER_FAMILY = "qwen"
FIELDS = ("subject_present", "manner_followed", "surprising")

SYSTEM = ("You compare what was asked of a picture with what an observer saw in it. You are given the subject asked for, "
          "the manner asked for, and the observer's description of the finished picture. You have not seen the picture: "
          "judge from the description only, and answer null where the description does not let you tell.\n"
          "subject_present: true if the description shows the subject that was asked for.\n"
          "manner_followed: true if the description shows the manner that was asked for.\n"
          "surprising: true if the description shows something notable that neither the subject nor the manner asked for.\n"
          "why: one short sentence.\n"
          'Reply with JSON only: {"subject_present": true|false|null, "manner_followed": true|false|null, '
          '"surprising": true|false|null, "why": "..."}')


def mode() -> str:
    v = os.environ.get("NASCENCE_DRAWING_GRADE", "").strip().lower()
    if v == "shadow":
        return "shadow"
    if v in ("1", "true", "on", "yes", "live"):
        return "live"
    return "off"


def build_user(subject: str, tail: str, description: str) -> str:
    """All three texts whole."""
    return f"Subject asked for: {subject}\nManner asked for: {tail}\nObserver's description: {description}"


def _log(row: dict) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "mode": "grade", "switch": mode(), **row},
                               ensure_ascii=False) + "\n")
    except Exception:
        pass


def _read(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


async def attempt_grade(system: str, user: str, url: str) -> tuple[dict, str]:
    """The only model call here. (parsed JSON, name of the model that answered)."""
    from core.model_client import call_node_json
    served: dict = {}
    out = await call_node_json(url, system, user, max_tokens=220, temperature=0.1, timeout=_dreamer.call_timeout(url, 180), retries=1, served=served)
    return out, str(served.get("model") or "")


def _family_of(url: str) -> str:
    try:
        from core.model_client import _model_for
        return str(_model_for(url) or "")
    except Exception:
        return ""


def after_look(stem: str, post=None) -> dict | None:
    """Grade one filed picture. OFF -> None. Returns the row written. Never raises. `post` is an injectable coroutine
    function with attempt_grade's signature (tests)."""
    try:
        m = mode()
        if m == "off":
            return None
        profile.guard_path(_LOG)          # a non-live process on the real data/ stops here, before any call
        side = _read(_ART / f"{stem}.json")
        seen = _read(_ART / f"{stem}.eye.json").get("perceptual_record") or {}
        subject, tail, description = side.get("subject") or "", side.get("tail") or "", seen.get("text") or ""
        row = {"stem": stem, "cycle": side.get("cycle"), "seed": side.get("seed"), "subject": subject, "tail": tail,
               "tail_source": side.get("tail_source"), "description": description, "observer": seen.get("observer")}
        url = os.environ.get("NASCENCE_DRAWING_GRADE_SEAT", "").strip()
        if not url:                       # no model grades its own description
            url = OTHER_SEAT if seen.get("observer") == _family_of(DEFAULT_SEAT) else DEFAULT_SEAT
        if not subject or not description:
            row["outcome"] = "no_eye_record" if subject else "no_sidecar"
        elif _family_of(url).lower().startswith(DRAWER_FAMILY):
            row["outcome"], row["grader"] = "refused_same_family", _family_of(url)
        elif m == "shadow":
            row["outcome"], row["grader"] = "would_grade", _family_of(url)
        else:
            import asyncio
            try:
                got, model = asyncio.run((post or attempt_grade)(SYSTEM, build_user(subject, tail, description), url))
                row["grader"] = model
                if model.lower().startswith(DRAWER_FAMILY):
                    row["outcome"] = "refused_same_family"
                else:
                    row.update({k: got.get(k) if isinstance(got.get(k), bool) else None for k in FIELDS})
                    row["why"] = str(got.get("why") or "")
                    row["outcome"] = "graded" if any(row[k] is not None for k in FIELDS) else "unusable"
            except Exception as e:                          # noqa: BLE001
                row["outcome"], row["error"] = "failed", clip_field(f"{type(e).__name__}: {e}", 200)
        _log(row)
        return row
    except Exception:
        return None
