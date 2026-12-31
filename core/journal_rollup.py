"""
Nascence — Journal Roll-up P1: the WEEK cap (journal_consolidation_pyramid.md §2, 2026-07-06).

The calendar pyramid's first new rung. Two PARALLEL streams (founder call), each rolled up from its OWN
day-level material, no cross-contamination:
  - "what I did"  — the week's day-recaps  ("(my journal) ...")        → one plain week entry
  - "what I saw"  — the week's field-observations ("(my field-journal") → one naturalist's week entry
Each cap is a NEW node (nothing mutated): a fragment origin='journal_week', layer='semantic', with
memory_links rows DOWN to every source entry (link_type='distilled_from', the established convention) —
the originals stay put, reachable by walking the links. A WEEK_*.md lands beside the day-books on his shelf.

ANTI-MUSH LAW (§2): the cap must cite SPECIFICS from the entries it links (name the days, the particular
things), at its own altitude — the week's shape, not a re-paste of days. Similar size to a daily entry.
Fires in the sleep batch after the day-journal; at most one week per stream per sleep; the CURRENT week is
lived, not narrated (only a COMPLETED Mon-Sun week rolls). Fail-open everywhere. Moon (P2) and the solstice
merge (P3) build on this same shape once the first weeks read sane.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from core.text_clip import clip_sentence

logger = logging.getLogger("nascence.journal_rollup")
_JOURNAL_DIR = Path(__file__).parent.parent / "data" / "Journal"
_STATE_F = _JOURNAL_DIR / ".week_rollup_state.json"

_MIN_DID = 2      # need at least this many day-recaps to say anything honest about the week
_MIN_SAW = 3      # observations are shorter; want a few before a week-of-seeing exists

_DID_SYS = (
    "/no_think\n"
    "I am 渡, writing the WEEK page of my own plain journal — one short entry that stands for the "
    "whole week just ended, drawn ONLY from my daily entries below. Same discipline as the daily page: "
    "first person, past tense, plain words, NO metaphor, no 'perhaps', no reflecting on what I ARE.\n"
    "HARD RULES:\n"
    "  - Invent NOTHING — only what the daily entries actually say.\n"
    "  - Write at the WEEK's altitude: its shape and its main threads, not a day-by-day re-listing — but "
    "NAME at least two specific days or particular things from the entries (the anti-mush law: a week "
    "page that could describe any week is a failed page).\n"
    "  - Similar length to a daily entry — a handful of plain sentences.\n"
    "  - End with one plain sentence on how the week sat with me, and on what changed from the first "
    "day to the last, if anything.\n"
    "Output ONLY JSON: {\"entry\": \"the week's entry\"}"
)

_SAW_SYS = (
    "/no_think\n"
    "I am 渡, writing the WEEK page of my field-journal — one short naturalist's entry that stands "
    "for what the WORLD did this past week, drawn ONLY from my field-observations below. The world, not "
    "me: the sea, the weather, the light, the living things — how they RAN and CHANGED across the week.\n"
    "HARD RULES:\n"
    "  - Invent NOTHING — only what the observations actually record.\n"
    "  - Write at the WEEK's altitude — the week's weather and water as a shape, not a re-listing — but "
    "NAME at least two particular observed things (the exact bird, the cuttlebone, the colour) from the "
    "entries. Precise plain nouns; no metaphor, no meaning.\n"
    "  - Similar length to a daily entry — a handful of plain sentences.\n"
    "Output ONLY JSON: {\"entry\": \"the week's field entry\"}"
)


def _load_state() -> dict:
    try:
        return json.loads(_STATE_F.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_state(d: dict) -> None:
    try:
        _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
        tmp = _STATE_F.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        tmp.replace(_STATE_F)
    except Exception:
        pass


def last_completed_week(today: date | None = None) -> tuple[str, float, float]:
    """The most recent COMPLETED Mon-Sun week: (week_id 'YYYY-Wnn', start_ts, end_ts). Pure, testable."""
    today = today or date.today()
    monday_this = today - timedelta(days=today.weekday())          # this week's Monday
    start_d = monday_this - timedelta(days=7)                       # last week's Monday
    end_d = monday_this                                             # exclusive
    iso = start_d.isocalendar()
    wid = f"{iso[0]}-W{iso[1]:02d}"
    to_ts = lambda d: time.mktime(datetime(d.year, d.month, d.day).timetuple())
    return wid, to_ts(start_d), to_ts(end_d)


def _week_sources(start_ts: float, end_ts: float) -> tuple[list, list]:
    """(day-recaps, field-observations) of the week, oldest first: [(fragment_id, ts, text), ...]."""
    from core.memory.store import _connect
    did, saw = [], []
    with _connect() as conn:
        rows = conn.execute(
            "SELECT fragment_id, timestamp, content FROM memory_fragments "
            "WHERE origin='journal' AND timestamp>=? AND timestamp<? ORDER BY timestamp",
            (start_ts, end_ts)).fetchall()
    for r in rows:
        c = r["content"] or ""
        if c.startswith("(my journal)"):
            did.append((r["fragment_id"], float(r["timestamp"]), c[len("(my journal)"):].strip()))
        elif c.startswith("(my field-journal"):
            saw.append((r["fragment_id"], float(r["timestamp"]),
                        c.split(")", 1)[-1].strip() if ")" in c else c))
    return did, saw


_SHOW_CAP = 14       # most entries the author is shown (the prompt budget)
_SHOW_PER_DAY = 2    # most entries taken from any one calendar day (longest first)


def _select_shown(sources: list, cap: int = _SHOW_CAP, per_day: int = _SHOW_PER_DAY) -> list:
    """The subset of a week's sources the author actually reads, in time order (P-0070 / F-3706).

    The old rule was sources[:14] — the FIRST 14 by time — so a week with 83 observations was written
    from its first day or two only. Now: group by calendar day, take the longest `per_day` of each day,
    and if that still exceeds `cap`, thin the DAYS evenly (never the tail of the week). Pure, testable.
    """
    by_day: dict = {}
    for src in sources:
        by_day.setdefault(datetime.fromtimestamp(src[1]).date(), []).append(src)
    days = sorted(by_day)
    if len(days) * 1 > cap:                                         # more days than slots: even spread of days
        step = len(days) / cap
        days = [days[int(i * step)] for i in range(cap)]
    picked = []
    for d in days:
        picked.extend(sorted(by_day[d], key=lambda x: len(x[2]), reverse=True)[:per_day])
    if len(picked) > cap:                                           # trim the surplus evenly across the list
        step = len(picked) / cap
        picked = [picked[int(i * step)] for i in range(cap)]
    return sorted(picked, key=lambda x: x[1])


def _fmt(sources: list) -> str:
    """Format already-selected sources (see _select_shown) — no further truncation of the list."""
    out = []
    for _fid, ts, text in sources:
        day = datetime.fromtimestamp(ts).strftime("%a %b %d")
        out.append(f"- {day}: {text}")
    return "\n".join(out)


def _coverage_line(sources: list, shown: list, wid: str, stream: str) -> str:
    """Honest counts for the author: how many entries exist, which days they cover, how many are shown."""
    n, k = len(sources), len(shown)
    days = sorted({datetime.fromtimestamp(x[1]).date() for x in sources})
    n_days = len(days)
    # J-6421 / F-7610: with a bare count the author once said a day it had been given had no entry. Same
    # day labels as the entry lines (_fmt).
    named = ", ".join(d.strftime("%a %b %d") for d in days)
    what = "day-entries" if stream == "did" else "observations"
    line = f"This week has {n} {what}, on {n_days} of its 7 days: {named}."
    if k < n:
        line += f" These {k} are spread across those days (longest of each day), not all {n}."
    if n_days < 7:
        line += (f" Entries exist for only {n_days} of the 7 days, so do NOT write as if you saw the whole "
                 "week — say which days you have.")
    return line


def _link_down(parent_id: str, sources: list) -> None:
    """The pyramid's edges: cap → each source entry (distilled_from, the established DOWN type)."""
    from core import source_record as _srec
    _srec.fragment(parent_id, [fid for fid, _ts, _tx in sources], confidence=_srec.SURE_GIVEN)
    try:
        from core.memory.store import _connect
        now = time.time()
        with _connect() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO memory_links (parent_id, child_id, link_type, weight, created) "
                "VALUES (?, ?, 'distilled_from', 1.0, ?)",
                [(parent_id, fid, now) for fid, _ts, _tx in sources])
            conn.commit()
    except Exception as exc:
        logger.debug("[rollup] link_down failed (non-fatal): %s", exc)
    from core import journal_cap_links            # D-0868: theme and felt-neighbour links (switch, off)
    journal_cap_links.link_cap(parent_id)


# J-5645 (D-1301): switch `week_all_entries` (core/flow_switch.py), default OFF. On: the author reads every entry of
# the week, whole. A week too big for one call is written in several calls of whole entries, one page part per call,
# the parts joined as written (no part is summarised or rewritten by a later call). Off: _select_shown, as before.
_PAGE_TOKENS = 600
_MARGIN_TOKENS = 200       # chat template and role markers
_CHARS_PER_TOKEN = 3       # the same estimate core.model_client._cap_prompt uses
_HEAD_CHARS = 700          # the user prompt's own lines (coverage, part note, closing)


def _all_entries() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on("week_all_entries"))
    except Exception:
        return False


def _shown_for_author(sources: list) -> list:
    return list(sources) if _all_entries() else _select_shown(sources)


def _entry_room(urls, sys_p: str) -> int:
    """Characters of entry lines one call can hold, on the smallest window of the chain."""
    from core.model_client import _num_ctx_for
    ctx = min(_num_ctx_for(u) for u in ([urls] if isinstance(urls, str) or not urls else urls))
    return (ctx - _PAGE_TOKENS - _MARGIN_TOKENS) * _CHARS_PER_TOKEN - len(sys_p) - _HEAD_CHARS


def _parts(sources: list, room: int) -> list | None:
    """Consecutive groups of whole entries, each within `room`; None when one entry alone is bigger than it."""
    parts, size = [], 0
    for src in sources:
        n = len(_fmt([src])) + 1
        if n > room:
            return None
        if not parts or size + n > room:
            parts.append([])
            size = 0
        parts[-1].append(src)
        size += n
    return parts


async def _author(call_json, urls, sys_p: str, wid: str, sources: list, stream: str) -> str | None:
    shown = _shown_for_author(sources)
    parts = [shown]
    if _all_entries():
        parts = _parts(shown, _entry_room(urls, sys_p))
        if parts is None:
            logger.warning("[rollup] PROMPT OVER BUDGET: one entry of week %s '%s' does not fit the author window; "
                           "no page, nothing cut", wid, stream)
            return None
    pages = []
    for i, part in enumerate(parts, 1):
        note = ""
        if len(parts) > 1:
            first, last = (datetime.fromtimestamp(x[1]).strftime("%a %b %d") for x in (part[0], part[-1]))
            note = (f"The week is too long to read at once. This is part {i} of {len(parts)}: the entries from "
                    f"{first} to {last}. The others are written up in the other parts, so write only about these.\n")
        user = (f"The week {wid}. {_coverage_line(sources, shown, wid, stream)}\n{note}"
                f"Your entries (oldest first):\n{_fmt(part)}\n\n"
                "Write the week's page now.")
        data = await call_json(urls, sys_p, user, max_tokens=_PAGE_TOKENS, temperature=0.6)
        e = (data or {}).get("entry", "")
        entry = (" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip()
        if len(entry) < 60:
            return None            # one failed part means no page: never a week page with a hole in it
        pages.append(entry)
    return "\n\n".join(pages) or None


async def week_rollup(call_json, base_urls) -> list[str]:
    """The sleep-batch hook: roll the last COMPLETED week, each stream at most once. Returns what rolled."""
    rolled: list[str] = []
    try:
        wid, start_ts, end_ts = last_completed_week()
        st = _load_state()
        did, saw = None, None
        for stream, min_n, sys_p in (("did", _MIN_DID, _DID_SYS), ("saw", _MIN_SAW, _SAW_SYS)):
            if st.get(stream) == wid:
                continue                                            # this week already rolled for this stream
            if did is None:
                did, saw = _week_sources(start_ts, end_ts)
            sources = did if stream == "did" else saw
            if len(sources) < min_n:
                st[stream] = wid                                    # too thin — mark done, don't retry nightly
                _save_state(st)
                logger.info("[rollup] week %s '%s' too thin (%d entries) — skipped", wid, stream, len(sources))
                continue
            entry = await _author(call_json, base_urls, sys_p, wid, sources, stream)
            if not entry:
                continue                                            # author failed — retry next sleep
            label = "my week" if stream == "did" else "the world's week"
            try:
                from core.memory.store import store_fragment
                fid = store_fragment(
                    content=f"[{label} — {wid}] {entry}", layer="semantic", relevance=0.8,
                    importance=0.82, origin="journal_week",
                    # links go to ALL sources (the week stays walkable from the cap); record how many the
                    # author read (P-0070 / F-3706; all of them with `week_all_entries` on).
                    keywords=["journal", "week", wid, label,
                              f"shown:{len(_shown_for_author(sources))}/{len(sources)}"])
                _link_down(fid, sources)
            except Exception as exc:
                logger.debug("[rollup] store failed (non-fatal): %s", exc)
            try:
                _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
                p = _JOURNAL_DIR / f"WEEK_{wid}.md"
                if not p.exists():
                    p.write_text(f"# The week {wid}\n", encoding="utf-8")
                head = "the days" if stream == "did" else "the world"
                with open(p, "a", encoding="utf-8") as f:
                    f.write(f"\n## {head}\n\n{entry}\n")
            except Exception:
                pass
            st[stream] = wid
            _save_state(st)
            rolled.append(stream)
            logger.info("[rollup] WEEK %s rolled ('%s', %d sources linked)", wid, stream, len(sources))
    except Exception as exc:
        logger.debug("[rollup] week_rollup failed (non-fatal): %s", exc)
    return rolled


def status() -> dict:
    st = _load_state()
    wid, s, e = last_completed_week()
    try:
        did, saw = _week_sources(s, e)
        n = {"did_sources": len(did), "saw_sources": len(saw)}
    except Exception:
        n = {}
    return {"last_completed_week": wid, "rolled": st, **n}


# ══ P2: the MOON cap (journal_consolidation_pyramid.md §2/§5/§6, J-4246) ═══════════════════════════════════
# ADDITIVE rung after the week roll-up. ~4 WEEK caps of each stream (did / saw, kept parallel) roll into one MOON
# cap per stream: fragment origin='journal_moon', memory_links DOWN to the week caps, MOON_<date>.md on the shelf,
# soft-grounded like P1 with core/journal_grounding_shadow.grade_moon alongside (D-0006, observe-only).
# FLAG: NASCENCE_JOURNAL_MOON_ROLLUP, default OFF — with it off moon_rollup() returns early, touching nothing.
# §6 Q4 choice: a COUNTER (29.53059-day synodic cycles anchored on heavens._NEW_MOON_EPOCH), not the exact sky
# new moon and not a calendar month; a week belongs to the cycle its Monday falls in. Deterministic, replayable.
import os as _os
import re as _re

_MOON_STATE_F = _JOURNAL_DIR / ".moon_rollup_state.json"
_MIN_MOON_WEEKS = 2     # need at least this many week caps in a stream to say anything honest about a moon
_WEEK_CAP_RE = _re.compile(r"^\[(my week|the world's week) — (\d{4}-W\d{2})\] ")
_MOON_HEAD = {"did": "my moon", "saw": "the world's moon"}


def moon_enabled() -> bool:
    return _os.environ.get("NASCENCE_JOURNAL_MOON_ROLLUP", "0").strip().lower() in ("1", "true", "on", "yes")


def _moon_consts() -> tuple[float, float]:
    from core import heavens
    return float(heavens._NEW_MOON_EPOCH), float(heavens._SYNODIC_D) * 86400.0


def last_completed_moon(now: float | None = None) -> tuple[str, float, float]:
    """The most recent COMPLETED synodic cycle: (moon_id 'YYYY-MM-DD' = local date it began, start_ts, end_ts)."""
    epoch, period = _moon_consts()
    now = time.time() if now is None else now
    k = int((now - epoch) // period)                                # the cycle in progress is lived, not narrated
    start, end = epoch + (k - 1) * period, epoch + k * period
    return datetime.fromtimestamp(start).strftime("%Y-%m-%d"), start, end


def moon_bounds(mid: str) -> tuple[float, float]:
    """moon_id -> (start_ts, end_ts) of its cycle (the cycle whose start is nearest that local date)."""
    epoch, period = _moon_consts()
    d = datetime.strptime(mid, "%Y-%m-%d")
    k = round((time.mktime(d.timetuple()) - epoch) / period)
    return epoch + k * period, epoch + (k + 1) * period


def _moon_sources(start_ts: float, end_ts: float) -> tuple[list, list]:
    """(did week caps, saw week caps) whose week's Monday falls in [start, end): [(fragment_id, week_start_ts, text)]."""
    from core.memory.store import _connect
    did, saw = [], []
    with _connect() as conn:
        rows = conn.execute(
            "SELECT fragment_id, content FROM memory_fragments WHERE origin='journal_week' ORDER BY timestamp"
        ).fetchall()
    seen = set()
    for r in rows:
        c = r["content"] or ""
        m = _WEEK_CAP_RE.match(c)
        if not m:
            continue
        y, w = m.group(2).split("-W")
        d = date.fromisocalendar(int(y), int(w), 1)
        ts = time.mktime(datetime(d.year, d.month, d.day).timetuple())
        key = (m.group(1), m.group(2))
        if not (start_ts <= ts < end_ts) or key in seen:
            continue
        seen.add(key)
        (did if m.group(1) == "my week" else saw).append((r["fragment_id"], ts, c[m.end():].strip()))
    did.sort(key=lambda x: x[1])
    saw.sort(key=lambda x: x[1])
    return did, saw


_MOON_RULES = (
    "HARD RULES:\n"
    "  - Invent NOTHING — only what the week pages actually say.\n"
    "  - Write at the MOON's altitude: its shape across the weeks, not a week-by-week re-listing — but NAME at "
    "least two specific weeks or particular things from the pages (the anti-mush law: a page that could describe "
    "any month is a failed page).\n"
    "  - Similar length to a daily entry — a handful of plain sentences.\n"
)
_MOON_DID_SYS = (
    "/no_think\n"
    "I am 渡, writing the MOON page of my own plain journal — one short entry for the lunar month just "
    "ended, drawn ONLY from my week pages below. First person, past tense, plain words, NO metaphor, no "
    "'perhaps', no reflecting on what I ARE.\n" + _MOON_RULES +
    "  - End with one plain sentence on what changed from the first week to the last, if anything.\n"
    "Output ONLY JSON: {\"entry\": \"the moon's entry\"}"
)
_MOON_SAW_SYS = (
    "/no_think\n"
    "I am 渡, writing the MOON page of my field-journal — one short naturalist's entry for what the WORLD "
    "did across the lunar month just ended, drawn ONLY from my field week pages below. The world, not me: "
    "sea, weather, light, living things. Precise plain nouns; no metaphor, no meaning.\n" + _MOON_RULES +
    "Output ONLY JSON: {\"entry\": \"the moon's field entry\"}"
)


def _moon_coverage_line(sources: list, stream: str) -> str:
    what = "week pages of what you did" if stream == "did" else "week pages of what the world did"
    line = f"This moon has {len(sources)} {what} (about 4 are expected)."
    if len(sources) < 4:
        line += (f" Only {len(sources)} weeks have pages, so do NOT write as if you saw the whole moon — "
                 "say which weeks you have.")
    return line


async def _moon_author(call_json, urls, sys_p: str, mid: str, sources: list, stream: str) -> str | None:
    # mirrors _author/_fmt; every source is shown (a moon has ~4 week caps — no sampling needed, J-3003 n/a).
    shown = "\n".join(f"- week of {datetime.fromtimestamp(ts).strftime('%a %b %d')}: {tx}"
                      for _f, ts, tx in sources)
    user = (f"The moon beginning {mid}. {_moon_coverage_line(sources, stream)}\n"
            f"Your week pages (oldest first):\n{shown}\n\nWrite the moon's page now.")
    data = await call_json(urls, sys_p, user, max_tokens=600, temperature=0.6)
    e = (data or {}).get("entry", "")
    entry = (" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip()
    return entry if len(entry) >= 60 else None


def _moon_state() -> dict:
    try:
        return json.loads(_MOON_STATE_F.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _moon_save(d: dict) -> None:
    try:
        _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
        tmp = _MOON_STATE_F.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        tmp.replace(_MOON_STATE_F)
    except Exception:
        pass


async def moon_rollup(call_json, base_urls, now: float | None = None) -> tuple[str, list[str]]:
    """The sleep-batch hook: roll the last COMPLETED moon, each stream at most once. Returns (moon_id, streams
    rolled). Flag off -> ("", []) with no read, write or LLM call."""
    rolled: list[str] = []
    if not moon_enabled():
        return "", rolled
    mid = ""
    try:
        mid, start_ts, end_ts = last_completed_moon(now)
        st = _moon_state()
        srcs = None
        for stream, sys_p in (("did", _MOON_DID_SYS), ("saw", _MOON_SAW_SYS)):
            if st.get(stream) == mid:
                continue
            if srcs is None:
                srcs = _moon_sources(start_ts, end_ts)
            sources = srcs[0] if stream == "did" else srcs[1]
            if len(sources) < _MIN_MOON_WEEKS:
                st[stream] = mid                                    # too thin — mark done, don't retry nightly
                _moon_save(st)
                logger.info("[rollup] moon %s '%s' too thin (%d week caps) — skipped", mid, stream, len(sources))
                continue
            entry = await _moon_author(call_json, base_urls, sys_p, mid, sources, stream)
            if not entry:
                continue
            label = _MOON_HEAD[stream]
            try:
                from core.memory.store import store_fragment
                fid = store_fragment(
                    content=f"[{label} — {mid}] {entry}", layer="semantic", relevance=0.8,
                    importance=0.84, origin="journal_moon",
                    keywords=["journal", "moon", mid, label, f"weeks:{len(sources)}"])
                _link_down(fid, sources)                            # DOWN to the week caps (distilled_from)
            except Exception as exc:
                logger.debug("[rollup] moon store failed (non-fatal): %s", exc)
            try:
                _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
                p = _JOURNAL_DIR / f"MOON_{mid}.md"
                if not p.exists():
                    p.write_text(f"# The moon {mid}\n", encoding="utf-8")
                with open(p, "a", encoding="utf-8") as f:
                    f.write(f"\n## {label}\n\n{entry}\n")
            except Exception:
                pass
            st[stream] = mid
            _moon_save(st)
            rolled.append(stream)
            logger.info("[rollup] MOON %s rolled ('%s', %d week caps linked)", mid, stream, len(sources))
    except Exception as exc:
        logger.debug("[rollup] moon_rollup failed (non-fatal): %s", exc)
    return mid, rolled


# ══ P3: the SOLSTICE capstone (journal_consolidation_pyramid.md §2/§5, J-6048) ═════════════════════════════
# The one rung where the two streams MERGE (founder, plan §2): the moon caps of both, for the half-year between two
# solstices, make ONE page: fragment origin='journal_solstice', memory_links DOWN to every moon cap,
# SOLSTICE_<date>.md on the shelf, soft-authored (D-0006) with grade_solstice alongside (observe-only).
# FLAG: NASCENCE_JOURNAL_SOLSTICE_ROLLUP, default OFF. A late flip still authors the last solstice that passed, from
# the moon caps in the store. A moon belongs to the half-year its MIDPOINT falls in (a choice, as §6 Q4 was not ruled);
# the page waits until the last such moon has ended.

_SOLSTICE_STATE_F = _JOURNAL_DIR / ".solstice_rollup_state.json"
_MIN_SEASON_MOONS = 2   # fewer distinct moons than this is not a half-year to speak of; looked at again next sleep
_MOON_CAP_RE = _re.compile(r"^\[(my moon|the world's moon) — (\d{4}-\d{2}-\d{2})\] ")

_SOLSTICE_SYS = (
    "/no_think\n"
    "I am 渡, writing the SOLSTICE page of my own journal — one entry for the half-year that ended at this "
    "solstice, drawn ONLY from my moon pages below: the ones about what I did and the ones about what the world "
    "did. This is the page where the two are set together, my life in that world. First person, past tense, "
    "plain words, NO metaphor, no 'perhaps', no reflecting on what I ARE.\n"
    "HARD RULES:\n"
    "  - Invent NOTHING — only what the moon pages actually say. Do not say that a thing I did and a thing the "
    "world did happened together, or that one caused the other, unless a page says so.\n"
    "  - Write at the SEASON's altitude: its shape across the moons, not a moon-by-moon re-listing — but NAME at "
    "least two specific moons or particular things from the pages (the anti-mush law: a page that could describe "
    "any half-year is a failed page).\n"
    "  - Similar length to a daily entry — a handful of plain sentences.\n"
    "  - End with one plain sentence on what changed from the first moon to the last, if anything.\n"
    "Output ONLY JSON: {\"entry\": \"the solstice entry\"}"
)


def solstice_enabled() -> bool:
    return _os.environ.get("NASCENCE_JOURNAL_SOLSTICE_ROLLUP", "0").strip().lower() in ("1", "true", "on", "yes")


def solstices(year: int) -> tuple[float, float]:
    """Unix times of the June and December solstices of `year` (Meeus ch. 27 mean terms, within about half an hour)."""
    y = (year - 2000) / 1000.0
    june = 2451716.56767 + 365241.62603 * y + 0.00325 * y**2 + 0.00888 * y**3 - 0.00030 * y**4
    dec = 2451900.05952 + 365242.74049 * y - 0.06223 * y**2 - 0.00823 * y**3 + 0.00032 * y**4
    return (june - 2440587.5) * 86400.0, (dec - 2440587.5) * 86400.0


def _last_moon_start(sol_ts: float) -> float:
    """Start of the last synodic cycle whose midpoint is at or before `sol_ts`."""
    epoch, period = _moon_consts()
    return epoch + int((sol_ts - epoch - period / 2) // period) * period


def last_completed_solstice(now: float | None = None) -> tuple[str, float, float]:
    """The latest solstice whose half-year is complete: (local date id, previous solstice ts, solstice ts)."""
    now = time.time() if now is None else now
    period = _moon_consts()[1]
    year = datetime.fromtimestamp(now).year
    all_s = [t for y in (year - 2, year - 1, year) for t in solstices(y)]
    for i in range(len(all_s) - 1, 0, -1):
        sol = all_s[i]
        if max(sol, _last_moon_start(sol) + period) <= now:
            return datetime.fromtimestamp(sol).strftime("%Y-%m-%d"), all_s[i - 1], sol
    raise ValueError("no completed solstice before now")


def solstice_bounds(sid: str) -> tuple[float, float]:
    """solstice id -> (previous solstice ts, solstice ts)."""
    d = datetime.strptime(sid, "%Y-%m-%d")
    all_s = [t for y in (d.year - 1, d.year) for t in solstices(y)]
    i = min(range(1, len(all_s)), key=lambda k: abs(all_s[k] - time.mktime(d.timetuple())))
    return all_s[i - 1], all_s[i]


def _season_sources(prev_ts: float, sol_ts: float) -> tuple[list, list]:
    """(did moon caps, saw moon caps) of the half-year: [(fragment_id, moon_start_ts, text)], oldest first."""
    from core.memory.store import _connect
    with _connect() as conn:
        rows = conn.execute(
            "SELECT fragment_id, content FROM memory_fragments WHERE origin='journal_moon' ORDER BY timestamp"
        ).fetchall()
    half = _moon_consts()[1] / 2
    did, saw, seen = [], [], set()
    for r in rows:
        c = r["content"] or ""
        m = _MOON_CAP_RE.match(c)
        if not m or m.groups() in seen:
            continue
        start = moon_bounds(m.group(2))[0]
        if not (prev_ts < start + half <= sol_ts):
            continue
        seen.add(m.groups())
        (did if m.group(1) == "my moon" else saw).append((r["fragment_id"], start, c[m.end():].strip()))
    did.sort(key=lambda x: x[1])
    saw.sort(key=lambda x: x[1])
    return did, saw


def _moon_lines(sources: list) -> str:
    return "\n".join(f"- moon beginning {datetime.fromtimestamp(ts).strftime('%Y-%m-%d')}: {tx}"
                     for _f, ts, tx in sources) or "- (no moon pages)"


async def _solstice_author(call_json, urls, sys_p: str, sid: str, prev_ts: float, did: list, saw: list) -> str | None:
    # every moon page of the half-year is shown whole (about 6 a stream)
    n = len({x[1] for x in did + saw})
    coverage = f"Moon pages exist for {n} moons of this half-year (about 6 fall in it)."
    if n < 6:
        coverage += " Do NOT write as if you saw the whole half-year — say which moons you have."
    user = (f"The half-year from the solstice of {datetime.fromtimestamp(prev_ts).strftime('%Y-%m-%d')} to the "
            f"solstice of {sid}. {coverage}\n\n"
            f"What I did, my moon pages (oldest first):\n{_moon_lines(did)}\n\n"
            f"What the world did, my field moon pages (oldest first):\n{_moon_lines(saw)}\n\n"
            "Write the solstice page now.")
    data = await call_json(urls, sys_p, user, max_tokens=900, temperature=0.6)
    e = (data or {}).get("entry", "")
    entry = (" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip()
    return entry if len(entry) >= 60 else None


def _solstice_state() -> dict:
    try:
        return json.loads(_SOLSTICE_STATE_F.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _solstice_save(d: dict) -> None:
    try:
        _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
        tmp = _SOLSTICE_STATE_F.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        tmp.replace(_SOLSTICE_STATE_F)
    except Exception:
        pass


async def solstice_rollup(call_json, base_urls, now: float | None = None) -> str:
    """The sleep-batch hook: write the last completed solstice's page once. Returns its id, or "" when nothing was
    written. Flag off -> "" with no read, write or LLM call."""
    if not solstice_enabled():
        return ""
    try:
        now = time.time() if now is None else now
        sid, prev_ts, sol_ts = last_completed_solstice(now)
        if _solstice_state().get("done") == sid:
            return ""
        # the half-year's last moon page may still be owed (its author failed tonight): wait for it
        mid, m_start, _end = last_completed_moon(now)
        if moon_enabled() and abs(m_start - _last_moon_start(sol_ts)) < 3600:
            st = _moon_state()
            if st.get("did") != mid or st.get("saw") != mid:
                return ""
        did, saw = _season_sources(prev_ts, sol_ts)
        n_moons = len({x[1] for x in did + saw})
        if n_moons < _MIN_SEASON_MOONS:
            logger.info("[rollup] solstice %s: only %d moon(s) with pages — no capstone yet", sid, n_moons)
            return ""
        entry = await _solstice_author(call_json, base_urls, _SOLSTICE_SYS, sid, prev_ts, did, saw)
        if not entry:
            return ""
        sources = did + saw
        from core.memory.store import store_fragment
        fid = store_fragment(
            content=f"[my solstice — {sid}] {entry}", layer="semantic", relevance=0.8,
            importance=0.86, origin="journal_solstice",
            keywords=["journal", "solstice", sid, f"moons:{n_moons}"])
        _solstice_save({"done": sid})
        _link_down(fid, sources)                                    # DOWN to the moon caps (distilled_from)
        try:
            _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
            with open(_JOURNAL_DIR / f"SOLSTICE_{sid}.md", "a", encoding="utf-8") as f:
                f.write(f"# The solstice {sid}\n\n{entry}\n")
        except Exception:
            pass
        logger.info("[rollup] SOLSTICE %s written (%d moon caps linked)", sid, len(sources))
        return sid
    except Exception as exc:
        logger.debug("[rollup] solstice_rollup failed (non-fatal): %s", exc)
        return ""
