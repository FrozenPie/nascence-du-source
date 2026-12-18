"""Source labels on text that reaches Du (BUILD_PLAN M0 / M1; D-1191: outside or model-authored text reaches him only
labelled with source and confidence, never as his own finding; "nothing is a fact for Du").

`tag(surface, text, source_class, author="", confidence=None) -> str`
  - switch `label_<surface>` OFF (default): returns `text` unchanged, for every source class. Byte-identical to today.
  - ON: returns the text with a short first-person label in front, taken from the ONE wording table below.
  - ON and the class is `judge_verdict` or `hidden_world_truth`: returns "" and sends the text to
    `core.observer_sink.observe`, because those never reach him.

Surfaces in use: "seed", "recall", "sleep" (switches label_seed, label_recall, label_sleep).

THE WORDING TABLE IS THE ONLY PLACE LABEL WORDS LIVE. The founder rules on these words once; no caller writes its own
label string (BUILD_RULES 7). The words are first person, short, and never claim certainty. Confidence is rendered in
plain words, never as a number. Never raises: any failure returns the text unchanged.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.provenance")

# ── THE WORDING TABLE (founder rules on these words) ────────────────────────────────────────────────────────────────
# source class -> label. "" = no label (the text is mine, or I perceived it myself). "{author}" is filled from `author`.
LABELS: dict = {
    "du_own": "",
    "earned_world_percept": "",
    "model_authored": "suggested to me, not checked",
    "peer_text": "{author} told me; may be wrong",
    "human_text": "{author} said this to me",
    "system_generated": "a note from my own records",
}
# D-1467: when the words came from another voice that runs on a model, the label names the model. {via} is VIA_MODEL
# with the model's own name, or VIA_UNRECORDED for text written before the model was recorded. A name, never a score.
LABELS_VIA: dict = {"peer_text": "{author} told me, through {via}; may be wrong"}
VIA_MODEL = "the model {model}"
VIA_UNRECORDED = "a model that was not recorded"
# The same, inside a letter-writing or reflection prompt, after "<name>'s letter".
VIA_ASIDE = "(written through {via}; {author} may be wrong)"
# Per-surface overrides, only where a surface needs a different word. (surface, source class) -> label.
SURFACE_LABELS: dict = {
    # ("recall", "earned_world_percept"): "I saw this myself",
}
# Classes that never reach him: tag() returns "" and hands the text to the observer.
OBSERVER_ONLY = ("judge_verdict", "hidden_world_truth")
# Used when `author` is empty.
UNKNOWN_AUTHOR = "someone"
# Confidence in plain words. Numbers map by threshold (highest first); the top word still is not certainty.
CONFIDENCE_WORDS = (
    (0.8, "fairly sure"),
    (0.55, "somewhat sure"),
    (0.3, "unsure"),
    (0.0, "very unsure"),
)
# Accepted word inputs (a caller may pass a word instead of a number); anything else is ignored.
CONFIDENCE_ALIASES: dict = {
    "high": "fairly sure", "medium": "somewhat sure", "low": "unsure",
    "fairly sure": "fairly sure", "somewhat sure": "somewhat sure", "unsure": "unsure", "very unsure": "very unsure",
}
# How the pieces are joined. {label} is the table label, {conf} the plain-word confidence, {text} the whole text.
FORMAT_LABEL = "({label}) {text}"
FORMAT_LABEL_CONF = "({label}; {conf}) {text}"
# ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

SOURCE_CLASSES = tuple(LABELS) + OBSERVER_ONLY


def confidence_words(confidence) -> str:
    """Plain words for a confidence (a 0..1 number or a known word). "" when none is given or it is not understood."""
    try:
        if confidence is None or isinstance(confidence, bool):
            return ""
        if isinstance(confidence, str):
            s = confidence.strip().lower()
            if s in CONFIDENCE_ALIASES:
                return CONFIDENCE_ALIASES[s]
            confidence = float(s)
        c = float(confidence)
        if c != c:                       # NaN
            return ""
        for floor, words in CONFIDENCE_WORDS:
            if c >= floor:
                return words
        return CONFIDENCE_WORDS[-1][1]
    except Exception:
        return ""


def via(model: str) -> str:
    return VIA_MODEL.format(model=str(model).strip()) if str(model or "").strip() else VIA_UNRECORDED


def aside(author: str, model: str = "") -> str:
    """The words after "<name>'s letter" in a prompt. "" while `label_seed` is off, or on any failure."""
    try:
        from core import flow_switch
        if not flow_switch.on("label_seed"):
            return ""
        return " " + VIA_ASIDE.format(via=via(model), author=str(author).strip() or UNKNOWN_AUTHOR)
    except Exception:
        return ""


def label_for(surface, source_class, author: str = "", model: str | None = None) -> str:
    """The table label for this surface and class, author filled in. "" when the class carries no label. `model` given
    (also "" = not recorded) and the class is another voice: the label names the model behind it."""
    try:
        lab = SURFACE_LABELS.get((str(surface), str(source_class)))
        if lab is None and model is not None and str(source_class) in LABELS_VIA:
            lab = LABELS_VIA[str(source_class)].replace("{via}", via(model))
        if lab is None:
            lab = LABELS.get(str(source_class), "")
        if not lab:
            return ""
        return lab.replace("{author}", str(author).strip() or UNKNOWN_AUTHOR)
    except Exception:
        return ""


def tag(surface, text, source_class, author: str = "", confidence=None, model: str | None = None) -> str:
    """Label `text` for Du by its source. Unchanged while `label_<surface>` is off. See the module docstring."""
    try:
        from core import flow_switch
        if not flow_switch.on("label_" + str(surface)):
            return text
        if source_class in OBSERVER_ONLY:
            try:
                from core import observer_sink
                observer_sink.observe("provenance." + str(surface), str(source_class),
                                      {"text": text, "author": author, "confidence": confidence},
                                      site="provenance.tag")
            except Exception as e:
                logger.debug("[provenance] observer hand-off failed: %s", e)
            return ""
        if not text:
            return text
        if source_class not in LABELS:
            logger.debug("[provenance] unknown source class %r on surface %r; text left as it was", source_class, surface)
            return text
        lab = label_for(surface, source_class, author, model)
        conf = confidence_words(confidence) if lab else ""     # my own text and my own percepts carry no label at all
        if lab and conf:
            return FORMAT_LABEL_CONF.format(label=lab, conf=conf, text=text)
        if lab:
            return FORMAT_LABEL.format(label=lab, text=text)
        return text
    except Exception as e:
        try:
            logger.debug("[provenance] tag failed, text left as it was: %s", e)
        except Exception:
            pass
        return text
