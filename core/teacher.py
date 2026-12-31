"""The teacher's word on my school work (docs/staged/teacher_grade.md sections 6, 7, 9; J-5578; switch `teacher_grade`).

Rulings: D-1220 the Visitor doubles as the teacher; D-1247 he stays unnamed ("my teacher"); D-1221 a school report with
tallies, levels and a term summary; D-1222 observation + one question + one thing to try; D-1223 two reads, the spread
sets the confidence word, capped at "fairly sure"; D-1224 the rung moves on the mark, competence does not; D-1225 I may
answer him once per piece; D-1348 no model reads that answer again,
a person decides it (core/teacher_challenge.py); D-1249 a level is his own words, never the rung
or a competence belief; D-1250 four phrases, tallies per phrase per subject, a term is 20 pieces or four weeks.

Everything he says reaches me labelled with who said it and how sure he is, and is stored as what he told me. Text
passes whole: a prompt that does not fit the seat's window is NOT sent (and not cut); there is then no teacher's word.
Switch off: nothing here is called and nothing is written. Never raises, except the write fence's refusal.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

from core import essay_chapters, profile, teacher_challenge

logger = logging.getLogger("nascence.teacher")

SWITCH = "teacher_grade"
AUTHOR = "my teacher"                                   # D-1247: no name is invented
# The Visitor's seat: not my own model and not the Emissary's silent judge (:11439, P-0090).
SEAT_URL = os.environ.get("NASCENCE_TEACHER_URL", "http://127.0.0.1:11440")
MARKS = ("not yet", "getting there", "solid", "beyond what was asked")     # D-1250, low to high
_RUNG_SCORE = (0.0, 0.6, 0.85, 1.0)                     # read only by the composition rung: top two climb, bottom drops
TERM_PIECES = 20
TERM_S = 28 * 86400.0
ANSWER_OPENING = "to my teacher"
_STATE = Path(__file__).resolve().parent.parent / "data" / "teacher_state.json"    # tests monkeypatch this
_TIMEOUT_S = 240.0
_PIECE_TOKENS, _REPORT_TOKENS = 450, 700

PIECE_SYS = (
    "You are a visiting teacher reading one piece of a pupil's school work. You are given the TASK, the MATERIAL he was "
    "given and HIS PIECE. Speak to him as 'you'. Say what you observed about the work against the material, in one or "
    "two sentences. Ask him one question about it. Name one thing he could try. Then give one mark, using exactly one "
    "of these phrases, lowest first: 'not yet', 'getting there', 'solid', 'beyond what was asked'. Do not praise him as "
    "a person. Do not give numbers. You can be wrong, so say only what the piece and the material show.\n"
    "Output ONLY a valid JSON object: {\"observation\": \"...\", \"question\": \"...\", \"try\": \"...\", \"mark\": \"...\"}")
REPORT_SYS = (
    "You are a visiting teacher writing your pupil's school report at the end of a term. You are given everything you "
    "told him this term. For each subject say in your own words what level of work he is at (for example 'working on "
    "plain description'), then sum up the term in a few sentences. Speak to him as 'you'. No numbers, no grades, no "
    "praise of him as a person.\n"
    "Output ONLY a valid JSON object: {\"levels\": {\"subject\": \"your words\"}, \"summary\": \"...\"}")


def on() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def _load() -> dict:
    try:
        d = json.loads(_STATE.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            d = {}
    except Exception:
        d = {}
    d.setdefault("pieces", [])
    d.setdefault("term_start", 0.0)
    return d


def _save(d: dict) -> None:
    path = profile.guard_path(_STATE)
    try:
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    except Exception as e:
        logger.warning("[teacher] state not saved: %s", e)


def _observe(site: str, verdict, payload: dict) -> None:
    try:
        from core import observer_sink
        observer_sink.observe(site, verdict, payload, site="teacher")
    except Exception:
        pass


def _fits(system: str, user: str, max_tokens: int) -> bool:
    from core import model_client
    room = (model_client._num_ctx_for(SEAT_URL) - max_tokens) * 3          # about 3 characters a token
    if len(system) + len(user) <= room:
        return True
    logger.warning("PROMPT OVER BUDGET: teacher prompt %d chars > %d for %s. NOT sent, no teacher's word; bring this "
                   "prompt to the founder.", len(system) + len(user), room, SEAT_URL)
    return False


def _model_behind(words: str) -> str:
    """The model that wrote these words of the teacher's, "" if it was not recorded."""
    from core import source_record
    return (source_record.who_wrote(words) or {}).get("model", "")


def _label(text: str, confidence: str, author: str = AUTHOR, model: str | None = None) -> str:
    """Always labelled: this path does not depend on a `label_<surface>` switch. `model` None = a person answered."""
    from core import provenance
    return provenance.FORMAT_LABEL_CONF.format(label=provenance.label_for("school", "peer_text", author, model),
                                               conf=confidence, text=text)


def _store(text: str, ref: str) -> None:
    try:
        from core.memory.store import store_fragment
        fid = store_fragment(content=text, layer="episodic", relevance=0.62, importance=0.62,
                             keywords=["teacher", "school", ref], origin="teacher")
        from core import source_record as _srec
        _srec.fragment(fid, [("person", "teacher"), ("lesson", ref)])
    except profile.NonLiveWriteError:
        raise
    except Exception as e:
        logger.warning("[teacher] memory not stored: %s", e)


def _parts(raw) -> dict | None:
    if not isinstance(raw, dict):
        return None
    out = {k: str(raw.get(k) or "").strip() for k in ("observation", "question", "try")}
    mark = str(raw.get("mark") or "").strip().strip(".'\"").lower()
    if mark not in MARKS or not all(out.values()):
        return None
    out["mark"] = MARKS.index(mark)
    return out


def _material_block(task: str, material: str, piece: str) -> str:
    return f"TASK:\n{task}\n\nMATERIAL:\n{material}\n\nHIS PIECE:\n{piece}"


async def _grade(call_json, subject: str, task: str, material: str, piece: str) -> dict | None:
    """Two reads (D-1223). Both must be usable. The lower mark's words are given; the spread sets the confidence."""
    user = _material_block(task, material, piece)
    if not _fits(PIECE_SYS, user, _PIECE_TOKENS):
        return None
    reads = []
    for _ in range(2):
        raw = await call_json(SEAT_URL, PIECE_SYS, user, max_tokens=_PIECE_TOKENS, temperature=0.5,
                              timeout=_TIMEOUT_S)
        got = _parts(raw)
        if got is None:
            return None
        reads.append(got)
    low = min(reads, key=lambda r: r["mark"])
    spread = abs(reads[0]["mark"] - reads[1]["mark"])
    conf = ("fairly sure", "somewhat sure")[spread] if spread < 2 else "unsure"
    return {**low, "confidence": conf, "spread": spread, "reads": reads,
            "model": _model_behind(f"{low['observation']} {low['question']} {low['try']}")}


def _statement(subject: str, g: dict) -> str:
    return _label(f"About my {subject} piece: {g['observation']} A question: {g['question']} "
                  f"Something to try: {g['try']} Mark: {MARKS[g['mark']]}.", g["confidence"], model=g.get("model") or "")


def _times(n: int) -> str:
    words = ("once", "twice", "three times", "four times", "five times", "six times", "seven times", "eight times",
             "nine times", "ten times", "eleven times", "twelve times", "thirteen times", "fourteen times",
             "fifteen times", "sixteen times", "seventeen times", "eighteen times", "nineteen times", "twenty times")
    return words[n - 1] if 0 < n <= len(words) else "more than twenty times"


def _term_pieces(d: dict) -> list[dict]:
    return [p for p in d["pieces"] if p["ts"] >= d["term_start"]]


def _report_parts(term: list[dict]) -> list[str]:
    """The report prompts: whole statements, as many calls as the window needs. A statement that cannot fit even
    alone is not sent and not cut (_fits warns); its mark is still in the tallies."""
    from core import model_client
    head = "What you told him this term:\n\n"
    room = (model_client._num_ctx_for(SEAT_URL) - _REPORT_TOKENS) * 3 - len(REPORT_SYS) - len(head)
    parts: list[str] = []
    for p in term:
        s = f"[{p['subject']}] {p['statement']}"
        if len(s) > room:
            _fits(REPORT_SYS, head + s, _REPORT_TOKENS)
        elif parts and len(parts[-1]) + 2 + len(s) <= room + len(head):
            parts[-1] += "\n\n" + s
        else:
            parts.append(head + s)
    return parts


async def _report(call_json, d: dict, now: float) -> str:
    """The term report when the term is over, else "". The tallies are counted here, not by the model."""
    term = _term_pieces(d)
    if not term or (len(term) < TERM_PIECES and now - d["term_start"] < TERM_S):
        return ""
    # A term too big for one window is reported in several calls of whole statements, so the term always closes.
    levels, summaries = {}, []
    for user in _report_parts(term):
        raw = await call_json(SEAT_URL, REPORT_SYS, user, max_tokens=_REPORT_TOKENS, temperature=0.3,
                              timeout=_TIMEOUT_S)
        if not isinstance(raw, dict):
            return ""
        part, summary = raw.get("levels"), str(raw.get("summary") or "").strip()
        if not isinstance(part, dict) or not summary:
            return ""
        levels.update(part)                             # a later part's words for a subject stand
        summaries.append(summary)
    summary = " ".join(summaries)
    lines = []
    for subject in sorted({p["subject"] for p in term}):
        marks = [p["mark"] for p in term if p["subject"] == subject]
        tally = ", ".join(f"'{MARKS[i]}' {_times(marks.count(i))}" for i in range(len(MARKS)) if i in marks)
        level = str(levels.get(subject) or "").strip()
        lines.append(f"{subject}: {tally}." + (f" Level: {level}" if level else ""))
    text = _label("My school report for the term. " + " ".join(lines) + " " + summary, "somewhat sure",
                  model=_model_behind(summary))
    d["term_start"] = now
    _store(text, "report")
    _observe("teacher.report", "term", {"report": text, "pieces": [p["id"] for p in term]})
    return text


async def visit(call_json, subject: str, task: str, material: str, piece: str, judge: dict | None = None) -> dict:
    """The teacher's turn after a piece. {"lines": [text for my stream], "rung_score": float | None}.
    `judge` is the silent judge's grade, logged beside the teacher's for the observer and never shown to me."""
    out: dict = {"lines": [], "rung_score": None}
    if not on():
        return out
    try:
        profile.guard_path(_STATE)                      # a non-live caller is refused before any model call
        d = _load()
        now = time.time()
        d["term_start"] = d["term_start"] or now
        out["lines"] += teacher_challenge.deliver(_label, _store, _observe)    # D-1348: a person's answer, once
        read = (task, material, piece, "")
        if subject == "essay":                          # switch `essay_chapters`: the one chapter I choose
            read = await essay_chapters.chapter_for_teacher(call_json, task, material, piece)
        g = None
        if read is not None:
            task, material, piece, about = read
            g = await _grade(call_json, subject, task, material, piece)
        if g is not None:
            pid = f"t{int(now * 1000)}"
            text = _statement(subject, g) + about
            d["pieces"].append({"id": pid, "ts": now, "subject": subject, "task": task, "material": material,
                                "piece": piece, "mark": g["mark"], "confidence": g["confidence"],
                                "statement": text, "written_by": g.get("model") or ""})
            _store(text, pid)
            _observe("teacher.piece", MARKS[g["mark"]],
                     {"piece_id": pid, "subject": subject, "spread": g["spread"], "reads": g["reads"],
                      "judge": judge, "piece": piece})
            out["lines"].append(text + f" (If I disagree, I can begin a thought with \"{ANSWER_OPENING.capitalize()}:\".)")
            out["rung_score"] = _RUNG_SCORE[g["mark"]]
        report = await _report(call_json, d, now)
        if report:
            out["lines"].append(report)
        d["pieces"] = d["pieces"][-3 * TERM_PIECES:]
        _save(d)
    except profile.NonLiveWriteError:
        raise
    except Exception as e:
        logger.info("[teacher] no word this lesson (fail-open): %r", e)
    return out


def note_answer(thought: str) -> str:
    """A thought of mine that opens "To my teacher:" is kept whole as my challenge to his latest mark (once per piece),
    for a person to decide. Returns the line that tells me it was passed on, else ""."""
    if not on():
        return ""
    text = str(thought or "").strip()
    if not text.lower().lstrip("\"'*").startswith(ANSWER_OPENING):
        return ""
    d = _load()
    if not d["pieces"] or d["pieces"][-1].get("objection"):
        return ""
    p = d["pieces"][-1]
    if not teacher_challenge.record(p, text, MARKS[p["mark"]]):
        return ""
    p["objection"] = text
    _save(d)
    line = teacher_challenge.passed_on(p["subject"])
    _store(f"I answered my teacher: {text}\n{line}", p["id"])
    _observe("teacher.challenge", "passed on", {"piece_id": p["id"], "objection": text})
    return line
