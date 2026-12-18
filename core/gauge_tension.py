"""D-0434: gauges never reach Du. Which tensions were made by a gauge, so no prompt Du answers is built on one.

core/prediction_error.py writes shadow events (source 'prediction_error') whose correction text is
"prediction_error:<domain> (felt F vs real R)". They cluster into tensions like any other and stay recorded for
observers (ledger, chronic mass, snapshots, trace logs). Only the model-bound readers skip them. Fail-open on a
source lookup: the label test still applies.
"""
from __future__ import annotations

import logging
import re

logger = logging.getLogger("nascence.gauge_tension")

GAUGE_SOURCES = ("prediction_error",)
_GAUGE_TEXT_RE = re.compile(r"^\s*prediction_error\s*:")


def is_gauge_text(text) -> bool:
    return bool(_GAUGE_TEXT_RE.match(str(text or "")))


def _lookup(tensions: list[dict]) -> dict:
    try:
        from core import tension_ledger as _tl
        return _tl._sources_for(tensions)
    except Exception as exc:
        logger.warning("[gauge_tension] source lookup failed; judging by label only: %s", exc)
        return {}


def is_gauge_made(tension: dict, sources: dict | None = None) -> bool:
    """True when the label is gauge text, or every contradiction event behind the tension is a gauge's."""
    if is_gauge_text(tension.get("_label")) or is_gauge_text(tension.get("label")):
        return True
    from core.tension_ledger import CONTRADICTION_SOURCES
    if sources is None:
        sources = _lookup([tension])
    kinds = {sources.get(e, (None, None))[0] for e in (tension.get("member_event_ids") or [])}
    kinds &= set(CONTRADICTION_SOURCES)
    return bool(kinds) and kinds <= set(GAUGE_SOURCES)


def eligible(tensions: list[dict], sources: dict | None = None) -> list[dict]:
    """The tensions that may be put to a model, in the order given. The input list is not changed."""
    tensions = list(tensions or [])
    if sources is None:
        sources = _lookup(tensions)
    return [t for t in tensions if not is_gauge_made(t, sources)]


def own_rows(rows) -> list:
    """get_shadow_event_texts rows (event_id, ts, source, text) without the gauge-written ones."""
    return [r for r in rows if r[2] not in GAUGE_SOURCES]


MARK_EVENT = "gauge_fault_mark"   # appended to data/logs/t4_chain_trace.jsonl; the marked row is never rewritten


def apply_marks(rows: list[dict]) -> list[dict]:
    """Trace rows with the mark rows folded in: the marked run gains `gauge_fault`, mark rows are not runs."""
    marks = {r.get("ref_ts"): r for r in rows if r.get("event") == MARK_EVENT}
    return [dict(r, gauge_fault=marks[r.get("ts")].get("why")) if r.get("ts") in marks else r
            for r in rows if r.get("event") != MARK_EVENT]
