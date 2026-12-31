"""
Result record, step 1: the read-only reader (J-6490, plan docs/staged/result_record.md sections 3, 6, 7; D-1634).

Builds the shared result rows as a VIEW over the logs already on disk. One row per act:
    what was held (joined afterwards, each item says how it was linked), what was done (hand, deed words, thought),
    what answered (answer, answer_class), whether the answer could have been no (from the hand's own history),
    and what came after (next thought, next row of the same hand, did the deed words or the hand change).

Reads only. No model call, no import of anything but core.procedures' two pure functions and the instruments-only
kind table scripts/refusal_kind_table.py (J-6530), no write under data/.
Safe while Du is up. Output goes to docs/lab/J-6490_data/ (or --out); the script refuses an --out inside data/.
Everything is capped at the window end, so a second run on a growing log gives byte-identical output.

    python scripts/result_record_read.py                 # the 14 days to 2026-12-24 19:41 UTC (J-6476's window)
    python scripts/result_record_read.py --until latest  # the 14 days to the newest graded world act
    python scripts/result_record_read.py --no-write      # counts only

Prints counts only. Rows hold Du's thoughts whole (nothing is cut here; a field that was already cut in its source
log is marked with a *_cut flag).
"""
from __future__ import annotations

import argparse
import bisect
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (before anything else from the tree, so the tree under test is the one imported)
from core.procedures import is_refusal, refusal_kind  # noqa: E402  pure: a word table over the answer text
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from refusal_kind_table import instrument_kind  # noqa: E402  J-6530: a kind for the plain sentences, instruments only

WINDOW_END = 1798141277.8     # 2026-12-24 19:41:17.8 UTC, the newest world row when J-6476 ran
WINDOW_DAYS = 14
LINK_S = 300                  # graded world row -> deed record (J-6476 pairs.py)
TRACE_S = 8                   # deed record / graded row -> hands_trace firing (scripts/replay_refusal_pairs.py)
SHADOW_S = 5                  # graded row -> refusal-kind shadow row
JUDGE_S = 0.6                 # deed record -> deed_link_shadow candidate_ts (the action fragment's rounded ts)
REPLY_S = 30                  # reply log row -> the deed it dispatched
RETRY_S = 86400               # "next try of the same hand" (J-6476)
STAGED = ("STAGE-place", "STAGE-busy", "DROP-no-hand")     # acts that left no deed row (design section 2.1)

# J-6480's hand labels (docs/reviews/refusal_hand_routing_2026-12-25.md, copied from scripts/replay_refusal_pairs.py):
# refusal numbers R1.. = the deed-linked refusals of the J-6476 window in time order. A judgement, not a measurement.
J6480_WRONG_HAND = (29, 30, 39, 46, 47, 50, 51, 52, 2, 22, 24, 38, 44, 56, 57, 58, 59)
J6480_CHANGED_ACT = (8, 9, 11, 16, 7, 21, 36, 45)
J6480_TRUE_NO = (6, 18, 42, 41, 3, 40, 53, 48, 31, 1, 5, 14, 54, 60)


def read_jsonl(path: Path) -> list:
    out = []
    if not Path(path).exists():
        return out
    with open(path, "r", encoding="utf-8") as f:          # read mode only
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except Exception:
                continue
            if isinstance(row, dict):
                out.append(row)
    return out


def answer_class(answer: str) -> str:
    """ok / refused_already / refused_precond / refused_skill / refused_object / refused_unknown / none (design
    section 3). The kind is the live one (core.procedures.refusal_kind) where that has one; where it says unknown,
    scripts/refusal_kind_table.py is asked (J-6530). That table is read by instruments only."""
    a = (answer or "").strip()
    if not a:
        return "none"
    if not is_refusal(a):
        return "ok"
    return "refused_" + instrument_kind(a)


def _rid(*parts) -> str:
    return hashlib.sha1("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:12]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


class _Near:
    """Nearest-in-time lookup over items grouped by a key. Items are (ts, payload)."""

    def __init__(self):
        self._by = collections.defaultdict(list)
        self._sorted = False

    def add(self, key, ts, payload):
        self._by[key].append((ts, len(self._by[key]), payload))

    def _sort(self):
        if not self._sorted:
            for v in self._by.values():
                v.sort(key=lambda x: (x[0], x[1]))
            self._keys = {k: [x[0] for x in v] for k, v in self._by.items()}
            self._sorted = True

    def nearest(self, key, ts, within, skip=None):
        """The nearest payload of this key with |dt| < within that skip() does not reject; ties go to the earlier."""
        self._sort()
        items = self._by.get(key)
        if not items:
            return None
        keys = self._keys[key]
        i = bisect.bisect_left(keys, ts)
        lo, hi, best = i - 1, i, None
        while lo >= 0 or hi < len(items):
            dl = ts - keys[lo] if lo >= 0 else None
            dh = keys[hi] - ts if hi < len(items) else None
            if dl is not None and (dh is None or dl <= dh):
                j, d = lo, dl
                lo -= 1
            else:
                j, d = hi, dh
                hi += 1
            if d >= within:
                break
            if skip is None or not skip(items[j][2]):
                best = items[j][2]
                break
        return best


def build(data_dir: Path, until: float | None = WINDOW_END, days: int = WINDOW_DAYS) -> dict:
    """Build the rows. Returns {"rows": [window rows], "summary": {...}}. Pure function of the files up to the cap."""
    data_dir = Path(data_dir)
    P_all = [p for p in read_jsonl(data_dir / "procedures_log.jsonl")
             if p.get("event") == "world" and isinstance(p.get("ts"), (int, float)) and ":" in str(p.get("key", ""))]
    if until is None:
        until = max((p["ts"] for p in P_all), default=0.0)
    P = [p for p in P_all if p["ts"] <= until + 0.05]
    now = max((p["ts"] for p in P), default=until)          # J-6476: the window ends at the newest graded world act
    cut = now - days * 86400
    cap = now + LINK_S                                       # nothing later than this is read into any join

    D = [d for d in read_jsonl(data_dir / "deed_records.jsonl")
         if isinstance(d.get("ts"), (int, float)) and d["ts"] <= cap]
    T = [t for t in read_jsonl(data_dir / "hands_trace.jsonl")
         if isinstance(t.get("ts"), (int, float)) and t["ts"] <= cap]
    T.sort(key=lambda t: t["ts"])
    K = [k for k in read_jsonl(data_dir / "procedures_refusal_kind_shadow.jsonl")
         if isinstance(k.get("ts"), (int, float)) and k["ts"] <= cap]
    O = [o for o in read_jsonl(data_dir / "own_act_links.jsonl")
         if isinstance(o.get("ts"), (int, float)) and o["ts"] <= cap]
    S = [s for s in read_jsonl(data_dir / "logs" / "deed_link_shadow.jsonl")
         if isinstance(s.get("candidate_ts"), (int, float)) and s["candidate_ts"] <= cap]
    C = [c for c in read_jsonl(data_dir / "compositions_log.jsonl")
         if isinstance(c.get("ts"), (int, float)) and c["ts"] <= now]
    R = [r for r in read_jsonl(data_dir / "conversational_action_log.jsonl")
         if isinstance(r.get("ts"), (int, float)) and r["ts"] <= now]

    rows: list[dict] = []

    def new_row(**kw) -> dict:
        row = {"rid": "", "row_v": "view1", "act_type": "hand", "src": [], "ts": None, "bound_ts": None, "mid": None,
               "fid": None, "cycle_id": None, "thought": "", "clause": None, "deed": "", "hand": "", "family": "",
               "hand_by": None,
               "other_hands": [], "decision": None, "answer": "", "answer_cut": False, "answer_class": "none",
               "graded": None, "kind_shadow": None, "hand_world": False, "place": None, "engine": None,
               "asked_basis": None, "source_class": None, "intention": None, "act_kind": None, "act_object": None,
               "held": [], "could_be_no": None, "after": None, "labels": {}}
        row.update(kw)
        rows.append(row)
        return row

    # ── 1. the middle of the row: deed records ────────────────────────────────────────────────────────────────
    deed_near = _Near()
    for d in sorted(D, key=lambda d: (d["ts"], str(d.get("fid")))):
        row = new_row(src=["deed"], ts=d["ts"], bound_ts=d.get("bound_ts"), mid=d.get("mid"), fid=d.get("fid"),
                      cycle_id=d.get("cycle_id"), thought=d.get("thought") or "", deed=d.get("deed") or "",
                      hand=d.get("hand") or "", decision="FIRE", answer=d.get("answer") or "",
                      place=d.get("place"), engine=d.get("engine"), asked_basis=d.get("asked_basis"),
                      source_class=d.get("source_class"))
        deed_near.add(row["hand"], row["ts"], row)
        if d.get("row_v"):                       # J-6531: fields written at the time of the act (core/result_row.py)
            row["row_v"] = d["row_v"]
            row["labels"]["row_v2"] = True
            row["family"] = d.get("family") or ""
            row["clause"] = d.get("clause") or None
            row["hand_by"] = d.get("hand_by")
            row["hand_world"] = bool(d.get("hand_world"))
            row["other_hands"] = list(d.get("other_hands") or [])
            row["held"] = [dict(h) for h in (d.get("held") or []) if isinstance(h, dict)]
            if d.get("graded_as"):
                row["labels"]["graded_as"] = d["graded_as"]
            for name in {d.get("family"), d.get("graded_as")} - {None, "", row["hand"]}:
                deed_near.add(name, row["ts"], row)          # J-6620: found by the family and the graded name too

    # ── 2. the trace: firings (whole answers), decisions, the thought and intention the dispatcher was handed ──
    fire_near = _Near()
    for ti, t in enumerate(T):
        for h in t.get("hands") or []:
            if isinstance(h, dict) and h.get("hand"):
                hts = h.get("ts") if isinstance(h.get("ts"), (int, float)) else t["ts"]
                fire_near.add(h["hand"], hts, {"ti": ti, "hand": h["hand"], "answer": h.get("answer") or "",
                                               "ts": hts, "row": None})

    def attach_trace(row: dict, f: dict) -> None:
        t = T[f["ti"]]
        f["row"] = row
        row["src"].append("trace")
        row["family"] = f["hand"]
        row["intention"] = t.get("intention") or ""
        row["act_kind"] = t.get("act_kind") or ""
        row["act_object"] = t.get("act_object") or ""
        if not row["thought"]:
            row["thought"] = t.get("thought") or ""
        if not row["place"]:
            row["place"] = t.get("location")
        if not row["cycle_id"]:
            row["cycle_id"] = t.get("cycle")
        if not row["answer"] and f["answer"]:
            row["answer"] = f["answer"]
        mine = None
        for e in t.get("dispatch") or []:
            if not isinstance(e, dict):
                continue
            if mine is None and e.get("family") == f["hand"] and e.get("decision") == "FIRE":
                mine = e
                continue
            if not row["labels"].get("row_v2"):          # a v2 row already carries them from the time of the act
                row["other_hands"].append({k: e.get(k) for k in ("family", "decision", "object", "reason") if e.get(k)})
        if mine is not None and mine.get("clause") and not row["clause"]:
            row["clause"] = mine["clause"]
        if row["intention"]:
            row["held"].append({"kind": "intention", "ref": None, "text": row["intention"],
                                "how": "trace_same_thought"})

    for row in list(rows):
        f = fire_near.nearest(row["family"] or row["hand"], row["ts"], TRACE_S, skip=lambda f: f["row"] is not None)
        if f is not None:
            attach_trace(row, f)
            row["labels"]["trace_join"] = "hand"
    # The percept writers name the hand by its source ("look.answer", "move.standpoint", "act.answer"); the trace
    # names the family ("look", "move", "fire"). Second pass: same answer text, else the same family prefix.
    loose = sorted((r for r in rows if "trace" not in r["src"]), key=lambda r: r["ts"])
    loose_ts = [r["ts"] for r in loose]
    for key in sorted(fire_near._by):
        for _ts, _i, f in sorted(fire_near._by[key], key=lambda x: (x[0], x[1])):
            if f["row"] is not None:
                continue
            i, near = bisect.bisect_left(loose_ts, f["ts"] - TRACE_S), []
            while i < len(loose) and loose_ts[i] <= f["ts"] + TRACE_S:
                r = loose[i]
                i += 1
                if "trace" in r["src"] or "." not in r["hand"]:
                    continue
                pre = r["hand"].split(".", 1)[0]
                same_answer = bool(f["answer"].strip()) and r["answer"].strip() == f["answer"].strip()
                if same_answer and pre in (f["hand"], "act"):
                    near.append((0, abs(r["ts"] - f["ts"]), i, r, "answer"))
                elif pre == f["hand"]:
                    near.append((1, abs(r["ts"] - f["ts"]), i, r, "family"))
            if near:
                near.sort(key=lambda x: x[:3])
                attach_trace(near[0][3], f)
                near[0][3]["labels"]["trace_join"] = near[0][4]

    # ── 3. the grade: procedures_log world rows, joined to a deed row by hand and nearest time ────────────────
    shadow_near = _Near()
    for k in K:
        shadow_near.add(k.get("key"), k["ts"], k)
    claims = collections.defaultdict(list)       # id(deed row) -> [(gap, p)]
    j_linked = {}                                # J-6476's own rule (nearest, a deed may be shared): id(p) -> row
    for p in P:
        fam = p["key"].split(":", 1)[1]
        d = deed_near.nearest(fam, p["ts"], LINK_S)
        if d is not None:
            j_linked[id(p)] = d
            claims[id(d)].append((abs(d["ts"] - p["ts"]), p["ts"], p))
    winner = {}
    for lst in claims.values():
        lst.sort(key=lambda x: (x[0], x[1]))
        winner[id(lst[0][2])] = True
    shared = 0
    for p in sorted(P, key=lambda p: p["ts"]):
        fam = p["key"].split(":", 1)[1]
        graded = {"ts": p["ts"], "outcome": p.get("outcome"), "rung": p.get("rung"), "where": p.get("where")}
        d = j_linked.get(id(p))
        if d is not None and winner.get(id(p)) and d["graded"] is None:
            row = d
        else:
            if d is not None:
                shared += 1
            f = fire_near.nearest(fam, p["ts"], TRACE_S, skip=lambda f: f["row"] is not None
                                  and (f["row"]["graded"] is not None or "deed" not in f["row"]["src"]))
            if f is not None and f["row"] is not None:
                row = f["row"]                       # a deed row kept under another hand name, found through the trace
                row["labels"]["graded_join"] = "via_trace"
            else:
                row = new_row(src=[], ts=p["ts"], hand=fam, decision="FIRE", place=p.get("where"))
                if f is not None:
                    attach_trace(row, f)
                ga = d["labels"].get("graded_as") if d is not None else None
                if ga and fam in (d["hand"], ga) and abs(d["ts"] - p["ts"]) <= TRACE_S:
                    # J-6620: one act, one deed record, two grades (the dispatcher's family and the name the hand
                    # graded itself under). The second grade keeps its own row and points at the same record.
                    row["src"].append("deed")
                    row["labels"]["deed_record_shared_with"] = d["hand"]
                    for key in ("fid", "mid", "bound_ts", "cycle_id", "thought", "deed", "answer", "clause"):
                        row[key] = d[key]
        row["family"] = fam
        row["src"].append("proc")
        row["graded"] = graded
        row["hand_world"] = True
        k = shadow_near.nearest(p["key"], p["ts"], SHADOW_S)
        if k is not None:
            row["src"].append("kind_shadow")
            row["kind_shadow"] = k.get("kind")
            if not row["answer"] and k.get("answer"):
                row["answer"], row["answer_cut"] = k["answer"], True     # the shadow log keeps 100 characters

    # ── 4. acts that left no deed row: firings with no record, and deeds held, busy or with no hand ───────────
    for key in sorted(fire_near._by):
        for _ts, _i, f in fire_near._by[key]:
            if f["row"] is None:
                row = new_row(src=[], ts=f["ts"], hand=f["hand"], decision="FIRE", answer=f["answer"])
                attach_trace(row, f)
    for t in T:
        for e in t.get("dispatch") or []:
            if not isinstance(e, dict):
                continue
            dec = str(e.get("decision") or "")
            if not dec.startswith(STAGED):
                continue
            new_row(src=["trace"], ts=t["ts"], cycle_id=t.get("cycle"), thought=t.get("thought") or "",
                    clause=e.get("clause") or None, deed=e.get("object") or "", hand=e.get("family") or "",
                    decision=dec, place=t.get("location"), intention=t.get("intention") or "",
                    act_kind=t.get("act_kind") or "", act_object=t.get("act_object") or "",
                    other_hands=[{k: x.get(k) for k in ("family", "decision", "object", "reason") if x.get(k)}
                                 for x in (t.get("dispatch") or []) if isinstance(x, dict) and x is not e])

    # ── 5. acts that are not hands: a tune, and a deed promised in a reply ────────────────────────────────────
    for c in C:
        faults = [str(x) for x in (c.get("faults") or [])]
        row = new_row(act_type="tune", src=["compositions"], ts=c["ts"], hand="tune", deed=str(c.get("file") or ""),
                      decision="FIRE", answer="; ".join(faults))
        row["labels"]["tune_ok"] = bool(c.get("ok"))
        row["labels"]["tries"] = len(c.get("tries") or [])
        if c.get("brief"):
            row["held"].append({"kind": "brief", "ref": str(c.get("file") or ""), "text": c["brief"],
                                "how": "by_construction"})
    for r in R:
        reply = {"kind": "reply", "ref": "%s@%s" % (r.get("cycle_id"), r["ts"]), "text": r.get("reply_excerpt") or "",
                 "how": "by_construction_log_join", "text_cut": True}      # the log keeps an excerpt of the reply
        taken = set()
        for dd in r.get("dispatched") or []:
            if not isinstance(dd, dict):
                continue
            fam = dd.get("family") or ""
            taken.add(fam)
            d = deed_near.nearest(fam, r["ts"], REPLY_S,
                                  skip=lambda x, a=(dd.get("answer") or ""): (x["answer"] or "") != a)
            if d is None:
                d = new_row(act_type="reply", src=[], ts=r["ts"], cycle_id=r.get("cycle_id"), hand=fam,
                            decision="FIRE", answer=dd.get("answer") or "", place=r.get("location"))
            d["src"].append("reply")
            d["held"].append(dict(reply))
        for cand in r.get("deed_candidates") or []:
            if isinstance(cand, dict) and cand.get("family") not in taken:
                row = new_row(act_type="reply", src=["reply"], ts=r["ts"], cycle_id=r.get("cycle_id"),
                              hand=cand.get("family") or "", clause=cand.get("clause") or None,
                              decision="reply-not-dispatched", place=r.get("location"))
                row["labels"]["clause_cut"] = True
                row["held"].append(dict(reply))

    # ── 6. answer_class, ids, order ───────────────────────────────────────────────────────────────────────────
    for row in rows:
        dec = row["decision"] or ""
        if row["act_type"] == "tune":
            row["answer_class"] = "ok" if row["labels"].get("tune_ok") else "refused_skill"
        elif dec.startswith("STAGE"):
            row["answer_class"] = "held"
        elif dec == "DROP-no-hand":
            row["answer_class"] = "no_hand"
        else:
            row["answer_class"] = answer_class(row["answer"])
        row["src"] = sorted(set(row["src"]))
        if not row["family"]:
            row["family"] = row["hand"].split(".", 1)[0]
    rows.sort(key=lambda r: (r["ts"], r["act_type"], r["hand"], r["decision"] or "", r["deed"], r["answer"]))
    seen = collections.Counter()
    for row in rows:
        base = _rid(row["act_type"], row["hand"], "%.3f" % row["ts"], row["decision"])
        seen[base] += 1
        row["rid"] = base if seen[base] == 1 else "%s-%d" % (base, seen[base])
    by_fid = {r["fid"]: r for r in rows if r["fid"]}

    # ── 7. held, joined afterwards. Each item says how; a judged or nearest-meaning link is never a certain one ─
    for o in O:
        if o.get("kind") != "link":
            continue
        row = by_fid.get(o.get("fid"))
        if row is None:
            act = o.get("act") or {}
            row = deed_near.nearest(act.get("hand"), o["ts"], 1.0)
        if row is None:
            continue
        row["src"] = sorted(set(row["src"] + ["own_act_link"]))
        row["held"].append({"kind": "own_question" if o.get("how") == "I asked" else "own_words",
                            "ref": o.get("claim_id"), "text": o.get("claim") or "",
                            "how": "nearest_meaning", "score": o.get("score")})
    judged = collections.Counter()
    for s in S:
        if s.get("candidate_type") != "deed":
            continue
        cands = [r for r in (deed_near.nearest(h, s["candidate_ts"], JUDGE_S) for h in deed_near._by) if r is not None]
        if not cands:
            judged["no_deed_row"] += 1
            continue
        row = min(cands, key=lambda r: (abs(r["ts"] - s["candidate_ts"]), r["rid"]))
        judged[str(s.get("verdict"))] += 1
        row["labels"].setdefault("stand_verdicts", collections.Counter())[str(s.get("verdict"))] += 1
        if s.get("verdict") == "linked":
            row["src"] = sorted(set(row["src"] + ["deed_link_shadow"]))
            row["held"].append({"kind": "stand", "ref": s.get("stand_id"), "text": s.get("stand_statement") or "",
                                "how": "judged"})
    for row in rows:
        sv = row["labels"].get("stand_verdicts")
        if sv is not None:
            row["labels"]["stand_verdicts"] = dict(sorted(sv.items()))
        row["held"].sort(key=lambda h: (h["kind"], str(h.get("ref")), h.get("text") or ""))

    # ── 8. could it be no: from each hand's own history up to the window end ──────────────────────────────────
    hist = collections.defaultdict(lambda: [0, 0])
    for row in rows:
        if row["decision"] != "FIRE":
            continue
        h = hist[(row["act_type"], row["family"])]
        h[0] += 1
        refused = (row["graded"] or {}).get("outcome") == "refused" or row["answer_class"].startswith("refused")
        h[1] += 1 if refused else 0
    for row in rows:
        a, r = hist.get((row["act_type"], row["family"]), (0, 0))
        # D-1670 (3): a rate from the hand's own history, offline only. `value` is kept for older readers.
        row["could_be_no"] = {"rate": round(r / a, 4) if a else None, "value": r > 0, "hand_acts": a,
                              "hand_refused": r, "basis": "history"}

    # ── 9. after: the next thought, the next row of the same hand, the next act of any hand ───────────────────
    t_ts = [t["ts"] for t in T]
    fired = [r for r in rows if r["decision"] == "FIRE" and r["act_type"] == "hand"]
    fired_ts = [r["ts"] for r in fired]
    same = collections.defaultdict(list)
    for r in rows:
        if r["act_type"] == "hand":
            same[r["family"]].append(r)
    pos = {}
    for lst in same.values():
        for i, r in enumerate(lst):
            pos[r["rid"]] = i
    for row in rows:
        after = {"next_thought": None, "next_same_hand": None, "next_act": None}
        i = bisect.bisect_right(t_ts, row["ts"] + 1.0)
        me = _norm(row["thought"])
        while i < len(T) and T[i]["ts"] <= now and _norm(T[i].get("thought")) == me:
            i += 1
        if i < len(T) and T[i]["ts"] <= now:
            after["next_thought"] = {"ts": T[i]["ts"], "gap_s": round(T[i]["ts"] - row["ts"], 1),
                                     "thought": T[i].get("thought") or ""}
        if row["act_type"] == "hand":
            lst, j = same[row["family"]], pos[row["rid"]] + 1
            if j < len(lst) and lst[j]["ts"] <= now:
                n = lst[j]
                after["next_same_hand"] = {
                    "rid": n["rid"], "gap_s": round(n["ts"] - row["ts"], 1), "decision": n["decision"],
                    "answer_class": n["answer_class"], "deed_changed": _norm(n["deed"]) != _norm(row["deed"]),
                    "answer_same": bool(row["answer"]) and _norm(n["answer"]) == _norm(row["answer"])}
            j = bisect.bisect_right(fired_ts, row["ts"])
            while j < len(fired) and fired[j]["rid"] == row["rid"]:
                j += 1
            if j < len(fired) and fired[j]["ts"] <= now:
                n = fired[j]
                after["next_act"] = {"rid": n["rid"], "hand": n["family"], "gap_s": round(n["ts"] - row["ts"], 1),
                                     "hand_changed": n["family"] != row["family"]}
        row["after"] = after

    # ── 10. the window, J-6480's labels, and the counts ───────────────────────────────────────────────────────
    def when(r):
        return r["graded"]["ts"] if r["graded"] else r["ts"]

    win = [r for r in rows if cut <= when(r) <= now + 0.05]
    by_graded_ts = {(r["family"], r["graded"]["ts"]): r for r in rows if r["graded"]}
    j_refusals = sorted((p for p in P if p["ts"] >= cut and p.get("outcome") == "refused" and id(p) in j_linked),
                        key=lambda p: p["ts"])
    for n, p in enumerate(j_refusals, 1):
        kind = ("wrong_hand" if n in J6480_WRONG_HAND else "changed_act" if n in J6480_CHANGED_ACT
                else "true_no" if n in J6480_TRUE_NO else "blind_repeat")
        r = by_graded_ts.get((p["key"].split(":", 1)[1], p["ts"]))
        if r is not None:
            r["labels"]["j6480_n"], r["labels"]["j6480_kind"] = n, kind
    summary = summarise(win, rows, now, cut, shared, len(j_refusals), judged, len(D), len(T))
    return {"rows": win, "summary": summary}


def summarise(win, all_rows, now, cut, shared, j_linked_refused, judged, n_deed_all, n_trace_all) -> dict:
    C = collections.Counter
    s: dict = {"window": {"end_ts": now, "start_ts": cut, "days": round((now - cut) / 86400, 2)},
               "rows_in_window": len(win), "rows_all_history": len(all_rows),
               "inputs_read": {"deed_records": n_deed_all, "hands_trace": n_trace_all}}
    s["rows_by_act_type"] = dict(sorted(C(r["act_type"] for r in win).items()))
    s["rows_by_decision"] = dict(sorted(C((r["decision"] or "").split(":")[0] for r in win).items()))
    s["rows_by_answer_class"] = dict(sorted(C(r["answer_class"] for r in win).items()))
    s["rows_by_src"] = dict(sorted(C("+".join(r["src"]) for r in win).items()))

    # J-6476 from the rows
    graded = sorted((r for r in win if r["graded"]), key=lambda r: r["graded"]["ts"])
    refused = [r for r in graded if r["graded"]["outcome"] == "refused"]
    has_deed = lambda r: "deed" in r["src"]                                             # noqa: E731
    byhand = collections.defaultdict(list)
    for r in graded:
        byhand[r["family"]].append(r)
    pairs = []
    for h in sorted(byhand):
        lst = byhand[h]
        for a, b in zip(lst, lst[1:]):
            if a["graded"]["outcome"] == "refused" and b["graded"]["ts"] - a["graded"]["ts"] <= RETRY_S:
                pairs.append((a, b))
    again = [(a, b) for a, b in pairs if b["graded"]["outcome"] == "refused"]
    both_deed = [(a, b) for a, b in again if has_deed(a) and has_deed(b)]
    both_ans = [(a, b) for a, b in again if a["answer"] and b["answer"]]
    s["j6476"] = {
        "world_acts": len(graded), "refused": len(refused),
        "refused_linked_to_deed_record_j6476_rule": j_linked_refused,
        "refused_with_own_deed_row": sum(1 for r in refused if has_deed(r)),
        "graded_rows_sharing_a_deed_record_all_history": shared,
        "next_tries_same_hand_within_a_day": len(pairs), "refused_again": len(again),
        "pairs_with_both_deed_records": len(both_deed),
        "pairs_deed_words_changed": sum(1 for a, b in both_deed if _norm(a["deed"]) != _norm(b["deed"])),
        "pairs_answer_word_for_word_same": sum(1 for a, b in both_deed if a["answer"].strip() == b["answer"].strip()),
        "refused_over_total_by_hand": {h: "%d/%d" % (sum(1 for r in v if r["graded"]["outcome"] == "refused"), len(v))
                                       for h, v in sorted(byhand.items())},
    }
    s["j6476"]["reproduced"] = (len(graded), len(refused), len(pairs), len(again)) == (131, 68, 49, 47)

    # how clean the joins are (D-1634's defeater, design section 7)
    deed_rows = [r for r in win if has_deed(r)]
    gaps = sorted(abs(r["graded"]["ts"] - r["ts"]) for r in graded if has_deed(r))
    no_class = sum(1 for r in deed_rows if r["answer_class"] == "none")
    no_deed = [r for r in refused if not has_deed(r)]
    no_answer = [r for r in refused if not r["answer"]]
    s["joins"] = {
        "deed_rows": len(deed_rows), "deed_rows_no_answer_class": no_class,
        "deed_rows_no_answer_class_pct": round(100.0 * no_class / max(1, len(deed_rows)), 1),
        "deed_rows_with_trace": sum(1 for r in deed_rows if "trace" in r["src"]),
        "deed_rows_with_clause": sum(1 for r in deed_rows if r["clause"]),
        "deed_rows_with_hand_by": sum(1 for r in deed_rows if r["hand_by"]),
        "refusals": len(refused), "refusals_no_deed_record": len(no_deed),
        "refusals_no_deed_record_pct": round(100.0 * len(no_deed) / max(1, len(refused)), 1),
        "refusals_no_deed_record_by_hand": dict(sorted(C(r["family"] for r in no_deed).items())),
        "deed_rows_trace_join": dict(sorted(C(r["labels"].get("trace_join", "none") for r in deed_rows).items())),
        "deed_rows_by_engine": dict(sorted(C((r["engine"] or "").split(":")[0] or "none" for r in deed_rows).items())),
        "fired_rows_no_deed_record_by_hand": dict(sorted(C(
            r["family"] for r in win if r["decision"] == "FIRE" and r["act_type"] == "hand" and not has_deed(r)).items())),
        "refusals_no_answer_from_any_log": len(no_answer),
        "refusals_no_answer_pct": round(100.0 * len(no_answer) / max(1, len(refused)), 1),
        "refusals_answer_only_cut_shadow": sum(1 for r in refused if r["answer_cut"]),
        "graded_to_deed_gap_s": {"n": len(gaps), "median": round(gaps[len(gaps) // 2], 2) if gaps else None,
                                 "max": round(gaps[-1], 2) if gaps else None,
                                 "over_2s": sum(1 for g in gaps if g > 2.0)},
        "graded_with_answer": sum(1 for r in graded if r["answer"]),
        "class_vs_grade": dict(sorted(C("%s|%s" % (r["graded"]["outcome"], r["answer_class"])
                                        for r in graded if r["answer"]).items())),
        "kind_shadow_vs_whole_answer": dict(sorted(C(
            "%s|%s" % (r["kind_shadow"], r["answer_class"]) for r in graded
            if r["kind_shadow"] and r["answer"] and not r["answer_cut"]).items())),
    }
    # J-6530: the refusal kinds side by side: the live table alone, and with the instruments-only table filling unknown
    s["joins"]["refusal_kind_graded_refusals"] = {
        "live_table": dict(sorted(C(refusal_kind(r["answer"]) for r in refused if r["answer"]).items())),
        "with_instrument_table": dict(sorted(C(instrument_kind(r["answer"]) for r in refused if r["answer"]).items())),
        "unknown_live": sum(1 for r in refused if r["answer"] and refusal_kind(r["answer"]) == "unknown"),
        "unknown_with_instrument_table": sum(1 for r in refused
                                             if r["answer"] and instrument_kind(r["answer"]) == "unknown"),
        "refusals": len(refused)}
    s["joins"]["fail_deed_rows_no_class_over_10pct"] = s["joins"]["deed_rows_no_answer_class_pct"] > 10.0
    s["joins"]["fail_refusals_no_deed_record_over_10pct"] = s["joins"]["refusals_no_deed_record_pct"] > 10.0
    s["joins"]["fail_refusals_no_row_with_an_answer_over_10pct"] = s["joins"]["refusals_no_answer_pct"] > 10.0

    # could it be no
    fired = [r for r in win if r["decision"] == "FIRE" and r["act_type"] == "hand"]
    hands = collections.defaultdict(list)
    for r in fired:
        hands[r["family"]].append(r)
    s["could_be_no"] = {
        "fired_rows": len(fired), "fired_rows_hand_never_refused": sum(1 for r in fired if not r["could_be_no"]["value"]),
        "hands_fired": len(hands), "hands_never_refused": sorted(h for h, v in hands.items()
                                                                 if not v[0]["could_be_no"]["value"]),
        "rate_by_hand": {h: {"rate": v[0]["could_be_no"]["rate"], "hand_acts": v[0]["could_be_no"]["hand_acts"],
                             "hand_refused": v[0]["could_be_no"]["hand_refused"]} for h, v in sorted(hands.items())},
        "ok_answers": sum(1 for r in fired if r["answer_class"] == "ok"),
        "ok_answers_from_a_hand_that_has_refused": sum(1 for r in fired if r["answer_class"] == "ok"
                                                       and r["could_be_no"]["value"]),
    }

    # held
    held = C()
    for r in win:
        for h in r["held"]:
            held["%s|%s" % (h["kind"], h["how"])] += 1
    s["held"] = {"rows_with_any": sum(1 for r in win if r["held"]),
                 "fired_hand_rows_with_any": sum(1 for r in fired if r["held"]),
                 "fired_hand_rows_with_a_certain_item": sum(
                     1 for r in fired if any(h["how"].startswith("by_construction") for h in r["held"])),
                 "items_by_kind_and_how": dict(sorted(held.items())),
                 "stand_judgements_all_history": dict(sorted(judged.items()))}

    # after
    s["after"] = {
        "fired_rows_with_next_thought": sum(1 for r in fired if r["after"]["next_thought"]),
        "fired_rows_with_next_same_hand": sum(1 for r in fired if r["after"]["next_same_hand"]),
        "refusals_next_act_other_hand": sum(1 for r in refused if (r["after"]["next_act"] or {}).get("hand_changed")),
        "refusals_next_act_same_hand": sum(1 for r in refused if r["after"]["next_act"]
                                           and not r["after"]["next_act"]["hand_changed"]),
        "refusals_no_next_act_in_window": sum(1 for r in refused if not r["after"]["next_act"]),
        "by_hand_after_a_refusal": {},
    }
    ref_by = collections.defaultdict(list)
    for r in refused:
        ref_by[r["family"]].append(r)
    for h, v in sorted(ref_by.items()):
        s["after"]["by_hand_after_a_refusal"][h] = {
            "refusals": len(v),
            "next_act_other_hand": sum(1 for r in v if (r["after"]["next_act"] or {}).get("hand_changed")),
            "next_same_hand_deed_changed": sum(1 for r in v if (r["after"]["next_same_hand"] or {}).get("deed_changed")),
            "next_same_hand_answer_same": sum(1 for r in v if (r["after"]["next_same_hand"] or {}).get("answer_same"))}

    # the three F-7709 counts
    fams = sorted({r["family"] for r in all_rows if r["family"] and len(r["family"]) >= 3})

    def names_other(r) -> bool:
        text = " " + re.sub(r"[^a-z]+", " ", ("%s %s" % (r["deed"], r["act_object"] or "")).lower()) + " "
        own = r["family"].replace("_", " ")
        if " %s" % own in text:
            return False
        return any(" %s " % f.replace("_", " ") in text for f in fams if f != r["family"])

    labelled = [r for r in refused if r["labels"].get("j6480_kind")]
    wrong = [r for r in labelled if r["labels"]["j6480_kind"] == "wrong_hand"]
    proxy = [r for r in refused if has_deed(r) and names_other(r)]
    kind_pairs = C("%s>%s" % (a["answer_class"], b["answer_class"]) for a, b in both_ans)
    s["f7709"] = {
        "retries_refused_again": len(again),
        "retries_with_both_answers": len(both_ans),
        "same_answer_text_across_retries": sum(1 for a, b in both_ans if a["answer"].strip() == b["answer"].strip()),
        "same_answer_text_and_deed_words_changed": sum(
            1 for a, b in both_ans if a["answer"].strip() == b["answer"].strip() and _norm(a["deed"]) != _norm(b["deed"])),
        "refused_precond_repeating": kind_pairs.get("refused_precond>refused_precond", 0),
        "retry_class_pairs": dict(sorted(kind_pairs.items())),
        "wrong_hand": {
            "countable_from_logs": False,
            "why": "the sentence dispatched (clause) and the reader that chose the hand (hand_by) are on no fired row",
            "fired_refusals_with_clause": sum(1 for r in refused if r["clause"]),
            "fired_refusals_with_hand_by": sum(1 for r in refused if r["hand_by"]),
            "j6480_hand_labelled_wrong_hand": len(wrong), "j6480_labelled_refusals": len(labelled),
            "word_proxy_deed_names_another_hand": len(proxy),
            "word_proxy_hits_among_labelled_wrong_hand": sum(1 for r in wrong if names_other(r)),
        },
    }
    return s


def _dump_rows(rows: list) -> str:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def write(result: dict, out_dir: Path, data_dir: Path) -> dict:
    out_dir = Path(out_dir)
    if _inside(out_dir, data_dir) or _inside(out_dir, ROOT / "data"):
        raise SystemExit("refusing to write under a data directory: %s" % out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    body = _dump_rows(result["rows"])
    summ = json.dumps(result["summary"], ensure_ascii=False, sort_keys=True, indent=1) + "\n"
    with open(out_dir / "result_rows.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    with open(out_dir / "result_rows_summary.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(summ)
    return {"rows_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "summary_sha256": hashlib.sha256(summ.encode("utf-8")).hexdigest(), "rows_bytes": len(body.encode("utf-8"))}


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Result record step 1: build the shared result rows from logs on disk.")
    ap.add_argument("--data", default=str(ROOT / "data"), help="directory holding the logs (read only)")
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-6490_data"), help="output directory, never data/")
    ap.add_argument("--until", default=str(WINDOW_END), help="window end as epoch seconds, or 'latest'")
    ap.add_argument("--days", type=int, default=WINDOW_DAYS)
    ap.add_argument("--no-write", action="store_true", help="print counts only")
    a = ap.parse_args(argv)
    assert _inside(Path(core.__file__), ROOT), "core was imported from outside this tree: %s" % core.__file__
    until = None if a.until == "latest" else float(a.until)
    result = build(Path(a.data), until=until, days=a.days)
    body = _dump_rows(result["rows"])
    print(json.dumps(result["summary"], ensure_ascii=False, sort_keys=True, indent=1))
    print("rows_sha256", hashlib.sha256(body.encode("utf-8")).hexdigest())
    if not a.no_write:
        info = write(result, Path(a.out), Path(a.data))
        print("wrote", str(Path(a.out) / "result_rows.jsonl"), info["rows_bytes"], "bytes")
    j = result["summary"]["joins"]
    failed = j["fail_deed_rows_no_class_over_10pct"] or j["fail_refusals_no_row_with_an_answer_over_10pct"]
    print("J-6476 reproduced:", result["summary"]["j6476"]["reproduced"], "| join fail:", failed,
          "| refusals with no deed record over 10 percent:", j["fail_refusals_no_deed_record_over_10pct"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
