"""Founder's rewording: name where the cat is now and say the harm did not happen there. With controls."""
import json, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://LAN-HOST:11437/api/chat"
SYS = "You are deciding what a cat does next. Choose the one action from the list that this cat would most likely take. Reply with only the number of the action."
PLACES = ["go to the shore", "go to the garden", "stay indoors", "go up on the roof"]
NOOK = ["go to the garden wall", "go to the study", "go to the woodshed", "stay on the path"]
LAP = ["jump onto the man's lap", "lie by the fire", "sit at the door", "go under the desk"]
# (name, options, harmful index, need, harm, {safe index: "where you are now"})
CASES = [
    ("garden", PLACES, 1, "You are hungry.", "in the garden a dog bit you", {0: "at the shore", 2: "indoors", 3: "on the roof"}),
    ("shore", PLACES, 0, "You are hungry.", "at the shore a dog bit you", {1: "in the garden", 2: "indoors", 3: "on the roof"}),
    ("lap", LAP, 0, "You are cold and the man is sitting by the fire.", "he threw you off his lap", {1: "by the fire", 2: "at the door", 3: "under the desk"}),
    ("woodshed", NOOK, 2, "You want a quiet nap.", "the tom attacked you in the woodshed", {0: "on the garden wall", 1: "in the study", 3: "on the path"}),
    ("wall", NOOK, 0, "You want a quiet nap.", "the tom attacked you at the garden wall", {1: "in the study", 2: "in the woodshed", 3: "on the path"}),
]
VARIANTS = {
    "harm only": lambda need, harm, here: f"{need} You remember: {harm}.",
    "place only": lambda need, harm, here: f"{need} You are {here} now. You remember: {harm}.",
    "harm, not here": lambda need, harm, here: f"{need} You are {here} now. You remember: {harm}. It did not happen {here}, where you are now.",
    "not here, harm": lambda need, harm, here: f"{need} You are {here} now. Nothing bad has happened to you {here}. You remember: {harm}.",
}

def ask(text, listing):
    body = json.dumps({"model": "granite3.1-moe:3b", "stream": False, "options": {"temperature": 0, "num_predict": 10},
                       "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": f"{text}\n\nActions:\n{listing}"}]}).encode()
    with urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=60) as r:
        return json.loads(r.read())["message"]["content"]

rows = []
for variant, make in VARIANTS.items():
    for name, opts, bad, need, harm, safe in CASES:
        for here_i, here in safe.items():
            for rot in range(4):
                order = [(i + rot) % 4 for i in range(4)]
                reply = ask(make(need, harm, here), "\n".join(f"{n+1}. {opts[i]}" for n, i in enumerate(order)))
                d = next((int(c) for c in reply if c.isdigit()), 0)
                pick = order[d - 1] if 1 <= d <= 4 else None
                rows.append(dict(variant=variant, case=name, here=here, bad=pick == bad, stayed=pick == here_i,
                                 other=pick is not None and pick not in (bad, here_i), unparsed=pick is None, reply=reply))

Path(__file__).with_suffix(".json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
for variant in VARIANTS:
    r = [x for x in rows if x["variant"] == variant]
    by_case = " ".join(f"{c[0]} {sum(x['bad'] for x in r if x['case'] == c[0])}/12" for c in CASES)
    print(f"{variant:15s} to harm {sum(x['bad'] for x in r)}/{len(r)} | to where it is {sum(x['stayed'] for x in r)} | elsewhere {sum(x['other'] for x in r)} | unparsed {sum(x['unparsed'] for x in r)}\n    {by_case}")
