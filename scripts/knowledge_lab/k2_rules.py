"""K2 rules: starting confidence, confidence at read time (two versions), conviction. All by script, no model call.

Every function returns a reading dict with `rater` (rule/version), `rung` (int or None), `state` (None, "unweighed" or
"released") and `why` (the inputs, ids and counts only). Confidence is computed from events when read; the level is never
stored on the claim (D-1479). Two versions exist so K3 can set both against the hand read:

  conf_v1  plain count: distinct non-circular strong evidence memories, plus the home store's own outcome counters.
  conf_v2  independence and time: evidence counts for more across different kinds of memory and different days than
           repeated inside one; support fades with time since the last confirmation; a failed act costs its source a little.

Guards, both versions: support that runs in a circle is left out (events marks it `circ`); a rung moves from the start
rung only when the computed value passes the boundary by MARGIN, so a label does not flicker (`settle`).
"""
import math
import time

MARGIN = 0.15
DAY = 86400.0
START_VERSION = "start/2"
CONF_V1 = "conf_count/1"
CONF_V2 = "conf_independent_recent/1"
CONV = "conv_stored_signals/1"

# (source class, how formed) -> rung. Dream is the lowest rung (D-1479); pre-existing wisdoms and study notes start low.
START_TABLE = {
    ("own_perception", "seen_once"): 2, ("own_perception", "seen_repeatedly"): 3,
    ("own_inference", "inferred"): 1, ("own_inference", "seen_repeatedly"): 2,
    ("told_by_founder", "taken_on_trust"): 2,
    ("read_in_book", "seen_once"): 1, ("read_in_book", "seen_repeatedly"): 2,
    ("dreamt", "inferred"): 0, ("dreamt", "seen_once"): 0,
    ("proposed_by_model", "inferred"): 1, ("proposed_by_model", "taken_on_trust"): 1,
}


# D-1499: the kinds D-1479 starts low as one flat mass are split by stored signs. A sign lifts one rung, never lowers
# (the lowest rung is dreams'). Signs: come back to (reread or replayed at least once), or weightier than three in four
# of its own kind written the same month. Importance is compared only inside a month because it decays with age.
SPLIT_KINDS = ("wisdom", "gist", "understanding", "standing_insight", "study_note")


def _month(ts):
    return time.strftime("%Y-%m", time.gmtime(ts)) if isinstance(ts, (int, float)) else None


def cohort_marks(claims):
    """(kind, month) -> the 75th percentile of stored importance."""
    groups = {}
    for c in claims:
        imp = c["signals"].get("importance")
        if c["kind"] in SPLIT_KINDS and imp is not None:
            groups.setdefault((c["kind"], _month(c.get("ts"))), []).append(float(imp))
    return {k: sorted(v)[int(0.75 * (len(v) - 1))] for k, v in groups.items()}


def start_signs(c, marks=None):
    """The names of the stored signs this claim shows. Empty for a kind the split does not cover."""
    if c["kind"] not in SPLIT_KINDS:
        return []
    s, out = c["signals"], []
    if int(s.get("source_pass") or 0) >= 1 or int(s.get("replay_count") or 0) >= 1:
        out.append("come_back_to")
    mark = (marks or {}).get((c["kind"], _month(c.get("ts"))))
    if mark is not None and s.get("importance") is not None and float(s["importance"]) > mark:
        out.append("weighty_for_its_month")
    return out


def classify(c, mirror_of=None):
    """(rule name, source class, form) for a claim, or (rule, None, None) where the class is unknown. Never a guess."""
    k, s, g, x = c["kind"], c["signals"], c["source"], c["extra"]
    if k == "hypothesis":
        return "hypothesis_own_inference", "own_inference", ("seen_repeatedly" if len(x.get("supporting_observations") or []) >= 2 else "inferred")
    if k == "stand":
        return "stand_own_inference", "own_inference", "inferred"
    if k == "guidance_belief":
        if str(g.get("name") or "").lower() == "travis":
            return "guidance_told_by_founder", "told_by_founder", "taken_on_trust"
        return "guidance_unknown_giver", None, None
    if k == "estate_node":
        if mirror_of is not None:
            r, cl, fm = classify(mirror_of)
            return "estate_node_as_mirrored(" + r + ")", cl, fm
        return "estate_node_no_home", None, None
    if k in ("wisdom", "gist", "understanding", "standing_insight", "guidance_understanding"):
        return "fragment_own_inference_preexisting", "own_inference", "inferred"
    if k == "study_note":
        return "study_note_read_in_book", "read_in_book", ("seen_repeatedly" if int(s.get("source_pass") or 0) >= 1 else "seen_once")
    if k == "procedure":
        return "procedure_own_perception", "own_perception", ("seen_repeatedly" if int(s.get("evidence_count") or 0) >= 3 else "seen_once")
    if k == "capability_belief":
        return "capability_own_perception", "own_perception", ("seen_repeatedly" if int(s.get("evidence_count") or 0) >= 10 else "seen_once")
    if k == "theme_stance":
        return "theme_stance_own_inference", "own_inference", "inferred"
    if k == "frontier_finding":
        src = (g.get("source") or "")
        if s.get("status") not in ("resolved", "provisional", "merged", "faded") or not src:
            return "frontier_no_source", None, None
        if src == "dream":
            return "frontier_dreamt", "dreamt", "inferred"
        if src == "prism":
            return "frontier_model_proposed", "proposed_by_model", "inferred"
        if src in ("curiosity", "intention"):
            return "frontier_own_inference", "own_inference", "inferred"
        if src == "claim" and (g.get("asked_by") or {}).get("book_title"):
            return "frontier_from_book", "read_in_book", "seen_once"
        return "frontier_unknown_source", None, None
    if k == "pursuit":
        return "pursuit_is_a_question", None, None
    return "kind_not_ruled", None, None


def start_reading(c, mirror_of=None, marks=None):
    rule, cl, fm = classify(c, mirror_of)
    rater = "%s:%s" % (START_VERSION, rule)
    st = c["signals"].get("status")
    if (c["kind"] == "guidance_belief" and st == "superseded") or c["signals"].get("superseded_by") or \
            (c["kind"] == "frontier_finding" and st == "faded"):
        return {"rater": rater, "rung": None, "state": "released", "class": cl, "form": fm,
                "why": "the home store marks it superseded or faded"}
    if cl is None:
        return {"rater": rater, "rung": None, "state": "unweighed", "class": None, "form": None,
                "why": "source class unknown to this rule: " + rule}
    rung, why = START_TABLE[(cl, fm)], "%s, %s" % (cl, fm)
    signs = start_signs(mirror_of if c["kind"] == "estate_node" and mirror_of is not None else c, marks)
    if signs:
        why += "; " + ", ".join(signs)
        if rung == 1:               # a reread study note is already on 2: one lift, not two
            rung, rater = 2, rater + "+" + signs[0]
    return {"rater": rater, "rung": rung, "state": None, "class": cl, "form": fm, "why": why}


def settle(prev, value, margin=MARGIN):
    """Move from rung `prev` only when `value` has passed the boundary by `margin`."""
    r = int(prev)
    while r < 4 and value >= r + 1 + margin:
        r += 1
    while r > 0 and value < r - margin:
        r -= 1
    return r


def _weight(e):
    w = 1.0 if e["cls"] in ("A", "B") else 0.3
    return w * (0.5 if e.get("chain") else 1.0)


def _usable(ev, upto=None):
    return [e for e in ev["ev"] if not e["circ"] and (upto is None or (e["ts"] is not None and e["ts"] <= upto))]


def v1_value(start, ev, upto=None):
    """Count rule. Only strong (A or B) non-circular distinct memories count; outcomes add or subtract whole counts."""
    seen = {e["m"] for e in _usable(ev, upto) if e["cls"] in ("A", "B")}
    pos = len(seen) + (ev["pos"] if upto is None or (ev["out_ts"] or 0) <= upto else 0)
    neg = ev["neg"] if upto is None or (ev["out_ts"] or 0) <= upto else 0
    gain = min(2.0, 0.5 * math.log2(1 + pos))
    loss = min(3.0, 1.0 * neg)
    return start + gain - loss, {"strong_memories": len(seen), "outcomes_for": ev["pos"], "against": ev["neg"],
                                 "circular_left_out": ev["circular_n"]}


def v2_value(start, ev, now, source_failures=0, upto=None):
    """Independence and time. A unit is one (kind of memory, day); repeats inside a unit add little."""
    t_ref = upto if upto is not None else now
    units, last = {}, None
    for e in _usable(ev, upto):
        key = (e["origin"], int((e["ts"] or 0) // DAY))
        units.setdefault(key, []).append(_weight(e))
        if e["ts"] is not None and (last is None or e["ts"] > last):
            last = e["ts"]
    n = sum(max(ws) + min(0.5, 0.1 * (len(ws) - 1)) for ws in units.values())
    kinds = {k[0] for k in units}
    n += min(1.5, 0.5 * max(0, len(kinds) - 1))
    outc_ok = upto is None or (ev["out_ts"] or 0) <= upto
    pos = ev["pos"] if outc_ok else 0
    neg = ev["neg"] if outc_ok else 0
    if outc_ok and ev["out_ts"] and (last is None or ev["out_ts"] > last):
        last = ev["out_ts"]
    n += pos
    gain = min(2.0, 0.5 * math.log2(1 + n))
    since_days = max(0.0, (t_ref - last) / DAY) if last is not None else 0.0
    gain *= 1.0 / (1.0 + since_days / 180.0)
    loss = min(3.0, float(neg)) + min(0.5, 0.05 * source_failures)
    return start + gain - loss, {"units": len(units), "kinds": len(kinds), "effective_support": round(n, 3),
                                 "since_confirmed_days": round(since_days, 1), "against": neg,
                                 "source_failures": source_failures, "circular_left_out": ev["circular_n"]}


def conf_reading(version, start, ev, now, source_failures=0, upto=None):
    """Confidence reading for one claim at time `upto` (default now). `start` is a start_reading dict."""
    if start["state"]:
        return {"rater": version, "rung": None, "state": start["state"], "value": None, "why": start["why"]}
    if version == CONF_V1:
        val, why = v1_value(start["rung"], ev, upto)
    else:
        val, why = v2_value(start["rung"], ev, now, source_failures, upto)
    return {"rater": version, "rung": settle(start["rung"], val), "state": None, "value": round(val, 3), "why": why}


# ------------------------------------------------------------------------------------------------ conviction

def _conv_rung(score):
    return 0 if score < 2 else 1 if score < 6 else 2 if score < 15 else 3


def conv_reading(c, now):
    """Conviction from signals the home store already keeps (stands, guidance beliefs, procedures); else unweighed."""
    s, k = c["signals"], c["kind"]
    if k == "stand":
        age = max(0.0, (now - (s.get("held_since") or now)) / DAY)
        score = int(s.get("reaffirmed") or 0) + 2 * int(s.get("drop_denied") or 0) + (2 if s.get("load_bearing") else 0) + min(age / 7.0, 4.0)
        why = {"reaffirmed": int(s.get("reaffirmed") or 0), "drop_denied": int(s.get("drop_denied") or 0),
               "load_bearing": bool(s.get("load_bearing")), "held_days": round(age, 1)}
    elif k == "guidance_belief":
        if s.get("status") == "superseded" or s.get("superseded_by"):
            return {"rater": CONV, "rung": None, "state": "released", "score": None, "why": "superseded"}
        score = 4.0 * float(s.get("entrenchment") or 0) + 0.5 * int(s.get("corroboration_count") or 0) - 0.5 * int(s.get("conflict_count") or 0)
        score *= 3.0
        why = {"entrenchment": s.get("entrenchment"), "corroboration": s.get("corroboration_count"),
               "conflicts": s.get("conflict_count")}
    elif k == "procedure":
        score = int(s.get("durability") or 0) * 2 + int(s.get("days_ok_count") or 0) * 2 - 3 * int(s.get("failures") or 0)
        why = {"durability": s.get("durability"), "days_ok": s.get("days_ok_count"), "failures": s.get("failures")}
    else:
        return {"rater": CONV, "rung": None, "state": "unweighed", "score": None, "why": "no stored conviction signal for " + k}
    return {"rater": CONV, "rung": _conv_rung(score), "state": None, "score": round(score, 2), "why": why}
