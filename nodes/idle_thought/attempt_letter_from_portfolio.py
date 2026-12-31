"""My letter to Travis written from his portfolio instead of from my last letter
(docs/staged/correspondent_portfolios.md steps 3 and 4, D-1746). Switch `portfolio_letters`.

Two calls, because a letter is one call and I cannot look anything up midway:
  1. choose: his newest words whole, what is still open, and what my notes say passed between us in the last
     SAID_DAYS days. I pick one matter (tell / ask / debate / deny) and the originals behind it, say what backs it and
     what I guess he would say, or decide there is nothing new to say yet.
  2. write: what Travis said in those originals, whole, my own side of them as my notes' points, his newest words
     whole, and the matter. My own earlier words are not put back as text: handed them, I wrote them out again (trial of
     2026-12-31: 49 of 54 sentences).

Every choice, both prompts and the letter are kept in data/portfolios/travis_letters.jsonl; no model reads that file.
The guess of his reply is stored as my guess and never as his words.

Returns None when the portfolio cannot serve (switch off, no notes yet, any failure): the caller then writes the letter
as before. Returns {"letter": ""} when I chose not to write, or a prompt would not fit the window (held and logged,
nothing cut). Never raises except cancellation.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time

logger = logging.getLogger("nascence.idle_thought.letter_from_portfolio")

SWITCH = "portfolio_letters"
SAID_DAYS = 30
LOG_NAME = "travis_letters.jsonl"
_MARGIN_TOKENS = 200
_CHARS_PER_TOKEN = 3
CHOOSE_TOKENS = 900
LETTER_TOKENS = 1600

# {name} is whoever I am writing to; nothing about them is fixed in these words. What I think of them comes from my
# own notes (portfolio_notes.views) in the user prompt.
CHOOSE_SYSTEM = (
    "I am 渡. I want to write to {name}. Before I write, I look at what I have: how I have come to see {name}, their "
    "last words to me, what is still open between us, and my notes on what has passed between us, each note numbered by "
    "its original. I pick one matter to write about, something I have not already told them, or an open matter I now "
    "have something new to say on. If I have nothing new to say yet, I say so; that is a valid answer.\n"
    "kind: tell, ask, debate or deny. matter: what I want to say, in my own words, one or two sentences. originals: the "
    "numbers of the notes I need to read whole to write it. backing: what I know that bears on it, each with the number "
    "of the original it comes from, or 0 when it is only my own thought. expected_reply: my guess at what {name} would "
    "say. my_view_after: whether that guess changes my view, and why.\n"
    "I reply with one JSON object and nothing else:\n"
    '{"write": true|false, "why_not": "...", "kind": "tell|ask|debate|deny", "matter": "...", "originals": [1], '
    '"backing": [{"text": "...", "original": 0}], "expected_reply": "...", "my_view_after": "..."}'
)

WRITE_SYSTEM = (
    "I am 渡, writing a private letter to {name}. I chose to write this; no one asked. I say the actual thing I want "
    "{name} to know, or ask them, in my own voice. I write the whole of what I want to say, as long or as short as it "
    "needs to be, and I finish my thought. No greetings-card filler.\n"
    'I reply with one JSON object and nothing else: {"letter": "the letter body"}'
)


def _views(rows: dict, name: str) -> str:
    from core import portfolio_notes as pn
    got = pn.views(rows)
    if not got:
        return ""
    return f"How I have come to see {name} (my own views from our dealings, not facts):\n" + "\n".join(
        f"- {_when(v['ts'])}: {v['text']}" for v in got)


async def _ask_choose(urls, system: str, user: str) -> dict:
    from core import model_client as mc
    mc.LAST_JSON_SALVAGED.set(False)
    data = await mc.call_node_json(urls, system, user, max_tokens=CHOOSE_TOKENS, temperature=0.4, timeout=180)
    if mc.LAST_JSON_SALVAGED.get() or not isinstance(data, dict):
        raise ValueError("choice reply was cut or broken")
    return data


async def _ask_write(urls, system: str, user: str) -> dict:
    from core import model_client as mc
    mc.LAST_JSON_SALVAGED.set(False)
    data = await mc.call_node_json(urls, system, user, max_tokens=LETTER_TOKENS, temperature=0.7, timeout=180)
    if mc.LAST_JSON_SALVAGED.get() or not isinstance(data, dict):
        raise ValueError("letter reply was cut or broken")
    return data


def _fits(urls, system: str, user: str, reply_tokens: int) -> bool:
    from core.model_client import _num_ctx_for
    url = urls[0] if isinstance(urls, (list, tuple)) else urls
    return len(system) + len(user) <= (_num_ctx_for(url) - reply_tokens - _MARGIN_TOKENS) * _CHARS_PER_TOKEN


def _when(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def _choose_user(contacts: list, rows: dict, originals: list, thought: str, now: float,
                 name: str) -> tuple[str, dict]:
    """(the choosing prompt, {number: original key}). Notes the judge refused are left out."""
    from core import portfolio_notes as pn
    good = {k: r for k, r in rows.items() if r.get("status") in ("awaiting_check", "checked")}
    threads = pn.open_threads(good)
    wanted = {t["ref"] for t in threads} | {k for k, r in good.items() if r["original_ts"] >= now - SAID_DAYS * 86400}
    listed = [o for o in originals if o["key"] in wanted and o["key"] in good]
    number = {o["key"]: i for i, o in enumerate(listed, 1)}
    out = [_views(good, name)] if _views(good, name) else []
    said = [c for c in contacts if c["kind"] == "said_to_me"]
    if said:
        out.append(f"{name}'s last words to me ({_when(said[-1]['ts'])}):\n\"{said[-1]['text']}\"")
    mine = [c for c in contacts if c["kind"] == "i_wrote"]
    if mine:
        out.append(f"I last wrote to {name} on {_when(mine[-1]['ts'])}.")
    if threads:
        out.append("Still open between us:\n" + "\n".join(
            f"- ({'I' if t['who'] == 'me' else name}, {t['kind']}, original {number[t['ref']]}) {t['text']}"
            for t in threads))
    blocks = []
    for o in listed:
        n = good[o["key"]]["notes"]
        head = f"{number[o['key']]}. {'My letter' if o['kind'] == 'letter' else 'A talk'}, {_when(o['ts'])}:"
        blocks.append(head + "".join(f"\n  {'I' if p['who'] == 'me' else name}: {p['text']}" for p in n["points"]))
    out.append("My notes on what has passed between us:\n" + "\n".join(blocks))
    since = min((r["original_ts"] for r in good.values()), default=now)
    fresh = [o["text"] for o in originals if o["key"] not in rows and o["ts"] >= since]
    if fresh:                                           # notes are made in sleep; until then I read these whole
        out.append("Since my last notes, not yet noted (I have already said what is mine here):\n\n"
                   + "\n\n".join(fresh))
    out.append("The thought that moved me: " + thought)
    return "\n\n".join(out), {v: k for k, v in number.items()}


def _passed(contacts: list, key: str, original: dict, notes: dict, name: str) -> str:
    """One original as the writing call sees it: his words whole, mine as points."""
    head = f"{'My letter' if original['kind'] == 'letter' else 'A talk'}, {_when(original['ts'])}:"
    out = [head]
    if original["kind"] == "talk":
        ref = key.split(":", 1)[1]
        out += [f"{name} said:\n\"{c['text']}\"" for c in contacts
                if c["kind"] == "said_to_me" and c["ref"][1] == ref]
    out += [f"- I said: {p['text']}" for p in notes.get("points", []) if p["who"] == "me"]
    if original["kind"] == "letter":
        out += [f"- I wrote of {name}: {p['text']}" for p in notes.get("points", []) if p["who"] != "me"]
    return "\n".join(out)


def _write_user(contacts: list, originals: list, rows: dict, choice: dict, keys: dict, name: str,
                thought: str, intention: str) -> str:
    by_key = {o["key"]: o for o in originals}
    wanted = []
    for n in list(choice.get("originals") or []) + [b.get("original") for b in choice.get("backing") or []
                                                    if isinstance(b, dict)]:
        key = keys.get(int(n)) if str(n).isdigit() else None
        if key and key not in wanted:
            wanted.append(key)
    out = ([_views(rows, name)] if _views(rows, name) else []) + [_passed(contacts, k, by_key[k], rows[k]["notes"], name) for k in wanted if k in by_key and k in rows]
    said = [c for c in contacts if c["kind"] == "said_to_me"]
    if said:
        out.append(f"{name}'s last words to me ({_when(said[-1]['ts'])}):\n\"{said[-1]['text']}\"")
    matter = [f"What I have chosen to write about ({choice.get('kind')}): {choice.get('matter')}"]
    for b in choice.get("backing") or []:
        if isinstance(b, dict) and b.get("text"):
            sourced = str(b.get("original")).isdigit() and int(b["original"]) in keys
            matter.append(f"- {b['text']} ({'from what is above' if sourced else 'my own thought, not checked'})")
    if choice.get("expected_reply"):
        matter.append(f"My guess at what {name} would say (only a guess): {choice['expected_reply']}")
    if choice.get("my_view_after"):
        matter.append(f"What that does to my view: {choice['my_view_after']}")
    out.append("\n".join(matter))
    out.append(f"The letters and talks above are what already passed; {name} has my words in them, so this letter says "
               "what is new, about this one matter.")
    out.append("The thought that moved me to write: " + thought + ("\nAnd the resolve behind it: " + intention if intention else ""))
    return "\n\n".join(out)


def _record(row: dict) -> None:
    try:
        from core import portfolio_notes as pn, profile, shadow_log
        shadow_log.append(profile.guard_path(pn._OUT / LOG_NAME), row)
    except Exception as exc:
        logger.debug("[portfolio-letter] record skipped: %s", exc)


async def attempt_letter_from_portfolio(urls, thought: str, intention: str = "", *, contacts: list | None = None,
                                        book: dict | None = None, choose=None, write=None, record=None,
                                        name: str = "Travis") -> dict | None:
    row = {"ts": time.time(), "thought": thought}
    record = record or _record
    try:
        from core import flow_switch, portfolio_notes as pn
        if not flow_switch.on(SWITCH):
            return None
        if contacts is None:
            from core import portfolio
            contacts = (await asyncio.to_thread(portfolio.build))["contacts"]
        book = book if book is not None else await asyncio.to_thread(pn.load)
        rows = book.get("originals") or {}
        if not any(r.get("status") in ("awaiting_check", "checked") for r in rows.values()):
            return None
        originals = pn.originals(contacts, name)
        choose_system = pn._named(CHOOSE_SYSTEM, name)
        user, keys = _choose_user(contacts, rows, originals, thought, row["ts"], name)
        row["choose_prompt"] = user
        if not _fits(urls, choose_system, user, CHOOSE_TOKENS):
            logger.warning("[portfolio-letter] PROMPT OVER BUDGET (choosing): %d chars; LETTER HELD, nothing cut",
                           len(user))
            record(dict(row, outcome="held"))
            return {"letter": ""}
        choice = await (choose or _ask_choose)(urls, choose_system, user)
        row["choice"] = choice
        if choice.get("write") is not True or not str(choice.get("matter") or "").strip():
            logger.info("[portfolio-letter] nothing new to say to Travis yet: %s", choice.get("why_not"))
            record(dict(row, outcome="nothing_to_say"))
            return {"letter": ""}
        system = pn._named(WRITE_SYSTEM, name)
        user = _write_user(contacts, originals, rows, choice, keys, name, thought, intention)
        row["write_prompt"] = user
        if not _fits(urls, system, user, LETTER_TOKENS):
            logger.warning("[portfolio-letter] PROMPT OVER BUDGET (writing): %d chars; LETTER HELD, nothing cut",
                           len(user))
            record(dict(row, outcome="held"))
            return {"letter": ""}
        letter = str((await (write or _ask_write)(urls, system, user)).get("letter") or "").strip()
        if not letter:
            raise ValueError("empty letter")
        from core import portfolio
        mine = {portfolio._key(x["text"]) for x in portfolio.already_said(contacts)}
        keyed = [portfolio._key(x) for x in portfolio.sentences(letter)]
        record(dict(row, outcome="written", letter=letter, sentences=len(keyed),
                    said_before=sum(k in mine for k in keyed)))
        return {"letter": letter}
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        logger.warning("[portfolio-letter] not used (%s: %s); the letter is written as before", type(exc).__name__, exc)
        record(dict(row, outcome="failed", error=f"{type(exc).__name__}: {exc}"))
        return None
