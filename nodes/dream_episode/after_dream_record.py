"""What a collision dream was made from, for the journal row, and the carry guard (J-5080, J-5081; F-5832, F-5834).

Before this, the tensions, loose thoughts and scene prompts lived only on the node while the dream ran, so a dream
could not be audited afterwards, and a failed extraction's stock phrase was carried into the next dream as if it
were his own unfaced thought. Nothing here is read by a model: it writes a log row and answers one yes/no for the
carry. Both functions are fail-open and never raise."""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def stamp_collision_row(node, record: dict) -> None:
    """Add the collision dream's inputs and after-dream results to a dream_log row, in place. Additive keys only
    ('collision'), plus 'engine' set to 'collision' so the row no longer says 'legacy' (F-5724). A row written
    with no collision run on the node (flag off, or scenes built elsewhere) is left exactly as it was."""
    try:
        from nodes import dream_node as _dn
        run = getattr(node, "_collision_run", None)
        if not _dn.DREAM_COLLISION_ON or not isinstance(run, dict) or not run.get("scene_log"):
            return
        from nodes.dream_episode.seed_part_scene_prompt import SYSTEM
        from nodes.dream_episode.attempt_collision_scene import _SCENE_MAX_TOKENS
        core = " ".join(str(run.get("carried_core") or "").split())
        tensions = run.get("tensions") or []
        after = run.get("after") or {}
        record["engine"] = "collision"
        record["collision"] = {
            "system_prompt": SYSTEM,
            "max_tokens": _SCENE_MAX_TOKENS,
            "tensions": [{"label": t.get("label"), "poles": list(t.get("poles") or []),
                          "carried": bool(core) and i == 0 and t.get("label") == core}
                         for i, t in enumerate(tensions)],
            "tension_stats": run.get("tension_stats") or {},
            "loose": [{"text": t, "source": s} for t, s in
                      zip(run.get("loose") or [], (run.get("loose_sources") or []) + [""] * 8)],
            "loose_stats": run.get("loose_stats") or {},
            "scenes": list(run.get("scene_log") or []),
            "supplied_tension_idx": sorted(run.get("supplied_tensions") or []),
            "after": {k: after.get(k) for k in (
                "extraction", "extraction_error", "judged", "judged_tension_idx", "judged_poles", "poles_met",
                "met_how", "met_reasons", "judge_user", "core_placeholder")} if after else None,
        }
        if run.get("real_sources"):   # factory flow C-123 (lineage): present only when the switch recorded them
            record["collision"]["real_sources"] = run["real_sources"]
            record["collision"]["loose_fragment_ids"] = list(run.get("loose_fragment_ids") or [])
    except Exception as exc:
        logger.debug("[dream-collision] journal stamp failed (row written without it): %r", exc)


def carry_is_real(rec: dict) -> bool:
    """False when the last dream's 'unfaced' text is the stock phrase (extraction failed, or the judge said not met
    and nothing was read), so there is no thought of his to take up tonight. True for everything else, and on any
    error (the legacy carry stands)."""
    try:
        from nodes.dream_episode.after_dream_extract import PLACEHOLDER_CORE
        after = ((rec.get("collision") or {}).get("after") or {})
        if after.get("core_placeholder"):
            return False
        return " ".join(str(rec.get("final_unresolved_core") or "").split()) != PLACEHOLDER_CORE
    except Exception:
        return True
