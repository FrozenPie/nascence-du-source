"""J-4993 read-only replay of the verb-required look rule. No model, no writes outside stdout.
usage: python replay.py [data_root]   (default C:/Nascence; reads hands_trace and the 2026-11-25 census)"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from core import literal_will as lw, look_verb_shadow as lvs  # noqa: E402

assert Path(lw.__file__).resolve().is_relative_to(ROOT)
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence")


def jl(p):
    with open(p, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                pass


def look(thought, intention, location="study"):
    """(today DEED, kept by verb-required rule, kept by the wide-verb variant)"""
    for r in lw.classify(thought or "", intention or "", location=location or "study"):
        if r["family"] == "look" and r["verdict"] == "DEED":
            strict = bool(r["features"]["deed_grammar"])
            text = f"{thought or ''} {intention or ''}"
            return True, strict, strict or lvs.kept_wide(text)
    return False, False, False


labels = [r for r in jl(DATA / "docs/reviews/intent_action_labels_2026-11-25.jsonl") if r["family"] == "look"]
raw = [r for r in jl(DATA / "docs/reviews/intent_action_census_2026-11-25_raw.jsonl")
       if r["kind"] == "firm_will_declined" and r["family"] == "look"]
norm = lambda s: " ".join((s or "").lower().split())
tally = collections.defaultdict(collections.Counter)
unmatched = 0
for lab in labels:
    s = norm(lab["sentence"])
    hit = next((r for r in raw if s in norm(f"{r['thought']} {r.get('intention') or ''}")), None)
    if hit is None:   # census row did not carry the whole thought: judge the labelled sentence alone
        unmatched += 1
        hit = {"thought": lab["sentence"], "intention": ""}
    today, strict, wide = look(hit["thought"], hit.get("intention"))
    c = tally[lab["label"]]
    c["rows"] += 1
    c["deed_today"] += today
    c["deed_strict"] += strict
    c["deed_wide"] += wide
print("labelled look declines (sentence matched to census thought; unmatched %d)" % unmatched)
for k, v in tally.items():
    print(" ", k, dict(v))
for lab in labels:
    if lab["label"] == "REAL_ACT_REFUSED":
        print("  real:", lab["object"], "|", lab["sentence"])

h = collections.defaultdict(collections.Counter)
lost = []
for row in jl(DATA / "data/hands_trace.jsonl"):
    for d in row.get("dispatch") or []:
        if d.get("family") != "look" or d.get("decision") not in ("FIRE", "hand-declined"):
            continue
        today, strict, wide = look(row.get("thought"), row.get("intention"), row.get("location"))
        c = h[d["decision"]]
        c["rows"] += 1
        c["deed_today"] += today
        c["drop_strict"] += today and not strict
        c["drop_wide"] += today and not wide
        if d["decision"] == "FIRE" and today and not strict:
            lost.append((wide, d.get("object"), row.get("thought")))
print("hands_trace live look decisions, replayed on the current classifier")
for k, v in h.items():
    print(" ", k, dict(v))
with open(Path(__file__).with_name("fired_that_would_drop.jsonl"), "w", encoding="utf-8") as f:
    for wide, obj, t in lost:
        f.write(json.dumps({"kept_wide": wide, "object": obj, "thought": t}, ensure_ascii=False) + "\n")
