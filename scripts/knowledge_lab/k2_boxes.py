"""K2 boxes: groups of claims made by script. Membership is a link naming the rule; each box has its own two readings.

Rules (all keyed on facts the home stores keep; a key shared by one claim only makes no box):
  same_source        same book (source id), same object, same cycle, same giver
  same_session       same encounter (a sitting), or same day within one kind of fragment claim
  same_subject       same domain (guidance), same estate type and parent, same theme
  same_question      same pursuit question text, same frontier question text (normalised)
  same_held_claim    the K1 mirror pairs (an estate node and the stand or guidance belief it copies)
A box reading is made from the box's own pooled events, never an average of its members' readings:
  confidence  start = the lowest member start (a stated rule); then the same count rule as conf_v1 over the union of
              distinct non-circular strong memories and the sum of outcome counts.
  conviction  the same conv rule over the summed signal counts of the members that have any.
"""
import hashlib
import re

from . import k2_rules as R

BOX_VERSION = "box/1"
DAY = 86400.0


def _norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", (t or "").lower())).strip()


def _keys(c):
    """(rule, key) pairs a claim belongs under."""
    k, s, g, x = c["kind"], c["signals"], c["source"], c["extra"]
    out = []
    if g.get("source_id"):
        out.append(("same_source", "book:%s" % g["source_id"]))
    if g.get("object_id"):
        out.append(("same_source", "object:%s" % g["object_id"]))
    if g.get("cycle_id"):
        out.append(("same_source", "cycle:%s" % g["cycle_id"]))
    if k == "guidance_belief" and g.get("name"):
        out.append(("same_source", "giver:%s" % g["name"]))
    if g.get("encounter_id"):
        out.append(("same_session", "encounter:%s" % g["encounter_id"]))
    elif c["store"] == "fragments" and c.get("ts"):
        out.append(("same_session", "%s:day:%d" % (k, int(c["ts"] // DAY))))
    if k == "guidance_belief" and x.get("domain"):
        out.append(("same_subject", "guidance_domain:%s" % x["domain"]))
    if k == "estate_node" and x.get("type"):
        out.append(("same_subject", "estate:%s:%s" % (x["type"], x.get("parent_id") or "-")))
    if k == "theme_stance" and x.get("theme_name"):
        out.append(("same_subject", "theme:%s" % x["theme_name"]))
    if k == "pursuit" and x.get("question"):
        out.append(("same_question", "pursuit:%s" % _norm(str(x["question"]))))
    if k == "frontier_finding" and x.get("q"):
        out.append(("same_question", "frontier:%s" % _norm(str(x["q"]))))
    return out


def make(claims, mirror_pairs):
    """box id -> {"rule", "key_hash", "members": [claim id]}. Only boxes of two or more."""
    raw = {}
    for c in claims:
        for rule, key in _keys(c):
            raw.setdefault((rule, key), []).append(c["id"])
    for a, b in mirror_pairs:
        raw.setdefault(("same_held_claim", "pair:%s|%s" % tuple(sorted((a, b)))), []).extend([a, b])
    out = {}
    for (rule, key), mem in raw.items():
        mem = sorted(set(mem))
        if len(mem) < 2:
            continue
        h = hashlib.sha1(("%s|%s" % (rule, key)).encode("utf-8")).hexdigest()[:16]
        out["box:%s:%s" % (rule, h)] = {"rule": rule + "/" + BOX_VERSION, "key_hash": h, "members": mem}
    return out


def readings(box, by_id, ev, start, now):
    """The box's own confidence and conviction readings from pooled events."""
    mem = [by_id[m] for m in box["members"]]
    sts = [start[m["id"]] for m in mem]
    weighed = [s for s in sts if s["rung"] is not None]
    if not weighed:
        conf = {"rater": R.CONF_V1 + "+" + BOX_VERSION, "rung": None, "state": "unweighed", "why": "no member has a weighed start"}
    else:
        base = min(s["rung"] for s in weighed)
        seen, pos, neg, circ = set(), 0, 0, 0
        for m in mem:
            e = ev[m["id"]]
            seen |= {x["m"] for x in e["ev"] if not x["circ"] and x["cls"] in ("A", "B")}
            pos += e["pos"]
            neg += e["neg"]
            circ += e["circular_n"]
        pooled = {"ev": [{"m": mm, "ts": None, "origin": None, "cls": "A", "circ": False} for mm in sorted(seen)],
                  "pos": pos, "neg": neg, "out_ts": None, "circular_n": circ}
        val, why = R.v1_value(base, pooled)
        why.update({"members": len(mem), "members_weighed": len(weighed), "start": base})
        conf = {"rater": R.CONF_V1 + "+" + BOX_VERSION, "rung": R.settle(base, val), "state": None, "value": round(val, 3), "why": why}
    # conviction: pool the stand-like counters by summing the signals, then score once
    kinds = {m["kind"] for m in mem}
    cv = [R.conv_reading(m, now) for m in mem]
    scored = [r for r in cv if r["rung"] is not None]
    if not scored:
        conv = {"rater": R.CONV + "+" + BOX_VERSION, "rung": None, "state": "unweighed", "why": "no member has a stored conviction signal"}
    else:
        pooled_score = sum(r["score"] for r in scored)
        conv = {"rater": R.CONV + "+" + BOX_VERSION, "rung": R._conv_rung(pooled_score), "state": None,
                "score": round(pooled_score, 2), "why": {"members_scored": len(scored), "members": len(mem), "kinds": sorted(kinds)}}
    return conf, conv
