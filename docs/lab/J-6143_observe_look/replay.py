"""J-6143 read-only replay: what newly passes the look hand's verb gate once "observe" is in it.
No model, no writes outside stdout.  usage: python replay.py [data_root] [--show N]"""
import collections
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from core import hands as h, literal_will as lw  # noqa: E402
from nodes.inner_monologue_node import _observe_target  # noqa: E402

assert Path(lw.__file__).resolve().is_relative_to(ROOT)
DATA = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "C:/Nascence")
SHOW = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0

BOX = ("letterbox", "letter-box", "letter box", "mailbox", "mail-box", "mail box", "postbox", "post box")
BOX_OLD = ("check", "open", "look in", "look inside", "look into", "peer into", "peer in", "look at", "look",
           "inspect", "examine", "see")
GEN_OLD = ("look", "watch", "study", "gaze", "glance", "examine", "inspect", "peer", "see")


def gate(low, extra=()):
    return (h.wants(low, BOX_OLD + extra, BOX) or h.wants(low, GEN_OLD + extra, any_object_ok=True))


def candidate(r):
    """The (text, intention, reading) dispatch() would hand the look hand for this trace row, or None."""
    loc = r.get("location") or "study"
    tries = []
    if (r.get("act_kind") or "").lower() == "world" and r.get("act_object"):
        obj = "I will " + r["act_object"].strip().rstrip(".")
        tries.append((obj, "", lw.classify(obj, "", location=loc)))
    t, i = r.get("thought") or "", r.get("intention") or ""
    tries.append((t, i, lw.classify(t, i, location=loc)))
    for text, intent, readings in tries:
        for c in readings:
            if c["family"] == "look" and c["verdict"] == "DEED":
                if re.search(r"\b(perhaps|maybe|might|could|would like to|i wonder|someday|one day)\b",
                             (c.get("clause") or "").lower()):
                    return None          # dispatch drops weak intent before any hand
                return text, intent, c
    return None


rows = deed = old_pass = 0
new, noun_like, first_ts, last_ts = [], 0, None, None
with open(DATA / "data/hands_trace.jsonl", encoding="utf-8") as f:
    for line in f:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        rows += 1
        first_ts = first_ts or r.get("ts")
        last_ts = r.get("ts") or last_ts
        got = candidate(r)
        if not got:
            continue
        deed += 1
        text, intent, c = got
        low = f"{text} {intent}".lower()
        if gate(low):
            old_pass += 1
            continue
        if not gate(low, ("observe",)):
            continue
        hist = next((d.get("decision") for d in (r.get("dispatch") or []) if d.get("family") == "look"), "no-row")
        ob = re.search(r"(?<![a-z-])observe(?![a-z-])[^.!?]*", low)
        new.append({"ts": r.get("ts"), "loc": r.get("location") or "?", "hist": hist,
                    "looked": bool({"observe", "look"} & set(r.get("acted") or [])),
                    "target": _observe_target(low) or "room",
                    "clause_has": "observe" in (c.get("clause") or "").lower(),
                    "phrase": ob.group(0)[:90] if ob else ""})


def day(ts):
    return time.strftime("%Y-%m-%d", time.localtime(ts)) if ts else "?"


print(f"trace rows {rows} ({day(first_ts)} to {day(last_ts)}); look DEED candidates {deed}; "
      f"pass the old gate {old_pass}")
print(f"NEWLY PASS the gate: {len(new)}")
for key in ("hist", "looked", "target", "loc", "clause_has"):
    print(f"  {key}: {dict(collections.Counter(x[key] for x in new).most_common())}")
lead = collections.Counter()
for x in new:
    before = x["phrase"]
    lead[" ".join(before.split()[1:3])] += 1
print("  words after 'observe' (top 10):", dict(lead.most_common(10)))
recent = [x for x in new if x["ts"] and last_ts - x["ts"] < 14 * 86400]
print(f"  in the last 14 days of the trace: {len(recent)}")
for x in new[-SHOW:] if SHOW else []:
    print("   ", day(x["ts"]), x["loc"], x["hist"], x["target"], "|", x["phrase"])
