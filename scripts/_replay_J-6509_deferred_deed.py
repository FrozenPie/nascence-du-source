"""J-6509: replay the deferred-deed drop (core/deferred_deed.py) over the recorded FIRE rows (read-only).

Same shape as the J-6496 replay: every hands_trace row whose dispatch holds a FIRE; the clause each family fired on is
recovered with literal_will.classify (plus the "I will <act_object>" reading when act_kind is world); rows today's
weak-intent words already drop are left out. No hand is called, no model, nothing is written.
Run: python scripts/_replay_J-6509_deferred_deed.py [path-to-hands_trace.jsonl] [--list]
"""
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import deferred_deed as dfd, literal_will as lw

WEAK = re.compile(r"\b(perhaps|maybe|might|could|would like to|i wonder|someday|one day)\b")
NAMED = ("whether to light the lamp", "wait for the bed to drain", "before i untangle the netting",
         "meant to water the herbs", "hesitate to strike the flint")


def cands(r):
    here = r.get("location") or "study"; out = {}
    if (r.get("act_kind") or "").lower() == "world" and r.get("act_object"):
        for c in lw.classify("I will " + r["act_object"].strip().rstrip("."), "", location=here):
            if c.get("verdict") == "DEED":
                out.setdefault(c["family"], c)
    for c in lw.classify(r.get("thought") or "", r.get("intention") or "", location=here):
        if c.get("verdict") == "DEED":
            out.setdefault(c["family"], c)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = Path(args[0]) if args else ROOT / "data" / "hands_trace.jsonl"
    rows = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"FIRE"' not in line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if any(d.get("decision") == "FIRE" for d in (r.get("dispatch") or [])):
                rows.append(r)
    cut14 = rows[-1]["ts"] - 14 * 86400
    n = n14 = got = 0
    drop = collections.Counter(); drop14 = collections.Counter(); by_ph = collections.Counter(); named = collections.Counter()
    listing = []
    for r in rows:
        try:
            c0 = cands(r)
        except Exception:
            c0 = {}
        recent = r["ts"] >= cut14
        for d in r["dispatch"]:
            if d.get("decision") != "FIRE":
                continue
            n += 1; n14 += recent
            c = c0.get(d["family"])
            if not c:
                continue
            got += 1
            cl = c.get("clause") or ""
            if WEAK.search(cl.lower()):
                continue
            why = dfd.deferred_reason(cl, d.get("object") or "", r.get("intention") or "")
            if why:
                drop[d["family"]] += 1; by_ph[why] += 1
                if recent:
                    drop14[d["family"]] += 1
                for p in NAMED:
                    if p in cl.lower():
                        named[p] += 1
                listing.append((d["family"], why, cl))
    print(f"FIRE rows {len(rows)}, FIRE decisions {n} ({n14} in the last 14 days of the trace), clause recovered {got}")
    print(f"deferred drops: {sum(drop.values())} all time, {sum(drop14.values())} last 14 days")
    print("by phrase:", dict(by_ph.most_common()))
    print("by family (all):", dict(drop.most_common()))
    print("by family (14 d):", dict(drop14.most_common()))
    print("named refusals dropped:", {p: named[p] for p in NAMED})
    if "--list" in sys.argv:
        for row in listing:
            print("  %s | %s | %s" % row)


if __name__ == "__main__":
    main()
