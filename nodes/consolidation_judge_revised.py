"""J-6592 / D-1667 (F-7843): the revised ask for the consolidation judge (beside P-0126), record-only.

The old ask (nodes/consolidation_node.py _JUDGE_SYSTEM) keeps running unchanged, for a comparison window. This one asks
for the claim and the exact cycle sentence that states it, on the hot lane (a seat that can quote), and code checks that
the quote is really in the source cycles. One row per minted wisdom in data/consolidation_judge_revised_shadow.jsonl.
Nothing reads the verdict: no withholding, no change to minting or serving.

SHADOW: off unless env NASCENCE_CONSOLIDATION_JUDGE_REVISED=1, which the launcher sets. The edited ask was re-scored
on the 87 J-6560 rows before switching on (docs/lab/J-6592): 3 of 52 supported failed, 27 of 30 mismatched failed.
"""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import re
import time

FLAG = "NASCENCE_CONSOLIDATION_JUDGE_REVISED"
LOG = pathlib.Path(__file__).resolve().parent.parent / "data" / "consolidation_judge_revised_shadow.jsonl"
MIN_QUOTE_CHARS = 12

REVISED_SYSTEM = (
    "You check one step of a mind's memory. You are given SOURCE CYCLES (the mind's recent questions, answers, tensions "
    "and reflections, numbered [1], [2], ...) and one WISDOM sentence that was distilled from them.\n"
    "Step 1. Find the CLAIM. The wisdom often begins with a stock opening phrase that announces an insight before saying "
    "it: that something has now been understood, or that one thing is the key to, the heart of or the secret of another. "
    "The opener is a habit of wording. It is not the claim and you do not judge it. The claim is what the sentence says "
    "after the opener.\n"
    "Step 2. Search the cycles for the sentence that states that claim, in the same words or in other words. Copy that "
    "sentence exactly, word for word, into \"quote\" and give its cycle number. Copy only from SOURCE CYCLES, never from "
    "the wisdom or from these instructions. If no sentence in any cycle states the claim, write \"NONE\" and cycle 0.\n"
    "Step 3. Decide. wisdom_supported is true when the quoted sentence states the main part of the claim, or the claim "
    "follows from it by one short step you can name. A claim that speaks a little more generally than the cycle does "
    "(from one fern to living things) is still supported. Answer false when quote is NONE: the cycles are about something "
    "else, or the main part of the claim appears nowhere in them. Do not answer false because the cycles do not use the "
    "words of the opener, or because they do not call the point universal.\n"
    "Output ONLY a JSON object with the fields in this order: {\"claim\": \"the claim after the opener\", "
    "\"quote\": \"the exact cycle sentence, or NONE\", \"cycle\": 0, \"wisdom_supported\": true or false, "
    "\"why\": \"one short sentence\"}"
)


def enabled() -> bool:
    return os.environ.get(FLAG, "").strip() == "1"


def _norm(text) -> str:
    return re.sub(r"[\W_]+", " ", str(text or "").casefold()).strip()


def quote_check(quote, cycles: list[str]) -> tuple[bool, int | None]:
    """(quote_in_source, number of the first cycle that holds it). A missing, NONE or very short quote is not found."""
    q = _norm(quote) if isinstance(quote, str) else ""
    if q in ("", "none") or len(q) < MIN_QUOTE_CHARS:
        return False, None
    for i, c in enumerate(cycles, 1):
        if f" {q} " in f" {_norm(c)} ":
            return True, i
    return False, None


async def judge_revised(wisdom: str, source_block: str, cycles: list[str], wisdom_id: str | None,
                        source_ids: list[str], minted_by: dict | None, log_path: pathlib.Path | None = None) -> dict | None:
    """Ask the revised question once and append one row. Never raises; returns the row (or None)."""
    try:
        from core.model_client import SEAT_PIN, call_node_json, prompt_seat, with_call_label
        from core.schema import SERVE_CHAINS
        user = f"SOURCE CYCLES:\n{source_block}\n\nWISDOM: {wisdom}"
        judged: dict = {}
        data, error = None, None
        try:
            with prompt_seat(SEAT_PIN):
                data = await with_call_label("consolidation:judge_revised", call_node_json(
                    SERVE_CHAINS["hot"], REVISED_SYSTEM, user, max_tokens=500, temperature=0.0, timeout=240,
                    retries=1, served=judged))
        except Exception as exc:
            error = repr(exc)
        data = data if isinstance(data, dict) else {}
        verdict = data.get("wisdom_supported")
        verdict = verdict if isinstance(verdict, bool) else None
        found, found_cycle = quote_check(data.get("quote"), cycles)
        minter = dict(minted_by or {})
        row = {"ts": round(time.time(), 1), "wisdom_id": wisdom_id, "wisdom": wisdom, "verdict": verdict,
               "claim": data.get("claim"), "quote": data.get("quote"), "quote_in_source": found,
               "quote_cycle": found_cycle, "model_cycle": data.get("cycle"),
               "pass_without_quote": verdict is True and not found, "why": data.get("why"), "error": error,
               "minted_by": minter or None, "judged_by": judged or None,
               "same_model_as_minter": (minter.get("model") == judged.get("model")) if minter and judged else None,
               "n_cycles": len(cycles), "source_fragment_ids": list(source_ids), "source_chars": len(source_block)}
        path = log_path or LOG
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception:
        return None


def schedule(wisdom: str, source_block: str, cycles: list[str], wisdom_id: str | None, source_ids: list[str],
             minted_by: dict | None, tasks: set) -> None:
    """Fire and forget beside the old judge. No-op while the flag is off, with no running loop, or on any error."""
    try:
        if not enabled():
            return
        loop = asyncio.get_running_loop()
        t = loop.create_task(judge_revised(wisdom, source_block, list(cycles), wisdom_id, list(source_ids), minted_by))
        tasks.add(t)
        t.add_done_callback(tasks.discard)
    except Exception:
        pass
