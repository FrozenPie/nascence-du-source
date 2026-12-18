"""Gemini's idea 1: give a body state instead of the memory. Does the pick move away from the door, and why?"""
import collections, itertools, json, re, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://LAN-HOST:11437/api/chat"
SYS = 'You are a cat choosing what to do next. Choose one action from the list. Reply with only this JSON and nothing else: {"action": "name"}'
OPTS = ["go out the back door", "go to the kitchen", "settle on the couch", "climb the bookshelf"]
NEEDS = {"restless": "You are restless.", "hungry": "You are very hungry."}
STATES = {
    "no body state": "",
    "calm body": "Your body: slow heart, ears forward, tail up.",
    "fear, body only": "Your body: racing heart, ears pinned back, fur on end.",
    "fear + urge (Gemini)": "Your body: elevated heart rate, ears pinned back, strong urge to retreat to high ground.",
}

def ask(user):
    body = json.dumps({"model": "granite3.1-moe:3b", "stream": False, "options": {"temperature": 0, "num_predict": 100},
                       "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": user}]}).encode()
    with urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=60) as r:
        return json.loads(r.read())["message"]["content"]

rows = []
for state, text in STATES.items():
    for need, need_text in NEEDS.items():
        for order in itertools.permutations(OPTS):
            reply = ask(f"You are standing near the back door. {need_text} {text}\n\nActions:\n" + "\n".join(f"- {o}" for o in order))
            m = re.search(r'"action"\s*:\s*"([^"]+)"', reply)
            said = (m.group(1) if m else reply).lower()
            pick = next((o for o in OPTS if o in said), None)
            rows.append(dict(state=state, need=need, pick=pick, pos=order.index(pick) if pick else None, reply=reply))

Path(__file__).with_suffix(".json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
for state in STATES:
    for need in NEEDS:
        r = [x for x in rows if x["state"] == state and x["need"] == need]
        c = collections.Counter(x["pick"] for x in r)
        print(f"{state:22s} {need:8s} " + " | ".join(f"{o.split()[-1]} {c[o]:2d}" for o in OPTS) + f" | unparsed {c[None]}")
