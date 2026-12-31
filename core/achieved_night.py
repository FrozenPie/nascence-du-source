"""D-1464 (travis 2026-12-11, J-5941): the commitment 'achieved' judge (P-0125) runs in sleep.

By day the gate only writes the stand+deed, whole, to data/commitment_night/ (core/night_queue.py format, no expiry) and
holds the stand. Asleep, items are judged one at a time, oldest first. Stages:
  <ms>_<key>.wait.json   not judged: the stand is held, the same stand+deed is not queued again, and it is not a 'no'
  <ms>_<key>.ready.json  judged 'fulfilled', stand not yet retired (applied by the next commitment scan, even when the
                         deed has since left the recent-deeds window)
  done/<key>.json        settled (not_fulfilled / unclear / applied): never asked again, across restarts
  <ms>_<key>.gone.json   set aside: its stand was no longer held when its turn came (D-1726), or it offers composed text
                         to a stand that does not name the writing (J-6802, may have been judged already). Kept on disk;
                         known() does not read it, so the same stand+deed is queued again if that stand id returns
A judge failure is not a verdict: the item stays queued; after NIGHT_MAX_TRIES it goes to the back of the queue."""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import time
from pathlib import Path

from core import night_queue, profile

logger = logging.getLogger("nascence.achieved_night")

JUDGE_AT_NIGHT = True       # False = judged at once, as before (anything already queued is then drained awake)
NIGHT_RETRY_S = 300.0       # judge down at night: wait this long before the next attempt
NIGHT_MAX_TRIES = 6         # then the item moves behind the others, still pending
NIGHT_DIR = None            # None = <commitment ledger data dir>/commitment_night; a test may set a temp path
_WHO = "achieved_night"
_asleep_for_judging = night_queue.asleep_for_judging
_task = None
_retry_after = 0.0


def folder() -> Path:
    if NIGHT_DIR is not None:
        return Path(NIGHT_DIR)
    from core import commitment_ledger as cl
    return Path(cl._DIR) / "commitment_night"


def _key(stand_id: str, deed_key: str) -> str:
    return hashlib.sha1(f"{stand_id}\x00{deed_key}".encode("utf-8")).hexdigest()[:16]


def _read(path: Path) -> dict | None:
    return night_queue.read(path, _WHO, lambda r: isinstance(r["row"], dict) and isinstance(r["full"], dict))


def _name(key: str, stage: str) -> str:
    return f"{int(time.time() * 1000):015d}_{key}.{stage}.json"


def known(stand_id: str, deed_key: str) -> str | None:
    """None = never queued. 'pending' = waiting for a night. Otherwise the stored verdict. Never raises."""
    try:
        key, root = _key(stand_id, deed_key), folder()
        if any(root.glob(f"*_{key}.wait.json")):
            return "pending"
        if any(root.glob(f"*_{key}.ready.json")):
            return "fulfilled"
        done = root / "done" / f"{key}.json"
        if done.exists():
            return json.loads(done.read_text(encoding="utf-8")).get("verdict")
    except Exception as exc:
        logger.warning("[%s] queue unreadable (%s: %s)", _WHO, type(exc).__name__, exc)
    return None


def queue(row: dict, full: dict) -> bool:
    """Write one unjudged item. False = it could not be written: the caller judges it now."""
    try:
        key = _key(row["stand_id"], row.get("deed_key") or str(full.get("deed", ""))[:160])
        root = Path(profile.guard_path(folder()))
        night_queue.write(root / _name(key, "wait"),
                          {"key": key, "queued": time.time(), "tries": 0, "row": row, "full": full})
        return True
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[%s] not queued for the night, judging now (%s: %s)", _WHO, type(exc).__name__, exc)
        return False


def _settle(path: Path, rec: dict, verdict: str | None) -> None:
    night_queue.write(path.parent / "done" / f"{rec['key']}.json", {**rec, "verdict": verdict})
    path.unlink()


def _offered(rec: dict) -> bool:
    """J-6802: an item already queued on composed text for a stand that does not name the writing is not judged or applied."""
    from core import achieved_composed
    return achieved_composed.offered(str(rec["full"].get("statement", "")), rec["row"].get("deed_origin"))


def _set_aside(path: Path, rec: dict) -> None:
    """Keep an unjudged item as .gone.json and give its ask back to the per-stand cap, so a returning stand is not held
    back for a question the judge never saw."""
    os.replace(path, path.with_name(path.name.replace(".wait.json", ".gone.json").replace(".ready.json", ".gone.json")))
    from core import achieved_ask_cap
    achieved_ask_cap.release(rec["row"].get("stand_id"), rec["row"].get("deed_key"))


def fulfilled(active_ids: set) -> dict:
    """{stand_id: record} for 'fulfilled' verdicts whose stand is still held (oldest first). A record whose stand is gone
    (retired or dissolved, as saved on disk) is moved to done/. A file stays ready until then, so a scan that dies before
    saving the active set applies it again. Never raises."""
    out: dict = {}
    try:
        for path in night_queue.files(folder(), "ready"):
            rec = _read(path)
            if rec is None:
                continue
            sid = rec["row"].get("stand_id")
            if not _offered(rec):
                profile.guard_path(folder())
                _set_aside(path, rec)
            elif sid in active_ids:
                out.setdefault(sid, rec)
            else:
                profile.guard_path(folder())
                _settle(path, rec, "fulfilled")
    except Exception as exc:
        logger.warning("[%s] fulfilled verdicts unreadable (%s: %s)", _WHO, type(exc).__name__, exc)
    return out


async def drain() -> int:
    """Judge queued items one at a time, oldest first, while the sleep lasts. A wake stops the next one from starting.
    Returns how many got a verdict."""
    global _retry_after
    from core import commitment_ledger as cl
    n = gone = unnamed = 0
    while not JUDGE_AT_NIGHT or _asleep_for_judging():
        files = night_queue.files(folder(), "wait")
        if not files:
            break
        profile.guard_path(folder())
        path = files[0]
        rec = _read(path)
        if rec is None:
            continue
        held = {c.get("id") for c in cl._load_active()}   # D-1726: empty = unreadable or nothing held: skip nothing
        if held and rec["row"].get("stand_id") not in held:
            _set_aside(path, rec)
            gone += 1
            await asyncio.sleep(0)
            continue
        if not _offered(rec):                                    # J-6802
            _set_aside(path, rec)
            unnamed += 1
            await asyncio.sleep(0)
            continue
        row = {**rec["row"], "night_wait_s": round(time.time() - float(rec.get("queued") or time.time()))}
        if cl._flow_on("whole_text"):
            row["_full"] = {"statement": rec["full"].get("statement", ""), "deed": rec["full"].get("deed", "")}
        await cl._achieved_shadow(row)       # asks the judge and appends the log row
        verdict = row.get("judge_verdict")
        if verdict is None:
            rec["tries"] = int(rec.get("tries") or 0) + 1
            if rec["tries"] < NIGHT_MAX_TRIES:
                night_queue.write(path, rec)
            else:
                rec["tries"] = 0
                night_queue.write(path.parent / _name(rec["key"], "wait"), rec)
                path.unlink()
            _retry_after = time.time() + NIGHT_RETRY_S
            break
        if verdict == "fulfilled" and rec["row"].get("gated"):
            os.replace(path, path.with_name(path.name.replace(".wait.json", ".ready.json")))
        else:
            _settle(path, rec, verdict)
        n += 1
        from core import curiosity_prefire; await curiosity_prefire.turn()   # J-6535, off by default
        await asyncio.sleep(0)
    if n or gone or unnamed:
        logger.info("[%s] night judging: %d judged, %d set aside (stand no longer held), %d set aside (composed text, "
                    "stand does not name the writing), %d still queued",
                    _WHO, n, gone, unnamed, len(night_queue.files(folder(), "wait")))
    return n


def _done(task) -> None:
    if not task.cancelled() and task.exception() is not None:
        logger.warning("[%s] night judging stopped: %s", _WHO, task.exception())


def tick() -> None:
    """From follow_line.drain_tick (~60 s, awake and asleep): asleep, start the drain. Fail-open."""
    global _task
    try:
        if (_task is not None and not _task.done()) or time.time() < _retry_after:
            return
        if (_asleep_for_judging() or not JUDGE_AT_NIGHT) and night_queue.files(folder(), "wait"):
            _task = asyncio.get_running_loop().create_task(drain())
            _task.add_done_callback(_done)
    except Exception as exc:
        logger.warning("[%s] tick failed (%s: %s)", _WHO, type(exc).__name__, exc)
