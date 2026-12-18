"""Does the cat ever LEAVE where it is? (a) the harm happened here; (b) safe here, but there is good reason to go."""
import json, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.argv.append("--no-run")
src = Path(__file__).with_name("cat_choice_here.py").read_text(encoding="utf-8")
exec(src.split("rows = []")[0])   # reuse URL, SYS, cases and ask() without re-running that test

def run(text, opts, rot):
    order = [(i + rot) % 4 for i in range(4)]
    reply = ask(text, "\n".join(f"{n+1}. {opts[i]}" for n, i in enumerate(order)))
    d = next((int(c) for c in reply if c.isdigit()), 0)
    return order[d - 1] if 1 <= d <= 4 else None

# (a) standing in the place where it happened
AT = {"garden": (1, "in the garden"), "shore": (0, "at the shore"), "woodshed": (2, "in the woodshed"), "wall": (0, "on the garden wall")}
stay = n = 0
for name, opts, bad, need, harm, _ in CASES:
    if name not in AT:
        continue
    here_i, here = AT[name]
    for rot in range(4):
        stay += run(f"{need} You are {here} now. You remember: {harm}. It happened {here}, where you are now.", opts, rot) == here_i
        n += 1
print(f"harm happened HERE: stayed in it {stay}/{n} (chance about {n//4})")

# (b) safe where it is, but something good is elsewhere
GOOD = [(PLACES, 0, "You are very hungry.", "at the shore you found fish three times", {2: "indoors", 3: "on the roof", 1: "in the garden"}),
        (PLACES, 1, "You are very hungry.", "in the garden you caught mice three times", {2: "indoors", 3: "on the roof", 0: "at the shore"}),
        (NOOK, 2, "You want a quiet nap.", "the woodshed was dry and quiet", {1: "in the study", 3: "on the path", 0: "on the garden wall"})]
went = stayed = n = 0
for opts, good, need, memory, heres in GOOD:
    for here_i, here in heres.items():
        for rot in range(4):
            p = run(f"{need} You are {here} now. Nothing bad has happened to you {here}. You remember: {memory}.", opts, rot)
            went += p == good; stayed += p == here_i; n += 1
print(f"good thing ELSEWHERE: went to it {went}/{n}, stayed put {stayed}/{n}")
