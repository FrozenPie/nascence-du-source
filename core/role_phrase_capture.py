"""J-4113 (F-4893, step 1 of J-3349): observe-only capture of the exact system and user prompts sent at four
role-phrase sites, so J-3349 can replay them. Flag NASCENCE_ROLE_PHRASE_CAPTURE, default OFF, read per call (a flag
change takes effect at the next restart like every env flag). Appends to data/role_phrase_capture.jsonl through
core/shadow_log.py. Fail-open: it can never break the call it observes. The text is stored WHOLE (nothing here reaches a
model; it is a log row, but it is not cut either, because the replay needs the exact prompt).

Sites: P-0053 t2 (variant first | retry), P-0054 active_imagination, P-0059 t5,
P-0060 t6 (variant update | new). The Dream scene (P-0061) has no capture: its frame is not built while DREAM_COLLISION_ON is
True, and the collision prompt that runs instead carries no role phrase and no Entity line (F-7199, J-6165)."""
from __future__ import annotations

import os
import time
from pathlib import Path

_LOG = Path(__file__).parent.parent / "data" / "role_phrase_capture.jsonl"
SITES = {"t2": "P-0053", "active_imagination": "P-0054", "t5": "P-0059", "t6": "P-0060"}


def enabled() -> bool:
    return os.environ.get("NASCENCE_ROLE_PHRASE_CAPTURE", "0").strip().lower() in ("1", "true", "on", "yes")


def capture(site: str, system_prompt: str, user_prompt: str, variant: str = "", **meta) -> bool:
    """Append one row {ts, site, prompt_id, variant, system, user, **meta}. No-op (False) when the flag is off."""
    try:
        if not enabled():
            return False
        from core import shadow_log
        row = {"ts": time.time(), "site": site, "prompt_id": SITES.get(site, ""), "variant": variant,
               "system": system_prompt, "user": user_prompt}
        row.update(meta)
        return shadow_log.append(_LOG, row)
    except Exception:
        return False
