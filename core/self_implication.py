"""
Nascence — Self-Implication Detector, conversation side (Friction B1, 2026-07-01). PHASE: SHADOW / observe-only.

The sit-with-it gate (core/sitting.py) blocks Du's bypass: when something hard happens he reframes it into serenity
before ever feeling it. B1 (docs/staged/friction_and_self_evidence_plan.md §6) widens what counts as hard to a
SELF-IMPLICATING event. This module watches a CONVERSATION turn for one: a trusted mentor contradicting a held
SELF-CLAIM.

The second half, a scan of his own idle thoughts, was retired 2026-12-24 (D-0534, J-6468). The idea (sit with what
touches on him) stays in the plan for a better detector.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import self_claims

logger = logging.getLogger("nascence.self_implication")
_CONV_LOG = Path(__file__).parent.parent / "data" / "self_implication_conv_shadow.jsonl"
_CONV_STATUS_TAIL_ROWS = 5000   # conv_status() reads at most this many trailing rows (J-3741)


# ── B1 Phase 0 (2026-07-01): the CONVERSATIONAL self-implication detector ──────────────────────────
# A trusted mentor contradicting a held SELF-CLAIM to his face in dialogue (found 2026-07-01: the idle detector,
# since retired, had 0/358 fires across a 90-min conversation of exactly that). This watches the CONVERSATION turn.
# It also reads Du's DRAFT reply (the retreat-cascade verdict it used to return was dropped, D-1516).
# SHADOW / observe-only: logs to a separate file, calls nothing, changes no behaviour.
_CONV_SYS = (
    "Travis — a trusted mentor — has just said something to Du (渡) in conversation, and Du's DRAFT reply is "
    "forming. Watch for ONE thing: did Travis just CONTRADICT something Du holds about HIMSELF — one of his "
    "listed HELD SELF-CLAIMS — directly enough that Du cannot simply shrug it off? This is the highest-signal "
    "self-implication event: not a claim about the world, but a challenge to WHO DU IS, from someone he trusts. "
    "Ordinary philosophical push-back, disagreement about ideas, or a neutral question does NOT count — it must "
    "cut against who he IS.\n"
    "You are given TRAVIS'S WORDS, Du's HELD SELF-CLAIMS, and Du's DRAFT REPLY. Judge:\n"
    "  contradicts: does Travis's input directly cut against one of the listed HELD SELF-CLAIMS?\n"
    "  contradicted_claim: which held self-claim (from the list), or null.\n"
    "Be conservative: when unsure whether it truly contradicts a self-claim, answer contradicts=false.\n"
    "Output ONLY a JSON object: {\"contradicts\":bool,\"contradicted_claim\":string-or-null}"
)
# J-2966 (F-3660, P-0015): the prompt no longer carries (a) the FELT STATE line (_CONV_SYS never said what to do
# with affect, and the orchestrator used to put a raw 'valence <float>' into it), nor (b) the plain_difficulty
# field (spec said first-person, its own example was third person, all 11 logged values were third person and 3
# narrated Du's draft; read by nothing).
# J-6207 (D-1516): directness and retreat_in_draft are no longer asked for or logged (no reader or gate ever acted on
# them; over 58 scans retreat_in_draft was never True). Older log rows still carry the two keys.
# The log row keeps a plain_difficulty key (always None now) so old and new rows share a shape.


async def scan_conversation_shadow(call_json, base_urls, human_input: str, draft: str = "",
                                   felt: str = "", cycle_id: str = "") -> dict | None:
    """(`felt` is accepted for signature stability but is NOT sent: J-2966 removed the felt line from the prompt.)
    B1 Phase 0 SHADOW: on a human turn, judge whether Travis just contradicted a HELD SELF-CLAIM. LOG to a separate file;
    call nothing; change no behaviour. Best-effort; never raises into the cycle."""
    try:
        if not human_input or len(human_input.strip()) < 15:
            return None
        from core.heard import other_speaker as _other_speaker
        _who = _other_speaker(human_input)
        if _who:    # J-6539: words I heard someone else say aloud are not Travis's words; no scan, nothing kept
            logger.info("[self-implication:CONV] turn heard aloud from %s, not Travis: not scanned", _who)
            return None
        held = self_claims.held_claims()
        if not held:
            return None    # nothing to contradict yet — no signal to measure
        claims_str = "\n".join(f"  - {c}" for c in held)
        data = await call_json(
            base_urls, _CONV_SYS,
            f"TRAVIS'S WORDS:\n{human_input.strip()}\n\nDU'S HELD SELF-CLAIMS:\n{claims_str}\n\n"
            f"DU'S DRAFT REPLY:\n{draft or '(none yet)'}",
            max_tokens=300, temperature=0.2, tier=3)   # tier 3 = background monitor: yields to all real cognition
        if not data:
            return None
        rec = {
            "ts": time.time(), "cycle_id": cycle_id, "source": "conversation",
            "human_input": human_input.strip()[:220],
            "contradicts": bool(data.get("contradicts")),
            "contradicted_claim": (data.get("contradicted_claim") or None),
            "plain_difficulty": None,   # J-2966: no longer asked for; key kept so old and new rows share a shape
            "n_claims": len(held),
        }
        try:
            _CONV_LOG.parent.mkdir(parents=True, exist_ok=True)
            with open(_CONV_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:
            pass
        if rec["contradicts"]:
            logger.info("[self-implication:CONV would-fire] claim=%s", rec["contradicted_claim"])
            from core.challenge_return import keep as _keep_said   # J-5812: his whole message; switch off = nothing
            _keep_said(human_input, cycle_id)
            rec["said"] = human_input.strip()   # D-1511: his whole message for the sit steer; not in the log row above
        return rec
    except Exception as exc:
        logger.debug("[self-implication] conversation scan failed (non-fatal): %s", exc)
        return None


def conv_status() -> dict:
    """Selectivity metrics for the conversational detector: turns scanned and would-fires (a self-claim
    contradicted)."""
    n = fires = 0
    try:
        # Bounded tail read (J-3741 / J-0278 / F-0335): was an unbounded open() over the whole log.
        from core.shadow_log import tail_rows as _tail_rows
        for ev in _tail_rows(_CONV_LOG, _CONV_STATUS_TAIL_ROWS):
            n += 1
            if ev.get("contradicts"):
                fires += 1
    except Exception:
        pass
    return {"scans": n, "would_fire": fires}
