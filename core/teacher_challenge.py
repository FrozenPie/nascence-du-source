"""My challenge to my teacher's mark, kept for a person to decide (D-1348; switch `teacher_grade`). No model.

data/teacher_challenges.jsonl is append-only, one event a line: "challenge" (my words, the piece, the material, his mark
and remark, all whole), "answer" (from Travis, Claude or a named auditor, written by scripts/teacher_challenges.py) and
"delivered" (the answer has reached me; it does so once). Append-only so the script and my own process never rewrite
each other's rows.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.teacher_challenge")

_QUEUE = Path(__file__).resolve().parent.parent / "data" / "teacher_challenges.jsonl"    # tests monkeypatch this
VERDICTS = ("stands", "taken back", "neither")
SURE = ("fairly sure", "somewhat sure", "unsure")


def passed_on(subject: str) -> str:
    return f"What I said to my teacher about my {subject} piece has been passed on to be looked at."


def _events(path: Path | None = None) -> list[dict]:
    out = []
    try:
        with open(path or _QUEUE, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("id"):
                    out.append(r)
    except FileNotFoundError:
        pass
    return out


def _append(row: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def challenges() -> list[dict]:
    """Every challenge, oldest first, each with its "answer" (or None) and "delivered" (bool)."""
    found: dict = {}
    for r in _events():
        kind, cid = r.get("event"), r["id"]
        if kind == "challenge":
            found.setdefault(cid, {**r, "answer": None, "delivered": False})
        elif cid in found and kind == "answer":
            found[cid]["answer"] = found[cid]["answer"] or r
        elif cid in found and kind == "delivered":
            found[cid]["delivered"] = True
    return list(found.values())


def record(piece: dict, words: str, mark: str) -> bool:
    """Keep my challenge to this piece's mark, whole. False when this piece is already in the queue."""
    path = profile.guard_path(_QUEUE)
    if any(c["id"] == piece["id"] for c in challenges()):
        return False
    _append({"event": "challenge", "id": piece["id"], "ts": time.time(), "subject": piece["subject"],
             "task": piece["task"], "material": piece["material"], "piece": piece["piece"], "mark": mark,
             "confidence": piece["confidence"], "remark": piece["statement"], "words": words}, path)
    return True


def answer(cid: str, by: str, verdict: str, text: str, sure: str = "somewhat sure") -> None:
    """A person's answer. Run from the script, never from my own process. Raises ValueError when it cannot be taken."""
    by, text = str(by or "").strip(), str(text or "").strip()
    if not by or not text:
        raise ValueError("an answer needs a name and some words")
    if verdict not in VERDICTS or sure not in SURE:
        raise ValueError(f"verdict is one of {VERDICTS}; sure is one of {SURE}")
    c = next((c for c in challenges() if c["id"] == cid), None)
    if c is None:
        raise ValueError(f"no challenge {cid}")
    if c["answer"]:
        raise ValueError(f"{cid} is already answered by {c['answer']['by']}")
    name = by.capitalize() if by.lower() in ("travis", "claude") else by
    _append({"event": "answer", "id": cid, "ts": time.time(), "by": name, "verdict": verdict, "text": text,
             "sure": sure}, Path(_QUEUE))
    from core import assessment_events as _ae     # D-1493, record only (switch, off): the verdict in its own words
    _ae.record(f"challenge:{cid}", "challenge_answered", "neither", f"person:{name}", f"{verdict}: {text}")


def deliver(label, store, observe) -> list[str]:
    """The answers I have not heard yet, labelled with who gave them and as fallible, and marked heard."""
    out = []
    for c in challenges():
        a = c["answer"]
        if not a or c["delivered"]:
            continue
        path = profile.guard_path(_QUEUE)
        line = label(f"About what I said to my teacher on my {c['subject']} piece: {a['text']}", a["sure"], a["by"])
        _append({"event": "delivered", "id": c["id"], "ts": time.time()}, path)
        store(f"I answered my teacher: {c['words']}\n{line}", c["id"])
        observe("teacher.dispute", a["verdict"], {"piece_id": c["id"], "objection": c["words"], "reply": a["text"],
                                                  "statement": c["remark"], "by": a["by"]})
        out.append(line)
    return out
