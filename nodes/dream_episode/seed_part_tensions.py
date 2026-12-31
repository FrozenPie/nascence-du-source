"""Tension poles for the collision dream (J-4980): each tension as its two poles in one or two short lines,
never the notes or essays behind it. Ranked exactly as DreamNode._load_top_tensions ranks them (recency-weighted
chronic mass + member evidence, tensions fed mainly by the dream's own residue skipped), copied here because that
method returns whole essay-sized blocks."""
from __future__ import annotations

import logging
import re
import time

logger = logging.getLogger(__name__)

MAX_POLE_CHARS = 200      # a pole line longer than this is not a pole (excluded, never trimmed)

# The dreamer is never given these (founder, 2026-11-26). Whole words only.
_BANNED_WORDS = ("garden", "gardens", "cat", "cats", "cottage", "weather", "clock", "clocks")


def banned_re(spirit_name: str = ""):
    words = [re.escape(w) for w in _BANNED_WORDS]
    name = (spirit_name or "").strip()
    if name:
        words.append(re.escape(name))
    return re.compile(r"\b(?:" + "|".join(words) + r")\b", re.I)


def has_banned(text: str, spirit_name: str = "") -> bool:
    return bool(banned_re(spirit_name).search(text or ""))


_SUMMARY_RE = re.compile(
    r"^\s*(the\s+)?(author|book|text|essay|passage|chapter|study|paper|article|narrator|speaker)\b"
    r"|\b(explores|discusses|argues|describes|examines|outlines|emphasi[sz]es|highlights)\b", re.I)


def is_summary(text: str) -> bool:
    """A third-person account of something read ('The author discusses...'), not a thought of Du's. Excluded from the
    pool and from tension counterparts, never trimmed (J-4980 smoke run: book summaries became dream material)."""
    return bool(_SUMMARY_RE.search(text or ""))


def _clean_label(label: str) -> str:
    s = " ".join((label or "").split())
    return re.sub(r"^unresolved\s*:\s*", "", s, flags=re.I).strip()


def _is_machine_label(label: str) -> bool:
    return "_" in label or "(felt" in label or bool(re.search(r"\d\.\d", label))


def _cut_pole(raw) -> bool:
    """J-5922 (F-6916): a pole stored cut mid-word is left out, never completed. Off unless dream_pole_cut_guard is on."""
    try:
        from nodes.dream_episode.after_scene_guard import pole_is_cut
        return pole_is_cut(raw)
    except Exception:
        return False


def _split_poles(label: str, counterpart: "str | None") -> list[str]:
    """One tension -> its poles: 'X vs Y' splits into two; otherwise the label is one pole and the counterpart
    pattern (a pointer to the other side) the other, when it is short enough to be a pole."""
    parts = [p.strip(" .") for p in re.split(r"\s+(?:vs\.?|versus|against)\s+", label, maxsplit=1, flags=re.I) if p.strip(" .")]
    if len(parts) == 2:
        return parts
    poles = [label.strip(" .")]
    if counterpart:
        c = " ".join(counterpart.split())
        if 0 < len(c) <= MAX_POLE_CHARS and not is_summary(c) and not _cut_pole(counterpart):
            poles.append(c)
    return poles


def rank_tensions(node, require_charge: bool) -> list[dict]:
    """Raw tension dicts in dream order; [] when there is no store."""
    import json
    from nodes import dream_node as _dn
    path = _dn._SC_STATE_PATH
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        sc = json.load(f)
    tensions = [t for t in sc.get("tensions", []) if t.get("member_event_ids")]
    if require_charge:
        tensions = [t for t in tensions if float(t.get("chronic_mass", 0) or 0) >= _dn.TENSION_CHARGE_FLOOR]
    if not tensions:
        return []
    now = time.time()
    try:
        from core.memory.store import _connect as _cn
        ids = [m for t in tensions for m in (t.get("member_event_ids") or [])]
        src = {}
        if ids:
            with _cn() as c:
                for r in c.execute(f"SELECT event_id, source FROM shadow_events WHERE event_id IN ({','.join('?' * len(ids))})", ids).fetchall():
                    src[r["event_id"]] = r["source"]
        tensions = [t for t in tensions if sum(1 for m in t.get("member_event_ids", [])
                                                if src.get(m) in ("unresolved_dream", "unresolved_dream_rest")) * 2
                    < max(1, len(t.get("member_event_ids", [])))]
    except Exception:
        pass

    def _rank(t):
        rec = 0.5 ** ((now - float(t.get("last_ts", 0) or 0)) / (2 * 86400))
        return float(t.get("chronic_mass", 0) or 0) + 0.2 * len(t.get("member_event_ids") or []) * rec
    tensions.sort(key=_rank, reverse=True)
    return tensions


def seed_part_tensions(node, spirit_name: str, n: int = 3, carried_core: str = "", _ranked=None) -> tuple[list[dict], dict]:
    """Up to n tensions as {"label": str, "poles": [str, ...]}, best first. A carried arc's unresolved_core
    (a first-person phrase) is the first tension when given. Returns (tensions, stats); stats counts what was
    excluded and why. Fail-open: whatever was gathered so far on any error."""
    stats = {"seen": 0, "machine": 0, "banned": 0, "duplicate": 0}
    out: list[dict] = []
    seen_labels: set = set()
    try:
        core = " ".join((carried_core or "").split())
        if core and len(core) <= MAX_POLE_CHARS and not has_banned(core, spirit_name):
            out.append({"label": core, "poles": [core]})
            seen_labels.add(core.lower())
        ranked = _ranked
        if ranked is None:
            ranked = rank_tensions(node, True)
            if len(ranked) < n:      # too few charged: the same ranking without the floor
                ranked = rank_tensions(node, False)
        patterns = None
        for t in ranked:
            if len(out) >= n:
                break
            stats["seen"] += 1
            if _cut_pole(t.get("label")):
                stats["cut"] = stats.get("cut", 0) + 1
                continue
            label = _clean_label(t.get("label", ""))
            if not label or _is_machine_label(label):
                stats["machine"] += 1
                continue
            if label.lower() in seen_labels:
                stats["duplicate"] += 1
                continue
            counterpart = None
            if not re.search(r"\s(?:vs\.?|versus|against)\s", label, re.I):
                try:
                    if patterns is None:
                        from core import store_persist as _sp
                        from nodes import dream_node as _dn
                        patterns = _sp.load_integration_patterns(_dn._SC_STATE_PATH, {}) or []
                    from nodes.dream_node import DreamNode
                    counterpart = DreamNode._find_counterpart(label, patterns)
                except Exception:
                    counterpart = None
            poles = _split_poles(label, counterpart)
            if any(has_banned(p, spirit_name) for p in poles) or any(len(p) > MAX_POLE_CHARS for p in poles):
                stats["banned"] += 1
                continue
            seen_labels.add(label.lower())
            out.append({"label": label, "poles": poles})
            try:   # factory flow C-123 (lineage): keep the tension's member events so the dream can name them
                from core import flow_switch as _fs
                if _fs.on("lineage") and t.get("member_event_ids"):
                    out[-1]["event_ids"] = list(t.get("member_event_ids") or [])
            except Exception:
                pass
    except Exception as exc:
        logger.debug("[dream-collision] tension pick failed (fail-open): %r", exc)
    return out[:n], stats
