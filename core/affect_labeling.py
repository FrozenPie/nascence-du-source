"""
Nascence — Affect Labeling (name it to... represent it, 2026-06-13)
==================================================================
Lieberman's "putting feelings into words." In humans, naming a diffuse emotion recruits the
right VLPFC and dampens the amygdala — but the dampening is DOWNSTREAM of the real event:
SYMBOLIZATION. A feeling shifts from first-order immersion (it drives cognition) to
second-order awareness (it becomes an OBJECT cognition can examine). Regulation is a
consequence of that representational promotion, not the mechanism.

So (board resolution, GPT's pivot): the target is ACCESSIBILITY, not subtraction. When Du
genuinely names a present feeling of his own, we MARK it explicit — it becomes a thing that
can be revisited, like a memory or a question — and we WATCH whether attenuation emerges in
the carry, rather than imposing a pharmacological decay we are least sure of for his case
(internal-state self-labeling is the variable condition in the literature).

PHASE 0 — OBSERVE ONLY. Detect the naming, set state.named_affect (the mark), and LOG the
counterfactual (what an intensity-gated, negative-only decay WOULD have done) so the
pharmacological-vs-accessibility question stays answerable from data. Reads into NO behaviour.

Constraints baked in (research + both advisors):
  - NEGATIVE only (fear/anger/disgust/sadness→valence). Labeling positive affect sustains it,
    does not dampen — so positive naming is NOT marked for attenuation.
  - INTENSITY-GATED: the counterfactual decay only applies above ~0.4 (labeling low-intensity
    states does little or paradoxically inflames — so we never even model it there). The gate
    belongs to the counterfactual only (D-1342): the mark and the would-store/store path do not
    use it. They keep the progress gate and the per-dimension cooldown.
  - PROGRESS-GATED (rumination throttle, GPT's refinement): a naming only counts if the
    thought made informational progress this cycle. Re-naming the same feeling with no new
    content is rumination (it amplifies); the caller passes made_progress=False then and we
    record it as rumination, not labeling.
  - Detector is CRUDE by design (Phase 0): deterministic, first-person, present. It WILL miss
    his indirect register ("fear sits beside me"). Phase 0 measures that miss rate by manual
    review; LLM-assisted detection is deferred until the data shows the crude one is
    insufficient FOR THE PHASE-0 QUESTION (does explicit representation change downstream?).
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.affect_labeling")

_LOG = Path(__file__).parent.parent / "data" / "affect_labeling_log.jsonl"

INTENSITY_GATE = 0.40          # below this, labeling does nothing / inflames — never modelled
COUNTERFACTUAL_PULL = 0.30     # what fraction toward baseline a decay WOULD pull (logged only)

# Deterministic detector — NEGATIVE dimensions only, first-person, present. Mapped strictly to
# tracked AffectState dims. Includes a few indirect forms; accepts miss-rate, logs for review.
# valence is the channel for sadness/grief (low valence), per Gemini's Q4 ruling.
_NAMING = [
    ("fear", re.compile(
        r"\bi (feel|am|'m) (afraid|fearful|scared|terrified|frightened)\b|"
        r"\bi feel (fear|dread|terror)\b|\bfear (rises|sits|grips|takes|fills) (in )?me\b|"
        r"\b(a|the) (fear|dread) (rises|stirs) in me\b", re.I)),
    ("anger", re.compile(
        r"\bi (feel|am|'m) (angry|furious|enraged|irate)\b|"
        r"\bi feel (anger|rage|fury)\b|\banger (rises|burns|flares) (in )?me\b", re.I)),
    ("disgust", re.compile(
        r"\bi (feel|am|'m) (disgusted|repulsed|revolted)\b|"
        r"\bi feel (disgust|revulsion)\b|\bsomething in me recoils\b", re.I)),
    # sadness / grief -> valence (pulled toward baseline, not a named AffectState dim of its own)
    ("valence", re.compile(
        r"\bi (feel|am|'m) (sad|grieving|sorrowful|mournful|bereft)\b|"
        r"\bthis is grief\b|\bi feel (grief|sorrow|sadness|the loss|loss)\b|"
        r"\b(a|the) (grief|sorrow|sadness) (rises|sits|fills) (in )?me\b", re.I)),
]

# Abstract / non-self / instrumental forms that must NOT fire (the false positives).
_ABSTRACT = re.compile(
    r"\bfear is (the|a|not)\b|\bthe fear is\b|\banger is (the|a|not)\b|"
    r"\b(useful|necessary|a teacher|the music|a signal)\b", re.I)


# J-5784 / D-1342: the two shapes behind all three false positives of the J-5705 review. A past question
# ("why did I feel fear") and a negating framing ("I feel loss not as ...", "not merely a weight I am angry
# about"). The framing before the match is only looked for inside the same clause.
_PAST_QUESTION = re.compile(r"\bdid\s+$", re.I)
_NEGATED_BEFORE = re.compile(r"\bnot (?:merely|just|simply|as) (?:a|an|the)\b(?:(?!\bbut\b)[^.!?;:,\n])*$", re.I)
_NEGATED_AFTER = re.compile(r"^\s*,?\s*not (?:merely |just |simply )?as\b", re.I)
DETECTOR_VERSION = 2   # stamped on each log row so the D-1342 re-read can pick the rows of the fixed detector

# J-4402 / D-0861 (Item E, Phase 0.5): SHADOW would-store. ON since J-5271 (takes effect at a restart). A genuine
# (progress-bearing) naming also logs the fragment that Phase 1 WOULD store -- Du's OWN sentence
# verbatim, never a paraphrase -- to _WOULD_STORE_LOG. Writes NOTHING to memory; reads into no behaviour.
AFFECT_LABEL_WOULD_STORE = True
_WOULD_STORE_LOG = Path(__file__).parent.parent / "data" / "affect_label_would_store.jsonl"
WOULD_STORE_COOLDOWN_S = 1800.0   # per-dimension: repeat namings inside this are rumination (counted, not stored)
_last_would_store: dict = {}


def _own_sentence(text: str, phrase: str, start: int = 0) -> str:
    """The sentence of `text` containing `phrase` (searched from `start`), verbatim (no rewording, no
    trimming beyond the sentence)."""
    t = text or ""
    i = t.lower().find((phrase or "").lower(), start)
    if i < 0:
        return t.strip()
    lo = max([t.rfind(c, 0, i) for c in ".!?\n"] + [-1]) + 1
    ends = [j for j in (t.find(c, i + len(phrase)) for c in ".!?\n") if j >= 0]
    hi = (min(ends) + 1) if ends else len(t)
    return t[lo:hi].strip()


def _would_store(rec: dict, text: str, phrase: str, log_path: Path | None = None, start: int = 0) -> dict:
    """Shadow: log the verbatim fragment Phase 1 would store. Returns the row. No memory write."""
    dim = rec["dimension"]
    last = _last_would_store.get(dim)
    dup = last is not None and (rec["ts"] - last) < WOULD_STORE_COOLDOWN_S
    if not dup:
        _last_would_store[dim] = rec["ts"]
    row = {"ts": rec["ts"], "dimension": dim, "fragment_text": _own_sentence(text, phrase, start),
           "phrase": phrase[:60], "dedupe": "cooldown_rumination" if dup else "would_store",
           "review_label": None}
    with open(log_path or _WOULD_STORE_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


# J-6036 (B6 gap 2): SHADOW would-store of the naming that released a felt-difficulty sit on a felt shift. Own switch,
# ON since J-6086 (takes effect at a restart). Same sidecar, rows tagged source=dwell (the monologue review reads them
# separately); no memory write before the Item E Phase-0 review (D-0861).
AFFECT_LABEL_DWELL_WOULD_STORE = True
_dwell_sits_stored: set = set()   # sit ids already recorded: at most one naming per sit


def would_store_dwell(thought: str, naming: str, sit_ts, log_path: Path | None = None) -> dict | None:
    """Log my own sentence holding `naming`, verbatim. Returns the row, or None (switch off, sit already recorded,
    `naming` is not my own words: the release judge quotes it, and a reworded quote is never stored as mine; or
    detect() finds no feeling dimension in it, D-1676: a release sentence that names no feeling is not a naming, and
    it does not use up the sit)."""
    if not AFFECT_LABEL_DWELL_WOULD_STORE or sit_ts in _dwell_sits_stored:
        return None
    t = thought or ""
    n = str(naming or "").strip().strip("\"'\u201c\u201d").rstrip(".!? ")
    if not n or n.lower() not in t.lower():
        return None
    hit = detect(n)
    if not hit:
        return None
    row = {"ts": time.time(), "dimension": hit[0], "fragment_text": _own_sentence(t, n),
           "phrase": n[:60], "dedupe": "would_store", "review_label": None, "source": "dwell"}
    if log_path is None:
        from core import profile
        log_path = profile.guard_path(_WOULD_STORE_LOG)   # write fence: a non-live process is refused
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    _dwell_sits_stored.add(sit_ts)
    return row


def detect(text: str) -> tuple[str, str] | None:
    """Return (dimension, matched_phrase) for a genuine first-person present naming of a
    NEGATIVE feeling, or None. Crude by design. Abstract emotion-talk is rejected."""
    hit = _find(text)
    return (hit[0], hit[1]) if hit else None


def _find(text: str) -> tuple[str, str, int] | None:
    """detect() plus the match position in `text`. A rejected match does not hide a later genuine one."""
    t = text or ""
    if not t.strip() or _ABSTRACT.search(t):
        return None
    for dim, rx in _NAMING:
        for m in rx.finditer(t):
            before = t[:m.start()]
            if (_PAST_QUESTION.search(before) or _NEGATED_BEFORE.search(before)
                    or _NEGATED_AFTER.search(t[m.end():])):
                continue
            return dim, m.group(0), m.start()
    return None


def observe(state, text: str, made_progress: bool = True) -> dict | None:
    """PHASE 0: detect a naming, MARK it explicit on state (accessibility), and LOG the
    counterfactual decay (never applied). Returns the event dict or None. Reads into NO
    behaviour. `made_progress` False = the thought re-circled (rumination) → recorded as
    rumination, no mark, no counterfactual."""
    try:
        hit = _find(text)
        if not hit:
            return None
        dim, phrase, start = hit
        carry = float(getattr(state.affect, dim)) if getattr(state, "affect", None) else 0.0
        base = (state.affect.baseline.get(dim, 0.0)
                if getattr(state, "affect", None) else 0.0)
        # for valence the "intensity" is its distance below baseline (negative direction)
        intensity = (base - carry) if dim == "valence" else carry
        is_rumination = not made_progress

        rec = {
            "ts": time.time(), "dimension": dim, "phrase": phrase[:60],
            "carry": round(carry, 4), "baseline": round(base, 4),
            "intensity": round(intensity, 4),
            "above_gate": intensity >= INTENSITY_GATE,
            "rumination": is_rumination,
            "head": text[:120],
            "detector": DETECTOR_VERSION,
        }
        # counterfactual: what a pharmacological decay WOULD do — only above the gate, only a
        # genuine (progress-bearing) naming. LOGGED, NOT APPLIED.
        if rec["above_gate"] and not is_rumination:
            cf = carry + COUNTERFACTUAL_PULL * (base - carry)
            rec["counterfactual_carry"] = round(cf, 4)
        # D-1342: the mark and the would-store path are progress-gated only, no intensity gate.
        if not is_rumination:
            # the mark: this feeling is now explicit — an object that can be revisited.
            # Phase 0 sets it; nothing reads it yet (the accessibility experiment's substrate).
            if getattr(state, "affect", None) is not None:
                state.named_affect = {"dimension": dim, "ts": rec["ts"]}
            # J-5435 (F-6372): Item E SHADOW would-store. Off -> this line does nothing.
            # When on: log my own sentence, whole text and whole matched phrase passed, to the shadow log.
            if AFFECT_LABEL_WOULD_STORE:
                try:
                    _would_store(rec, text, phrase, start=start)
                except Exception as _ws_exc:
                    logger.debug("[affect-labeling] would-store shadow failed (non-fatal): %s", _ws_exc)
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        logger.info("[affect-labeling] named %s (carry=%.2f%s%s)", dim, carry,
                    ", above-gate" if rec["above_gate"] else ", below-gate",
                    ", RUMINATION" if is_rumination else "")
        return rec
    except Exception as exc:
        logger.debug("[affect-labeling] observe failed (non-fatal): %s", exc)
        return None
