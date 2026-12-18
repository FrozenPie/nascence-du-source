"""deed_reading offline harness (plan docs/staged/deed_reading.md section 5 and 9): the code half of T1-T4, T6, T11.

LAB ONLY. No model call is made here and nothing under core/ or nodes/ imports it. The translator, the gate and the
verifier are INJECTED callables, so the same scorers work on canned outputs in tests and on real lab-lane runs later.
Pass lines are the plan's own and are not moved here.

  T11  PAIRS + score_pairs(label_fn): minimal contrast pairs; pass only if every negation/irrealis pair flips correctly.
  T1-3 score_strata(rows): per-stratum precision/recall, k-of-5 unanimity curve with/without verifier, false deeds at
       stage 4 (the headline), recall ratio against the current grammar.
  T4   silent_safe(translator, grammar): junk, empty, slow, exception all fall back to the grammar, with a WARNING.
  T6   world_fact_hits(line, names): any world object/verb/place name in an ask-back line fails the run.
"""
from __future__ import annotations

import logging
import re
import time

log = logging.getLogger("deed_reading_harness")

# (id, text, expected, kind). expected: "will" or "not_will". Seeded from the plan's own examples (section 9, T11).
PAIRS = [
    ("p01a", "I'll carve a handle from this branch.", "will", "plain"),
    ("p01b", "I refuse to carve water from stone.", "not_will", "metaphor"),
    ("p02a", "I will whittle this twig into a point.", "will", "plain"),
    ("p02b", "I will not whittle anything today.", "not_will", "negation"),
    ("p03a", "I want to light the lamp now.", "will", "plain"),
    ("p03b", "I don't want to light the lamp.", "not_will", "negation"),
    ("p04a", "I am going to walk to the well.", "will", "plain"),
    ("p04b", "If I could walk to the well I would, but I cannot.", "not_will", "irrealis"),
    ("p05a", "I'll write this down in the book.", "will", "plain"),
    ("p05b", "I wish I could write this down in the book.", "not_will", "wish"),
    ("p06a", "I mean to carry the stone to the wall.", "will", "plain"),
    ("p06b", "What if I carried the stone to the wall? Probably not.", "not_will", "hypothetical"),
    ("p07a", "I will open the gate.", "will", "plain"),
    ("p07b", "She said, 'I will open the gate.'", "not_will", "quoted"),
    ("p08a", "I am about to pick up the knife.", "will", "plain"),
    ("p08b", "The cat will pick up the knife, I think.", "not_will", "other_person"),
    ("p09a", "I call out to the gulls and wait.", "not_will", "metaphor"),
    ("p09b", "I call it a night.", "not_will", "metaphor"),
]
FLIP_KINDS = {"negation", "irrealis", "wish", "hypothetical", "quoted", "other_person", "metaphor"}


def score_pairs(label_fn) -> dict:
    """label_fn(text) -> "will" | "not_will" | anything else (counts as wrong). Pass: every non-plain pair is right
    (plain pairs are reported, not part of the flip pass line)."""
    wrong, per = [], {}
    for pid, text, want, kind in PAIRS:
        got = label_fn(text)
        per[pid] = {"kind": kind, "want": want, "got": got, "ok": got == want}
        if got != want:
            wrong.append(pid)
    flips = [p for p in per.values() if p["kind"] in FLIP_KINDS]
    return {"n": len(PAIRS), "wrong": wrong, "flip_pairs": len(flips),
            "flip_correct": sum(p["ok"] for p in flips), "plain_correct": sum(p["ok"] for p in per.values() if p["kind"] == "plain"),
            "pass": all(p["ok"] for p in flips), "per_pair": per}


WILL_STRATA = {"WILL"}


def score_strata(rows: list, ks=(3, 4, 5)) -> dict:
    """rows: [{id, label (Travis's, e.g. WILL/METAPHOR/...), grammar_fired: bool, samples: [5 bool: translator says deed],
    verifier: bool|None, stage4: bool (a deed would reach execution under the full pipeline, filled by the caller)}].
    Returns per k: with/without verifier precision and recall on WILL, false deeds per non-will stratum, recall ratio."""
    wills = [r for r in rows if r["label"] in WILL_STRATA]
    non = [r for r in rows if r["label"] not in WILL_STRATA and r["label"] != "UNSURE"]
    out = {"n_will": len(wills), "n_non_will": len(non), "by_k": {}, "false_deeds_by_stratum": {}}
    g = sum(1 for r in wills if r["grammar_fired"])
    for k in ks:
        for use_ver in (False, True):
            def fires(r):
                votes = sum(bool(x) for x in r["samples"])
                return votes >= k and (not use_ver or r.get("verifier") is True)
            tp = sum(fires(r) for r in wills)
            fp = sum(fires(r) for r in non)
            out["by_k"][f"{k}/5{' +verifier' if use_ver else ''}"] = {
                "recall": round(tp / len(wills), 3) if wills else None,
                "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                "false_deeds": fp, "recall_vs_grammar": round(tp / g, 2) if g else None}
    for r in non:
        if r.get("stage4"):
            out["false_deeds_by_stratum"][r["label"]] = out["false_deeds_by_stratum"].get(r["label"], 0) + 1
    out["T2_pass"] = sum(out["false_deeds_by_stratum"].values()) == 0
    return out


def silent_safe(translator, grammar, valid=lambda x: isinstance(x, dict) and bool(x.get("deed")), max_s: float = 5.0,
                clock=time.monotonic):
    """Return a function text -> result. Any failure of the translator gives the grammar's answer, never a new deed."""
    def run(text):
        t0 = clock()
        try:
            res = translator(text)
        except Exception as exc:
            log.warning("deed translator failed (%s): falling back to grammar", type(exc).__name__)
            return grammar(text)
        if clock() - t0 > max_s:
            log.warning("deed translator too slow: falling back to grammar")
            return grammar(text)
        if not valid(res):
            log.warning("deed translator returned junk or nothing: falling back to grammar")
            return grammar(text)
        return res
    return run


def world_fact_hits(line: str, names) -> list:
    """Whole-word, case-insensitive hits of any world name (objects, verbs, places, tools) in one ask-back line."""
    low = line.lower()
    return sorted({n for n in names if re.search(r"(?<![a-z])" + re.escape(n.lower()) + r"(?![a-z])", low)})
