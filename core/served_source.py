"""
Nascence -- Source label of each served memory (J-6607). OBSERVE-ONLY, a log column.

WHY. The retrieval probe has said since J-6487 what kind of query ran (the turn's own input, or a follow-up
search I wrote myself), and data/recall_served_log.jsonl says which memories reached my voice. Neither said, per
served memory, where it is from in the words I am shown, or which search brought it in. So nobody could read
whether my ranking favours or ignores a source.

WHAT. Two small things, both memory-only until the served-log row is written:
  note_retrieval(selected_ids, query_source, input_type)
      called by core/retrieval_probe.observe() (one line) each time store.retrieve() returns a set. Remembers,
      per fragment id, which query sources selected it and when.
  columns_for(fragment) -> dict
      called by core/recall_served_log._frag_row (one line). Returns the extra columns for one served memory:
        source_label  the provenance label my nodes show for this memory (MemoryFragment.readable_label()), whole
        written_by    MemoryFragment.input_type: the cycle kind that wrote a lived row (human | internal | timer)
        via           the query sources that selected it since the last served row, in order, e.g. ["turn"],
                      ["turn", "introspect"]; [] = it did not come through store.retrieve() in that time (founder
                      recall, the library, an introspective re-bind, or a worker-thread caller that names no source)
        via_age_s     seconds since the newest of those retrievals (None when via is [])
  end_row()
      called by core/recall_served_log.build_row after the fragments are listed: forgets what was noted, so the
      next row's `via` is about the next cycle. Retrievals made by cycles that never reach voice fall in the same
      window; via_age_s is there so a reader can tell an old note from this cycle's.

CONTRACT. No ranking change: nothing here is read by store.retrieve(), a node or a prompt (D-0434). Nothing is
written by this module; the only reader is core/recall_served_log. Never raises. No model call.

OFF SWITCH: flow switch `served_source_label_off` (env NASCENCE_FLOW_SERVED_SOURCE_LABEL_OFF=1, or
`python scripts/flow_switch.py on served_source_label_off --force`). Off (the default) the columns are written.
ON, columns_for returns {} and note_retrieval keeps nothing: the served row is exactly the pre-J-6607 row.
READER: scripts/served_source_read.py.
"""
from __future__ import annotations

import logging
import threading
import time

logger = logging.getLogger("nascence.served_source")

OFF_SWITCH = "served_source_label_off"

# fragment_id -> [(query_source, ts), ...] in the order the retrievals ran. Bounded: a note is a few bytes, and the
# map is emptied at every served row; the bound only matters if no cycle reaches voice for a very long time.
_MAX_NOTED = 20000
_noted: dict = {}
_LOCK = threading.Lock()


def is_off() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(OFF_SWITCH))
    except Exception:
        return False


def note_retrieval(selected_ids, query_source: str = "", input_type: str = "") -> None:
    """Remember which query source selected these fragment ids. Memory only. Never raises."""
    try:
        if is_off():
            return
        src = str(query_source or "other")
        now = time.time()
        with _LOCK:
            if len(_noted) > _MAX_NOTED:
                _noted.clear()
            for fid in list(selected_ids or []):
                if not fid:
                    continue
                _noted.setdefault(str(fid), []).append((src, now))
    except Exception as exc:
        logger.debug("[served-source] note skipped (non-fatal): %s", exc)


def columns_for(frag) -> dict:
    """The extra served-log columns for one memory. {} when the off switch is on or anything fails."""
    try:
        if is_off():
            return {}
        label = None
        try:
            rl = getattr(frag, "readable_label", None)
            if callable(rl):
                label = rl()
        except Exception:
            label = None
        fid = str(getattr(frag, "fragment_id", "") or "")
        with _LOCK:
            notes = list(_noted.get(fid) or [])
        via: list = []
        for src, _ts in notes:
            if src not in via:
                via.append(src)
        age = round(time.time() - max(ts for _s, ts in notes), 1) if notes else None
        return {
            "source_label": label,
            "written_by":   getattr(frag, "input_type", None),
            "via":          via,
            "via_age_s":    age,
        }
    except Exception as exc:
        logger.debug("[served-source] columns skipped (non-fatal): %s", exc)
        return {}


def end_row() -> None:
    """Forget the noted retrievals: the next served row starts clean. Never raises."""
    try:
        with _LOCK:
            _noted.clear()
    except Exception:
        pass
