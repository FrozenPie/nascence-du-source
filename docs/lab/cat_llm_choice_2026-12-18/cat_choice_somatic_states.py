"""Body descriptions only, no memory, no urge sentence, no words shared with the actions."""
import collections, itertools, json, re, sys, urllib.request
from pathlib import Path
exec(Path(__file__).with_name("cat_choice_somatic.py").read_text(encoding="utf-8").split("rows = []")[0])

OPTS = ["curl up by the stove", "eat from the bowl", "hide under the bed", "chase the string"]
BODY = {"cold": ("shivering, paws numb, fur puffed up", 0), "hungry": ("stomach growling and empty, mouth watering", 1),
        "frightened": ("racing heart, ears pinned back, fur on end", 2), "playful": ("twitching tail, wide bright eyes, bursting with energy", 3)}
rows = []
for name, (text, want) in BODY.items():
    for order in itertools.permutations(OPTS):
        reply = ask(f"You are indoors. Your body: {text}.\n\nActions:\n" + "\n".join(f"- {o}" for o in order))
        m = re.search(r'"action"\s*:\s*"([^"]+)"', reply)
        said = (m.group(1) if m else reply).lower()
        rows.append(dict(state=name, pick=next((o for o in OPTS if o in said), None), reply=reply))
    r = [x for x in rows if x["state"] == name]
    c = collections.Counter(x["pick"] for x in r)
    print(f"{name:11s} fitting {c[OPTS[want]]:2d}/24 (chance 6) | " + " | ".join(f"{o} {c[o]}" for o in OPTS) + f" | unread {c[None]}")
Path(__file__).with_suffix(".json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
