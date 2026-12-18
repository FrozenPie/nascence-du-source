"""A refinery cluster too big for one call, read in several calls of whole members (switch `refinery_batches`).

Design: docs/reviews/refinery_big_clusters_2026-12-09.md. Members are packed whole, oldest to newest, into batches that
fit both the writer's and the judge's window; one partial insight is written per batch; one combining call joins the
partials (in groups first, again and again, when the partials themselves do not fit). Nothing is cut or selected. Any
failed or empty call, or a member too big for a batch, returns None: no insight this run, nothing linked or cooled.

Judge: every writing call is graded against exactly what that call read (a batch against its members, a combining call
against its partial readings and the earlier insight). No judge call ever holds the whole cluster.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.refinery")

_COMBINE_SYSTEM = (
    "This is my own consolidating memory. Below are my partial readings of one theme, oldest first, each made from a "
    "different stretch of my own recurring self-observations, and possibly the standing insight I already hold there. "
    "They are my readings, not established facts. Join them into ONE first-person standing insight (40-90 words): what "
    "I keep discovering about myself here, the durable shape, not a list. Preserve what is genuinely IN the readings; "
    "invent nothing; if they disagree or change over time, that IS the insight. "
    "Output ONLY JSON: {\"insight\": \"...\"}"
)


def _room(base_urls, system: str) -> int:
    """Characters of notes one call may carry: the writer's window, never more than the 8192-token judge's."""
    from core.model_client import _num_ctx_for
    from core import refinery as rf
    url = base_urls if isinstance(base_urls, str) else list(base_urls)[0]
    ctx = min(_num_ctx_for(url), 8192)
    longest = max(len(system), len(_COMBINE_SYSTEM), len(rf._FAITH_SYSTEM))
    return (ctx - 300) * 3 - longest - 1200      # 1200: headers and the text the judge is given to check


async def _write(call_json, base_urls, system: str, user: str) -> str:
    data = await call_json(base_urls, system, user, max_tokens=220, temperature=0.4)
    text = str(data.get("insight", "")).strip()
    if not text:
        raise ValueError("empty insight")
    return text


async def distil(call_json, base_urls, rows: list, system: str, prior_text: str, first_person: bool):
    """{"insight", "steps", "batches"} or None. `steps` lists each writing call as (written, notes, prior, members)."""
    try:
        from core.essay_grade_groups import pack
        from core import refinery as rf
        ordered = sorted(rows, key=lambda r: r["timestamp"] or 0)
        texts = [rf._shown_line(r["content"]) for r in ordered]
        room = _room(base_urls, system)
        groups = pack([f"  - {t}" for t in texts], room)
        if not groups:
            logger.warning("[refinery] cluster of %d members: one member is too big for a batch; no insight this run",
                           len(rows))
            return None
        head = "MY" if first_person else "HIS"
        steps, level = [], []
        for n, group in enumerate(groups, 1):
            notes = [texts[i] for i in group]
            user = (f"{head} RECURRING SELF-OBSERVATIONS ON THIS THEME ({len(texts)} total; part {n} of {len(groups)}, "
                    "oldest first):\n" + "\n".join(f"  - {t}" for t in notes)
                    + "\n\nDistil the standing insight now.")
            partial = await _write(call_json, base_urls, system, user)
            level.append(partial)
            steps.append((partial, notes, None, len(notes)))

        def combine_user(parts, prior):
            user = f"THE STANDING INSIGHT I ALREADY HOLD HERE:\n  {prior}\n\n" if prior else ""
            return (user + "MY PARTIAL READINGS OF THIS THEME (oldest first):\n"
                    + "\n".join(f"  - {p}" for p in parts) + "\n\nJoin them into the standing insight now.")

        while len(level) > 1 or prior_text:
            if len(combine_user(level, prior_text)) <= room:
                final = await _write(call_json, base_urls, _COMBINE_SYSTEM, combine_user(level, prior_text))
                steps.append((final, level, prior_text or None, 0))
                level = [final]
                break
            parts = pack([f"  - {p}" for p in level], room - 200)
            if not parts or len(parts) >= len(level):
                logger.warning("[refinery] partial readings and earlier insight do not fit; no insight this run")
                return None
            joined = []
            for group in parts:
                some = [level[i] for i in group]
                if len(some) == 1:
                    joined.append(some[0])
                    continue
                text = await _write(call_json, base_urls, _COMBINE_SYSTEM, combine_user(some, ""))
                steps.append((text, some, None, 0))
                joined.append(text)
            level = joined
        return {"insight": level[0], "steps": steps, "batches": len(groups)}
    except Exception as exc:
        logger.warning("[refinery] cluster of %d members: batched distil failed, no insight this run: %s",
                       len(rows), exc)
        return None


async def judge(batch: dict, members_total: int) -> dict:
    """Grade each writing step against what it read. supported: False if any step fails, True only if all pass."""
    from core import refinery as rf
    verdicts, whys, err, elapsed, hub, judged = [], [], None, 0.0, None, 0
    for written, notes, prior, members in batch["steps"]:
        one = await rf._judge_faithfulness(written, notes, prior, members_total)
        verdicts.append(one.get("supported"))
        hub = one.get("hub") or hub
        elapsed += one.get("elapsed_s") or 0.0
        if one.get("supported") is False and one.get("why"):
            whys.append(one["why"])
        if one.get("supported") is not None:
            judged += members
        err = one.get("err") or err
        if one.get("err") in ("timeout", "http"):
            break
    done = len(verdicts) == len(batch["steps"]) and all(v is True for v in verdicts)
    supported = False if any(v is False for v in verdicts) else (True if done else None)
    return {"supported": supported, "why": (whys[0] if whys else None), "err": err, "elapsed_s": round(elapsed, 2),
            "hub": hub, "members_total": members_total, "members_judged": judged, "member_chars_cap": None,
            "prior_included": any(s[2] for s in batch["steps"]), "judged_in": "batches",
            "batches": batch["batches"], "step_verdicts": verdicts, "steps_total": len(batch["steps"])}
