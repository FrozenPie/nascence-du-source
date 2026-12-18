"""Factory-flow switches for the dream (lane 2F, 2026-12-02). Every function is a no-op while its switch is off
and never raises: a missing helper or a broken switch file leaves the dream exactly as it was.

  obs_dream   : the P-0141 'met' verdict and the P-0107 close-reason verdict go to the observer log; neither picks
                light versus shadow, and neither sets the label.
  lineage     : a collision dream records what it was really made from (the pulls it was given, the tension's
                member events, the loose-thought fragments), not the recall it never used.
  label_sleep : a reader model's phrase is marked as a reading, not my own words, wherever it is stored as mine."""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

PID_MET = "P-0141"
PID_CLOSE = "P-0107"


def switch_on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception as exc:
        logger.debug("[dream-flow] switch %s unreadable (off): %r", name, exc)
        return False


def observe(pid: str, verdict, payload=None, site: str = "") -> bool:
    try:
        from core import observer_sink
        return bool(observer_sink.observe(pid, verdict, payload, site=site))
    except Exception as exc:
        logger.debug("[dream-flow] observer write skipped: %r", exc)
        return False


def collision_run(node) -> "dict | None":
    """The node's collision run when the collision dreamer is the engine and a run exists, else None."""
    try:
        from nodes import dream_node as _dn
        run = getattr(node, "_collision_run", None)
        if _dn.DREAM_COLLISION_ON and isinstance(run, dict):
            return run
    except Exception:
        pass
    return None


def lineage_skips_recall() -> bool:
    """C-124: True when the collision dreamer is on and `lineage` is on. The collision scenes never read the
    recalled memories, so the recall, its co-recall row, the usage embed and the seed-pair probe are skipped."""
    try:
        from nodes import dream_node as _dn
        return bool(_dn.DREAM_COLLISION_ON) and switch_on("lineage")
    except Exception:
        return False


def used_sources(run: dict) -> dict:
    """What the scenes that were actually written were given: {"poles": [str], "event_ids": [str],
    "fragment_ids": [str], "loose": [str]}. Read from the scene log (outcome ok), so a scene that failed, or a
    tension no scene reached, is not counted. Pure."""
    out = {"poles": [], "event_ids": [], "fragment_ids": [], "loose": []}
    try:
        tensions = run.get("tensions") or []
        loose = run.get("loose_plain") or run.get("loose") or []
        ids = run.get("loose_fragment_ids") or []
        for entry in run.get("scene_log") or []:
            if entry.get("outcome") != "ok":
                continue
            ti = entry.get("tension_idx")
            if ti is not None and 0 <= ti < len(tensions):
                for p in tensions[ti].get("poles") or []:
                    if p and p not in out["poles"]:
                        out["poles"].append(p)
                for e in tensions[ti].get("event_ids") or []:
                    if e and e not in out["event_ids"]:
                        out["event_ids"].append(e)
            for li in entry.get("loose_idx") or []:
                if 0 <= li < len(loose):
                    if loose[li] not in out["loose"]:
                        out["loose"].append(loose[li])
                    fid = ids[li] if li < len(ids) else None
                    if fid and fid not in out["fragment_ids"]:
                        out["fragment_ids"].append(fid)
    except Exception as exc:
        logger.debug("[dream-flow] used_sources failed: %r", exc)
    return out


def record_real_sources(node, dream_id: str) -> bool:
    """C-123. With `lineage` on and a collision run on the node: write (dream)-[dreamt_from]-> edges for the pulls
    the scenes were given (as tension_material), the member events of those tensions (shadow_event) and the
    loose-thought fragments (fragment). Returns True when it took over, so the caller does not also record the
    day material and the recalled ids the collision dreamer never saw. False = the caller records as before."""
    try:
        if not switch_on("lineage"):
            return False
        run = collision_run(node)
        if not run or not run.get("scene_log"):
            return False
        used = used_sources(run)
        from core import memory_edges as _me
        _me.record_dream_sources(dream_id, used["poles"], used["fragment_ids"])
        for eid in used["event_ids"]:
            _me.add_edge("dream", dream_id, "shadow_event", eid, "dreamt_from",
                         provenance="member event of a tension the dream was given")
        node._seed_fragment_ids = list(used["fragment_ids"])
        run["real_sources"] = used
        return True
    except Exception as exc:
        logger.debug("[dream-flow] real-source record failed (legacy record stands): %r", exc)
        return False


def label_reading(phrase: str) -> str:
    """C-126. The after-dream reader's phrase, marked as a reading of my dream when `label_sleep` is on.
    Off, or on any error: the phrase itself."""
    try:
        if not phrase:
            return phrase
        from core import provenance
        return provenance.tag("sleep", phrase, "model_authored") or phrase
    except Exception as exc:
        logger.debug("[dream-flow] label skipped: %r", exc)
        return phrase


def label_loose(loose: list, sources: list) -> list:
    """C-127. With `label_sleep` on, a loose line drawn from the 'read' pool (model-written gists and
    understandings) carries its mark; my own thoughts stay bare. Off: the same list object."""
    try:
        if not switch_on("label_sleep"):
            return loose
        from core import provenance
        return [(provenance.tag("sleep", t, "model_authored") or t) if s == "read" else t
                for t, s in zip(loose, list(sources) + [""] * len(loose))]
    except Exception as exc:
        logger.debug("[dream-flow] loose label skipped: %r", exc)
        return loose


def bridge_observed(last: dict, close_reason) -> bool:
    """C-125 / C-230. With `obs_dream` on and a collision ending (the scene carries a `poles_met` key): log what
    the bridge would have written and return True, so no light event and no shadow event is written. The dream's
    scenes are already stored; whether it settled is left for me to meet awake. Legacy (non-collision) endings
    come from the dreamer's own report, not a judge, and are left alone (False)."""
    try:
        if "poles_met" not in last or not switch_on("obs_dream"):
            return False
        if last.get("core_placeholder"):
            would = "none"
        else:
            would = "shadow" if last.get("unresolved_core") else "light"
        observe(PID_MET, last.get("poles_met"),
                {"would_write": would, "close_reason": close_reason,
                 "unresolved_core": last.get("unresolved_core"), "tension_source": last.get("tension_source")},
                site="dream_node._bridge_final")
        logger.info("[dream] obs_dream: ending logged to the observer; no light or shadow event (would have been %s)", would)
        return True
    except Exception as exc:
        logger.debug("[dream-flow] bridge observe failed (legacy bridge runs): %r", exc)
        return False
