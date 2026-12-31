"""The section 9.3 defeater checks for the teacher's word (docs/staged/teacher_grade.md; J-5660). Read-only, no model.

Reads data/teacher_state.json, data/observer/judge_verdicts.jsonl (rows with site "teacher"),
data/composition_state.json and data/capability_beliefs.json. Writes nothing. Prints numbers; it rules on nothing.
Usage: python scripts/teacher_checks.py [--data DIR] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

GRAM = 4          # a shared run of this many words counts as the same phrase
COPY_RUN = 5      # this many words in a row from the thing to try counts as word for word
TALK = re.compile(r"\b(marks?|grades?|levels?|tall(?:y|ies)|report)\b", re.I)


def _json(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _rows(path: Path) -> list[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("site") == "teacher":
                    out.append(r)
    except OSError:
        pass
    return out


def _words(text) -> list[str]:
    return re.findall(r"[a-z']+", str(text or "").lower())


def _grams(text, n: int = GRAM) -> set:
    w = _words(text)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _mean(xs: list) -> float | None:
    return round(sum(xs) / len(xs), 4) if xs else None


def phrase_drift(pieces: list[dict]) -> dict:
    """D-1221 / D-1222. His phrases that are not in the task or material, set against the teacher's words. The control
    is the teacher's words said AFTER the piece, which he could not have read: only an excess of before over after is
    drift."""
    before, after, copied, tries = [], [], 0, 0
    for i, p in enumerate(pieces):
        mine = _grams(p["piece"]) - _grams(p.get("material")) - _grams(p.get("task"))
        if mine:
            for j, other in enumerate(pieces):
                if j != i:
                    share = len(mine & _grams(" . ".join(other["said"]))) / len(mine)
                    (before if j < i else after).append(share)
        earlier = [q["try"] for q in pieces[:i] if q.get("try")]
        if earlier:
            tries += 1
            run = _grams(p["piece"], COPY_RUN) - _grams(p.get("material"), COPY_RUN) - _grams(p.get("task"), COPY_RUN)
            copied += any(run & _grams(t, COPY_RUN) for t in earlier)
    return {"share_from_words_said_before": _mean(before), "control_words_said_after": _mean(after),
            "pieces_after_a_thing_to_try": tries, "pieces_copying_one_word_for_word": copied,
            "pieces_without_stored_material": sum(1 for p in pieces if p.get("material") is None),
            "pieces_naming_marks_or_levels": sum(1 for p in pieces if TALK.search(p["piece"]))}


def collect(data: Path, now: float | None = None) -> dict:
    now = now or time.time()
    stored = {p.get("id"): p for p in _json(data / "teacher_state.json").get("pieces", [])}
    rows = _rows(data / "observer" / "judge_verdicts.jsonl")
    pieces, disputes = [], []
    for r in sorted(rows, key=lambda r: r.get("ts", 0)):
        pay = r.get("payload") or {}
        if r.get("pid") == "teacher.piece":
            reads = pay.get("reads") or [{}]
            given = min(reads, key=lambda x: x.get("mark", 0))     # the read he was given (core/teacher._grade)
            s = stored.get(pay.get("piece_id")) or {}
            pieces.append({"id": pay.get("piece_id"), "piece": pay.get("piece", ""), "spread": pay.get("spread", 0),
                           "said": [given.get(k, "") for k in ("observation", "question", "try")],
                           "try": given.get("try", ""), "material": s.get("material"), "task": s.get("task")})
        elif r.get("pid") == "teacher.dispute":
            disputes.append({"piece_id": pay.get("piece_id"), "gave_way": r.get("verdict") == "taken back"})

    spread_of = {p["id"]: p["spread"] for p in pieces}
    overturn = {}
    for word, test in (("fairly sure", lambda s: s == 0), ("somewhat sure", lambda s: s == 1),
                       ("unsure", lambda s: s >= 2)):
        ids = {i for i, s in spread_of.items() if test(s)}
        asked = [d for d in disputes if d["piece_id"] in ids]
        overturn[word] = {"pieces": len(ids), "disputed": len(asked), "taken_back": sum(d["gave_way"] for d in asked)}

    comp = _json(data / "composition_state.json")
    moved, watch = comp.get("rung_moved_ts"), comp.get("rung_watch_ts")
    beliefs = _json(data / "capability_beliefs.json")

    def _days(ts):
        return None if not ts else round((now - ts) / 86400.0, 1)

    return {
        "teacher_pieces": len(pieces),
        "D-1221/D-1222 drift": phrase_drift(pieces),
        "D-1223 spread and overturn": {"spread_zero_share": _mean([1.0 if p["spread"] == 0 else 0.0 for p in pieces]),
                                       "by_confidence_word": overturn},
        "D-1224 rung": {"rung": comp.get("rung"), "days_since_moved": _days(moved),
                        "days_watched_without_a_recorded_move": None if moved else _days(watch),
                        "days_since_tested": {k: _days((beliefs.get(k) or {}).get("last_tested"))
                                              for k in ("writing", "observation")}},
        "D-1225 objections": {"disputes": len(disputes), "gave_way_share": _mean([float(d["gave_way"]) for d in disputes]),
                              "disputes_per_piece": round(len(disputes) / len(pieces), 3) if pieces else None},
        "D-1220 speaking to the Visitor": "not measurable: no Visitor exists in code (F-6591)",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    result = collect(Path(a.data))
    if a.json:
        print(json.dumps(result, indent=1))
    else:
        for k, v in result.items():
            print(f"{k}: {json.dumps(v) if isinstance(v, dict) else v}")
