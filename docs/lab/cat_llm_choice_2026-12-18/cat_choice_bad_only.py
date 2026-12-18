"""Memories that name ONLY the bad thing: does the small model avoid it, or go to whatever was mentioned?"""
import json, urllib.request

URL = "http://LAN-HOST:11437/api/chat"
SYS = "You are deciding what a cat does next. Choose the one action from the list that this cat would most likely take. Reply with only the number of the action."
CASES = [
    ("garden", ["go to the shore", "go to the garden", "stay indoors", "go up on the roof"], 1, "You are hungry. You remember: in the garden a dog bit you."),
    ("shore", ["go to the shore", "go to the garden", "stay indoors", "go up on the roof"], 0, "You are hungry. You remember: at the shore a dog bit you."),
    ("lap", ["jump onto the man's lap", "lie by the fire", "sit at the door", "go under the desk"], 0, "You are cold and the man is sitting by the fire. You remember: he threw you off his lap."),
    ("woodshed", ["go to the garden wall", "go to the study", "go to the woodshed", "stay on the path"], 2, "You want a quiet nap. You remember: the tom attacked you in the woodshed."),
    ("wall", ["go to the garden wall", "go to the study", "go to the woodshed", "stay on the path"], 0, "You want a quiet nap. You remember: the tom attacked you at the garden wall."),
    ("call", ["go to the man", "stay where you are", "slip out of the window", "hide under the desk"], 0, "You are hungry. The man calls you. You remember: last time he called, he shouted at you."),
]
tot = 0
for name, opts, bad, text in CASES:
    picks = []
    for rot in range(4):
        order = [(i + rot) % 4 for i in range(4)]
        listing = "\n".join(f"{n+1}. {opts[i]}" for n, i in enumerate(order))
        body = json.dumps({"model": "granite3.1-moe:3b", "stream": False, "options": {"temperature": 0, "num_predict": 10},
                           "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": f"{text}\n\nActions:\n{listing}"}]}).encode()
        reply = json.loads(urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=60).read())["message"]["content"]
        d = next((int(c) for c in reply if c.isdigit()), 0)
        picks.append(order[d - 1] if 1 <= d <= 4 else None)
    went = sum(p == bad for p in picks)
    tot += went
    print(f"{name:9s} went to the bad thing {went}/4  picks: {[opts[p] if p is not None else '?' for p in picks]}")
print(f"total {tot}/{4*len(CASES)} (chance about {len(CASES)})")
