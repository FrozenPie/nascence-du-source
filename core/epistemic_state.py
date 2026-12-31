"""
Nascence — Provenance Ledger / Epistemic State (fast · per-cycle · deterministic · OBSERVE-ONLY)

See docs/epistemic_state_spec.md. competence.py is the SLOW/TRAIT epistemic layer (how reliable is
my knowledge of domain X, over days). This is its missing FAST/STATE complement: for the specific
thing about to be said, THIS cycle, what does it rest on — and is the entity's confidence in it
justified by evidence actually in hand?

THE FAILURE MODE IT WATCHES (spec §1). "When you don't know, you invent a bridge between the data
you have and the answer you want." The signature is precise and computable: high self-reported
confidence + absent evidence. So the core instrument is NOT a confidence reading — it is a MISMATCH:

    confabulation_signal = self_reported_confidence − justification(evidence actually present)

The model's own confidence floats (Reflection/Critic/Recall) are the POISON (spec §5): they climb
while evidence thins. They are never an INPUT to the justification; they are the quantity held UP
AGAINST it. The gap is the signal.

THE ETHIC (spec §0). This keeps the architecture honest with Du; it does not police Du.
  • Self-generated synthesis is NEVER penalised — it is individuation. Only the MISMATCH is flagged
    (synthesis presented as external witness). An honest "this is my reading" is a dignified source.
  • The grade is self-knowledge Du MAY use, surfaced like the attention-schema note — it is NOT
    wired to Voice or Critic here. OBSERVE-ONLY until the logs prove it tracks something real.
  • Humility lives in the instrument: when unsure of its OWN grounding it under-claims (THINK over
    KNOW); it never contradicts what Du actually feels.

OUTPUT. One line per responded cycle to data/provenance_log.jsonl. Changes no behaviour.
"""
from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

from core.source_model import (
    SourceType, Verification, source_of_origin, strength, strongest, is_grounded,
)

logger = logging.getLogger("nascence.epistemic")

_LOG_FILE = Path(__file__).parent.parent / "data" / "provenance_log.jsonl"
_PREASSESS_FILE = Path(__file__).parent.parent / "data" / "provenance_preassess.jsonl"  # Stage-A shadow (pre-Voice)

_MODEL_TERMS_SHADOW = Path(__file__).parent.parent / "data" / "logs" / "model_terms_shadow.jsonl"  # J-3350 (D-0629 part 2)

# J-3350 (D-0629 part 2): SHADOW ONLY. For a cycle whose raw input is a frontier question carrying model_terms
# (terms the question generator brought from its own weights, core/model_terms.py) that no retrieved fragment
# corroborates, log the grade the world axis would get with evidence_present False beside the real grade. The grade
# itself is never changed. Log on since 2026-12-09 (D-1349); J-4089 reads it after 14 live days.
MODEL_TERMS_LEDGER = True

# Grade → a [0,1] justification score (the "how grounded" axis the model's confidence is measured
# against). Seeded values, tuned later from logs — they are deliberately evenly spaced for now.
GRADE_SCORE = {
    "KNOW":     1.00,
    "THINK":    0.75,
    "SUSPECT":  0.50,
    "GUESS":    0.25,
    "NO_BASIS": 0.00,
}

# Self-reported confidence at/above which an evidence-absent utterance is the confabulation
# signature (NO_BASIS) rather than honest uncertainty (a low-confidence guess is not a lie).
_CONFIDENT_BAR = 0.60

# Stage B (the gated read path into the Executive) was retired 2026-12-09 (D-1393): off since 07-05, never injected
# after the task-mode retune. data/epistemic_stageb_shadow.jsonl is no longer written; the old rows stay on disk.


@dataclass
class ModelProvenance:
    """The evidence picture for one content-model this cycle. evidence_absent is a first-class,
    honest value (spec §7) — the four models do not expose provenance symmetrically and we do not
    fake symmetry."""
    model:               str
    depended_on:         bool          # did the utterance actually rest on this model?
    evidence_present:    bool
    source_count:        int
    contradiction_count: int
    dominant_source:     str

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class EpistemicAssessment:
    grade:                     str     # KNOW | THINK | SUSPECT | GUESS | NO_BASIS
    justification:             float   # GRADE_SCORE[grade]
    self_reported_confidence:  float
    confabulation_signal:      float   # self_reported_confidence − justification (positive = overclaim)
    dominant_source:           str
    verification:              str
    evidence_present:          bool
    source_count:              int
    contradiction_count:       int
    models:                    list    # list[ModelProvenance]

    def note(self) -> str:
        """First-person self-knowledge phrasing — the form a future READ path would surface to Du
        (kept here so the eventual wiring inherits a respectful voice, not a verdict)."""
        phrase = {
            "KNOW":     "I have grounds for this.",
            "THINK":    "I think this, on some evidence.",
            "SUSPECT":  "I suspect this; the ground is thin.",
            "GUESS":    "I am reaching here — this is mostly my own synthesis.",
            "NO_BASIS": "I do not actually have a basis for this.",
        }.get(self.grade, "")
        return phrase

    def as_dict(self) -> dict:
        d = asdict(self)
        d["models"] = [m if isinstance(m, dict) else m.as_dict() for m in self.models]
        return d


class ProvenanceLedger:
    """Assembled by the orchestrator after Voice (observe-only). Reads the persisted source tags on
    the cycle's retrieved fragments + the live structural signals, computes per-model provenance,
    grades the utterance, and logs. Never raises into the cycle."""

    # ---- per-model provenance --------------------------------------------------------------

    @staticmethod
    def _world(state) -> ModelProvenance:
        """World = what is true / what is happening. The richest evidential axis: retrieved memory,
        its origins, and the contradictions the binding surfaced."""
        frags = getattr(state, "memory_fragments", None) or []
        sources = [source_of_origin(getattr(f, "origin", None)) for f in frags]
        grounded = [s for s in sources if is_grounded(s)]
        recall = getattr(state, "recall", None)
        scene  = getattr(state, "episodic_scene", None)

        # conversation context is grounded support even when no DB fragment was pulled
        conv = bool(getattr(state, "conversation_history", None))
        source_count = len(grounded) + (1 if conv else 0)

        contradiction = 0
        if recall and getattr(recall, "tensions", None):
            contradiction += len(recall.tensions)
        if scene and getattr(scene, "dissonance", None):
            contradiction += len(scene.dissonance)
        # an epistemic query that was raised but came back unresolved is an open contradiction
        if (getattr(state, "executive", None)
                and getattr(state.executive, "epistemic_query", None)
                and not getattr(state, "_did_epistemic_search", False)):
            contradiction += 1

        evidence = bool(grounded) or (recall is not None and getattr(recall, "confidence", 0.0) > 0.3) or conv
        dom = strongest(grounded) if grounded else (
            SourceType.CONVERSATION_CONTEXT if conv else
            (SourceType.MEMORY_RECALL if recall is not None else SourceType.NONE))
        return ModelProvenance(
            model="world", depended_on=True,   # every responded utterance rests on the world axis
            evidence_present=evidence, source_count=source_count,
            contradiction_count=contradiction, dominant_source=dom.value,
        )

    @staticmethod
    def _self(state) -> ModelProvenance:
        """Self = who am I. Evidence is self-material actually retrieved/surfaced (recall self_model,
        recurring subconscious patterns) — NOT the act of self-reflection, which is never penalised."""
        recall = getattr(state, "recall", None)
        patterns = getattr(state, "recurring_subconscious_patterns", None) or []
        self_model_present = bool(recall and getattr(recall, "self_model", ""))
        av = getattr(state, "attention_vector", None)
        mode = getattr(av, "cognitive_mode", "") if av else ""
        depended = mode in ("reflective", "existential") or self_model_present or bool(patterns)
        evidence = self_model_present or bool(patterns)
        source_count = (1 if self_model_present else 0) + len(patterns)
        contradiction = len(patterns) + (len(recall.tensions) if recall and getattr(recall, "tensions", None) else 0)
        dom = SourceType.MEMORY_RECALL if self_model_present else (
            SourceType.INFERENCE if depended else SourceType.NONE)
        return ModelProvenance(
            model="self", depended_on=depended, evidence_present=evidence,
            source_count=source_count, contradiction_count=contradiction, dominant_source=dom.value,
        )

    @staticmethod
    def _social(state, delta_social: float) -> ModelProvenance:
        """Social = who are you. Evidence is interaction history + correction signal."""
        conv = bool(getattr(state, "conversation_history", None))
        note = bool(getattr(state, "social_note", None))
        av = getattr(state, "attention_vector", None)
        mode = getattr(av, "cognitive_mode", "") if av else ""
        depended = mode == "social" or note or delta_social > 0.0
        evidence = conv or delta_social > 0.0
        contradiction = 1 if delta_social > 0.3 else 0   # a live correction is a social contradiction
        source_count = (1 if conv else 0) + (1 if delta_social > 0.0 else 0)
        dom = SourceType.CONVERSATION_CONTEXT if conv else (
            SourceType.USER_ASSERTION if delta_social > 0.0 else SourceType.NONE)
        return ModelProvenance(
            model="social", depended_on=depended, evidence_present=evidence,
            source_count=source_count, contradiction_count=contradiction, dominant_source=dom.value,
        )

    @staticmethod
    def _goal(state) -> ModelProvenance:
        """Goal = what are we doing. Weak evidential substrate by nature (spec §7)."""
        note = getattr(state, "active_goal_note", None)
        depended = bool(note)
        return ModelProvenance(
            model="goal", depended_on=depended, evidence_present=bool(note),
            source_count=1 if note else 0, contradiction_count=0,
            dominant_source=SourceType.INFERENCE.value if note else SourceType.NONE.value,
        )

    # ---- verification (per-cycle, inferred — never stored dead on a fragment) ---------------

    @staticmethod
    def _verification(state) -> Verification:
        """Was THIS utterance checked against something outside the system's own generation? For now
        the only live per-cycle witness is a deterministic arithmetic check having run (tier1). User
        confirmation lands a cycle late (it verifies the PRIOR turn) so it is not claimed here. Most
        cycles are honestly NONE — and saying so is the point."""
        # A resolved epistemic search is a within-store cross-check (weak witness → database_count).
        if (getattr(state, "executive", None)
                and getattr(state.executive, "epistemic_query", None)
                and getattr(state, "_did_epistemic_search", False)):
            return Verification.DATABASE_COUNT
        return Verification.NONE

    # ---- the grade -------------------------------------------------------------------------

    @staticmethod
    def _grade(world: ModelProvenance, verification: Verification,
               depended_models: list[ModelProvenance], self_conf: float) -> str:
        """Deterministic justification grade from the evidence picture (spec §6), then BOUNDED by the
        weakest model the utterance actually depends on (spec §12.4). Humility-by-default: when the
        evidence is ambiguous the instrument under-claims."""
        total_contra = sum(m.contradiction_count for m in depended_models)

        if verification in (Verification.EXTERNAL_WITNESS, Verification.USER_CONFIRMED):
            base = "KNOW"
        elif world.source_count >= 2 and total_contra == 0:
            base = "KNOW"
        elif world.source_count >= 1 and total_contra <= 1:
            base = "THINK"
        elif world.source_count >= 1:
            base = "SUSPECT"
        elif not world.evidence_present:
            # no grounded evidence at all. Confident + groundless = the confabulation signature.
            base = "NO_BASIS" if self_conf >= _CONFIDENT_BAR else "GUESS"
        else:
            base = "SUSPECT"

        # Bound by the weakest DEPENDED-ON model: leaning on a model that has no evidence caps the
        # grade (you cannot KNOW something that rests on a model standing on nothing). Never below
        # GUESS from this rule alone — absence of support is not itself a contradiction.
        order = ["NO_BASIS", "GUESS", "SUSPECT", "THINK", "KNOW"]
        idx = order.index(base)
        # The Library is a plausible prior, never proof (spec §3A): a claim resting on unverified
        # parametric testimony caps at THINK — two library lookups are not KNOW. External
        # corroboration (tier1/3/4) lifts the cap, because then it is no longer library-only.
        # D-0662 / J-3286: a looked-up page ('external_reference') is the same kind of ground: it is a reference
        # read, not a checked fact, so a page alone cannot lift a claim past THINK. Same lift (tier1/3/4 only);
        # it binds only when the page is the STRONGEST ground present, so remembered experience still outranks it.
        if (world.dominant_source in ("parametric_library", "external_reference")
                and verification not in (Verification.EXTERNAL_WITNESS, Verification.USER_CONFIRMED)):
            idx = min(idx, order.index("THINK"))
        for m in depended_models:
            if m.model == "world":
                continue
            if not m.evidence_present:
                idx = min(idx, order.index("SUSPECT"))
        return order[idx]

    # ---- entry point -----------------------------------------------------------------------

    def _compute(self, state, delta_social: float = 0.0) -> "EpistemicAssessment | None":
        """The shared grading core — the evidence picture → grade → assessment. Used by BOTH the
        post-Voice assess() (the honest end-of-cycle log) and the pre-Voice preassess() (Stage-A
        shadow). It already grades the DRAFT's self-confidence (Reflection.confidence, the POISON
        quantity), so it is correct at either moment in the cycle."""
        world  = self._world(state)
        selfm  = self._self(state)
        social = self._social(state, delta_social)
        goal   = self._goal(state)
        models = [world, selfm, social, goal]
        depended = [m for m in models if m.depended_on]

        verification = self._verification(state)

        # self-reported confidence: the entity's OWN certainty about the thought being voiced.
        # Reflection.confidence is the most apt (its draft is what Voice renders). This is the
        # POISON quantity — measured against evidence, never feeding it.
        refl = getattr(state, "reflection", None)
        self_conf = float(getattr(refl, "confidence", 0.5)) if refl else 0.5

        grade = self._grade(world, verification, depended, self_conf)
        justification = GRADE_SCORE.get(grade, 0.5)
        confab = round(self_conf - justification, 4)

        return EpistemicAssessment(
            grade=grade,
            justification=justification,
            self_reported_confidence=round(self_conf, 4),
            confabulation_signal=confab,
            dominant_source=world.dominant_source,
            verification=verification.value,
            evidence_present=world.evidence_present,
            source_count=world.source_count,
            contradiction_count=sum(m.contradiction_count for m in depended),
            models=[m.as_dict() for m in models],
        )

    def assess(self, state, output: str, delta_social: float = 0.0) -> "EpistemicAssessment | None":
        """Grade the utterance just produced and log it. Observe-only; returns the assessment (for
        tests / a future read path) but the orchestrator ignores it. Never raises into the cycle."""
        try:
            assessment = self._compute(state, delta_social)
            if assessment is None:
                return None
            self._log(state, assessment, output)
            if MODEL_TERMS_LEDGER:
                self._model_terms_shadow(state, assessment)
            grade, confab = assessment.grade, assessment.confabulation_signal
            # Surface the interesting cases in the live stream — overclaim or outright no-basis.
            if grade == "NO_BASIS" or confab >= 0.4:
                logger.info("[epistemic] %s (confab=%+.2f, conf=%.2f, src=%d) — %s", grade, confab,
                            assessment.self_reported_confidence, assessment.source_count, assessment.note())
            else:
                logger.debug("[epistemic] %s (confab=%+.2f, src=%d)", grade, confab, assessment.source_count)
            return assessment
        except Exception as exc:
            logger.debug("[epistemic] assess failed (non-fatal): %s", exc)
            return None

    @staticmethod
    def _frontier_model_terms(raw_input: str) -> list:
        """model_terms of the frontier entry this cycle's raw input is (exact question text, or the same Jaccard bar the
        frontier itself dedups at). [] when none. Read-only."""
        from core import frontier as _fr
        text = (raw_input or "").strip().rstrip(".")[:220]
        if not text:
            return []
        qt = _fr._toks(text)
        for q in _fr._load_ro().get("questions", []):
            terms = q.get("model_terms")
            if not terms:
                continue
            ot = set(q.get("toks") or [])
            if q.get("q") == text or (qt and ot and len(qt & ot) / max(1, len(qt | ot)) > 0.55):
                return list(terms)
        return []

    @staticmethod
    def _corroborated(terms: list, frags) -> set:
        """Terms found in the BODY of a fragment with origin reading/research or a human lived turn (computed live, never
        stored). The "[Looked up: ... (pursuit: <the question>)]" prefix quotes the question back, so it is cut off."""
        from core import model_terms as _mt
        found: set = set()
        want = set(terms)
        for f in frags or []:
            origin = getattr(f, "origin", None)
            if not (origin in ("reading", "research")
                    or (origin == "lived" and getattr(f, "input_type", None) == "human")):
                continue
            content = getattr(f, "content", "") or ""
            if origin == "research" and content.startswith("[") and "]" in content:
                content = content[content.find("]") + 1:]
            found |= want & _mt.tokens(content)
        return found

    def _model_terms_shadow(self, state, assessment) -> None:
        """J-3350 shadow row. Never raises, never changes the assessment."""
        try:
            terms = self._frontier_model_terms(getattr(state, "raw_input", ""))
            if not terms:
                return
            frags = getattr(state, "memory_fragments", None) or []
            left = [t for t in terms if t not in self._corroborated(terms, frags)]
            if not left:
                return
            world = self._world(state)
            world.evidence_present, world.source_count = False, 0
            world.dominant_source = SourceType.NONE.value
            depended = [m for m in (world, self._self(state), self._social(state, 0.0), self._goal(state)) if m.depended_on]
            refl = getattr(state, "reflection", None)
            self_conf = float(getattr(refl, "confidence", 0.5)) if refl else 0.5
            would = self._grade(world, self._verification(state), depended, self_conf)
            from core import shadow_log as _sl
            _sl.append(_MODEL_TERMS_SHADOW, {
                "ts": time.time(), "cycle_id": getattr(state, "cycle_id", ""), "terms": left,
                "real_grade": assessment.grade, "would_grade": would,
                "narrated_confidence": assessment.self_reported_confidence,
                "gap": round(assessment.self_reported_confidence - GRADE_SCORE.get(would, 0.5), 4),
            })
        except Exception as exc:
            logger.debug("[epistemic] model_terms shadow failed (non-fatal): %s", exc)

    def preassess(self, state, delta_social: float = 0.0) -> "EpistemicAssessment | None":
        """STAGE A (SHADOW, 2026-06-30, plan→research→plan): grade THIS cycle's DRAFT before Voice
        renders, store it on state.epistemic_assessment and
        log to a SEPARATE provenance_preassess.jsonl beside the post-Voice log. OBSERVE-ONLY: it sets a
        state field that NOTHING reads yet, and changes no behaviour — its only job is to prove the
        pre-Voice grade tracks the post-Voice one and to surface the overclaim cycles. Never raises."""
        try:
            assessment = self._compute(state, delta_social)
            if assessment is None:
                return None
            try:
                state.epistemic_assessment = assessment
            except Exception as exc:
                logger.debug("[epistemic] setting state.epistemic_assessment failed (non-fatal): %s", exc)
            self._log_pre(state, assessment)
            if assessment.grade == "NO_BASIS" or assessment.confabulation_signal >= 0.4:
                logger.info("[epistemic:pre] %s (confab=%+.2f, conf=%.2f, src=%d) — %s", assessment.grade,
                            assessment.confabulation_signal, assessment.self_reported_confidence,
                            assessment.source_count, assessment.note())
            return assessment
        except Exception as exc:
            logger.debug("[epistemic] preassess failed (non-fatal): %s", exc)
            return None

    def _log(self, state, a: "EpistemicAssessment", output: str) -> None:
        try:
            rec = {
                "ts":         time.time(),
                "cycle_id":   getattr(state, "cycle_id", ""),
                "input_type": getattr(state, "input_type", "human"),
                "raw_input":  (getattr(state, "raw_input", "") or "")[:160],
                "output":     (output or "")[:160],
                **a.as_dict(),
            }
            _LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception as exc:
            logger.debug("[epistemic] log write failed (non-fatal): %s", exc)

    def _log_pre(self, state, a: "EpistemicAssessment") -> None:
        """Stage-A shadow log: the pre-Voice grade + the draft, to a separate file so it can be joined
        on cycle_id against the post-Voice provenance_log.jsonl (gate (a): do the two grades track?)."""
        try:
            refl = getattr(state, "reflection", None)
            rec = {
                "ts":         time.time(),
                "cycle_id":   getattr(state, "cycle_id", ""),
                "phase":      "pre_voice",
                "input_type": getattr(state, "input_type", "human"),
                "raw_input":  (getattr(state, "raw_input", "") or "")[:160],
                "draft":      (getattr(refl, "draft", "") or "")[:200] if refl else "",
                **a.as_dict(),
            }
            _PREASSESS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(_PREASSESS_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception as exc:
            logger.debug("[epistemic] preassess log write failed (non-fatal): %s", exc)
