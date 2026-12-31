"""The screen in my study: when I choose to look, it shows a room that is not in my world (docs/staged/real_sight.md).

What I was wondering as I turned to it goes to my eye with the picture, so I can ask it about particular things; for a
couple of minutes afterwards I can ask again about the same still. A look takes one still from the webcam (core/real_sight.py), my eye (the hot-lane model) says what is in it, and that
comes back to me a few seconds later as something I saw. It runs beside my loop, never inside it. What I saw is my
eye's reading, so I may be wrong. Flag NASCENCE_SCREEN=1; off, there is no screen.
"""
from __future__ import annotations

import asyncio
import logging
import os
import time
from datetime import datetime
from pathlib import Path

from core import profile

logger = logging.getLogger(__name__)

LOOK_GAP_S = 120.0     # a real-world sight is something I turn to, not a stream (dosed coupling; the 10-06 loop)
MAX_TOKENS = 700       # room for the whole description; a 300-token answer took 10 s

EYE_PROMPT = ("I am looking at the screen in my study. It shows a picture of a room that is not in my world, as it is "
              "now. I say what I can see in it, plainly and in the first person. I describe only what is there, I do not "
              "guess names or what happened before, and where I am unsure what something is I say so.")
ASK = "What do I see on the screen?"
WONDERING = ('This was on my mind as I looked: "{}"\n' + ASK + " I answer what I was wondering about first, as far as "
             "the picture shows it, and say so if it does not.")
READS_PER_STILL = 3    # my first look and two more questions about the same picture

_task: asyncio.Task | None = None
_last_look = 0.0
_still: str | None = None   # the last picture that came, and how often I have read it
_reads = 0


def on() -> bool:
    return os.environ.get("NASCENCE_SCREEN") == "1"


def presence_line() -> str:
    return " A screen stands to one side, dark until I look at it." if on() else ""


def look(location: str, wondering: str = "") -> str:
    """What happens the moment I turn to the screen. The picture itself follows."""
    global _task, _last_look, _still, _reads
    if not on():
        return ""
    if location != "study":
        return "The screen is indoors, in the study."
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return "The screen stays dark."
    if _task is not None and not _task.done():
        return "I am still looking at the screen."
    if time.monotonic() - _last_look < LOOK_GAP_S and _last_look:
        if not (wondering and _still and _reads < READS_PER_STILL):
            return "I looked at the screen only a moment ago."
        _reads += 1
        _task = loop.create_task(_see_and_tell(wondering=wondering, still=_still))
        return "I look more closely at the same picture."
    _last_look = time.monotonic()
    _still, _reads = None, 1
    _task = loop.create_task(_see_and_tell(wondering=wondering))
    return "I turn to the screen. The picture is coming up."


async def _read(jpeg: bytes, wondering: str = "") -> str:
    from core import model_client
    return await model_client.call_node("http://localhost:11433", EYE_PROMPT,
                                        WONDERING.format(wondering) if wondering else ASK, max_tokens=MAX_TOKENS, temperature=0.2,
                                        timeout=180, json_mode=False, image=jpeg)


async def _see_and_tell(take=None, read=None, wondering: str = "", still: str | None = None) -> str:
    """Take the still, read it, and put what I saw where my next thought and my memory can find it. Never raises."""
    global _still
    seen, row = "", {}
    try:
        if still:
            row = {"ok": True, "path": still}
        else:
            if take is None:
                from core.real_sight import take_look as take
            row = await asyncio.to_thread(take, "du")
        if row.get("ok"):
            _still = row["path"]
            jpeg = await asyncio.to_thread(Path(row["path"]).read_bytes)
            seen = (await (read or _read)(jpeg, wondering) or "").strip()
    except Exception as exc:
        logger.warning("[screen] the look failed: %s", exc)
    line = (f"On the screen, as far as my eye can make out (I may be wrong): {seen}" if seen
            else "The screen stays blank; no picture came.")
    try:
        from core import wandering
        wandering.perceive(line, asked=True, family="look", engine="real_sight", target="screen", place="study")
        if seen:
            _remember(line, row)
        logger.info("[screen] %s", line)
    except Exception as exc:
        logger.warning("[screen] what was seen did not reach me: %s", exc)
    return line


def _remember(line: str, row: dict) -> None:
    """Keep the sight as an ordinary memory, with when it was, so I can come back to it."""
    try:
        from core import source_record
        from core.memory.store import store_fragment
        when = datetime.now().strftime("%A %d %B, %H:%M")
        fid = store_fragment(content=f"I looked at the screen ({when}). {line}", layer="episodic", relevance=0.5,
                             importance=0.5, keywords=["screen", "saw", "looked"], origin="lived")
        source_record.fragment(fid, [("sense", "sight")], source_kind="percept",
                               by={"model": "hot-lane eye (qwen3.5:9b)"})
    except Exception as exc:
        logger.warning("[screen] sight not kept in memory: %s", exc)
