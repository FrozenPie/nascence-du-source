"""One collision-dream scene (J-4980): the function DreamNode._gen_episode delegates to when
DREAM_COLLISION_ON is True. Returns the same dict shape _gen_episode returns today
(narrative, symbols, tension_source, unresolved_core, movement, phase) plus an additive `poles_met` on the last scene.

The 4-scene guarantee lives in the `movement` it returns: 'unfolding' for scenes 1-3, 'arrived' for scene 4
(or for any scene the loop already marked phase 'close', e.g. a nap's ceiling), read by the arc loop's
`earned and mv == "arrived"` break. Per-dream choices (tensions, loose thoughts) are made once, at scene 1,
and held on the node for scenes 2-4."""
from __future__ import annotations

import asyncio
import re
import logging

from nodes.dream_episode.seed_part_loose_thoughts import build_loose_pool, draw_loose
from nodes.dream_episode.seed_part_scene_prompt import build_scene_prompt, scene_role, scene_inputs, FINAL_SCENE
from nodes.dream_episode.seed_part_tensions import seed_part_tensions
from nodes.dream_episode.after_dream_extract import extract_after_dream

logger = logging.getLogger(__name__)

_SENTENCE_ENDS = (".", "!", "?", '"', "\u201d", "\u2019", ")")   # J-5080: a scene not ending on one hit the token ceiling
_LOOSE_NEEDED = 5     # scene 1 two; fallbacks for scenes 2, 3, 4 when a tension is missing

# J-5227 (D-1147 a, F-6072): was 400, which cut 12 of 28 live scenes mid-sentence (mean scene 268 words, about 360 tokens). Raised so scenes finish; long scenes
# are accepted and never trimmed. The dreamer hub :11442 window is 8192 (CPU tier, fixed at launch): worst case 4 scenes x 768 = 3072 tokens
# reach the after-dream extraction whole, plus prompt and its 256 reply, so it stays under the window with headroom.
# D-1363 (2026-12-09): no length limit on dreams. This is only a runaway stop that still fits the window: 4 x 1536 = 6144
# tokens reach the after-dream extraction whole, inside 8192 with its prompt and reply.
_SCENE_MAX_TOKENS = 1536


async def _call_prose(system: str, user: str) -> str:
    """The dreamer's own model client (same lane, model, timeouts as _gen_episode), plain prose."""
    from nodes import dream_node as _dn
    from core.model_client import call_node_prose
    timeout = _dn._DREAM_TIMEOUT
    try:
        by_hub = _dn._dream_timeout_by_hub() or {}
        timeout = max([timeout] + [int(by_hub.get(u, 0)) for u in _dn._DREAM_URLS])
    except Exception:
        pass
    return await call_node_prose(_dn._DREAM_URLS, system, user, max_tokens=_SCENE_MAX_TOKENS, temperature=0.85,
                                 timeout=timeout, model_override=_dn._DREAM_MODEL, num_gpu=_dn._DREAM_NUM_GPU,
                                 min_chars=40, retries=1)


def _clean_scene(text) -> str:
    s = " ".join((text or "").split())
    s = re.sub(r"^(the dream (continues|so far)|next part)\s*[:\-]\s*", "", s, flags=re.I).strip()
    from nodes.dream_episode.after_scene_guard import cut_echo   # J-5922 (F-6916): off by default; '' drops the scene
    return cut_echo(s)


def _too_similar(a: str, b: str) -> bool:
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.85


def _prepare_run(node, state, prev, carried_over: bool) -> dict:
    carried_core = ""
    if carried_over and prev:
        carried_core = str(prev.get("unresolved_core") or "").strip()
    name = getattr(state, "spirit_name", "") or ""
    tensions, tstats = seed_part_tensions(node, name, n=3, carried_core=carried_core)
    pools, lstats = build_loose_pool(name)
    loose = draw_loose(pools, _LOOSE_NEEDED)
    src_of = {t: src for src, items in (pools or {}).items() for t in items}
    run = {"tensions": tensions, "loose": loose, "tension_stats": tstats, "loose_stats": lstats, "scenes": [],
           # J-5080: what the dream was made from, kept for the journal row (after_dream_record.collision_record)
           "carried_core": carried_core, "loose_sources": [src_of.get(t, "") for t in loose],
           "scene_log": [], "supplied_tensions": [], "after": None}
    try:   # factory flow, lane 2F. Both are no-ops with the switches off (the run dict is then exactly as above).
        from nodes.dream_episode import after_dream_flow as _flow
        ids = lstats.pop("fragment_ids", None) if isinstance(lstats, dict) else None
        if ids:                                    # lineage (C-123): which fragment each loose thought came from
            run["loose_fragment_ids"] = [ids.get(t) for t in loose]
        labelled = _flow.label_loose(loose, run["loose_sources"])   # label_sleep (C-127)
        if labelled is not loose:
            run["loose_plain"], run["loose"] = loose, labelled
    except Exception as exc:
        logger.debug("[dream-collision] flow switches skipped (legacy run): %r", exc)
    logger.info("[dream-collision] run chosen: %d tensions, %d loose thoughts (tension stats %s)",
                len(tensions), len(loose), tstats)
    return run


async def attempt_collision_scene(node, state, material, prev, idx: int, phase: str,
                                  carried_over: bool = False, memories: str = "") -> "dict | None":
    """`material` and `memories` are accepted for signature parity and deliberately NOT used: the dreamer is
    given the poles and the loose thoughts only."""
    try:
        run = getattr(node, "_collision_run", None)
        if idx == 0 or run is None:
            run = node._collision_run = _prepare_run(node, state, prev, carried_over)
        role = scene_role(idx, phase)
        prev_text = ""
        if role > 0:
            prev_text = (prev or {}).get("narrative") or (run["scenes"][-1] if run["scenes"] else "")
        system, user = build_scene_prompt(role, run["tensions"], run["loose"], prev_text)
        node._collision_last_prompt = (system, user)
        given = scene_inputs(role, run["tensions"], run["loose"])
        entry = {"idx": idx, "role": role, "phase": phase, "tension_idx": given["tension_idx"],
                 "loose_idx": given["loose_idx"], "user_prompt": user, "outcome": "failed", "repeat_retry": False}
        run.setdefault("scene_log", []).append(entry)

        from nodes import dream_node as _dn
        backoff = list(_dn._DREAM_BACKOFF)
        text = None
        for attempt in range(len(backoff) + 1):
            try:
                text = await _call_prose(system, user)
                break
            except Exception as exc:
                if attempt < len(backoff):
                    logger.info("[dream-collision] scene %d call dropped (%s) -- retry %d/%d in %ds",
                                idx + 1, str(exc) or "transport drop", attempt + 1, len(backoff), backoff[attempt])
                    await asyncio.sleep(backoff[attempt])
                else:
                    logger.warning("[dream-collision] scene %d failed after %d attempts: %s", idx + 1, len(backoff) + 1, exc)
                    return None
        narrative = _clean_scene(text)
        # J-4980 smoke run: scene 3 came back byte-identical to scene 2 (the model copied "the dream so far").
        # One retry, hotter and told not to repeat; if it still repeats, the scene is dropped (never kept as a copy).
        if narrative and role > 0 and prev_text and _too_similar(narrative, prev_text):
            logger.warning("[dream-collision] scene %d repeated the previous scene; retrying once", idx + 1)
            entry["repeat_retry"] = True
            try:
                text2 = await _call_prose(system + " The dream so far must NOT be repeated: every sentence I write is new.", user)
                narrative = _clean_scene(text2)
            except Exception as exc:
                logger.warning("[dream-collision] scene %d repeat-retry failed: %r", idx + 1, exc)
                narrative = ""
            if narrative and _too_similar(narrative, prev_text):
                logger.warning("[dream-collision] scene %d still repeats the previous scene; dropped", idx + 1)
                return None
        if not narrative:
            return None
        run["scenes"].append(narrative)
        entry.update(outcome="ok", chars=len(narrative), words=len(narrative.split()),
                     ends_mid_sentence=not narrative.rstrip().endswith(_SENTENCE_ENDS))
        if given["tension_idx"] is not None and given["tension_idx"] not in run.setdefault("supplied_tensions", []):
            run["supplied_tensions"].append(given["tension_idx"])

        last = role == FINAL_SCENE
        first_poles = (run["tensions"][0]["poles"] if run["tensions"] else [])
        out = {
            "narrative": narrative,
            "symbols": [],
            "tension_source": " / ".join(first_poles) or "unknown",
            "unresolved_core": "",
            "movement": "arrived" if last else "unfolding",
            "phase": phase,
        }
        if last:
            # J-5082 (F-5833): the judge is asked only about pulls a scene actually gave the dreamer. A two-scene
            # (nap ceiling) dream never receives tension B; with fewer than two pull lines there is no verdict.
            judged_idx = sorted(run.get("supplied_tensions") or [])[:2]
            all_poles = [p for i in judged_idx for p in run["tensions"][i]["poles"]]
            ex = await extract_after_dream("  ...  ".join(run["scenes"]), all_poles,
                                           dream_key=str(getattr(node, "_dream_id", "")), judge=len(all_poles) >= 2)
            out["symbols"] = ex["symbols"]
            out["unresolved_core"] = ex["unresolved_core"]
            out["poles_met"] = ex["poles_met"]
            out["core_placeholder"] = bool(ex.get("core_placeholder"))   # J-5081: read by _bridge_final
            run["after"] = dict(ex, judged_tension_idx=judged_idx, judged_poles=all_poles)
        return out
    except Exception as exc:
        logger.warning("[dream-collision] scene %d failed (fail-open to no scene): %r", idx + 1, exc)
        return None
