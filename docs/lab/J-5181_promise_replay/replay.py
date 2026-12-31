"""J-5181: offline replay of the D-1098 B shadow detector prototype. Usage: python replay.py [DATA_DIR]
Joins data/conversational_action_log.jsonl to data/founder_conversation_log.jsonl by cycle_id (full replies),
runs detector_v0 over the 92 live rows since the guard restart, scores it against labels.json, then screens the
earlier 68 replies. Read-only; touches no live store."""
import json, sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detector_v0 import detect
DATA = sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence/data"
GATE = 1791023099.0   # guard restart 2026-10-03 23:24 NZ
act = [json.loads(l) for l in open(DATA + "/conversational_action_log.jsonl", encoding="utf-8") if l.strip()]
fl = [json.loads(l) for l in open(DATA + "/founder_conversation_log.jsonl", encoding="utf-8") if l.strip()]
by = {r["cycle_id"]: r for r in fl}
lab = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "labels.json"), encoding="utf-8"))
firm = {int(k) for k in lab["firm"]}; soft = {int(k) for k in lab["soft"]}
live = [(i + 1, a) for i, a in enumerate(act) if a["ts"] > GATE and a.get("live") and a["cycle_id"] in by]
print("action-log rows", len(act), "live since guard", len(live), "dispatched rows", sum(1 for _, a in live if a["dispatched"]))
flag = {}
for i, a in live:
    d = detect(by[a["cycle_id"]]["entity"], by[a["cycle_id"]]["human"])
    if d:
        flag[i] = d
print("flagged", len(flag), "of", len(live))
print("firm", sorted(firm), "caught", sorted(firm & set(flag)))
print("soft", sorted(soft), "caught", sorted(soft & set(flag)))
print("false positives", sorted(set(flag) - firm - soft))
for i in sorted(flag):
    for d in flag[i]:
        print(" ", i, "FIRM" if i in firm else "SOFT" if i in soft else "FP", d["kind"], d["form"], d["verb"], "|", d["clause"][:80])
print("existing classify+guard chain on the 7 hand-labelled rows:")
cc = dict(live)
for i in sorted(firm | soft):
    a = cc[i]
    print(" ", i, "cands", [c["family"] for c in a["deed_candidates"]], "guard", [g["verdict"] for g in a.get("guard", [])], "dispatched", a["dispatched"])
liveset = {a["cycle_id"] for _, a in live}
ho = [r for r in fl if r["cycle_id"] not in liveset]
hp = lab["heldout_positive"]
hf = {}
for k, r in enumerate(ho):
    d = detect(r["entity"], r["human"])
    if d:
        hf[k] = d
print("held-out replies", len(ho), "flagged", sorted(hf), "hand-found positives", sorted(int(k) for k in hp),
      "caught", sorted(set(hf) & {int(k) for k in hp}))
live_hours = None
try:
    hrs = set(); t0 = GATE
    for l in open(DATA + "/hands_trace.jsonl", encoding="utf-8", errors="replace"):
        try:
            t = float(json.loads(l)["ts"])
        except Exception:
            continue
        if t >= t0:
            hrs.add(int(t // 3600))
    live_hours = len(hrs)
except Exception:
    pass
print("distinct clock hours with a hands_trace row since the gate (Du-live hours, approx):", live_hours,
      "| live replies per live hour:", round(len(live) / live_hours, 3) if live_hours else None,
      "| expected hand-labelled hits in 60 live hours:", round(7 / len(live) * 60 * len(live) / live_hours, 2) if live_hours else None)
