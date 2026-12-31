"""Correspondent portfolios, step 2 (docs/staged/correspondent_portfolios.md 3, 3b, 3c): my night notes and the open
threads, for Travis only.

While I sleep I read one original at a time, whole (a letter of mine, or one talk: what he said and what I answered),
and write notes on that original only: the points, who made each, why it came up, what is still unanswered, where we
differ, and which still-open matters it settles. A judge other than the writer then checks the notes against the
original. Nothing here reaches a prompt I act from, recall or behaviour: step 3 is not built.

Kept in data/portfolios/travis_notes.json, apart from the contacts file, one row per original, replaced in one move.
  * no row            received, not processed
  * awaiting_check    notes written, not yet judged
  * checked           the judge found them borne out
  * check_failed      the judge did not; the notes are kept and open no thread
  * failed            the notes call failed; tried again on a later night, at most MAX_ATTEMPTS times
Open threads are worked out from the rows every time, never edited: a later original that answers one leaves both
records standing.

Originals older than FIRST_DAYS before the first run are left alone and counted (the whole history is about 1,900
originals). NASCENCE_PORTFOLIO_NOTES_DAYS widens or narrows that; the start is fixed on the first run.

Switch `portfolio_notes` (core/flow_switch.py), default off. Run by core/night_mind.py beside the night thought: one
call at a time, only when the lane is free, stopped when the sleep ends.

    python -m core.portfolio_notes          # counts and open threads; calls no model
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.portfolio_notes")

SWITCH = "portfolio_notes"
_OUT = Path(__file__).resolve().parent.parent / "data" / "portfolios"
NAME = "travis_notes.json"
VERSION = 1
FIRST_DAYS = 30
MAX_ATTEMPTS = 3
MAX_FAILS_IN_ROW = 5          # the lane is down: stop for this sleep
MAX_TOKENS = 1400
TEMPERATURE = 0.2
PAUSE_S = 2.0
_MARGIN_TOKENS = 200
_CHARS_PER_TOKEN = 3          # core.model_client._cap_prompt's estimate
JUDGE_KEY = "sound"

# Every prompt here takes the person's name, so the same words serve anyone I deal with. {name} is filled by
# _named(); the braces of the JSON shape are left alone.
SYSTEM = (
    "I am 渡. At night I keep my own record of what passes between me and {name}. I am reading one original, whole, and "
    "I write notes on this original only. I state only what it says, except under about. "
    "I write in the first person: where the notes mean me they say I, me or my, never a name and never 'the writer'.\n"
    "points: the distinct things said, and by whom, each matter once, in one short sentence in my own words, not the "
    "text copied sentence by sentence. In a letter I wrote, anything about {name} is what I wrote, not something {name} "
    "said.\n"
    "why: why it came up, only if the text shows it; otherwise empty.\n"
    "asked: questions or requests in this text still unanswered at its end, and who asked each.\n"
    "differed: disagreements still standing at its end, and whose position each line states.\n"
    "answers: if a numbered list of still-open matters is given, the numbers this text answers or settles; otherwise "
    "an empty list.\n"
    "about: what this original shows me about who {name} is: what {name} cares about, does, knows, or is like. My "
    "own view, in my own words, each line about {name} and naming {name}, drawn only from what {name} said, never from "
    "what I said, never about me and never a line copied from the text. An empty list when {name} said nothing in it.\n"
    'Each who is "me" or "{name}". These are notes, not a letter. I reply with one JSON object and nothing else:\n'
    '{"points": [{"who": "me|{name}", "text": "..."}], "why": "...", "asked": [{"who": "me|{name}", "text": "..."}], '
    '"differed": [{"who": "me|{name}", "text": "..."}], "answers": [1], "about": ["..."]}'
)

CHECK_SYSTEM = (
    "I am 渡. I am checking notes about me and {name} against the one original they were written from. Each line of "
    "the notes is given to a speaker. I answer true only if every line is borne out by the original and given to the "
    "right speaker. I answer false if any line says something the original does not, or gives words to the wrong "
    "speaker.\n"
    'I reply with one JSON object and nothing else: {"sound": true|false, "why": "<one short clause>"}'
)


def _named(prompt: str, name: str) -> str:
    return prompt.replace("{name}", name)


def views(rows: dict) -> list[dict]:
    """What I have come to think about the person, oldest first. My views, not facts; a later one can differ."""
    # talks only: what I wrote about them in my own letters is my saying, not something they showed me
    ok = [r for k, r in rows.items() if k.startswith("fragment:") and r.get("status") in ("awaiting_check", "checked")]
    return [{"ts": r["original_ts"], "text": v} for r in sorted(ok, key=lambda r: r["original_ts"])
            for v in r["notes"].get("about", [])]


def enabled() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def originals(contacts: list[dict], name: str = "Travis") -> list[dict]:
    """One per letter of mine and one per talk (his words with my answer), oldest first."""
    out, talks = [], {}
    for c in contacts:
        kind, ref = c.get("kind"), c.get("ref") or ["", ""]
        day = time.strftime("%Y-%m-%d %H:%M", time.localtime(c["ts"]))
        if kind == "i_wrote":
            out.append({"key": f"letter:{ref[1]}", "ts": c["ts"], "kind": "letter",
                        "text": f"A letter I wrote to {name} on {day}:\n\n{c['text']}"})
        elif kind == "said_to_me":
            o = {"key": f"fragment:{ref[1]}", "ts": c["ts"], "kind": "talk",
                 "text": f"Talk with {name} on {day}.\n\n{name} said: {c['text']}"}
            talks[ref[1]] = o
            out.append(o)
        elif kind == "i_answered" and c.get("to") in talks:
            talks[c["to"]]["text"] += f"\n\nI answered: {c['text']}"
    return sorted(out, key=lambda o: o["ts"])


def open_threads(rows: dict) -> list[dict]:
    """Every question and disagreement no later original has settled, oldest first."""
    ok = {k: r for k, r in rows.items() if r.get("status") in ("awaiting_check", "checked")}
    closed = {i for r in ok.values() for i in r["notes"].get("answers", [])}
    out = []
    for key, r in sorted(ok.items(), key=lambda kv: kv[1]["original_ts"]):
        for field in ("asked", "differed"):
            for n, item in enumerate(r["notes"].get(field, [])):
                tid = f"{key}#{field}{n}"
                if tid not in closed:
                    out.append({"id": tid, "kind": field, "who": item["who"], "text": item["text"], "ref": key,
                                "ts": r["original_ts"], "checked": r["status"] == "checked"})
    return out


def _clean(reply, shown: list[dict], name: str = "Travis") -> dict:
    """The reply in the stored shape. Raises when it holds no point; an answer number not shown is ignored."""
    def items(field):
        out = []
        for x in (reply.get(field) or []):
            if not isinstance(x, dict):
                raise ValueError(f"{field} item is not an object")
            who = str(x.get("who") or "").strip().lower()
            text = str(x.get("text") or "").strip()
            if who not in ("me", name.lower()) or not text:
                raise ValueError(f"{field} item without a speaker or words")
            out.append({"who": "me" if who == "me" else name, "text": text})
        return out

    if not isinstance(reply, dict):
        raise ValueError("reply is not an object")
    notes = {"points": items("points"), "why": str(reply.get("why") or "").strip(), "asked": items("asked"),
             "differed": items("differed"), "answers": [],
             "about": [str(v).strip() for v in (reply.get("about") or []) if str(v).strip()]}
    if not notes["points"]:
        raise ValueError("no points")
    for n in (reply.get("answers") or []):
        if str(n).isdigit() and 1 <= int(n) <= len(shown):
            notes["answers"].append(shown[int(n) - 1]["id"])
    return notes


def _user_prompt(original: dict, shown: list[dict], name: str = "Travis") -> str:
    out = "THE ORIGINAL:\n\n" + original["text"]
    if shown:
        out += "\n\nSTILL OPEN BEFORE THIS:\n" + "\n".join(
            f"{i}. ({'I' if t['who'] == 'me' else name}, {t['kind']}) {t['text']}" for i, t in enumerate(shown, 1))
    return out


def _check_user(original: str, notes: dict) -> str:
    lines = [f"{field}, {x['who']}: {x['text']}" for field in ("points", "asked", "differed") for x in notes[field]]
    if notes["why"]:
        lines.append("why it came up: " + notes["why"])
    return f"THE ORIGINAL ('I' and 'me' are the writer of these notes):\n\n{original}\n\nTHE NOTES:\n" + "\n".join(lines)


async def _call_hot(system: str, user: str) -> tuple:
    """(reply dict, model name) from the hot lane. A cut or broken reply is a failure, never notes."""
    from core import model_client as mc
    from core.schema import SERVE_CHAINS
    lane = SERVE_CHAINS["hot"]
    url = lane[0] if isinstance(lane, list) else lane
    room = (mc._num_ctx_for(url) - MAX_TOKENS - _MARGIN_TOKENS) * _CHARS_PER_TOKEN
    if len(system) + len(user) > room:
        logger.warning("[portfolio_notes] PROMPT OVER BUDGET: %d chars, room %d; this original is held, nothing cut",
                       len(system) + len(user), room)
        raise ValueError("over the window")
    mc.LAST_JSON_SALVAGED.set(False)
    data = await mc.call_node_json(lane, system, user, max_tokens=MAX_TOKENS, temperature=TEMPERATURE,
                                   timeout=180, retries=1, tier=3)
    if mc.LAST_JSON_SALVAGED.get():
        raise ValueError("reply was cut or broken (salvaged)")
    return data, mc._model_for(url)


async def _judge(system: str, user: str) -> tuple:
    """(True / False / None when no judge answered, judge name)."""
    from core import judge_panel as jp
    verdict = await jp.rule(system, user, JUDGE_KEY, context="portfolio_notes", node="portfolio_notes")
    return verdict, "judge_panel"


def _lane_free() -> bool:
    try:
        from core import lane_scheduler as ls
        st = ls.status()
        return int(st.get("active", 0)) == 0 and int(st.get("waiting", 0)) == 0
    except Exception:
        return True


def load(out_dir: Path = _OUT) -> dict:
    """The notes file, or an empty one. A file that is there and cannot be read raises: it is never written over."""
    path = Path(out_dir) / NAME
    if not path.exists():
        return {"v": VERSION, "entity": "travis", "since": None, "originals": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def _save(book: dict, todo_all: list, out_dir: Path) -> None:
    from core import profile
    rows = book["originals"]
    inside = [o for o in todo_all if o["ts"] >= book["since"]]
    by = {}
    for r in rows.values():
        by[r["status"]] = by.get(r["status"], 0) + 1
    book["counts"] = dict(by, not_processed=sum(o["key"] not in rows for o in inside),
                          before_start=len(todo_all) - len(inside))
    book["open_threads"] = open_threads(rows)
    path = profile.guard_path(Path(out_dir) / NAME)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


async def attempt_portfolio_notes(running, *, contacts: list | None = None, out_dir: Path = _OUT, call=None,
                                  judge=None, lane_free_fn=None, pause: float = PAUSE_S, name: str = "Travis") -> dict:
    """Rebuild the contacts record, then note and check originals while `running()` is true. Never raises (except
    cancellation when the sleep ends; a half-done original then stays as it was)."""
    summ = {"written": 0, "failed": 0, "checked": 0, "check_failed": 0, "stopped": None}
    try:
        call, judge, lane_free_fn = call or _call_hot, judge or _judge, lane_free_fn or _lane_free
        if contacts is None:
            from core import portfolio, profile
            profile.guard_path(portfolio._OUT / "travis.json")
            contacts = (await asyncio.to_thread(portfolio.build))["contacts"]
        everything = originals(contacts, name)
        book = await asyncio.to_thread(load, out_dir)
        rows = book["originals"]
        if not book.get("since"):
            days = float(os.environ.get("NASCENCE_PORTFOLIO_NOTES_DAYS") or FIRST_DAYS)
            book["since"] = time.time() - days * 86400.0

        async def turn() -> bool:
            while running() and not lane_free_fn():      # every other call goes first
                await asyncio.sleep(pause)
            return bool(running())

        in_row = 0
        for o in everything:
            row = rows.get(o["key"])
            if o["ts"] < book["since"] or (row and (row["status"] != "failed" or row["attempts"] >= MAX_ATTEMPTS)):
                continue
            if not await turn():
                break
            # a letter of mine can settle only what he holds open; a talk carries both of us
            shown = [t for t in open_threads(rows) if t["ts"] < o["ts"]
                     and (o["kind"] == "talk" or t["who"] != "me")]
            new = {"original_ts": o["ts"], "ts": time.time(), "attempts": (row or {}).get("attempts", 0) + 1}
            try:
                reply, new["writer"] = await call(_named(SYSTEM, name), _user_prompt(o, shown, name))
                new["notes"], new["status"] = _clean(reply, shown, name), "awaiting_check"
                summ["written"] += 1
                in_row = 0
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                new["status"], new["error"] = "failed", f"{type(exc).__name__}: {exc}"
                summ["failed"] += 1
                in_row += 1
            rows[o["key"]] = new
            await asyncio.to_thread(_save, book, everything, out_dir)
            if in_row >= MAX_FAILS_IN_ROW:
                summ["stopped"] = "errors"
                break
            await asyncio.sleep(pause)

        texts = {o["key"]: o["text"] for o in everything}
        for key, row in list(rows.items()):
            if row["status"] != "awaiting_check" or key not in texts:
                continue
            if not await turn():
                break
            verdict, by = await judge(_named(CHECK_SYSTEM, name), _check_user(texts[key], row["notes"]))
            if verdict is None:
                continue                                 # stays awaiting check
            row["status"] = "checked" if verdict else "check_failed"
            row["checker"], row["verdict"], row["checked_ts"] = by, bool(verdict), time.time()
            summ[row["status"]] += 1
            await asyncio.to_thread(_save, book, everything, out_dir)
            await asyncio.sleep(pause)
        await asyncio.to_thread(_save, book, everything, out_dir)
        summ["stopped"] = summ["stopped"] or ("done" if running() else "sleep over")
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        summ["stopped"] = f"error: {type(exc).__name__}: {exc}"
    logger.info("[portfolio_notes] %s", summ)
    return summ


def main() -> None:
    book = load()
    print("counts:", book.get("counts") or "nothing processed yet")
    for t in open_threads(book["originals"]):
        print(f"- ({t['who']}, {t['kind']}{'' if t['checked'] else ', unchecked'}) {t['text']}  [{t['ref']}]")


if __name__ == "__main__":
    main()
