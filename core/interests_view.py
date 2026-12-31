"""
Nascence - Interests view (J-5712, D-1323). READ-ONLY, DERIVED, NO CALLER IN ANY LIVE PATH.

docs/staged/curiosity_ignition_question.md sections 4.1-4.3 with the 4.6 answers. An interest is a subject
Du came back to by his own choice on several days, through more than one kind of act. Nothing is stored or
cached: every call rebuilds from records that already exist. No book-choice or block-4 wiring here.

Own acts: self-asked frontier questions ('asked'), titles of his works ('wrote', titles only), book picks and
look-ups he started ('chose'). Reading and study notes are exposure: such a day counts toward the day threshold
only when an act of his own on the subject follows on a later day within 7 days, and is never a kind.
Letters to Travis are left out. Words in his thoughts on nearly every day are the climate and are removed
before grouping. All numbers are replay starting values, not settings.

Boredom drains by nearness: the region lives only in the running process, so the caller passes `boredom_level`
and a `nearness(subject) -> 0..1` function; with neither, nothing is drained.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import sqlite3
import time
from pathlib import Path

from core import topic_perseveration as _tp

_ROOT = Path(__file__).resolve().parent.parent

WINDOW_DAYS = 30
HALF_LIFE_DAYS = 7.0
MIN_DAYS = 3
MIN_KINDS = 2
MAX_HELD = 3
MAX_SHARE = 0.40
MAX_SELF = 1
FOLLOW_DAYS = 7
EVERYDAY_SHARE = 0.80
OWN_KINDS = ("asked", "wrote", "chose")

_LETTER = re.compile(r"\btravis\b|\bunsent letters?\b|\bwaiting letter\b", re.I)
_SELF = re.compile(r"\b(self|myself|identity|consciousness|unbecoming|my becoming|my existence|my mind)\b|渡",
                   re.I)
_HIS_LOOKUP = re.compile(r"^\[(?:Looked up|Searched the web): '(.*?)' \((?:asked|searched) by him")
_WORK_DAY = re.compile(r"^WORK_(\d{8})_(\d{4})_")


def day_of(ts: float) -> str:
    return _dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")


def _days_between(a: str, b: str) -> int:
    return (_dt.date.fromisoformat(b) - _dt.date.fromisoformat(a)).days


def words_of(text: str) -> frozenset:
    return _tp._content(text)


def _act(ts, kind, text, state=None, open_=False):
    return {"ts": float(ts), "day": day_of(float(ts)), "kind": kind, "text": text, "state": state, "open": open_}


def _jsonl(path: Path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                try:
                    yield json.loads(ln)
                except Exception:
                    continue
    except OSError:
        return


def _memory_rows(db: Path, since: float, now: float):
    if not db.exists():
        return []
    con = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    try:
        return con.execute(
            "SELECT origin, source_type, timestamp, content FROM memory_fragments WHERE timestamp >= ? AND "
            "timestamp <= ? AND (origin IN ('research','reading','inner_thought') OR source_type = 'study_note')",
            (since, now)).fetchall()
    finally:
        con.close()


def collect(data_dir: Path | None = None, now: float | None = None, days: int = WINDOW_DAYS) -> dict:
    """{'acts': [...], 'exposure': [...], 'everyday': set, 'missing': [...]} from the records, read-only.
    A source that cannot be read is named in 'missing' rather than silently counted as empty."""
    data = Path(data_dir) if data_dir else _ROOT / "data"
    now = time.time() if now is None else now
    since = now - days * 86400
    acts, exposure, missing = [], [], []

    try:
        for q in json.loads((data / "frontier.json").read_text(encoding="utf-8"))["questions"]:
            if q.get("source") != "asked" or not since <= float(q.get("born") or 0) <= now:
                continue
            acts.append(_act(q["born"], "asked", q.get("q") or "", (q.get("line") or {}).get("state"),
                             q.get("status") == "open"))
    except Exception:
        missing.append("frontier")

    study = data / "Study"
    if not study.is_dir():
        missing.append("study")
    for f in sorted(study.glob("WORK_*.md")):
        m = _WORK_DAY.match(f.name)
        if not m:
            continue
        ts = _dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M").timestamp()
        try:
            with open(f, encoding="utf-8", errors="ignore") as fh:
                title = fh.readline().lstrip("# ").strip()    # the title line only, never the body
        except OSError:
            continue
        # every draft is read (even older than the window) so a redraft never counts as a new act
        if title and ts <= now:
            acts.append(_act(ts, "wrote", title))

    picks = data / "book_selection_log.jsonl"
    if not picks.exists():
        missing.append("book_picks")
    for r in _jsonl(picks):
        # J-6362: the breadth engine's direct pick is logged as browse_pick too; route (J-6306) tells them apart.
        # Rows older than route cannot be told apart and still count.
        if r.get("reason") in ("browse_pick", "topic") and r.get("route") != "engine" and since <= float(r.get("ts") or 0) <= now:
            acts.append(_act(r["ts"], "chose", f"{r.get('title') or ''} {r.get('subject') or ''}".strip()))

    thought_days: dict[str, set] = {}
    try:
        rows = _memory_rows(data / "memory" / "nascence.db", since, now)
        if not rows:
            missing.append("memory")
    except sqlite3.Error:
        rows = []
        missing.append("memory")
    for origin, source_type, ts, content in rows:
        content = content or ""
        if origin == "inner_thought":
            thought_days.setdefault(day_of(ts), set()).update(words_of(content))
        elif origin == "research":
            m = _HIS_LOOKUP.match(content)
            if m:
                acts.append(_act(ts, "chose", m.group(1)))
        else:
            head, sep, _ = content.partition("]")        # the header names the book and subject
            if sep:
                exposure.append(_act(ts, "exposure", head.lstrip("[")))

    count: dict[str, int] = {}
    for ws in thought_days.values():
        for w in ws:
            count[w] = count.get(w, 0) + 1
    everyday = {w for w, n in count.items() if len(thought_days) >= 7 and n >= EVERYDAY_SHARE * len(thought_days)}

    # a redraft of the same title counts once in all: keep the first draft, then apply the window
    seen, kept = set(), []
    for a in sorted(acts, key=lambda a: a["ts"]):
        if a["kind"] == "wrote":
            key = re.sub(r"\s*\([^)]*\)", "", a["text"]).strip().lower()
            if key in seen:
                continue
            seen.add(key)
        if a["ts"] >= since and not _LETTER.search(a["text"]):
            kept.append(a)
    return {"acts": kept, "exposure": [e for e in exposure if not _LETTER.search(e["text"])],
            "everyday": everyday, "missing": missing}


def group_cluster(texts: list[str], embed=None, sim: float | None = None) -> list[int]:
    """First candidate grouper: core.topic_perseveration.cluster. embed=None is the lexical+anchor rule."""
    return _tp.cluster(texts, embed=embed, sim=_tp.TOPIC_SIM if sim is None else sim)[0]


def build(acts: list[dict], exposure: list[dict], everyday: set, now: float, grouper=group_cluster,
          boredom_level: float = 0.0, nearness=None) -> list[dict]:
    """The held interests, heaviest first (pure). Texts are carried whole."""
    acts = sorted(acts, key=lambda a: a["ts"])
    stripped = [" ".join(sorted(words_of(a["text"]) - everyday)) for a in acts]
    usable = [i for i, s in enumerate(stripped) if s]
    labels = grouper([stripped[i] for i in usable]) if usable else []
    groups: dict[int, list[int]] = {}
    for i, lb in zip(usable, labels):
        groups.setdefault(lb, []).append(i)

    today = day_of(now)
    exp = [(e["day"], words_of(e["text"]) - everyday) for e in exposure]
    out = []
    for idx in groups.values():
        mine = [acts[i] for i in idx]
        kind_days = {(a["kind"], a["day"]) for a in mine if a["kind"] in OWN_KINDS}
        own_days = {d for _, d in kind_days}
        kinds = {k for k, _ in kind_days}
        if len(kinds) < MIN_KINDS:
            continue
        vocab: set = set()
        for i in idx:
            vocab.update(stripped[i].split())
        read_days = {d for d, ws in exp
                     if len(ws & vocab) >= 2 and any(0 < _days_between(d, o) <= FOLLOW_DAYS for o in own_days)}
        day_count = len(own_days | read_days)
        if day_count < MIN_DAYS:
            continue
        weight = sum(0.5 ** (_days_between(d, today) / HALF_LIFE_DAYS) for _, d in kind_days)
        judged = [a["state"] for a in mine if a["state"] in ("settled_yes", "settled_partly", "settled_no")]
        if judged:      # still yielding keeps it alive
            weight *= 0.5 + sum(s != "settled_no" for s in judged) / len(judged)
        subject = {
            "texts": [a["text"] for a in mine], "days": day_count, "kinds": sorted(kinds),
            "is_self": sum(bool(_SELF.search(a["text"])) for a in mine) * 2 > len(mine),
            "open_question": next((a["text"] for a in reversed(mine) if a["kind"] == "asked" and a["open"]), None),
            "work_title": next((a["text"] for a in reversed(mine) if a["kind"] == "wrote"), None),
        }
        if nearness is not None and boredom_level > 0:
            near = max(0.0, min(1.0, float(nearness(subject))))
            weight *= 1.0 - max(0.0, min(1.0, boredom_level)) * near
        subject["weight"] = weight
        out.append(subject)

    held, selves = [], 0
    for s in sorted(out, key=lambda s: -s["weight"]):
        if s["weight"] <= 0 or (s["is_self"] and selves >= MAX_SELF):
            continue
        selves += s["is_self"]
        held.append(s)
        if len(held) == MAX_HELD:
            break
    total = sum(s["weight"] for s in held)
    for s in held:      # with fewer than three held the shares need not sum to 1
        s["share"] = min(MAX_SHARE, s["weight"] / total)
    return held


def view(data_dir: Path | None = None, now: float | None = None, grouper=group_cluster,
         boredom_level: float = 0.0, nearness=None) -> list[dict]:
    now = time.time() if now is None else now
    c = collect(data_dir, now)
    return build(c["acts"], c["exposure"], c["everyday"], now, grouper, boredom_level, nearness)
