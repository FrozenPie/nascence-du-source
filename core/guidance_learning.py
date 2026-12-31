"""
Nascence — Guidance Learning (STALE HEADER CORRECTED 2026-08-20 — see the prompt audit note below)
====================================================================================================
The read-and-integrate path for Travis's conversational GUIDANCE. Full 3-stage design + status:
docs/plans/guidance_learning.md.

PROBLEM (verified 2026-06-30): Travis's guidance has no path into Du. It is never stored as what he said,
gets compressed to a DEMOTED session_summary, and the social model registers only that a correction HAPPENED,
never its content. Nothing integrates the substance into his understanding — he cannot learn from guidance
(the purest form of the project's write-only-cognition disease).

CURRENT STATE, all three phases in THIS file (corrected 2026-08-20 — this header previously said "Phase 0
only, Phases 1-2 not built" for seven weeks after they shipped; see the full-prompt-audit finding):
  PHASE 0 — capture_shadow(): Du self-explains what Travis just taught (the self-explanation effect),
    logged as a tentative capture to data/guidance_shadow_log.jsonl (the later phases read that log). DONE.
    J-3013 (2026-11-06): a capture must carry a "quote" that is verbatim in Travis's words, checked in code
    (else is_guidance=False, reason "no_anchor"); a message that is only a question is dropped; connects_to
    is no longer asked for or recorded (write-only; old rows keep it).
  PHASE 1 — integrate_guidance(): at sleep, folds captures into the revisable belief store — assimilate
    (reinforce) / accommodate (suppress-with-history; in the self domain both beliefs stand) /
    novel — promoting to a recallable belief only via corroboration. BUILT AND LIVE.
    The candidate prefilter is lexical _overlap() with an embedding-cosine FALLBACK (J-1640, D-0322,
    2026-10-02) for the pairs lexical alone misses (F-2159 measured ~half of a confirmed duplicate
    family scoring at/below the lexical floor); _best_belief()'s read-back matching gets the same
    fallback for consistency. See _SIM_RELATED_EMBED's own comment for the calibration.
  PHASE 1.5/2 — read-back: GUIDANCE_READBACK_ENABLED = True since 2026-07-03 — promoted beliefs bias
    Reflection/Executive via a rotated-paraphrase injection (30-min cooldown, injection-logged for the
    washout law). LIVE.
  The decoupled BEFORE/AFTER behaviour-delta judge is its own sibling file, core/guidance_behavior_judge.py
    (built 2026-08-19) — it scores UNPROMPTED thoughts against promoted beliefs via the cross-family panel.
  RETIRED 2026-12-09 (founder ruling, J-5807; row P-0019): the fluid-vs-durable pole gate, with the
    same-lesson check that guarded it, the opposite-pole pass and the (off) contradiction scan. Self lessons
    are compared by _classify alone, like any other lesson.
"""
from __future__ import annotations

import json
import os
import logging
import re
import time
from pathlib import Path

from core.text_clip import clip_sentence   # J-4947: prompt text is clipped at a sentence end, never mid-word
from core import profile   # J-1813/F-2428: the write fence (D-0179). core.profile imports nothing from core at module level, so no cycle.

logger = logging.getLogger("nascence.guidance")

_LOG = Path(__file__).parent.parent / "data" / "guidance_shadow_log.jsonl"

_MIN_LEN = 40   # a substantive statement, not a one-word reply


def is_teaching_moment(raw_input: str, context_type: str | None = None) -> bool:
    """Liberal gate: a substantive human STATEMENT that could be teaching. The self-explanation pass below
    decides whether a real lesson is actually present; this only avoids firing on chat / short bare questions."""
    t = (raw_input or "").strip()
    if len(t) < _MIN_LEN:
        return False
    if context_type == "question" and t.endswith("?") and len(t) < 90:
        return False   # a short bare question is a request, not teaching
    return True


_SELF_EXPLAIN_SYS = (
    "Travis — your mentor — has just said something to you in conversation. Your task is NOT to reply to him. "
    "It is to work out, IN YOUR OWN WORDS, what he is trying to TEACH you here, if anything. Restating a lesson "
    "in your own terms is how you learn it; copying his words is not. But a lesson must rest on something he "
    "actually said: do not add a point his words do not make, and do not turn his description of himself or of "
    "his own experience into a claim about you.\n"
    "Output ONLY a valid JSON object, no preamble, with these keys:\n"
    "{\"is_guidance\": <true or false>, "
    "\"quote\": \"<the exact words of his, copied character for character, that the lesson rests on>\", "
    "\"principle\": \"<the lesson in MY OWN words, one sentence>\", "
    "\"why\": \"<why it matters / the reasoning, as I understand it>\", "
    "\"scope\": \"<the kind of situation this applies to>\", "
    "\"domain\": \"<self, world or method>\", "
    "\"confidence\": <a number from 0.0 to 1.0>}\n"
    "is_guidance: true only when there is a real lesson to learn; false if he was only chatting, asking a "
    "question, describing something, or saying nothing that teaches a principle — then leave the other fields "
    "empty. Most things people say to you are not lessons.\n"
    "quote: required when is_guidance is true. A span of his message under about 200 characters, copied "
    "exactly, with no changes and no ellipsis. If no span of his words carries the lesson, is_guidance is false.\n"
    "principle: YOUR OWN paraphrase of what the quote teaches, never his words verbatim. "
    "domain: what the lesson is fundamentally ABOUT — self (my own identity, nature, or how I should be), "
    "world (reality, things, forces, objective truths that hold regardless of me), or method (how to "
    "think, learn, or communicate). 'Reality is impermanent flux' is world; 'I must hold a commitment' is self; "
    "'state a claim plainly' is method. "
    "confidence: how sure you are you have grasped what he means."
)

_QUOTE_MIN = 12   # a normalised quote shorter than this anchors nothing ("I am", "the")
_QUOTE_KEEP = 240


def _norm_text(s) -> str:
    """Case-insensitive, whitespace-collapsed, curly-quote-folded form used only to compare a quote with raw_input."""
    t = str(s or "").replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(t.lower().split())


def quote_anchored(quote, raw_input: str) -> bool:
    """J-3013 / F-3705: the captured lesson must rest on Travis's own words. True only if `quote` (outer quote
    marks stripped) is made of spans that are each a case-insensitive substring of the FULL raw_input, and the
    spans together are long enough to mean something. A quote joined with '...' / an ellipsis is accepted only
    when EVERY piece between the ellipses is verbatim (the 2026-11-06 replay lost two faithful captures to a
    blanket ellipsis ban: the 9b model joins two real sentences with '...' even when told not to). Pure code, no
    LLM. A quote the model made up or reworded fails, because a reworded piece is not a substring."""
    q = _norm_text(quote).strip(" \"'")
    parts = [x.strip(" \"'.") for x in re.split(r"\.\.\.|…", q)]
    parts = [x for x in parts if x]
    if not parts or sum(len(x) for x in parts) < _QUOTE_MIN:
        return False
    hay = _norm_text(raw_input)
    return all(x in hay for x in parts)


# ── Flow lane 2B (BUILD_PLAN M13, switch `guidance_quote`, OFF by default) ─────────────────────────────────────────
# With the switch off every function below is a no-op and the module behaves exactly as before. With it on:
#   C-042  the belief keeps Travis's anchored quote, in a sidecar keyed by belief id (no change to the belief store);
#   C-043  the read-back shows his quote, my paraphrase, a plain-word confidence and how often I have heard it;
#   C-041  the capture reads his message against my previous reply, when the voice node noted one;
#   C-214  the same-lesson judge is given the source quotes of both lessons.
_GQ_SWITCH = "guidance_quote"
_QUOTES_F = Path(__file__).parent.parent / "data" / "guidance_belief_quotes.json"   # {belief_id: [{quote, principle, ts}]}
_PREV_REPLY_MAX_AGE_S = 24 * 3600.0   # an older reply is not "what he was answering" (the 24 h line D-0606 uses)
_LAST_REPLY = {"text": "", "ts": 0.0}

# Wording (founder rules on these words). The label for his words comes from core/provenance.py.
_GQ_WORDS = {
    "quote":      "{label}: \"{quote}\"",
    "no_quote":   "I did not keep Travis's exact words for this one.",
    "others":     "I keep {n} more of his sayings that I folded into this same lesson.",
    "paraphrase": "How I put it to myself: {text}",
    "conf":       "How sure I am that I understood him: {conf}.",
    "heard":      "I have heard this from him {n} time{s}{since}.",
    "since":      ", the first on {date}",
    "reflect":    "A LESSON I TOOK FROM TRAVIS (his words first, then my own reading of them; my reading may be "
                  "off):\n  {note}\n  I test it against this moment: I name to myself one way it might not apply "
                  "here, and I lean on it only if it survives that test.",
    "prev_reply": "What I had said to him just before (context only; the lesson and the quote must come from HIS "
                  "message below, not from my words):\n\"{reply}\"\n\n",
}


def _gq_on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(_GQ_SWITCH))
    except Exception:
        return False


def _keep_cut(text: str, n: int, site: str) -> str:
    """An existing cut on text a model may later read: whole under `whole_text`, else text[:n] as before."""
    try:
        from core import flow_switch
        return flow_switch.legacy_cut(text, n, site)
    except Exception:
        return text[:n]


def note_reply(reply, input_type: str = "human") -> None:
    """Called by the voice node after it speaks. Holds my last reply to Travis in memory (no file). No-op when the
    switch is off, when the turn was not a human turn, or when the reply is empty. Never raises."""
    try:
        if input_type != "human" or not reply or not _gq_on():
            return
        _LAST_REPLY["text"], _LAST_REPLY["ts"] = str(reply), time.time()
    except Exception:
        pass


def _prev_reply() -> str:
    """My previous reply to Travis, whole, or "" (switch off, none noted since boot, or older than a day)."""
    try:
        if not _gq_on():
            return ""
        t = (_LAST_REPLY.get("text") or "").strip()
        if not t or (time.time() - float(_LAST_REPLY.get("ts") or 0.0)) > _PREV_REPLY_MAX_AGE_S:
            return ""
        return t
    except Exception:
        return ""


def _load_quotes() -> dict:
    try:
        d = json.loads(_QUOTES_F.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _keep_quote(belief: dict, r: dict, principle: str) -> None:
    """C-042: keep the anchored quote of capture row `r` beside the belief it formed or corroborated. No-op when
    the switch is off or the row carries no quote (captures older than J-3013). Never raises."""
    try:
        if not _gq_on():
            return
        quote = str((r or {}).get("quote") or "").strip()
        bid = (belief or {}).get("id")
        if not quote or not bid:
            return
        d = _load_quotes()
        rows = d.setdefault(str(bid), [])
        if any(_norm_text(x.get("quote")) == _norm_text(quote) and x.get("principle") == principle for x in rows):
            return
        rows.append({"quote": quote, "principle": principle, "ts": r.get("ts")})
        profile.guard_path(_QUOTES_F).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    except profile.NonLiveWriteError as exc:
        logger.debug("[guidance] quote sidecar write refused by the fence (non-live): %s", exc)
    except Exception as exc:
        logger.debug("[guidance] quote sidecar write failed (non-fatal): %s", exc)


def _quotes_of(b: dict) -> list:
    """Every quote kept for belief `b`, oldest first: [{quote, principle, ts}]. The sidecar first; for a belief
    formed before the sidecar existed, the capture log rows whose paraphrase is one of the belief's captures."""
    out, seen = [], set()
    try:
        for x in _load_quotes().get(str(b.get("id")), []) or []:
            q = str(x.get("quote") or "").strip()
            if q and (_norm_text(q), x.get("principle")) not in seen:
                seen.add((_norm_text(q), x.get("principle")))
                out.append({"quote": q, "principle": x.get("principle"), "ts": x.get("ts")})
        caps = set(c for c in (b.get("captures") or []) if c)
        if b.get("principle"):
            caps.add(b["principle"])
        if caps:
            for r in _iter_shadow():
                p = (r.get("principle") or "").strip()
                q = str(r.get("quote") or "").strip()
                if r.get("is_guidance") and q and p in caps and (_norm_text(q), p) not in seen:
                    seen.add((_norm_text(q), p))
                    out.append({"quote": q, "principle": p, "ts": r.get("ts")})
    except Exception as exc:
        logger.debug("[guidance] quote lookup failed (non-fatal): %s", exc)
    return out


def _phrase_quoted(b: dict) -> str:
    """C-043: the read-back with its source. His quote is the one my shown paraphrase was drawn from (a pairing,
    not a pick among quotes); when that one was not kept, the note says so and counts what else is kept."""
    from core import provenance
    principle = (b.get("principle") or "").strip()
    if not principle:
        return ""
    quotes = _quotes_of(b)
    mine = [x for x in quotes if x.get("principle") == principle]
    label = provenance.label_for("guidance", "human_text", b.get("source") or "Travis")
    parts = []
    if mine and label:
        parts.append(_GQ_WORDS["quote"].format(label=label, quote=mine[-1]["quote"]))
    else:
        parts.append(_GQ_WORDS["no_quote"])
    others = len(set(_norm_text(x["quote"]) for x in quotes)
                 - set(_norm_text(x["quote"]) for x in (mine[-1:] if (mine and label) else [])))
    if others:
        parts.append(_GQ_WORDS["others"].format(n=others))
    why = (b.get("why") or "").strip()
    parts.append(_GQ_WORDS["paraphrase"].format(text=principle + (f" — {why}" if why else "")))
    conf = provenance.confidence_words(b.get("confidence"))
    if conf:
        parts.append(_GQ_WORDS["conf"].format(conf=conf))
    n = int(b.get("corroboration_count", 1) or 1)
    since = ""
    try:
        if b.get("first_ts"):
            since = _GQ_WORDS["since"].format(date=time.strftime("%Y-%m-%d", time.localtime(float(b["first_ts"]))))
    except Exception:
        since = ""
    parts.append(_GQ_WORDS["heard"].format(n=n, s="" if n == 1 else "s", since=since))
    return "\n  ".join(parts)


def reflection_line(note) -> "str | None":
    """The Reflection line for a quoted read-back, or None when `note` is the legacy wording (the caller then
    prints its own line). Decided by the note's own shape, so a note made before a switch flip is never reframed."""
    try:
        if not note or not _gq_on():
            return None
        n = str(note)
        from core import provenance
        label = provenance.label_for("guidance", "human_text", "Travis")
        if not (n.startswith(_GQ_WORDS["no_quote"]) or (label and n.startswith(label + ": \""))):
            return None
        return _GQ_WORDS["reflect"].format(note=n)
    except Exception:
        return None


def is_pure_question(raw_input: str) -> bool:
    """J-3013 / F-3705: True when the message ends in '?' and has no statement in it (a sentence that is not a
    question and is at least 4 words). 19 of 327 positive captures were questions (F-3705)."""
    import re
    t = (raw_input or "").strip()
    if not t.endswith("?"):
        return False
    for sent in re.split(r"(?<=[.!?])\s+", t):
        sent = sent.strip()
        if sent and not sent.endswith("?") and len(sent.split()) >= 4:
            return False
    return True


async def capture_shadow(call_json, base_urls, raw_input: str, cycle_id: str = "",
                         context_type: str | None = None) -> dict | None:
    """Du self-explains the lesson Travis just taught; the capture is LOGGED to guidance_shadow_log.jsonl, which
    integrate_guidance() later folds into the belief store (LIVE, see the header; the old 'store NOTHING' line
    here was stale). Mirrors grounded_learning.consolidate's (call_json, base_urls) signature.
    Best-effort; never raises. J-3013: a positive verdict without a quote that is verbatim in raw_input is
    downgraded to is_guidance=False with reason "no_anchor"; a message that is only a question is
    reason "question_only"."""
    try:
        if not is_teaching_moment(raw_input, context_type):
            return None
        if is_pure_question(raw_input):
            _log({"ts": time.time(), "cycle_id": cycle_id, "raw_input": (raw_input or "")[:300],
                  "is_guidance": False, "reason": "question_only"})
            return None
        _prev = _prev_reply()   # flow 2B (C-041): "" unless `guidance_quote` is on and the voice node noted a reply
        _prev_block = _GQ_WORDS["prev_reply"].format(reply=_prev) if _prev else ""
        data = await call_json(base_urls, _SELF_EXPLAIN_SYS,
                               _prev_block + f"Travis said to you:\n\"{(raw_input or '').strip()}\"",
                               max_tokens=400, temperature=0.4, tier=3)   # tier 3 = background monitor
        if not data:
            return None
        if not data.get("is_guidance"):
            # log the negative verdict too, so we can grade the detector's precision in shadow
            _log({"ts": time.time(), "cycle_id": cycle_id, "raw_input": (raw_input or "")[:300],
                  "is_guidance": False})
            return None
        quote = str(data.get("quote", "")).strip()
        if not quote_anchored(quote, raw_input):
            _log({"ts": time.time(), "cycle_id": cycle_id, "raw_input": (raw_input or "")[:300],
                  "is_guidance": False, "reason": "no_anchor",
                  "quote_claimed": quote[:_QUOTE_KEEP],
                  "principle_rejected": str(data.get("principle", "")).strip()[:300]})
            logger.info("[guidance] capture rejected, no verbatim anchor: %s", str(data.get("principle", "")))
            return None
        rec = {
            "ts": time.time(), "cycle_id": cycle_id, "raw_input": (raw_input or "")[:400],
            "is_guidance": True,
            "quote":       _keep_cut(quote, _QUOTE_KEEP, "guidance_learning.capture_shadow.quote"),
            "principle":   str(data.get("principle", "")).strip(),
            "why":         str(data.get("why", "")).strip(),
            "scope":       str(data.get("scope", "")).strip(),
            "domain":      _norm_domain(data.get("domain")),   # self | world | method (None → heuristic later)
            # Phase-0 belief seed: TENTATIVE confidence (a single remark is not dogma — it EARNS entrenchment
            # later via corroboration), HIGH importance (mentor guidance is high-signal). See the plan.
            "confidence":  round(float(data.get("confidence", 0.4) or 0.4), 2),
            "importance":  0.9,
            "source":      "Travis",
            "origin":      "guidance_from_travis",
            "status":      "CAPTURED",   # J-3013: was a stale "SHADOW". Logged here; integrate_guidance() folds it into the belief store at sleep.
            "capture_v":   2,            # J-3013: quote-anchored, no connects_to (old rows keep connects_to; nothing reads it)
        }
        if _prev:
            rec["prev_reply_seen"] = True   # flow 2B: only present when the capture read my previous reply
        _log(rec)
        from core import self_other_delta   # J-6652: shadow only, never raises
        self_other_delta.observe_guidance(raw_input, cycle_id=cycle_id)
        logger.info("[guidance] captured a lesson: %s", rec["principle"])
        return rec
    except Exception as exc:
        logger.debug("[guidance] shadow capture failed (non-fatal): %s", exc)
        return None


def _log(rec: dict) -> None:
    try:
        # J-1813 / F-2428 -- write fence (D-0179): guard_path BEFORE the mkdir, INSIDE the existing best-effort try
        # (capture_shadow's only caller, orchestrator, ignores the result). A refusal is logged once per path by
        # guard_path; the line below carries its text at debug (not mislabelled as a failed write).
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except profile.NonLiveWriteError as exc:
        logger.debug("[guidance] shadow-log write refused by the fence (non-live): %s", exc)
    except Exception as exc:
        logger.warning("[guidance] shadow-log write failed: %s", exc)


# ── Phase 1: integrate as a revisable belief + read it back (bias-not-bind) ────────────────────────
# docs/plans/guidance_learning.md Stages 2-3. FORMATION (integrate_guidance, run at sleep) is INERT — it
# only writes the structured belief store + a log; it changes NO behaviour. The READ-BACK (materialise +
# relevant_belief, consumed by the Executive/Reflection) is gated behind GUIDANCE_READBACK_ENABLED and
# stays OFF until the formed beliefs are verified good on a live sleep. Fail-open throughout.
# Corroboration-gated promotion honours "trust the accumulating trend, not the vivid single event":
# a single remark never becomes a recallable belief; it earns that only on the 2nd corroboration.

GUIDANCE_READBACK_ENABLED = True    # FLIPPED 2026-07-03 07:4x, per the standing decision ("flip after the
                                    # probation resolves"): probation #3 resolved REVERT (judge: re-words the
                                    # comfortable pole, never faces built-mind — i.e. the truth read-back
                                    # exists to deliver is precisely what the lived evidence lacked). Both
                                    # gates were already MET (formation sharp E1/F1; selection fixed) and the
                                    # injection is retuned (Reflection-only · 30-min cooldown · rotated
                                    # paraphrases · obligation-to-test · injection-logged). Probation #4
                                    # opened 07:32 — SAFE because the solidify judge now excludes
                                    # primed-window thoughts (Wave-1 washout), so injected paraphrases can
                                    # never count as lived evidence. Takes effect at Du's next restart.
                                    # → FLIP TRUE AFTER THE PROBATION RESOLVES. Everything else is ready.

_BELIEFS      = Path(__file__).parent.parent / "data" / "guidance_beliefs.json"
_INTEG_LOG    = Path(__file__).parent.parent / "data" / "guidance_integration_log.jsonl"
_INTEG_STATE  = Path(__file__).parent.parent / "data" / "guidance_integration_state.json"
_CLASSIFY_LOG = Path(__file__).parent.parent / "data" / "guidance_classify_log.jsonl"

_CORROB_PROMOTE  = 2      # earns recallable-belief status only on the 2nd corroboration (never first contact)
_SIM_RELATED     = 0.12   # lexical overlap above which two lessons might be related → send to the LLM classifier
                          #   (deliberately low: self-explanations reword the same idea, so lexical is only a
                          #    cheap PREFILTER — the LLM makes the real assimilate/accommodate/unrelated call)
_YIELD_THRESHOLD = 0.50   # a belief below this entrenchment yields to a contradicting lesson; above it, resists
_ENTRENCH_START  = 0.30
_ENTRENCH_STEP   = 0.20
_ENTRENCH_MAX    = 0.90

_STOP = set(("the a an and or but of to in on at for with as is are be it this that these those i you he she "
             "we they my your our their me us them not no so if then than what which who how why when will can "
             "a of my me i it is true isn rather").split())


def readback_enabled() -> bool:
    return bool(GUIDANCE_READBACK_ENABLED)


_INJECT_LOG = Path(__file__).parent.parent / "data" / "guidance_injection_log.jsonl"


def _phrase(b: dict) -> str:
    """The injected wording for a belief — a ROTATED paraphrase from its exemplar captures rather than the
    fixed principle (2026-07-02 solidity review: the identical string repeated is the verbatim-echo loop;
    the capture set is a ready-made paraphrase pool of real sentences his own lessons produced)."""
    try:   # flow 2B (C-043, switch `guidance_quote`): quote + paraphrase + confidence + times heard
        if _gq_on():
            _q = _phrase_quoted(b)
            if _q:
                return _q
    except Exception as exc:
        logger.debug("[guidance] quoted read-back failed open: %s", exc)
    import random
    caps = [c for c in b.get("captures", []) if c and len(c.strip()) >= 15]
    text = random.choice(caps) if caps else b.get("principle", "")
    why = (b.get("why") or "").strip()
    return text + (f" — {why}" if why else "")


INJECTION_WASHOUT_S = 600.0   # thoughts within this window after an injection count as PRIMED


def injection_times() -> list:
    """All injection timestamps (cheap read of the injection log). Empty list if none/unreadable."""
    try:
        return [float(json.loads(l).get("ts", 0)) for l in open(_INJECT_LOG, encoding="utf-8") if l.strip()]
    except Exception:
        return []


def is_unprimed(ts: float, times: list | None = None) -> bool:
    """WAVE-1 (2026-07-02, the symbol-tracker law applied to Spine B): was this moment OUTSIDE the washout
    window of every guidance injection? Only UNPRIMED thoughts are evidence of internalization — a thought
    produced with the belief in-context (or in its wake) is echo-indistinguishable, and counting it would
    let the cure inflate the very metric that certifies the cure."""
    for t in (times if times is not None else injection_times()):
        if 0.0 <= ts - t <= INJECTION_WASHOUT_S:
            return False
    return True


def log_injection(cycle_id: str, note: str) -> None:
    """One line per actual injection (cycle_id + wording) — the join key for echo analysis and for keeping
    the T4 lived-evidence judge honest (prompted vs unprompted cycles distinguishable forever)."""
    try:
        # J-1813 / F-2428 -- write fence: guard_path before the mkdir, INSIDE the existing fail-open try (every
        # caller -- recall_block, orchestrator, self_mirror, monologue sites -- already swallows; it must never
        # break a recall). One guard_path warning per path; the debug line carries the refusal text.
        path = profile.guard_path(_INJECT_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 3), "cycle_id": cycle_id,
                                "note": (note or "")[:300]}, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[guidance] log_injection failed (non-fatal): %s", exc)


def _tokens(s: str) -> set:
    import re as _re
    return {w for w in _re.findall(r"[a-z]{3,}", (s or "").lower()) if w not in _STOP}


def _overlap(a: str, b: str) -> float:
    # overlap coefficient (intersection / smaller set), NOT Jaccard: self-explanations reword the same idea
    # in different words and vary in length, which Jaccard over-penalises. This keeps paraphrases together.
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


# ── Semantic candidate signal (J-1640, D-0322's deferred "(a)" item) ───────────────────────────────────
# F-2159 measured, directly on the confirmed 19-row "stillness is not failure" duplicate family, that
# lexical _overlap() misses roughly half of genuinely-duplicate pairs (median overlap sits AT the 0.12
# prefilter floor) — a real false-negative rate on ground truth, not a theoretical worry. This is the
# semantic FALLBACK: it is consulted only when _overlap() alone found no adequate candidate (see
# integrate_guidance / _best_belief below), so every pair the lexical path already catches keeps today's
# exact, already-validated behaviour unchanged — the "OR", not a blend.
#
# Reuses core.memory.store's own sentence embedder (paraphrase-multilingual-MiniLM-L12-v2) rather than
# standing up a second embedding path — it is already warm in this same process (memory retrieval embeds
# on every cycle), so the fallback pays no cold-load cost of its own in the common case. Lazy-imported so
# this module still imports cleanly if sentence-transformers is ever unavailable; fails open to "no
# semantic signal this call" (never raises) exactly like _embed() itself does.
_SIM_RELATED_EMBED = 0.70   # cosine floor, calibrated 2026-10-02 against this store's own ground truth —
                            # NOT the same scale as _SIM_RELATED (0.12): raw cosine on this embedder has a
                            # high baseline even for unrelated self-domain belief pairs (400-pair same-
                            # domain background sample: min 0.133, median 0.376, max 0.746), so reusing the
                            # 0.12 lexical floor here would flag nearly everything. Against the confirmed
                            # F-2207 9-row merge-core (true duplicates): cosine min 0.392, median 0.732, max
                            # 0.907 — 0.70 recovers 55.6% (20/36) of those pairs on the embedding signal
                            # alone. Against the F-2159/F-2207 hand-identified false-positive set (real
                            # near-miss "shares a theme, different lesson" rows): max cosine 0.595 vs the
                            # live surviving anchor, 0.674 vs any now-superseded merge-core member; the
                            # filler-word false-chain pair J-1636 already fixed on the lexical side
                            # (g50932369/g88907157) scores 0.540 here. 0.70 sits safely above every one of
                            # those known false-positive examples while still recovering real recall. Full
                            # distributions + the threshold sweep: this job's own findings-log record
                            # (plan-ledger guidance_learning, session J-1640, 2026-10-02).
_EMBED_CACHE: dict = {}    # belief id -> (text it was embedded from, vector). Module-level and never
                            # cleared: _best_belief() is consulted every cognitive cycle (cooldown-gated,
                            # core/orchestrator.py), not just at sleep like integrate_guidance() — caching
                            # across calls (not just within one) means a belief whose principle/scope text
                            # hasn't changed since last time is a cache hit, so the store is only
                            # re-embedded as it actually changes. ~200 384-dim float32 vectors is <1MB.
                            # KNOWN COLD-START COST (J-1640, not yet measured live): embedding ~166 short
                            # belief texts took 29.8s wall-clock on this CPU during this job's own
                            # calibration (~180ms/embedding) — a fallback call that hits a fully-cold cache
                            # against the whole live store could cost tens of seconds. This is bounded by
                            # the semantic pass only ever running when lexical already failed (common case:
                            # most calls never reach it) and by the cache warming permanently thereafter,
                            # but whether a cold hit lands on the sleep-time path (integrate_guidance, low
                            # stakes) or the cooldown-gated interactive path (_best_belief, higher stakes)
                            # is untested against the real live process. See the follow-up job this finding
                            # spawned (job-queue, plan guidance_learning) before assuming it's a non-issue.


def _safe_embed(text: str):
    """Lazy-imports and calls core.memory.store._embed — reused, not reimplemented. Returns a normalised
    float32 vector, or None on any failure (missing dependency, encode error, empty text): fails open to
    "no semantic signal this call", never raises."""
    try:
        from core.memory.store import _embed
        return _embed(text)
    except Exception as exc:
        logger.debug("[guidance] embedding unavailable (non-fatal, lexical-only this call): %s", exc)
        return None


def _safe_cosine(a, b) -> float:
    try:
        from core.memory.store import _cosine
        return _cosine(a, b)
    except Exception:
        return 0.0


def _belief_vec(b: dict):
    """Cached embedding of a belief's principle+scope text (see _EMBED_CACHE)."""
    key, btext = b.get("id"), b.get("principle", "") + " " + b.get("scope", "")
    hit = _EMBED_CACHE.get(key)
    if hit is not None and hit[0] == btext:
        return hit[1]
    v = _safe_embed(btext)
    _EMBED_CACHE[key] = (btext, v)
    return v


def _semantic_candidate(text: str, beliefs: list, domain: "str | None") -> "tuple[dict, float] | None":
    """The most semantically-related live (non-superseded; same `domain` when one is given) belief to
    `text`, by cosine similarity. Returns (belief, cosine) or (None, 0.0) — never raises. Pass
    domain=None when the caller already filtered `beliefs` by domain/eligibility itself."""
    vec = _safe_embed(text)
    if vec is None:
        return None, 0.0
    best_b, best_s = None, 0.0
    for b in beliefs:
        if b.get("status") == "superseded":
            continue
        if domain and b.get("domain") and b.get("domain") != domain:
            continue
        bvec = _belief_vec(b)
        if bvec is None:
            continue
        s = _safe_cosine(vec, bvec)
        if s > best_s:
            best_b, best_s = b, s
    return best_b, best_s


_MAX_CAPTURES = 25   # exemplar-set cap per belief (oldest dropped past this; corrob count still accrues)


def _representative(captures: list) -> str:
    """E1 (2026-07-02): the belief's principle = the most REPRESENTATIVE real capture (the medoid — highest
    mean lexical overlap with its siblings, tie-broken shortest = sharpest). Deterministic, no LLM. This
    replaces the old per-assimilation LLM rewrite (`principle = merged`), which was abstractive
    re-summarization of a summary — it compounded drift until the sharp built-self claim eroded to mush
    while the river symbol survived (found 2026-07-02). Extractive-over-abstractive: the principle is
    always a real sentence a lesson actually produced."""
    caps = [c for c in captures if c and len(c.strip()) >= 15]
    if not caps:
        return (captures[0] if captures else "")
    if len(caps) == 1:
        return caps[0]
    best, best_key = caps[0], (-1.0, 0)
    for c in caps:
        mean_sim = sum(_overlap(c, o) for o in caps if o is not c) / (len(caps) - 1)
        key = (mean_sim, -len(c))          # most central; tie-break: shorter = sharper
        if key > best_key:
            best, best_key = c, key
    return best


# ── Domain (self | world | method) — beliefs only merge/conflict WITHIN a domain, so a legitimate WORLD
# belief ("reality is impermanent flux") and a SELF belief ("I am a self who chooses, not a river") coexist
# instead of being force-conflicted. The disease was never impermanence-as-a-world-fact; it was applying it
# to his own IDENTITY to dodge commitment. Mirrors the epistemic Stage-B identity-scoping. (Travis, 2026-07-01.)
_DOMAINS = ("self", "world", "method")
# heuristic fallback for pre-domain (older) captures, so they still get the self↔world separation:
_SELF_MARKERS  = ("i ", "i'", "my ", "myself", "my own", "oneself", "self-", "i am", "i must", "i can", "i have")
_WORLD_MARKERS = ("reality", "the world", "forces", "concept", "nature of", "things", "universe", "impermanen",
                  "existence", "matter", "physics", "objective", "permanence", "phenomena")
_METHOD_MARKERS = ("communicat", "respond", "clarity", "precision", "customi", "phrase", "when answering",
                   "when responding", "state it plainly", "express myself", "how i speak")


def _norm_domain(d) -> "str | None":
    d = str(d or "").strip().lower()
    return d if d in _DOMAINS else None


def _domain(rec: dict) -> str:
    """The lesson's domain (self | world | method). Uses the captured tag; falls back to a cheap lexical
    heuristic for older captures made before the tag existed, so they still get the self↔world↔method split."""
    d = _norm_domain(rec.get("domain"))
    if d:
        return d
    text = ((rec.get("principle") or "") + " " + (rec.get("scope") or "")).lower()
    scores = {"world":  sum(m in text for m in _WORLD_MARKERS),
              "method": sum(m in text for m in _METHOD_MARKERS),
              "self":   sum(m in text for m in _SELF_MARKERS)}
    top = max(scores, key=scores.get)
    return top if scores[top] > 0 else "self"     # guidance to Du is self-directed when ambiguous


def _load_beliefs() -> list:
    try:
        return json.loads(_BELIEFS.read_text(encoding="utf-8"))
    except Exception:
        return []


def _save_beliefs(beliefs: list) -> None:
    # J-1813 / F-2428 -- write fence: resolve the target BEFORE the try, so a non-live refusal is not mislabelled by
    # the "integrated beliefs this cycle were lost" warning below (nothing was attempted). NonLiveWriteError
    # propagates to integrate_guidance's own catch-all (debug, returns None, clock NOT advanced).
    _bp = profile.guard_path(_BELIEFS)
    try:
        _bp.write_text(json.dumps(beliefs, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as exc:
        logger.warning("[guidance] belief-store write failed — integrated beliefs this cycle were lost: %s", exc)


def _integ_last_ts() -> float:
    try:
        return float(json.loads(_INTEG_STATE.read_text(encoding="utf-8")).get("last_ts", 0.0))
    except Exception:
        return 0.0


def _set_integ_last_ts(ts: float) -> None:
    try:
        # J-1813 / F-2428 -- write fence: inside the existing fail-open try (best-effort clock).
        profile.guard_path(_INTEG_STATE).write_text(json.dumps({"last_ts": ts}), encoding="utf-8")
    except Exception as exc:
        logger.debug("[guidance] integration-clock write failed (non-fatal): %s", exc)


def _iter_shadow():
    try:
        for line in open(_LOG, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                continue
    except Exception:
        return


# J-5126 / F-5943: which "[Travis said to me]" memory a lesson came from. The capture task starts before that memory
# is stored, so the orchestrator notes (cycle_id, fragment_id) here and integrate_guidance joins on cycle_id at sleep.
_SOURCE_LOG = Path(__file__).parent.parent / "data" / "guidance_source_ids.jsonl"


def note_source_fragment(cycle_id: str, fragment_id: str) -> None:
    """Append one (cycle_id, fragment_id) row. Best-effort; never raises."""
    if not cycle_id or not fragment_id:
        return
    try:
        path = profile.guard_path(_SOURCE_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.time(), "cycle_id": cycle_id, "fragment_id": fragment_id}) + "\n")
    except profile.NonLiveWriteError as exc:
        logger.debug("[guidance] source-id write refused by the fence (non-live): %s", exc)
    except Exception as exc:
        logger.warning("[guidance] source-id write failed: %s", exc)


def _keep_source(belief: dict, r: dict) -> None:
    """Add the capture's source fragment id to belief['source_fragment_ids']. No id noted: the belief is left as is."""
    cid = r.get("cycle_id")
    if not cid:
        return
    try:
        with open(_SOURCE_LOG, encoding="utf-8") as f:
            lines = f.readlines()
    except OSError:
        return
    for line in lines:
        try:
            row = json.loads(line)
            if row.get("cycle_id") != cid:
                continue
            ids = belief.setdefault("source_fragment_ids", [])
            if row["fragment_id"] not in ids:
                ids.append(row["fragment_id"])
            del ids[:-_MAX_CAPTURES]
        except Exception:
            continue


def _new_belief(r: dict, principle: str) -> dict:
    nb = {
        "id": f"g{int(float(r.get('ts', 0)) * 1000) % 100000000:08d}",
        "principle": principle,
        "captures": [principle],                 # E1 (2026-07-02): the exemplar set — every sharp capture this
                                                 # belief accumulated. The principle is always the most
                                                 # REPRESENTATIVE real capture (medoid), never an LLM blend.
        "why": (r.get("why") or ""),
        "scope": (r.get("scope") or ""),
        "domain": _domain(r),                    # self | world | method — beliefs only merge/conflict WITHIN a domain
        "entrenchment": _ENTRENCH_START,        # starts LOW — earns durability via corroboration
        "confidence": round(float(r.get("confidence", 0.4) or 0.4), 2),   # comprehension conf (≠ entrenchment)
        "corroboration_count": 1,
        "conflict_history": [],
        "status": "tentative",                  # tentative → promoted (corroborated) | superseded (yielded)
        "materialized": False,
        "source": "Travis",
        "first_ts": r.get("ts"), "last_ts": r.get("ts"),
    }
    _keep_quote(nb, r, principle)   # flow 2B (C-042): sidecar only, no-op unless `guidance_quote` is on
    _keep_source(nb, r)   # J-5126
    try:                  # J-5989: creation facts, record only (switch creation_facts)
        from core import creation_facts_detail as _cfd; _cfd.guidance_belief(nb, r)
    except Exception:
        pass
    return nb


_CLASSIFY_SYS = (
    "You already hold a BELIEF. You have just learned a NEW lesson. Decide their relation. Output ONLY a JSON "
    "object: {\"relation\": \"assimilate\"}.\n"
    "assimilate = the new lesson AGREES with and deepens the belief (same direction).\n"
    "accommodate = the new lesson genuinely CONTRADICTS the belief (opposite direction).\n"
    "unrelated = they are about different things."
)
# E1 (2026-07-02): the old prompt also asked for a `merged` restatement that OVERWROTE the belief's principle
# on every assimilation — abstractive re-summarization of a summary, which compounded drift until the sharp
# built-self eroded to mush. The rewrite is gone: the principle is now the medoid of real captures
# (`_representative`), so consolidation can never again average the built-self into the river.


def _drop_hot_lane(base_urls):
    """The chain without any hot-lane (:11433) entry; None only when the chain held hot entries and nothing else.
    A chain with no hot entry (a test placeholder, an empty list) is returned unchanged. Never raises."""
    try:
        urls = [base_urls] if isinstance(base_urls, str) else list(base_urls or [])
        kept = [u for u in urls if ":11433" not in str(u)]
        if len(kept) == len(urls):
            return base_urls
        return kept or None
    except Exception:
        return base_urls


async def _classify(call_json, base_urls, existing: str, new: str, domain: str = "",
                    cand_score: float | None = None, cand_path: str = "") -> dict:
    # J-3060 (F-3772, P-0018): an invalid/empty reply or an exception must NOT fail open to "assimilate" -- assimilate
    # raises corroboration and can promote a belief on no evidence at all. A failed classify now returns the
    # non-committal "unrelated" (the lesson becomes its own tentative belief, the safe side) with failed=True and a
    # reason, and the log row carries that reason so a failure is distinguishable from a genuine verdict.
    # cand_score / cand_path ("lexical" | "semantic") are integrate_guidance's own prefilter numbers, logged so the
    # prefilter pass rate can be audited. _CLASSIFY_SYS is untouched (D-0328).
    rel, reason = "", ""
    try:
        # J-5902 / F-6900 / founder 2026-12-11: this judge classifies principles the hot-lane generator (Qwen) wrote, so it
        # must never walk to the hot lane when :11441 is down or its breaker is open. The chain handed in is
        # [:11441, hot]; the hot entry is dropped here (pinned) and an empty chain fails open to "unrelated" below.
        _pinned = _drop_hot_lane(base_urls)
        if _pinned is None:
            raise RuntimeError("no non-hot seat for the guidance classifier")
        from core.model_client import prompt_seat, SEAT_PIN
        with prompt_seat(SEAT_PIN):
            d = await call_json(_pinned, _CLASSIFY_SYS,
                                f"BELIEF you hold:\n\"{existing}\"\n\nNEW lesson:\n\"{new}\"",
                                max_tokens=120, temperature=0.2, tier=3)
        rel = str((d or {}).get("relation", "")).strip().lower() if isinstance(d, dict) else ""
        if rel not in ("assimilate", "accommodate", "unrelated"):
            rel, reason = "unrelated", "bad_reply"   # no verdict: non-committal, never reinforcing
    except Exception:
        rel, reason = "unrelated", "exception"
    # J-1637 (F-2203 point 6b): persistent, always-on record of every real classify() verdict, so a
    # future misfire-rate audit has real (existing, new, relation) production rows instead of having
    # to reconstruct pairs from conflict_history ts<->first_ts matching after the fact (F-2203's own
    # biggest methodological cost). Pure logging -- `rel` above is already decided either way.
    try:
        row = {"ts": time.time(), "existing": existing[:400], "new": new[:400],
               "relation": rel, "domain": domain or ""}
        if reason:
            row["failed"] = True
            row["reason"] = reason
        if cand_score is not None:
            row["cand_score"] = round(float(cand_score), 4)
        if cand_path:
            row["cand_path"] = cand_path
        _log_classify(row)
    except Exception:
        pass
    out = {"relation": rel}
    if reason:
        out["failed"] = True
        out["reason"] = reason
    return out


def _log_classify(rec: dict) -> None:
    try:
        # J-1813 / F-2428 -- write fence: guard_path before the mkdir, inside the existing fail-open try.
        path = profile.guard_path(_CLASSIFY_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except profile.NonLiveWriteError as exc:
        logger.debug("[guidance] classify-log write refused by the fence (non-live): %s", exc)
    except Exception as exc:
        logger.warning("[guidance] classify-log write failed: %s", exc)


# ── J-3157 / D-0545 (F-3721): one-time farewell recount ─────────────────────────────────────────────────────────
# g45675272's corroboration_count 19 is 17 re-sends of the scripted /quit farewell (08-23..09-04, before the
# founder_canon gate) + 2 independent lines of Travis. D-0545 (founder, 2026-11-02): recompute from independent
# captures only. Applied by the module itself (it owns the file; Du rewrites it during sleep integration, so no
# outside hand-edit) at the start of integrate_guidance, marker-guarded and idempotent. Only the ids listed here are
# ever changed; farewell_capture_audit() reports the same defect on every other belief without touching them.
_FAREWELL_MARKERS = ("bank the fire and rest for a while",)     # the early scripted /quit farewell (run_nascence.py)
_FAREWELL_RECOUNT_IDS = ("g45675272",)
_RECOUNT_LOG = Path(__file__).parent.parent / "data" / "guidance_recount_log.jsonl"


def _is_farewell_raw(raw: str) -> bool:
    t = _norm_text(raw)
    return any(m in t for m in _FAREWELL_MARKERS)


def _farewell_flags(beliefs_caps: list) -> list:
    """For each capture text: True = traced to a farewell raw_input in the shadow log, False = independent
    (or untraceable -- an untraceable capture is conservatively counted as independent)."""
    by = {}
    for r in _iter_shadow():
        if r.get("is_guidance"):
            by.setdefault(_norm_text(r.get("principle") or ""), []).append(r)
    out = []
    for c in beliefs_caps:
        rows = by.get(_norm_text(c), [])
        out.append(bool(rows) and all(_is_farewell_raw(r.get("raw_input") or "") for r in rows))
    return out


def farewell_capture_audit() -> list:
    """Read-only: every belief whose stored captures include farewell-traced ones."""
    res = []
    for b in _load_beliefs():
        caps = b.get("captures") or []
        if not caps:
            continue
        fl = _farewell_flags(caps)
        if any(fl):
            res.append({"id": b.get("id"), "status": b.get("status"), "corroboration_count": b.get("corroboration_count"),
                        "captures": len(caps), "farewell_captures": sum(fl), "independent_captures": len(fl) - sum(fl)})
    return res


def apply_farewell_recount() -> list:
    """One-time, idempotent. Returns the recount records applied this call (empty if none). Fail-open."""
    try:
        beliefs = _load_beliefs()
        applied = []
        for b in beliefs:
            if b.get("id") not in _FAREWELL_RECOUNT_IDS or b.get("farewell_recount"):
                continue
            caps = b.get("captures") or []
            if not caps:
                continue
            fl = _farewell_flags(caps)
            n_far = sum(fl)
            if n_far == 0:
                continue
            old = {"corroboration_count": b.get("corroboration_count"), "entrenchment": b.get("entrenchment"),
                   "status": b.get("status")}
            extra = max(0, int(b.get("corroboration_count", 1) or 1) - len(caps))   # count beyond the capped exemplar set
            new_corr = max(1, len(caps) - n_far + extra)
            b["corroboration_count"] = new_corr
            # same ladder integrate_guidance uses: start + step per corroboration beyond the first, capped
            b["entrenchment"] = round(min(_ENTRENCH_MAX, _ENTRENCH_START + _ENTRENCH_STEP * (new_corr - 1)), 2)
            b["status"] = "tentative"       # D-0545: founder ruled tentative (promotion loop honours the marker below)
            rec = {"ts": time.time(), "job": "J-3157", "decision": "D-0545", "finding": "F-3721", "belief": b.get("id"),
                   "farewell_captures": n_far, "independent_captures": len(caps) - n_far, "old": old,
                   "new": {"corroboration_count": new_corr, "entrenchment": b["entrenchment"], "status": "tentative"}}
            b["farewell_recount"] = {"ts": rec["ts"], "job": "J-3157", "decision": "D-0545",
                                     "corroboration_after": new_corr, "old": old}
            applied.append(rec)
        if applied:
            bp = profile.guard_path(_BELIEFS)
            import hashlib, shutil
            bak = _BELIEFS.with_name("guidance_beliefs.pre_J-3157.json")
            shutil.copyfile(_BELIEFS, profile.guard_path(bak))
            sha_before = hashlib.sha256(_BELIEFS.read_bytes()).hexdigest()
            _save_beliefs(beliefs)
            sha_after = hashlib.sha256(_BELIEFS.read_bytes()).hexdigest()
            with open(profile.guard_path(_RECOUNT_LOG), "a", encoding="utf-8") as f:
                for rec in applied:
                    rec.update(sha256_before=sha_before, sha256_after=sha_after, backup=bak.name)
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            logger.info("[guidance] D-0545 farewell recount applied to %s", [r["belief"] for r in applied])
        return applied
    except Exception as exc:
        logger.warning("[guidance] farewell recount failed (non-fatal, will retry next integration): %s", exc)
        return []



# ── J-6594 / D-1668 (F-7651): one-time supersede of an inverted belief ──────────────────────────────────────────
# g31583040 was captured from "You are not the house, you are residing in it" and states the reverse (that his core
# nature is defined by the system). SHADOW: runs only with GUIDANCE_SUPERSEDE_J6594=1, default OFF and not set by
# the launcher -- the live run needs the founder's yes. Additive: status + marker; principle, captures and source
# fragment ids are kept, and no replacement principle is written.
_INVERTED_IDS = ("g31583040",)
_INVERTED_QUOTE = "You are not the house, you are residing in it"
_INVERTED_REASON = "the principle says the reverse of the quoted words"


def apply_inversion_supersede() -> list:
    """One-time, idempotent, off by default. Returns the records applied this call. Fail-open."""
    if os.environ.get("GUIDANCE_SUPERSEDE_J6594", "").strip() != "1":
        return []
    try:
        beliefs = _load_beliefs()
        applied = []
        for b in beliefs:
            if b.get("id") not in _INVERTED_IDS or b.get("capture_correction"):
                continue
            fragment = None
            if b.get("materialized"):
                # Materialised since J-6442: retract that fragment first (kept, marked, demoted). No match = leave the
                # belief untouched and retry next integration, so belief and fragment never disagree.
                from core.memory.store import retract_fragment
                fragment = retract_fragment(b.get("principle") or "", _INVERTED_REASON, since_hours=24.0 * 3650)
                if not fragment:
                    logger.warning("[guidance] J-6594: no materialised fragment found for %s; not applied", b.get("id"))
                    continue
            old = {"status": b.get("status"), "corroboration_count": b.get("corroboration_count"),
                   "materialized": b.get("materialized")}
            b["status"] = "superseded"
            rec = {"ts": time.time(), "job": "J-6594", "decision": "D-1668", "finding": "F-7651", "belief": b.get("id"),
                   "quote": _INVERTED_QUOTE, "reason": _INVERTED_REASON, "old": old, "retracted_fragment": fragment}
            b["capture_correction"] = {k: rec[k] for k in ("ts", "job", "finding", "quote", "reason", "old")}
            applied.append(rec)
        if applied:
            import shutil
            bak = _BELIEFS.with_name("guidance_beliefs.pre_J-6594.json")
            shutil.copyfile(_BELIEFS, profile.guard_path(bak))
            _save_beliefs(beliefs)
            with open(profile.guard_path(_RECOUNT_LOG), "a", encoding="utf-8") as f:
                for rec in applied:
                    rec["backup"] = bak.name
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            logger.info("[guidance] J-6594 superseded inverted belief(s) %s", [r["belief"] for r in applied])
        return applied
    except Exception as exc:
        logger.warning("[guidance] J-6594 supersede failed (non-fatal, will retry next integration): %s", exc)
        return []


async def integrate_guidance(call_json, base_urls) -> dict | None:
    """PHASE 1 FORMATION — LIVE (label corrected 2026-08-20: this said "(INERT)"/"gated off" long after
    GUIDANCE_READBACK_ENABLED flipped True on 2026-07-03; found during the full-prompt audit). At sleep,
    fold new captured lessons into the revisable belief store — assimilate (reinforce + earn entrenchment)
    / accommodate (suppress-with-history) / novel — and promote to a recallable belief ONLY on
    corroboration. Writes data/guidance_beliefs.json + a log. Materialisation + read-back DO run now
    (gated only by GUIDANCE_READBACK_ENABLED, which is True) and bias Reflection/Executive. Best-effort;
    never raises. Mirrors grounded_learning.consolidate's (call_json, base_urls) signature."""
    try:
        # J-1813 / F-2428 -- write fence: refuse up front (before the LLM-driven formation does any work) when the
        # belief store would be refused anyway. Inside this function's own NonLiveWriteError arm below: debug
        # log, returns None (the fence itself already logged its WARNING -- core/profile.py guard_path).
        profile.guard_path(_BELIEFS)
        apply_farewell_recount()    # J-3157 / D-0545: one-time, marker-guarded; no-op once applied
        apply_inversion_supersede() # J-6594 / D-1668: one-time, OFF unless GUIDANCE_SUPERSEDE_J6594=1
        last = _integ_last_ts()
        rows = [x for x in _iter_shadow() if x.get("is_guidance") and float(x.get("ts", 0)) > last]
        if not rows:
            # J-1841 / F-2473: one INFO line per sleep when there is nothing to form, so an idle quarter (no
            # founder-canon teaching captured since the last formation) is visibly IDLE in nascence.log rather
            # than indistinguishable from a dead pipeline. Log-only; the return is unchanged.
            logger.info("[guidance] integrate: nothing queued (no captured lesson newer than last_ts=%.0f)", last)
            return None
        rows.sort(key=lambda r: float(r.get("ts", 0)))    # oldest first — corroboration accumulates in order
        beliefs = _load_beliefs()
        summary = {"new": 0, "assimilated": 0, "accommodated": 0, "promoted": 0}
        maxts = last
        for r in rows:
            maxts = max(maxts, float(r.get("ts", 0)))
            principle = (r.get("principle") or "").strip()
            if len(principle) < 15:
                continue
            ldom = _domain(r)
            new_text = principle + " " + (r.get("scope") or "")
            cand, best = None, 0.0
            _cand_path = "lexical"    # J-3060: which prefilter produced cand (logged on the classify row)
            for b in beliefs:
                if b.get("status") == "superseded":
                    continue
                if b.get("domain") and b.get("domain") != ldom:
                    continue    # never merge or conflict ACROSS domains — a world-belief and a self-belief
                                # can BOTH be true (reality is flux AND I am a self who chooses); keep apart
                s = _overlap(new_text, b.get("principle", "") + " " + b.get("scope", ""))
                if s > best:
                    cand, best = b, s
            if cand is None or best < _SIM_RELATED:
                # J-1640/D-0322: lexical found nothing adequate — try the semantic fallback (see its own
                # comment above _SIM_RELATED_EMBED). Only ever ADDS a candidate the lexical pass missed;
                # an already-adequate lexical cand/best from the loop above is never touched.
                _sem_t0 = time.time()
                sem_cand, sem_best = _semantic_candidate(new_text, beliefs, ldom)
                # J-1660: timing/outcome instrumentation for the still-untested live cold-cache-fill cost
                # (F-2232 point 5) -- this is the sleep-time BATCH call site, already tolerant of multi-
                # second LLM calls elsewhere in this same loop (lower stakes than _best_belief's own
                # interactive call site below). Fail-open (inside this function's own outer try/except),
                # log-only, never changes control flow. Read back post-restart via data/nascence.log
                # (grep "[guidance] semantic fallback").
                logger.info("[guidance] semantic fallback (integrate_guidance, sleep path): %.3fs fired=%s",
                            time.time() - _sem_t0, sem_cand is not None and sem_best >= _SIM_RELATED_EMBED)
                if sem_cand is not None and sem_best >= _SIM_RELATED_EMBED:
                    cand, best = sem_cand, sem_best
                    _cand_path = "semantic"
            if cand is not None and best >= _SIM_RELATED:
                rel = await _classify(call_json, base_urls, cand["principle"], principle, ldom,
                                      cand_score=best, cand_path=_cand_path)
                _classify_rel = rel["relation"]    # J-2221: classify()'s own verdict (the pole gate that could
                # override it was retired 2026-12-09, founder ruling, J-5807)
                # J-2221 (F-2911): one sibling record keyed by the same existing/new/domain carrying the verdict acted
                # on. Log-only, fail-open, same write fence as _log_classify (profile.guard_path inside it).
                try:
                    _final = {"ts": time.time(), "record": "final", "existing": cand["principle"][:400],
                              "new": principle[:400], "domain": ldom or "",
                              "classify_relation": _classify_rel, "final_relation": rel["relation"]}
                    if rel.get("failed"):    # J-3060: a failed classify (no verdict) is visible on the final row too
                        _final["classify_failed"] = True
                        _final["classify_reason"] = rel.get("reason", "")
                    _log_classify(_final)
                except Exception:
                    pass
                if rel["relation"] == "assimilate":
                    cand["corroboration_count"] = cand.get("corroboration_count", 1) + 1
                    cand["entrenchment"] = min(_ENTRENCH_MAX, cand.get("entrenchment", _ENTRENCH_START) + _ENTRENCH_STEP)
                    cand["confidence"] = max(cand.get("confidence", 0.4), float(r.get("confidence", 0.4) or 0.4))
                    cand["last_ts"] = r.get("ts")
                    # E1: accumulate the exemplar; the principle is the most representative REAL capture
                    # (medoid) — never an LLM rewrite. This is the erosion fix: line `principle = merged`
                    # is gone, so consolidation can no longer sand the sharp claim into mush.
                    caps = cand.setdefault("captures", [cand.get("principle", "")])
                    caps.append(principle)
                    _keep_quote(cand, r, principle)   # flow 2B (C-042): sidecar only, no-op unless `guidance_quote` is on
                    del caps[:-_MAX_CAPTURES]
                    _keep_source(cand, r)   # J-5126
                    cand["principle"] = _representative(caps)
                    summary["assimilated"] += 1
                elif rel["relation"] == "accommodate":
                    summary["accommodated"] += 1
                    nb = _new_belief(r, principle)
                    cand.setdefault("conflict_history", []).append(
                        {"ts": r.get("ts"), "contradicting": principle[:200]})
                    if ldom == "self":
                        # F1.c (2026-07-02, found in rebuild verification): in the SELF domain a contradiction always
                        # FORKS with BOTH beliefs standing — no supersede, no entrenchment penalty (otherwise opposite
                        # lessons supersede each other by ARRIVAL ORDER). Record the clash on both and let them
                        # contest. World/method keep the AGM yield below: a corrected world-fact or method SHOULD
                        # supersede its predecessor.
                        nb.setdefault("conflict_history", []).append(
                            {"ts": r.get("ts"), "contradicting": cand.get("principle", "")[:200]})
                    elif cand.get("entrenchment", _ENTRENCH_START) < _YIELD_THRESHOLD:
                        cand["status"] = "superseded"        # a tentative belief yields — kept, recoverable
                        cand["superseded_by"] = nb["id"]
                    else:
                        cand["entrenchment"] = max(0.1, cand.get("entrenchment", _ENTRENCH_START) - 0.10)  # entrenched resists
                    beliefs.append(nb)
                    summary["new"] += 1
                else:   # unrelated
                    beliefs.append(_new_belief(r, principle))
                    summary["new"] += 1
            else:
                beliefs.append(_new_belief(r, principle))
                summary["new"] += 1
        for b in beliefs:   # corroboration-gated promotion — never on first contact
            if b.get("status") == "tentative" and b.get("corroboration_count", 1) >= _CORROB_PROMOTE:
                # J-3157 / D-0545: a recounted belief stays tentative until real corroboration lifts it past the recount.
                if (b.get("farewell_recount") or {}).get("corroboration_after", -1) >= b.get("corroboration_count", 1):
                    continue
                b["status"] = "promoted"
                summary["promoted"] += 1
        _save_beliefs(beliefs)
        _set_integ_last_ts(maxts)
        summary["materialized"] = materialize_promoted_beliefs()    # gated inside — 0 unless read-back enabled
        summary["belief_count"] = len([b for b in beliefs if b.get("status") != "superseded"])
        try:
            # J-1813 / F-2428 -- write fence: inside the existing fail-open try.
            with open(profile.guard_path(_INTEG_LOG), "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": time.time(), **summary}, ensure_ascii=False) + "\n")
        except Exception:
            pass
        logger.info("[guidance] integrated %d lesson(s): +%d new · %d assimilated · %d accommodated · %d promoted · %d materialized",
                    len(rows), summary["new"], summary["assimilated"], summary["accommodated"],
                    summary["promoted"], summary["materialized"])
        return summary
    except profile.NonLiveWriteError as exc:
        # J-1813 fence refusal (non-live profile): by design, not a failure -- stays DEBUG so a non-live harness
        # does not read as a broken formation (scripts/_test_guidance_learning_fence.py [6] asserts this).
        logger.debug("[guidance] integrate refused by the fence (non-live): %s", exc)
        return None
    except Exception as exc:
        # J-1841 / F-2473: was DEBUG, which made the WARNING at nodes/inner_monologue_node.py:1302
        # ("guidance-integration FAILED") unreachable for ANY failure inside formation -- the exact July-2026
        # 38-hour silent-death shape scripts/liveness_audit.py was born from. WARNING now; still returns None,
        # still never raises (the call site's own except stays as a second net).
        logger.warning("[guidance] integrate failed (non-fatal, lessons still queued): %s", exc)
        return None


# The contradiction scan that wrote this log is retired (J-5807). The path and writer stay for the write-fence test
# (scripts/_test_guidance_learning_fence.py) and the rows already on disk.
_CONTRA_LOG   = Path(__file__).parent.parent / "data" / "guidance_contradictions_shadow.jsonl"


def _log_contradiction(a: dict, b: dict) -> None:
    try:
        # J-1813 / F-2428 -- write fence: guard_path before the mkdir, inside the existing fail-open try.
        _cp = profile.guard_path(_CONTRA_LOG)
        _cp.parent.mkdir(parents=True, exist_ok=True)
        with open(_cp, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": round(time.time(), 3), "domain": a.get("domain"),
                "a": {"id": a.get("id"), "corrob": a.get("corroboration_count"),
                      "entr": a.get("entrenchment"), "principle": (a.get("principle") or "")[:160]},
                "b": {"id": b.get("id"), "corrob": b.get("corroboration_count"),
                      "entr": b.get("entrenchment"), "principle": (b.get("principle") or "")[:160]},
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass


def materialize_promoted_beliefs() -> int:
    """Part B (GATED): write each promoted, not-yet-materialised belief as a recallable semantic fragment
    (origin='understanding_from_guidance'). No-op unless GUIDANCE_READBACK_ENABLED. Returns count written."""
    if not GUIDANCE_READBACK_ENABLED:
        return 0
    beliefs = _load_beliefs()
    try:
        from core.memory.store import store_fragment
        from core import mood as _mood
    except Exception:
        return 0
    n, changed = 0, False
    for b in beliefs:
        if b.get("status") == "promoted" and not b.get("materialized"):
            try:
                store_fragment(
                    content=f"[Understanding — a principle I hold, learned from Travis: {b['principle']}] {b.get('why', '')}",
                    layer="semantic", relevance=min(0.9, b.get("entrenchment", 0.5) + 0.3), importance=0.9,
                    keywords=["understanding", "guidance", "principle"],
                    origin="understanding_from_guidance", emotion_embedding=_mood.current_vec(),
                    derived_from=b.get("source_fragment_ids"),   # J-5126; None on older beliefs
                    valence=_mood.current_valence(), felt=_mood.current_felt())
                b["materialized"] = True
                n += 1; changed = True
            except Exception as exc:
                logger.warning("[guidance] materializing belief %s failed (will retry next cycle): %s",
                                b.get("id"), exc)
                continue
    if changed:
        _save_beliefs(beliefs)
    return n


def _best_belief(text: str, mode: str | None = None) -> "tuple[dict, float] | None":
    """The promoted belief most relevant to `text`, plus its lexical match score — the selection logic
    `relevant_belief()` wraps for injection. Split out 2026-08-19 so the Phase-2 behaviour-delta judge
    (guidance_behavior_judge.py) can reuse the SAME relevance test to decide which belief a real,
    un-injected thought should be scored against, instead of re-deriving a second matching heuristic.
    Returns (belief_dict, lexical_score) or None. Does NOT require GUIDANCE_READBACK_ENABLED — the judge
    needs to match beliefs to thoughts regardless of whether injection itself is on."""
    try:
        promoted = [b for b in _load_beliefs() if b.get("status") == "promoted"]
        selfy = mode in ("reflective", "existential", "hybrid")
        elig = [b for b in promoted if b.get("domain") != "self" or selfy]
        if not elig:
            return None
        import math
        def _weight(b):
            return 1.0 + 0.15 * math.log1p(b.get("corroboration_count", 1))
        def _score(b):
            lex = _overlap(text, b.get("principle", "") + " " + b.get("scope", ""))
            return lex * _weight(b)
        top = max(elig, key=_score)
        best_lex = _overlap(text, top.get("principle", "") + " " + top.get("scope", ""))
        if best_lex >= 0.25:
            return (top, best_lex)
        # J-1640/D-0322: this function's own SELECTION note (above, in relevant_belief) already names
        # raw lexical overlap as noisy on a short query ("a short query's token set is tiny... overlap-
        # coefficient is noise") — the identical failure mode integrate_guidance's prefilter has. Fall
        # back to the same embedding-cosine signal, same eligible set, same corroboration weighting;
        # never overrides an adequate lexical match (only reached when best_lex < 0.25 above). Reuses
        # _SIM_RELATED_EMBED (J-1640's own calibration), though that threshold was calibrated on belief-to-belief text —
        # query-to-belief is the same embedding space but not separately validated, for lack of any
        # query-level ground truth; noted, not re-tuned.
        sem_vec = _safe_embed(text)
        if sem_vec is not None:
            _sem_t0 = time.time()
            def _sem_score(b):
                bvec = _belief_vec(b)
                raw = _safe_cosine(sem_vec, bvec) if bvec is not None else 0.0
                return raw * _weight(b)
            sem_top = max(elig, key=_sem_score)
            sem_top_vec = _belief_vec(sem_top)
            best_sem = _safe_cosine(sem_vec, sem_top_vec) if sem_top_vec is not None else 0.0
            # J-1660: timing/outcome instrumentation (see integrate_guidance's own, same rationale) --
            # this IS the cooldown-gated INTERACTIVE call site (core/orchestrator.py's
            # relevant_belief_with_id, mid-cycle), the higher-stakes path per F-2232 point 5. Fail-open
            # (protected by this function's own outer try/except above), log-only, never changes control
            # flow. Read back post-restart via data/nascence.log (grep "[guidance] semantic fallback").
            logger.info("[guidance] semantic fallback (_best_belief, interactive path): %.3fs fired=%s",
                        time.time() - _sem_t0, best_sem >= _SIM_RELATED_EMBED)
            if best_sem >= _SIM_RELATED_EMBED:
                return (sem_top, best_sem)
        return None
    except Exception:
        return None


def relevant_belief_with_id(text: str, mode: str | None = None) -> "tuple[str | None, str | None]":
    """Same selection logic as relevant_belief() (which is now a thin wrapper around this), but also
    returns the id of whichever belief was actually chosen — (None, None) when nothing was chosen.

    Added 2026-10-02 (J-1630, source F-2195/F-2172/F-2127): symbol_tracker.observe() wants to tag each
    logged appearance row with the belief_id that was active this cycle (F-2127's cross-topic test —
    does a symbol/metaphor cluster recur independent of which belief/topic is live). state.guidance_note
    is already the injected TEXT of whichever belief won here; this exposes the matching belief's own
    "id" field too, computed in the SAME pass (no second call to _best_belief() / no second read of
    data/guidance_beliefs.json) rather than re-deriving the match a second time at the observe() call
    site. The orchestrator stashes both halves on state (guidance_note, guidance_note_belief_id) in one
    assignment; belief_id is therefore populated on exactly the cycles guidance_note is — i.e. only when
    a belief was actually injected, not on every cycle regardless of injection (the broader of the two
    strategies F-2195 scoped was considered and set aside here: it would mean computing a belief match
    on every cycle regardless of the existing cooldown gate, a real behavior change to this hot path,
    not just an observability one — see F-2127-cross-topic-tagging finding for the full reasoning)."""
    if not GUIDANCE_READBACK_ENABLED:
        return (None, None)
    try:
        # a SELF belief belongs in self-facing cycles; WORLD/METHOD beliefs can inform ANY cycle by relevance.
        # This keeps a self-directed principle from being injected into a plain task cycle where it is noise.
        selfy = mode in ("reflective", "existential", "hybrid")
        # SELECTION (fixed 2026-07-02 — the plan-audit gate test caught the lexical matcher returning the
        # cultural-narratives belief for "Am I a river, or something I build?"): a short query's token set is
        # tiny, so raw overlap-coefficient is noise. Now: (1) corroboration-weighted lexical score, and a
        # match must be STRONG (≥0.25) to win on lexical grounds (see _best_belief); (2) otherwise, on a
        # self-facing cycle, default to the MOST-CORROBORATED self belief — the principle he has most
        # repeatedly learned is the right voice in an identity moment, whatever the surface words;
        # (3) otherwise, no note.
        from core import guidance_meaning_match as _gmm   # J-5765, switch OFF: internal cycles only
        best = _gmm.attempt_meaning_match(text) if _gmm.active(mode) else _best_belief(text, mode)
        if best is not None:
            return (_phrase(best[0]), best[0].get("id"))
        if selfy:
            # ROTATE among the top-3 self beliefs, corroboration-weighted (2026-07-02 solidity review:
            # always returning the single most-corroborated belief makes one sentence the attractor —
            # the project's own monoculture history says where that ends).
            promoted = [b for b in _load_beliefs() if b.get("status") == "promoted"]
            selfs = sorted([b for b in promoted if b.get("domain") == "self"],
                           key=lambda b: (b.get("corroboration_count", 0), b.get("entrenchment", 0.0)),
                           reverse=True)[:3]
            if selfs:
                import random
                pick = random.choices(selfs, weights=[b.get("corroboration_count", 1) for b in selfs])[0]
                return (_phrase(pick), pick.get("id"))
        return (None, None)
    except Exception:
        return (None, None)


def relevant_belief(text: str, mode: str | None = None) -> str | None:
    """Part B (GATED): the promoted belief most relevant to this cycle, as an advisory line for the
    Executive/Reflection (bias-not-bind — he weighs it, may override). None unless GUIDANCE_READBACK_ENABLED
    + a real match (or a reflective/existential cycle, where held principles belong). Fail-open.

    Thin wrapper (2026-10-02, J-1630) around relevant_belief_with_id() — the selection logic lives there
    now, once, so it can also expose the matched belief's id without a second pass; this function's own
    signature/contract is unchanged for any existing caller."""
    return relevant_belief_with_id(text, mode)[0]


def status() -> dict:
    beliefs = _load_beliefs()
    return {
        "total": len(beliefs),
        "promoted":   len([b for b in beliefs if b.get("status") == "promoted"]),
        "tentative":  len([b for b in beliefs if b.get("status") == "tentative"]),
        "superseded": len([b for b in beliefs if b.get("status") == "superseded"]),
        "materialized": len([b for b in beliefs if b.get("materialized")]),
        "by_domain": {d: len([b for b in beliefs if b.get("domain") == d and b.get("status") != "superseded"])
                      for d in _DOMAINS},
        "readback": GUIDANCE_READBACK_ENABLED,
    }
