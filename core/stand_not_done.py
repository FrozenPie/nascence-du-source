"""Record-only "not done" ending for a deed stand (J-5606, D-1292 part 2). Switch `not_done_record`, default OFF.

It writes which held deed stands WOULD end as not done, to data/commitment_not_done_shadow.jsonl. It retires nothing,
changes no stand, writes no ledger event, fires no stakes and no "commitment held" reward, calls no model, and nothing
reads the log back into a prompt. There is no timer: age says nothing about whether I meant a stand.

Two signals, each named on the row, neither of them certain:
  own_words      one sentence of my own thought says plainly that something was not done or its moment passed, and
                 shares a content word with the stand. A word match, so it can be wrong.
  scan_abandons  the commitment scan read my thought as abandoning the stand. This also covers reasons that are not
                 "not done"; the scan's reason is kept whole so a reader can tell.

"Deed stand" = second-look label deed or unclear, or no label yet (the stands a deed may still finish). Real deeds
labelled insight, value or practice are therefore not seen here (F-6461, J-5545).

What became of a stand in the same scan (held, drop denied, dissolved) is joined from commitment_ledger.jsonl by
cycle_id + stand_id.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

logger = logging.getLogger("nascence.stand_not_done")

SWITCH = "not_done_record"
LOG_NAME = "commitment_not_done_shadow.jsonl"
_DEED_KINDS = ("deed", "unclear", None)

_NOT_DONE = re.compile(
    r"\bI\s+(?:did\s+not|didn't|have\s+not|haven't|had\s+not|hadn't|never|failed\s+to|missed|could\s+not|couldn't"
    r"|was\s+too\s+late|am\s+too\s+late)\b"
    r"|\b(?:moment|chance|time)\s+(?:has\s+|had\s+|is\s+)?(?:passed|gone)\b"
    r"|\btoo\s+late\b|\bleft\s+(?:it\s+)?undone\b",
    re.IGNORECASE)


def _plain_sentences(thought: str, stand_words: set, words) -> list:
    """[(sentence, shared words)] for every sentence that says not done and names something of the stand. Whole."""
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\n+", (thought or "").replace("’", "'")):
        if not _NOT_DONE.search(s):
            continue
        shared = sorted(words(s) & stand_words)
        if shared:
            out.append((s.strip(), shared))
    return out


def record(active: list, dissolutions, thought: str, cycle_id: str, now: float, data_dir: Path) -> int:
    """Append one row per held deed stand that has a signal in this scan. Returns the number of rows. Reads `active`
    only. Never raises."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return 0
        from core import commitment_ledger as cl
        abandons = {}
        for d in (dissolutions or []):
            if isinstance(d, dict) and str(d.get("relation", "")).strip().lower() == "abandons":
                abandons[str(d.get("id", "")).strip()] = d
        rows = []
        for c in active:
            if not c.get("load_bearing"):
                continue
            sid = str(c.get("id", ""))
            kind = cl._stand_kind(sid)
            if kind not in _DEED_KINDS:
                continue
            stand_words = cl._ow(c.get("statement", "")) - cl._OVERLAP_STOPWORDS
            said = _plain_sentences(thought, stand_words, cl._ow)
            drop = abandons.get(sid)
            if not said and drop is None:
                continue
            rows.append({
                "ts": now, "cycle_id": cycle_id, "stand_id": sid, "would_end": "not_done", "record_only": True,
                "signals": (["own_words"] if said else []) + (["scan_abandons"] if drop is not None else []),
                "stand_kind": kind, "statement": c.get("statement", ""), "scope": c.get("scope", ""),
                "held_since": c.get("held_since"), "scans": c.get("scans", 0),
                "said": [{"sentence": s, "shared_words": w} for s, w in said],
                "scan_why": None if drop is None else str(drop.get("why", "")),
                "scan_kind": None if drop is None else drop.get("kind"),
                "thought": thought})
        if rows:
            with open(Path(data_dir) / LOG_NAME, "a", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return len(rows)
    except Exception as exc:
        logger.debug("[stand_not_done] record failed (non-fatal): %r", exc)
        return 0
