"""J-6624: read-only replay for questions around acts, stage 0 (plan docs/staged/questions_around_acts.md).

For the stored water refusals and the stored willed-water thoughts, per question: did my own deed record hold an
answer at that time, how old was it, and when it did not, was that absence (nothing of the kind had happened), a
record that was not kept (it had happened, the hands trace shows it, the deed record did not hold it), or, when the
record did hold it, a retrieval failure (the thought that willed the act shows no word of it).

It runs the same builders as the live module (core.act_questions.build_before / build_after) on the record as it
stood before each act. Stores are opened for reading only; a hash canary is taken before and after. No model call.

  python scripts/act_questions_replay.py --data C:/Nascence/data --out <dir outside the repo>

Prints a summary; the per-case rows go to <out>/act_questions_replay_J-6624.jsonl.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import act_questions as AQ  # noqa: E402

FAMS = ("water", "water_fill")
DRY_RX = re.compile(r"barrel is dry", re.I)
WET_RX = re.compile(r"already wet through", re.I)
# instrument-side cue words, used only here to read a stored thought; none of this reaches Du
CUE_DRY = re.compile(r"\b(dry|empty|emptied|barrel|trickle|no water|rain)\w*", re.I)
CUE_WET = re.compile(r"\b(wet|soak|sodden|waterlog|damp|pool|drench|moist|saturat|flood|mud)\w*", re.I)
SPRING = re.compile(r"\bspring\b", re.I)


def read_jsonl(p: Path):
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
                if isinstance(r, dict):
                    yield r
            except ValueError:
                continue


def sha(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kind_of(ans: str) -> str:
    return "dry" if DRY_RX.search(ans or "") else "wet" if WET_RX.search(ans or "") else ""


def brought(held_text: str, thought: str):
    """Does the willing thought show a word of the held answer? None when the held answer is not a water refusal."""
    k = kind_of(held_text)
    if not k:
        return None
    return bool((CUE_DRY if k == "dry" else CUE_WET).search(thought or ""))


def med_days(xs) -> str:
    xs = [x for x in xs if x is not None]
    if not xs:
        return "n/a"
    q = statistics.quantiles(xs, n=4) if len(xs) >= 4 else [min(xs), statistics.median(xs), max(xs)]
    return "median %.1f d (quartiles %.1f to %.1f, n=%d)" % (statistics.median(xs) / 86400, q[0] / 86400, q[2] / 86400, len(xs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    assert not out.resolve().is_relative_to(data.resolve()), "output must not be under the data dir"
    out.mkdir(parents=True, exist_ok=True)
    stores = [data / "deed_records.jsonl", data / "hands_trace.jsonl"]
    canary0 = {str(p): sha(p) for p in stores}

    deeds = AQ.deed_rows(stores[0])
    deeds_ts = [float(r["ts"]) for r in deeds]
    first_rec = deeds_ts[0] if deeds_ts else float("inf")
    by_cycle = {}
    for r in deeds:
        by_cycle.setdefault(str(r.get("cycle_id") or "")[:24], r)

    # the hands trace: every answer a water hand ever gave (what happened), and the cases
    happened, cases = [], []
    for r in read_jsonl(stores[1]):
        disp = [d for d in (r.get("dispatch") or []) if d.get("family") in FAMS]
        # older rows carry the watering answer under the hand name "garden": the same deed, read here as water
        hands = [dict(h, hand="water" if h.get("hand") == "garden" else h["hand"]) for h in (r.get("hands") or [])
                 if isinstance(h, dict) and h.get("answer") and (h.get("hand") in FAMS or (h.get("hand") == "garden" and kind_of(h["answer"])))]
        full = by_cycle.get(str(r.get("cycle") or "")[:24])
        thought = (full or {}).get("thought") or r.get("thought") or ""
        base = {"ts": float(r.get("ts") or 0.0), "cycle": r.get("cycle") or "", "place": r.get("location") or "",
                "thought": thought, "thought_whole": bool(full)}
        for h in hands:
            ts = float(h.get("ts") or r.get("ts") or 0.0)
            happened.append({"ts": ts, "hand": h["hand"], "answer": h["answer"], "place": r.get("location") or "", "kind": kind_of(h["answer"]),
                             "cycle": str(r.get("cycle") or "")[:24]})
            if kind_of(h["answer"]):
                obj = next((d.get("object") or "" for d in disp if d.get("family") == h["hand"]), "") or (r.get("act_object") or "")
                cases.append(dict(base, case="refusal", kind=kind_of(h["answer"]), ts=ts, hand=h["hand"], object=obj, answer=h["answer"]))
        for d in disp:
            cases.append(dict(base, case="willed", kind="", hand=d["family"], object=d.get("object") or "", decision=d.get("decision") or "", answer=""))
    happened.sort(key=lambda x: x["ts"])

    def record_before(t: float, cyc: str) -> list:
        """The deed record as it stood before this act: nothing from the same thought (its own answer is not a past answer)."""
        import bisect
        return [r for r in deeds[:bisect.bisect_left(deeds_ts, t - 1.0)] if str(r.get("cycle_id") or "")[:24] != cyc]

    def happened_before(t: float, hand: str, place: str, kind: str = "", cyc: str = "") -> bool:
        return any(x["ts"] < t - 1.0 and x["cycle"] != cyc and x["hand"] == hand and (not place or x["place"] == place) and (not kind or x["kind"] == kind)
                   for x in happened)

    stats: dict = {}

    def tally(group: str, q: str, held: bool, age, why_not: str = "", was_brought=None):
        s = stats.setdefault((group, q), {"n": 0, "held": 0, "ages": [], "absent_never": 0, "absent_record_not_kept": 0,
                                          "held_refusal": 0, "retrieval_failure": 0, "brought": 0})
        s["n"] += 1
        if held:
            s["held"] += 1
            s["ages"].append(age)
            if was_brought is not None:
                s["held_refusal"] += 1
                s["brought" if was_brought else "retrieval_failure"] += 1
        else:
            s[why_not] += 1

    built = bad_items = cut = spring_thought = spring_record = 0
    n_ref = {"dry": 0, "wet": 0}
    with open(out / "act_questions_replay_J-6624.jsonl", "w", encoding="utf-8") as fo:
        for c in cases:
            t, hand, place, thought = c["ts"], c["hand"], c["place"], c["thought"]
            deed = ("water " + c["object"]).strip() if c["object"] and "water" not in c["object"].lower() else (c["object"] or "water")
            cyc = str(c["cycle"])[:24]
            rows = record_before(t, cyc)
            texts = {r["answer"] for r in rows}
            b = AQ.build_before(hand, deed, c["object"], {}, thought, c["cycle"], place, now=t, rows=rows, held=[], items=[])
            rr = (AQ.build_after(hand, deed, c["object"], {}, thought, c["answer"], "", c["cycle"], place, now=t, rows=rows,
                                 outcome="refused") if c["case"] == "refusal" else None)
            built += bool(b) and (c["case"] != "refusal" or bool(rr))
            for row in (b, rr):
                for q in (row or {}).get("questions", []):
                    for i in q["experience"] + q["told_or_read"]:
                        bad_items += not (i.get("source") and "age_s" in i)
                        cut += i["source"] in ("deed_record", "told_or_read") and i["text"] not in texts
            group = ("refusal_" + c["kind"]) if c["case"] == "refusal" else "willed_water"
            if c["case"] == "refusal":
                n_ref[c["kind"]] += 1
                spring_thought += bool(SPRING.search(thought))
            qb = {q["form"]: q for q in b["questions"]}
            sole = {"case": c["case"], "kind": c["kind"], "ts": t, "hand": hand, "place": place, "cycle": c["cycle"], "q": {}}
            # before: what will happen (newest answer same hand, same place)
            e = qb["what_will_happen"]["experience"]
            was = brought(e[0]["text"], thought) if e else None
            tally(group, "before.what_will_happen", bool(e), e[0]["age_s"] if e else None,
                  "absent_record_not_kept" if happened_before(t, hand, place, "", cyc) else "absent_never", was)
            sole["q"]["what_will_happen"] = {"held": bool(e), "age_s": e[0]["age_s"] if e else None, "brought": was,
                                             "unmet": qb["what_will_happen"]["unmet_earlier_answer"]}
            # before: what do I need (an earlier refusal of this hand, in the world's words)
            e = [i for i in qb["need_where"]["experience"] if i["kind"] == "earlier_refusal_same_hand"]
            was = brought(e[0]["text"], thought) if e else None
            tally(group, "before.need_where", bool(e), e[0]["age_s"] if e else None,
                  "absent_record_not_kept" if any(x["ts"] < t - 1.0 and x["cycle"] != cyc and x["hand"] == hand and x["kind"] for x in happened) else "absent_never", was)
            # before: how much (my last look at a thing my deed names); the hands trace keeps no looks to compare
            e = qb["how_much"]["experience"]
            tally(group, "before.how_much", bool(e), e[0]["age_s"] if e else None, "absent_record_not_kept" if t < first_rec else "absent_never")
            if rr:
                qa = {q["form"]: q for q in rr["questions"]}
                e = [i for i in qa["met_before"]["experience"] if i["kind"] == "same_answer_before"]
                tally(group, "after.met_before", bool(e), e[0]["age_s"] if e else None,
                      "absent_record_not_kept" if happened_before(t, hand, "", c["kind"], cyc) else "absent_never",
                      brought(e[0]["text"], thought) if e else None)
                # after: where else is there some. Instrument-side reading: does my record before this act name the spring
                sp = [r for r in rows if SPRING.search(str(r.get("answer") or "") + " " + str(r.get("deed") or ""))]
                spring_record += bool(sp)
                tally(group, "after.where_else(record names the spring)", bool(sp), (t - float(sp[-1]["ts"])) if sp else None,
                      "absent_record_not_kept" if t < first_rec else "absent_never", bool(SPRING.search(thought)) if sp else None)
            fo.write(json.dumps(sole, ensure_ascii=False) + "\n")

    canary1 = {str(p): sha(p) for p in stores}
    n = len(cases)
    print("cases: %d  (refusals: dry %d, wet %d; willed-water thoughts: %d)" % (n, n_ref["dry"], n_ref["wet"], n - n_ref["dry"] - n_ref["wet"]))
    print("deed record: %d rows, kept from %s; cases before the record began: %d" % (
        len(deeds), __import__("datetime").datetime.fromtimestamp(first_rec).strftime("%Y-%m-%d"), sum(c["ts"] < first_rec for c in cases)))
    print("rows built: %d of %d (%.0f%%); items without source or age: %d; texts not whole: %d" % (built, n, 100.0 * built / max(1, n), bad_items, cut))
    print("refusal thoughts naming the spring: %d of %d; refusals where the record before the act named the spring: %d" % (
        spring_thought, n_ref["dry"] + n_ref["wet"], spring_record))
    print("thoughts read whole (joined to the deed record): %d of %d; the rest are the hands trace copy" % (sum(c["thought_whole"] for c in cases), n))
    for (group, q) in sorted(stats):
        s = stats[(group, q)]
        print("%-14s %-44s n=%-4d held=%-4d not held=%-4d (never happened %d, happened but no record kept %d) | age %s | held a water refusal %d: in thought %d, retrieval failure %d" % (
            group, q, s["n"], s["held"], s["n"] - s["held"], s["absent_never"], s["absent_record_not_kept"], med_days(s["ages"]),
            s["held_refusal"], s["brought"], s["retrieval_failure"]))
    print("canary: stores unchanged by hash: %s" % (canary0 == canary1))
    (out / "act_questions_replay_J-6624_summary.json").write_text(json.dumps(
        {"cases": n, "refusals": n_ref, "built": built, "bad_items": bad_items, "not_whole": cut, "canary_ok": canary0 == canary1,
         "stats": {"%s|%s" % k: {kk: (vv if kk != "ages" else med_days(vv)) for kk, vv in v.items()} for k, v in stats.items()}},
        indent=1), encoding="utf-8")
    return 0 if canary0 == canary1 else 1


if __name__ == "__main__":
    sys.exit(main())
