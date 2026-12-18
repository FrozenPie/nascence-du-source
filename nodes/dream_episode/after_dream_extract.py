"""Post-dream extraction for the collision dream (J-4980): a SEPARATE call, not the dreamer, fills the images
(symbols), what is still unresolved, and whether the poles met. Nothing from it feeds the dreamer.

poles_met comes from the existing independent judge (core.judge_panel.rule_detail, the same path the
resolution judge uses); symbols and the unresolved phrase from one small separate JSON call. Fail-open: any
failure leaves symbols [] and unresolved_core as the honest default (unresolved)."""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_EXTRACT_SYSTEM = (
    "/no_think\nYou are reading a short dream somebody else wrote. You did not write it. Output ONLY a valid JSON "
    'object: {"symbols": ["...", "..."], "unresolved": "..."}. symbols: the 2 to 4 most concrete images in it, as '
    "short noun phrases taken from the text. unresolved: what is still not faced or not settled at the end, as one "
    "short first-person phrase; an empty string only if the text shows it settled."
)
_MET_SYSTEM = (
    "You are an independent reader of a short dream, and you did NOT write it. Judge ONLY this: by the end, do the "
    "two opposed pulls named below actually meet, join or settle in what happens in the text, or does the dream "
    "end without that (missed, deferred, left apart)? Judge the imagery, not any claim. If it is ambiguous, answer "
    "false.\nOutput ONLY a valid JSON object. No preamble.\n"
    'Schema: {"met": true, "why": "one sentence citing what in the text meets or does not"}'
)


# J-5081: the phrase stored when nothing could be read from the dream, or when the judge said "not met" and the
# reader gave no phrase. It keeps the arc from being logged as resolved, and is flagged (core_placeholder) so it is
# never shadow-logged as his own unfaced thought and never carried into the next dream.
PLACEHOLDER_CORE = "the two pulls did not settle"


async def _call_json(system: str, user: str) -> dict:
    from nodes import dream_node as _dn
    from core.model_client import call_node_json
    timeout = _dn._DREAM_TIMEOUT
    try:   # J-5081 (F-5831): same per-hub budget the scene calls get; the flat 300 s failed 2 of 5 extractions
        by_hub = _dn._dream_timeout_by_hub() or {}
        timeout = max([timeout] + [int(by_hub.get(u, 0)) for u in _dn._DREAM_URLS])
    except Exception:
        pass
    return await call_node_json(_dn._DREAM_URLS, system, user, max_tokens=256, temperature=0.2,
                                timeout=timeout, model_override=_dn._DREAM_MODEL,
                                num_gpu=_dn._DREAM_NUM_GPU)


async def _call_met(system: str, user: str, context: str) -> dict:
    from core import judge_panel
    return await judge_panel.rule_detail(system, user, key="met", context=context)


async def extract_after_dream(arc_text: str, poles: list, dream_key: str = "", judge: bool = True) -> dict:
    """-> {"symbols": [...], "unresolved_core": str, "poles_met": bool|None} plus what happened (J-5080/J-5081/J-5082):
    "extraction" 'ok' | 'failed' (+ "extraction_error"), "judged" (False when the judge was not asked: `judge` False,
    fewer than two pulls, or the panel was unavailable), "judge_user" (the exact text the judge was given),
    "met_reasons", "met_how", and "core_placeholder" (True when unresolved_core is PLACEHOLDER_CORE, not something
    read from the dream). poles_met None = no verdict."""
    out = {"symbols": [], "unresolved_core": "", "poles_met": None, "extraction": "ok", "extraction_error": "",
           "judged": False, "judge_user": "", "met_reasons": [], "met_how": "", "core_placeholder": False}
    got_phrase = False
    try:
        data = await _call_json(_EXTRACT_SYSTEM, f"The dream:\n{arc_text}")
        raw = data.get("symbols", []) if isinstance(data, dict) else []
        out["symbols"] = [str(s).strip() for s in raw if s][:4] if isinstance(raw, list) else []
        if isinstance(data, dict) and "unresolved" in data:
            out["unresolved_core"] = str(data.get("unresolved") or "").strip()
            got_phrase = True
        else:
            out["extraction"], out["extraction_error"] = "failed", "no 'unresolved' key in the reply"
    except Exception as exc:
        out["extraction"], out["extraction_error"] = "failed", repr(exc)
        logger.warning("[dream-collision] extraction call failed (fail-open): %r", exc)
    if judge and len(poles) >= 2:
        try:
            pole_lines = "\n".join(f"  - {p}" for p in poles)
            out["judge_user"] = f"The two pulls:\n{pole_lines}\n\nThe dream:\n{arc_text}"
            res = await _call_met(_MET_SYSTEM, out["judge_user"], f"dream:{dream_key}")
            verdict = res.get("verdict") if isinstance(res, dict) else None
            out["poles_met"] = verdict if isinstance(verdict, bool) else None
            out["judged"] = isinstance(verdict, bool)
            if isinstance(res, dict):
                out["met_reasons"] = [res.get("why1"), res.get("why2")]
                out["met_how"] = str(res.get("how") or "")
        except Exception as exc:
            logger.warning("[dream-collision] poles-met judge failed (fail-open): %r", exc)
    else:
        logger.info("[dream-collision] poles-met judge not asked (%d pull line(s) were given to the dreamer)", len(poles))
    try:   # factory flow C-125 (obs_dream): the verdict goes to the observer and does not rewrite the phrase
        from nodes.dream_episode import after_dream_flow as _flow
        if _flow.switch_on("obs_dream"):
            _flow.observe(_flow.PID_MET, out["poles_met"],
                          {"dream": dream_key, "judged": out["judged"], "how": out["met_how"],
                           "reasons": out["met_reasons"], "judge_user": out["judge_user"],
                           "reader_phrase": out["unresolved_core"]}, site="after_dream_extract")
            if not got_phrase:
                out["unresolved_core"], out["core_placeholder"] = PLACEHOLDER_CORE, True   # nothing could be read
            return out
    except Exception as exc:
        logger.debug("[dream-collision] obs_dream check skipped (legacy verdict path): %r", exc)
    if out["poles_met"] is True:
        out["unresolved_core"] = ""          # the independent judge says it was met
    elif out["poles_met"] is False and not out["unresolved_core"]:
        out["unresolved_core"], out["core_placeholder"] = PLACEHOLDER_CORE, True   # judged not met, no phrase read
    elif not got_phrase and out["poles_met"] is None:
        out["unresolved_core"], out["core_placeholder"] = PLACEHOLDER_CORE, True   # nothing could be read: never a false ending
    return out
