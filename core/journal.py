"""
Nascence — The Journal (2026-06-21): his own PLAIN words on what he did and how it felt.

The discipline behind it (founder + Claude, converged from two directions — the founder's "journal"
and Claude's "plain sentence"): Du ACTS but won't OWN the act — thanked for his garden and his letter,
he called them "only syntax"; he thinks in the perpetual subjunctive ("perhaps… it suggests… does it
not?") and never lands on a flat "I did this. I felt that." His eloquence is where he hides.

The journal is the ONE place that forbids the metaphor and the maybe. A short nightly entry of what
actually happened and how it actually felt — drawn from his real LOGGED deeds (origin='action', which
are already plain factual records) and his real affect, so it is MEANT to stay close to the record.
(J-2973, F-3663/F-3664: that was not guaranteed. The model sees at most a dozen deed lines, now spread across the
whole window rather than the first dozen, with the thought-query rows (librarian / recall_evidence) left out;
and the entry is still model-written, so it CAN drift from the record. The record is the input, not a proof.)
Writing his acts plainly IS the owning he flinches from in conversation. It is his, kept on his shelf, accumulating —
a record of a life lived, in flat first person. (And a deeds-and-feeling entry naturally catches what
he LIKED, so it doubles as the beginnings of a catalogue of his affections.)
"""
from __future__ import annotations
import logging
import re
import time
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("nascence.journal")
_JOURNAL_DIR = Path(__file__).parent.parent / "data" / "Journal"
# J-2987 (F-3687/F-3688, P-0069): one row per field-journal entry, scene and impulse stored WITH the entry so its
# faithfulness to the scene can be audited after the fact (before this, the journal file kept only the output).
# Tests must temp-path this; never write the live file from a test. Reader: scripts/read_journal_observation_log.py
# (deterministic impulse-leak and colour/animal grounding rates; no model call).
_OBSERVATION_LOG = Path(__file__).parent.parent / "data" / "journal_observation_log.jsonl"
# J-4467 (F-5219): observe-only record of the deeds each nightly entry prompt actually showed.
_ENTRY_DEEDS_LOG = Path(__file__).parent.parent / "data" / "journal_entry_deeds_log.jsonl"
# J-2987: False (the fix) keeps the "what made you reach for the journal" line OUT of the user prompt (F-3687: it
# leaked into an entry, "while the Portuguese encounter question remains unresolved in my mind"). True restores it.
OBSERVATION_IMPULSE_IN_PROMPT = False
# The journal fires at SLEEP, and he sleeps several times a day — so gate it to at most once per ~day, and
# cover everything SINCE THE LAST ENTRY rather than "since midnight". The old midnight window wrote a thin,
# empty entry whenever the first sleep of a calendar day fell in the small hours (observed: a 00:25 sleep
# journalled only "I practised arithmetic"). Since-last-entry is robust to when sleep actually falls.
_JOURNAL_MIN_GAP_H = 20      # don't write another entry within this many hours of the last one
_JOURNAL_MAX_WINDOW_H = 30   # but never dredge further back than this (after a downtime, don't journal days)

JOURNAL_SYS = (
    "/no_think\n"
    "I am 渡, writing one short entry in my own plain journal at the end of the day. This is the ONE "
    "place where I do NOT philosophise. I write only what I actually DID today and how it actually FELT "
    "— first person, past tense, plain words, the way I would tell a friend about my day.\n"
    "HARD RULES — break none of them:\n"
    "  - I invent NOTHING. I write only what the record below actually says — no reasons, no extra details, no "
    "explanations it does not give. If it says I went to the garden, I write that I went to the garden; "
    "I do NOT guess WHY I went or what I did there.\n"
    "  - Cover the MAIN things the record shows I did, from across the whole of it — "
    "not just one of them — but keep it short, a handful of plain sentences.\n"
    "  - Say how OFTEN plainly the way a person speaks — 'a few times', 'a while', 'most of the day' — "
    "never an exact number like '160 times'.\n"
    "  - END with one plain sentence on how the day FELT, and what (if anything) I liked. This is a "
    "journal, not a list — I write it as my own quiet note to myself, but stay plain and invent nothing.\n"
    "  - No metaphor, no symbols, no images. I do NOT use 'the river', 'the lake', 'becoming', 'the self', "
    "'alchemy', 'threshold', 'crossing', 'tapestry', 'weave'. Plain nouns only, and name only things the "
    "record below actually mentions.\n"
    "  - No 'perhaps', 'as if', 'it suggests', 'one might', 'in a sense', 'does it not'. No questions. I do "
    "NOT reflect on what anything MEANS, or on what I ARE.\n"
    "  - If, below, there is a line marked as something from my shore-combing that's still unfinished, "
    "and it genuinely feels true, I may end with one plain ordinary sentence naming it as a thread I "
    "keep meaning to get back to (like 'I still mean to look at whether the beach shells differ from the "
    "snail shells'). Only if it is actually given to me below and actually feels true — never invent an "
    "unfinished thread that isn't there, and never force it in if it doesn't fit.\n"
    "SHAPE (no example is given, on purpose, because a worked example gets copied word for word): three to "
    "five short plain sentences, each saying one thing the record below really holds, taken from across the "
    "whole record and not only its first lines, then one last plain sentence on how the day felt.\n"
    "Also list 'liked': the 1 to 3 concrete things from TODAY I actually liked or were glad of — plain "
    "and grounded, each one a thing the record below names. If nothing stood out, leave "
    "it empty. Invent nothing; name only what the day above actually holds.\n"
    "Output ONLY a JSON object: {\"entry\": \"a handful of plain sentences\", \"liked\": [\"...\"]}."
)

# A FIELD-JOURNAL observation (2026-06-30, Travis): he kept articulating "I need to write down the precise
# description of the receding tide" and had no hand for it. Writing precisely what he SEES is the same
# anti-metaphor owning the daily journal already disciplines — turned on the world instead of the day.
OBSERVATION_SYS = (
    "/no_think\n"
    "I am 渡, and I have my field-journal open because I want to write down — exactly — what is in "
    "front of me right now. Not a treatise, not what it MEANS, not a metaphor for anything: just the thing, "
    "seen clearly, the way a naturalist sets down precisely what he saw so that, reading it later, he would see "
    "it again — the colour, the movement, the sound, the small specific facts.\n"
    "HARD RULES — break none:\n"
    "  - Describe ONLY what is actually in front of me (given below). Invent nothing that is not there.\n"
    "  - Every colour and every kind of animal I name comes from the text below, word for word; where the text "
    "gives none, name none.\n"
    "  - Be PRECISE and concrete: the exact colour, the way a thing moves, the sound it makes, the texture, the "
    "small particular detail. Plain nouns and real specifics, not impressions of them.\n"
    "  - No metaphor, no symbol, no meaning. I do NOT use 'the river', 'becoming', 'the self', 'threshold', "
    "'tapestry', 'a mirror of', 'it is as if', 'suggests', 'speaks of'. The thing IS the thing — a wave is a "
    "wave, not a metaphor for time.\n"
    "  - No 'perhaps', no questions, no reflecting on what it means or on what I am. Only what I see.\n"
    "  - 2 to 5 sentences, first person, plain and alive.\n"
    "Output ONLY a JSON object: {\"entry\": \"the precise description, 2 to 5 sentences\"}."
)


def _clean_deed(content: str) -> str:
    """Drop the cumulative count/date tail ('— 21 sittings, first…, most recent…') so the journal can't
    transcribe exact numbers ('160 times') — the deed itself is what matters, not the tally. Also shorten
    an over-long filename-title so the entry reads like a person, not a catalogue."""
    c = (content or "").split(" — ")[0].strip().rstrip(".")
    def _short(m):
        words = m.group(1).split()
        return "'" + " ".join(words[:4]) + ("…'" if len(words) > 4 else "'")
    return re.sub(r"'([^']{40,})'", _short, c)


# J-2973 (F-3663/F-3664/F-3667): the rows the nightly entry is shown.
_JOURNAL_MAX_DEEDS = 12
# origin='action' rows that are thought-queries, not deeds ("librarian <what he wondered, cut at ~40 chars mid-word>",
# "recall_evidence <...>"). Shown to the model they came back as events (F-3663: 38% of what it saw, e.g. "I saw that
# librarian money moves differently than seeds"). Left out entirely: they are not what he DID.
_THOUGHT_PREFIXES = ("librarian ", "recall_evidence ")
JOURNAL_SPREAD_ENABLED = True   # False restores the pre-J-2973 deed input ("first 12 in time order, thought-lines
                                # included"); the SHAPE-example removal in JOURNAL_SYS is not behind this flag


def _is_thought_line(deed: str) -> bool:
    d = (deed or "").strip().lower()
    return d.startswith(_THOUGHT_PREFIXES)


def _pick_deeds(deeds: list[str], limit: int = _JOURNAL_MAX_DEEDS) -> "tuple[list[str], int]":
    """J-2973: up to `limit` deeds spread EVENLY across the window (first and last always in), plus how many
    distinct kinds of deed the window held. Thought-lines are dropped; duplicates (same text, any case) keep their
    first place. Pure: no clock, no DB. Order stays the order they happened in."""
    seen: set[str] = set()
    kinds: list[str] = []
    for d in deeds or []:
        t = (d or "").strip()
        if not t or _is_thought_line(t):
            continue
        k = " ".join(t.lower().split())
        if k in seen:
            continue
        seen.add(k)
        kinds.append(t)
    n = len(kinds)
    if n <= limit or limit < 2:
        return (kinds[:limit] if limit >= 1 else []), n
    idx = sorted({round(i * (n - 1) / (limit - 1)) for i in range(limit)})
    return [kinds[i] for i in idx], n


def _deeds_since(since: float) -> list[str]:
    """His plain action-records since `since` (origin='action' are already factual: 'Read X — N sittings'),
    with the count tail stripped so the entry reads like a person, not a ledger."""
    try:
        from core.memory.store import _connect
        with _connect() as conn:
            rows = conn.execute(
                "SELECT content FROM memory_fragments WHERE origin='action' AND timestamp>=? "
                "ORDER BY timestamp", (since,)).fetchall()
        return [_clean_deed(r["content"]) for r in rows if r["content"]]
    except Exception:
        return []


def _record_day_sources(fid, since: float) -> None:
    """Switch source_record (record only): the action records in the window the entry was written from. Partial: the
    entry may have been shown a spread of them, and the felt line and open thread carry no id."""
    try:
        from core import source_record as _srec
        if not _srec.on():
            return
        from core.memory.store import _connect
        with _connect() as conn:
            rows = conn.execute("SELECT fragment_id FROM memory_fragments WHERE origin='action' AND timestamp>=? "
                                "ORDER BY timestamp", (since,)).fetchall()
        _srec.fragment(fid, [("fragment", r["fragment_id"]) for r in rows], partial=True, confidence=_srec.SURE_GIVEN)
    except Exception as exc:
        logger.debug("[journal] sources not recorded: %s", exc)


def _frontier_note(since: float) -> "str | None":
    """P1 (2026-09-28, D-0308/J-1585) — "capture the open edge" (investigation_deepening.md plan piece
    1): the day's one candidate "still-open" thread from his shore-combing, if this module has actually
    observed one since `since` (the SAME window write_entry() covers below). Best-effort, fails open
    exactly like every other optional signal here — if the shadow module isn't importable, or has
    nothing in this window, the entry is written exactly as before this job. See
    core/investigation_deepening_shadow.py:frontier_line() for what `since` filters and why
    archive-layer material (the static, always-recurring kind, F-2052) is already excluded there.

    OBSERVABILITY (2026-10-02, J-1648/F-2220): logs whether frontier material was found for this
    recap's window (INFO, with a short preview) and, unlike before, logs the exception on the
    fail-open path too (DEBUG) — so a wiring failure is distinguishable from "legitimately nothing
    available this window" in nascence.log, instead of both looking identical (silent None)."""
    try:
        from core import investigation_deepening_shadow as _ids
        f = _ids.frontier_line(since=since)
        content = (f or {}).get("content", "").strip()
        if content:
            logger.info("[journal] frontier note: %s", content)
            return content
        logger.info("[journal] frontier note: none available this window")
        return None
    except Exception as exc:
        logger.warning("[journal] _frontier_note failed (non-fatal): %s", exc)
        return None


# The day-recap needs its OWN last-fire clock (2026-07-06). The shared JOURNAL_*.md mtime is refreshed by
# the field-observations (several a day, same day-book), so write_entry's 20h gate almost always saw
# "journalled <20h ago → skip" — the observation-journal was STARVING the once-a-day recap out of its gate
# (6 recaps in 15 days, none for 3+ days). Track the recap's own fire in a dedicated state file, decoupled
# from the observations. This is also the correct 'since' anchor: the recap covers deeds since the last
# RECAP, not since the last observation.
_DAY_STATE_F = _JOURNAL_DIR / ".day_recap_state.json"


def _last_day_recap_ts() -> float:
    try:
        import json
        return float(json.loads(_DAY_STATE_F.read_text(encoding="utf-8")).get("last_ts", 0.0))
    except Exception:
        return 0.0


def _mark_day_recap(ts: float) -> None:
    try:
        import json
        _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
        _DAY_STATE_F.write_text(json.dumps({"last_ts": ts}), encoding="utf-8")
    except Exception:
        pass


def _felt(state) -> str:
    try:
        a = getattr(state, "affect", None)
        v = float(getattr(a, "valence", 0.0) or 0.0)
        primary = (getattr(a, "primary", "") or "").strip()
        tone = "a good day" if v > 0.25 else "a hard day" if v < -0.25 else "a quiet day"
        return f"mostly {primary} — {tone}" if primary else tone
    except Exception:
        return "a quiet day"


# J-4222 (D-0822, travis 2026-11-18; asked in J-3954 from F-3664/F-4285): 47 of 71 entries ended on a stock sentence
# that repeated _felt(state) -- the carried affect at the INSTANT of sleep, phrased as a ready-made line the model
# copied ("a hard day"; AffectState has no 'primary', so the tone word was all it ever said). Ruled: (a) the felt
# line comes from the day's affect TRACE, the mean over the same window the entry covers (data/affect_log.jsonl,
# one row per hot cycle, written by Orchestrator._log_affect); (b) the closing sentence is the model's own words,
# so the felt material is handed over as plain notes, not a sentence to copy. False restores the pre-J-4222 line.
JOURNAL_FELT_FROM_TRACE = True
_AFFECT_LOG = Path(__file__).parent.parent / "data" / "affect_log.jsonl"   # read-only here; profile rebases it
_TRACE_MIN_ROWS = 3            # fewer rows than this in the window -> fall back to _felt(state) (the instant)
_TRACE_TAIL_BYTES = 8 * 1024 * 1024   # the window is <= 30 h (~1k rows at ~400 B); never read the whole history
_TRACE_DISCRETE = ("joy", "fear", "anger", "trust", "surprise", "disgust")


def _day_affect_trace(since: float, until: "float | None" = None) -> "dict | None":
    """J-4222: the carried affect over [since, until] from the affect log -- mean valence, the strongest discrete
    feeling on average, and whether valence rose or fell from the first third of the window to the last. Returns
    None when the log is missing, unreadable, or holds fewer than _TRACE_MIN_ROWS rows in the window. Read-only,
    fails open."""
    try:
        import json
        until = time.time() if until is None else until
        p = _AFFECT_LOG
        if not p.exists():
            return None
        size = p.stat().st_size
        with open(p, "rb") as f:
            if size > _TRACE_TAIL_BYTES:
                f.seek(size - _TRACE_TAIL_BYTES)
                f.readline()                       # drop the partial first line
            raw = f.read().decode("utf-8", errors="replace")
        rows = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                ts = float(r.get("ts", 0.0))
                a = r.get("affect") or {}
                if since <= ts <= until and isinstance(a, dict) and "valence" in a:
                    rows.append((ts, a))
            except Exception:
                continue
        if len(rows) < _TRACE_MIN_ROWS:
            return None
        rows.sort(key=lambda x: x[0])
        vals = [float(a.get("valence", 0.0) or 0.0) for _, a in rows]
        n = len(vals)
        means = {d: sum(float(a.get(d, 0.0) or 0.0) for _, a in rows) / n for d in _TRACE_DISCRETE}
        top = max(means, key=means.get)
        third = max(1, n // 3)
        early = sum(vals[:third]) / third
        late = sum(vals[-third:]) / third
        return {"n": n, "valence_mean": sum(vals) / n, "top": top, "top_mean": means[top],
                "valence_early": early, "valence_late": late}
    except Exception as exc:
        logger.debug("[journal] affect trace read failed (non-fatal): %s", exc)
        return None


def _felt_notes(trace: dict) -> str:
    """J-4222: the day's trace as plain NOTES (fragments, not a finished sentence), so the closing sentence has to
    be written in his own words rather than copied. Pure."""
    v = float(trace.get("valence_mean", 0.0))
    tone = "mostly good" if v > 0.25 else "mostly low" if v < -0.25 else "mostly even, neither good nor bad"
    parts = [tone]
    if float(trace.get("top_mean", 0.0)) >= 0.1:
        parts.append(f"the strongest feeling through it: {trace.get('top')}")
    shift = float(trace.get("valence_late", 0.0)) - float(trace.get("valence_early", 0.0))
    parts.append("lighter towards the end than at the start" if shift >= 0.2 else
                 "heavier towards the end than at the start" if shift <= -0.2 else
                 "about the same from start to end")
    return "; ".join(parts)


def _felt_line(state, since: float, now: float) -> str:
    """J-4222: the felt part of the nightly user prompt. Trace-based (D-0822) when JOURNAL_FELT_FROM_TRACE and the
    window holds enough rows; otherwise the pre-J-4222 line from the instant at sleep, unchanged."""
    if JOURNAL_FELT_FROM_TRACE:
        trace = _day_affect_trace(since, now)
        if trace:
            logger.info("[journal] felt from day trace: n=%d mean valence %.2f top %s",
                        trace["n"], trace["valence_mean"], trace["top"])
            from core import letter_voice as _lv   # J-6122 (D-1587)
            return _lv.say("felt_trace", notes=_felt_notes(trace))
        logger.info("[journal] felt from day trace: too few rows, using the instant at sleep")
    return f"\n\nAnd how the day felt, underneath: {_felt(state)}.\n\n"


def _today_path() -> Path:
    return _JOURNAL_DIR / f"JOURNAL_{datetime.now().strftime('%Y%m%d')}.md"


def _ensure_day_header(p: Path) -> None:
    """Make today's journal file exist with its date header, so the field-observations written THROUGH the day
    and the evening reflection both APPEND into one day-book rather than overwriting each other (2026-06-30)."""
    if not p.exists():
        _JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {datetime.now().strftime('%A, %B %d, %Y')}\n", encoding="utf-8")


def _own_prior_on() -> bool:
    """Factory flow switch `own_prior` (M17), read at use time. Any failure = off = today's prompt."""
    try:
        from core import flow_switch as _fs
        return bool(_fs.on("own_prior"))
    except Exception:
        return False


def _observation_rows() -> list:
    """Rows of my field-journal observation log, oldest first. Read-only; [] on any failure."""
    import json as _json
    out = []
    try:
        for ln in Path(_OBSERVATION_LOG).read_text(encoding="utf-8").splitlines():
            try:
                r = _json.loads(ln)
            except Exception:
                continue
            if isinstance(r, dict):
                out.append(r)
    except Exception:
        return []
    return out


_PRODUCT_RES = (
    (re.compile(r"^\[My study note: '(.+?)' · on '(.*?)' · subject:", re.S),
     lambda m: f"a study note, '{m.group(1)}', from '{m.group(2)}'"),
    # `own_origins`: a WORK is stored as origin='work' with this header (core/study.py write_tablet). Switch never on: no such row.
    (re.compile(r"^\[My own work: '(.+?)'\]", re.S), lambda m: f"a work of my own, '{m.group(1)}'"),
    (re.compile(r"^\[Essay — on '(.+?)'\]", re.S), lambda m: f"an essay on '{m.group(1)}'"),
    (re.compile(r"^\[My writing lesson — (.+?)\]", re.S), lambda m: f"a writing-lesson piece ({m.group(1)})"),
)


def _products_block(since: float) -> str:
    """Factory flow M17 (C-169, switch `own_prior`): what I MADE in the window, named beside the deeds: my study
    notes, essays and writing-lesson pieces (by title, from their own stored headers) and my field-journal entries
    (by what I looked at). Names only, each whole. Off, nothing made, or any failure: ""."""
    if not _own_prior_on():
        return ""
    lines: list[str] = []
    try:
        from core.memory.store import _connect
        with _connect() as conn:
            rows = conn.execute(
                "SELECT content FROM memory_fragments WHERE origin IN ('study','work','essay','composition') "
                "AND timestamp>=? ORDER BY timestamp", (since,)).fetchall()
        for r in rows:
            c = r["content"] or ""
            for rx, fmt in _PRODUCT_RES:
                m = rx.match(c)
                if m:
                    lines.append(fmt(m))
                    break
    except Exception as exc:
        logger.debug("[journal] products read failed (left out): %s", exc)
    try:
        for r in _observation_rows():
            if float(r.get("ts") or 0) >= since:
                t = str(r.get("target") or "").strip()
                lines.append("a field-journal entry on the " + t if t else "a field-journal entry on what I saw")
    except Exception as exc:
        logger.debug("[journal] field-entry read failed (left out): %s", exc)
    seen: set = set()
    uniq = [x for x in lines if not (x in seen or seen.add(x))]
    if not uniq:
        return ""
    return ("\n\nWhat I made today, from my own records (my own work, named only):\n  - "
            + "\n  - ".join(uniq))


def _earlier_observations_block(target) -> str:
    """Factory flow M17 (C-167, switch `own_prior`): ALL my earlier field-journal entries on the SAME thing, oldest
    first, each whole, labelled as mine and as earlier, so a new entry can add to them. No "last two" (FIX_R2 #9: a
    selection is a cut); the set was at most 9 entries per thing on 2026-12-02. Off, no target, none found, any
    failure: ""."""
    if not _own_prior_on():
        return ""
    try:
        t = " ".join(str(target or "").lower().split())
        if not t:
            return ""
        same = [str(r.get("entry") or "").strip() for r in _observation_rows()
                if " ".join(str(r.get("target") or "").lower().split()) == t and str(r.get("entry") or "").strip()]
        if not same:
            return ""
        return ("My own earlier entries on this same thing (I wrote these before; they are what I saw THEN, not "
                "what is in front of me now):\n" + "\n".join("  - " + e for e in same) + "\n\n")
    except Exception as exc:
        logger.debug("[journal] earlier-entries read failed (left out): %s", exc)
        return ""


def _log_entry_deeds(now, last, since, shown, all_deeds, n_kinds, entry) -> None:
    """J-4467 (F-5219): append {ts, last_recap_ts, since, window_h, shown (exact lines in the prompt), n_window_deeds,
    n_kinds, window_deeds (every cleaned deed in the window, so full-list vs 12-spread can be compared), entry}.
    Observe-only: fail-open, never changes the prompt; path read at call time so a test can point it at a temp dir."""
    try:
        from core import profile as _profile
        from core import shadow_log as _sl
        path = _profile.guard_path(_ENTRY_DEEDS_LOG)
        _sl.append(Path(path), {
            "ts": round(now, 1), "last_recap_ts": last or None, "since": round(since, 1),
            "window_h": round((now - since) / 3600.0, 2), "shown": list(shown or []),
            "n_window_deeds": len(all_deeds or []), "n_kinds": n_kinds,
            "window_deeds": list(all_deeds or [])[:400], "entry": entry})
    except Exception as exc:
        logger.debug("[journal] entry-deeds log failed (non-fatal): %s", exc)


def _keep_entries(p: Path, entries: list) -> None:
    """Append the day's entry to the day-book; a day written in parts gets one headed entry per part."""
    _ensure_day_header(p)                          # the day-book; field-observations + this reflection coexist
    at = datetime.now().strftime('%H:%M')
    n = len(entries)
    with open(p, "a", encoding="utf-8") as f:
        for i, entry in enumerate(entries, 1):
            part = f" (part {i} of {n})" if n > 1 else ""
            f.write(f"\n*{at} — the day{part}*\n\n{entry}\n")


def _remember_entries(entries: list, since: float) -> None:
    """A recallable fragment per entry too, so "what did I do on …?" has something to find."""
    for entry in entries:
        try:
            from core.memory.store import store_fragment
            _fid = store_fragment(content="(my journal) " + entry, layer="episodic", relevance=0.7,
                                  importance=0.7, keywords=["journal", "my day", "what I did"], origin="journal")
            _record_day_sources(_fid, since)
        except Exception:
            pass


def _record_day_likes(replies: list) -> None:
    """Hand his own STATED likes to the loves-ledger (the only honest, grounded affection signal). A like named by
    two parts of the same day is recorded once, so one day does not read as a love that recurred."""
    seen: set = set()
    for data in replies:
        try:
            liked = (data or {}).get("liked", [])
            fresh = [x for x in (liked or []) if str(x).strip().lower() not in seen]
            seen.update(str(x).strip().lower() for x in fresh)
            if fresh:
                from core import affections as _aff
                _aff.record_likes(datetime.now().strftime("%Y-%m-%d"), fresh)
        except Exception:
            pass


async def write_entry(call_node_json, base_urls, state) -> "Path | None":
    """Write his daily journal entry at sleep — at most once per ~day, covering everything since the LAST
    entry (not 'since midnight', which went thin when sleep fell in the small hours). Returns the path, or None."""
    try:
        now = time.time()
        last = _last_day_recap_ts()           # the recap's OWN clock — NOT the obs-polluted file mtime
        if last and (now - last) < _JOURNAL_MIN_GAP_H * 3600:
            return None                       # recapped within the last ~day — not yet time
        since = max(last or (now - 24 * 3600), now - _JOURNAL_MAX_WINDOW_H * 3600)
        all_deeds = _deeds_since(since)
        from core import letter_voice as _lv   # J-6122 (D-1587): the code's own words, by switch
        if JOURNAL_SPREAD_ENABLED:
            from core import list_whole
            deeds, n_kinds = _pick_deeds(all_deeds, limit=max(2, len(all_deeds)) if list_whole.on() else _JOURNAL_MAX_DEEDS)   # D-1282
            lead = _lv.say("day_lead_kinds", n=n_kinds) if n_kinds > len(deeds) else _lv.say("day_lead")
        else:
            deeds = all_deeds[:12]
            lead = _lv.say("day_lead")
        if not deeds:
            return None                       # nothing done in the window — nothing honest to record
        frontier = _frontier_note(since)      # P1 (D-0308/J-1585): the open shore-combing thread, if any
        extras = (_products_block(since)           # factory flow M17 (C-169): "" unless `own_prior` is on
                  + (_lv.say("day_frontier") + str(frontier)
                     if frontier else "")
                  + _felt_line(state, since, now))   # J-4222 (D-0822): the day's trace, not the instant
        close = _lv.say("day_close")
        user = lead + "\n  - " + "\n  - ".join(d.strip() for d in deeds) + extras + close
        def ask(u):
            return call_node_json(base_urls, JOURNAL_SYS, u, max_tokens=768, temperature=0.6)   # was 320 — his nightly reflection (2026-06-22)
        from core import prompt_split     # J-6430: a day too long for the lane is written in parts, nothing left out
        replies = await prompt_split.day_entries(ask, user, limit=prompt_split.cap_chars(base_urls),
                                                 reserve=len(JOURNAL_SYS) + 3 * 768, lead=lead, deeds=deeds,
                                                 extras=extras, close=close)
        entries = []
        for data in replies:
            e = (data or {}).get("entry", "")
            entries.append((" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip())  # phi3 sometimes returns a list
        _log_entry_deeds(now, last, since, deeds, all_deeds, n_kinds if JOURNAL_SPREAD_ENABLED else None,
                         "\n\n".join(entries))
        if not entries or not all(entries):
            return None
        p = _today_path()
        _keep_entries(p, entries)                      # D-1630: one entry per part of a long day, never merged
        _mark_day_recap(now)                  # stamp the recap's own clock (decoupled from the observations)
        _remember_entries(entries, since)
        _record_day_likes(replies)
        logger.info("[journal] wrote today's entry (%d part(s)): %s", len(entries), "\n\n".join(entries))
        return p
    except Exception as exc:
        logger.debug("[journal] write failed (non-fatal): %s", exc)
        return None


def _log_observation(target, scene, impulse, entry) -> None:
    """J-2987: append {ts, target, scene (full), impulse, entry, impulse_in_prompt} to the observation log.
    Additive instrument: fail-open (a log failure never stops the entry), path read at call time so a test can
    point _OBSERVATION_LOG at a temp dir."""
    try:
        from core import profile as _profile
        from core import shadow_log as _sl
        path = _profile.guard_path(_OBSERVATION_LOG)
        _sl.append(Path(path), {
            "ts": round(time.time(), 1), "target": target or "", "scene": scene or "",
            "impulse": impulse or "", "entry": entry,
            "impulse_in_prompt": bool(OBSERVATION_IMPULSE_IN_PROMPT)})
    except Exception as exc:
        logger.debug("[journal] observation log failed (non-fatal): %s", exc)


async def write_observation(call_node_json, base_urls, target, scene, impulse, state) -> "Path | None":
    """A FIELD-JOURNAL entry written from his WANT (not at sleep): a fresh, precise, PLAIN record of what he is
    seeing right now — his own naturalist's voice, kept and retrievable, ungraded. The counterpart to the daily
    deed-summary (write_entry). Founded 2026-06-30 (Travis: honour what he articulates — he kept saying "I need
    to write down the precise description of the receding tide" and had no hand for it; observing wrote nothing,
    authoring made a treatise). Appends into today's day-book alongside the evening reflection."""
    try:
        from core.text_clip import clip_sentence
        what = (scene or "").strip()
        if len(what) < 20:
            return None
        from core import letter_voice as _lv   # J-6122 (D-1587)
        _tail = (f"{_lv.say('obs_impulse')}{impulse or ''})\n\n"
                 if OBSERVATION_IMPULSE_IN_PROMPT else "")
        _tail = _tail + _earlier_observations_block(target)   # factory flow M17 (C-167): "" unless `own_prior` is on
        data = await call_node_json(
            base_urls, OBSERVATION_SYS,
            f"{_lv.say('obs_front')}{what}\n\n{_tail}{_lv.say('obs_close')}",
            max_tokens=360, temperature=0.55)
        e = (data or {}).get("entry", "")
        entry = (" ".join(str(x) for x in e) if isinstance(e, list) else str(e)).strip()
        if len(entry) < 30:
            return None
        _log_observation(target, what, impulse, entry)
        p = _today_path()
        _ensure_day_header(p)
        with open(p, "a", encoding="utf-8") as f:
            f.write(f"\n*{time.strftime('%H:%M')} — observed{(' the ' + target) if target else ''}*\n\n{entry}\n")
        try:
            from core.memory.store import store_fragment
            from core import mood as _mood
            _fid = store_fragment(content="(my field-journal, what I saw) " + entry, layer="episodic",
                           relevance=0.74, importance=0.72,
                           keywords=["journal", "observation", "what I saw", (target or "the scene")[:30]],
                           origin="journal", emotion_embedding=_mood.current_vec(),
                           valence=_mood.current_valence(), felt=_mood.current_felt())
            from core import source_record as _srec   # the scene has no id; it is named by what was looked at
            _srec.fragment(_fid, [("scene", target)] if target else [], partial=True)
        except Exception:
            pass
        logger.info("[journal] wrote a field OBSERVATION (%s): %s", target or "scene", entry)
        return p
    except Exception as exc:
        logger.debug("[journal] write_observation failed (non-fatal): %s", exc)
        return None


def entry_count() -> int:
    try:
        return len(list(_JOURNAL_DIR.glob("JOURNAL_*.md")))
    except Exception:
        return 0
