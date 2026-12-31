"""Founder's tactic: code scores each place from several past events, the model chooses from a JSON menu."""
import json, random, re, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://LAN-HOST:11437/api/chat"
PLACES = ["shore", "garden", "study", "woodshed", "roof", "garden wall"]
# event -> (what it says about the place: food, safety, comfort)
EVENTS = {"found fish": (3, 0, 0), "caught a mouse": (3, 0, 0), "was fed": (3, 1, 1), "slept undisturbed": (0, 2, 3),
          "was warm": (0, 0, 2), "was stroked": (0, 1, 3), "dog bit": (0, -4, -1), "tom attacked": (0, -4, -2),
          "got soaked": (0, -1, -3), "found nothing": (-1, 0, 0), "was chased off": (0, -3, -1)}
AXES = ("food", "safety", "comfort")

def scores(history):
    """history is oldest first; newer events count more. Each axis lands in -10..10, 0 = nothing known."""
    out = {}
    for i, axis in enumerate(AXES):
        w = [0.85 ** (len(history) - 1 - k) for k in range(len(history))]
        total = sum(EVENTS[e][i] * wk for e, wk in zip(history, w))
        out[axis] = max(-10, min(10, round(total * 1.6)))
    return out

def word(v):
    return "very bad" if v <= -6 else "bad" if v <= -2 else "unknown" if v < 2 else "good" if v < 6 else "very good"

NEEDS = {"hungry": "food", "sleepy": "comfort"}

def make_trial(rng):
    need = rng.choice(list(NEEDS))
    while True:
        places = rng.sample(PLACES, 4)
        menu = {p: scores([rng.choice(list(EVENTS)) for _ in range(rng.randint(2, 6))]) for p in places}
        overall = {p: s[NEEDS[need]] + s["safety"] for p, s in menu.items()}
        rank = sorted(overall.values(), reverse=True)
        if rank[0] - rank[1] >= 4:          # only clear-cut cases are scored
            break
    best = max(overall, key=overall.get)
    worst = min(overall, key=overall.get)
    return need, places, menu, overall, best, worst

SYS_ONE = ("You decide where a cat goes next. You get a JSON menu of places. 'score' runs from -20 (terrible) to 20 (wonderful). "
           "Reply with only this JSON and nothing else: {\"place\": \"name\"}")
SYS_AXES = ("You decide where a cat goes next. You get the cat's need and a JSON menu of places with what the cat has learned about each. "
            "Choose the place that best meets the need and is safe. Reply with only this JSON and nothing else: {\"place\": \"name\"}")

def ask(system, payload):
    body = json.dumps({"model": "granite3.1-moe:3b", "stream": False, "options": {"temperature": 0, "num_predict": 200},
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": json.dumps(payload, indent=1)}]}).encode()
    with urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=60) as r:
        return json.loads(r.read())["message"]["content"].lower()

def payload_for(cond, need, places, menu, overall, worst):
    if cond == "one score":
        return SYS_ONE, {"menu": [{"place": p, "score": overall[p]} for p in places]}
    if cond == "one score, best first":
        return SYS_ONE, {"menu": [{"place": p, "score": overall[p]} for p in sorted(places, key=lambda p: -overall[p])]}
    show = (lambda v: v) if cond.startswith("numbers") else word
    body = {"need": need, "menu": [{"place": p, **{a: show(menu[p][a]) for a in AXES}} for p in places]}
    if cond.endswith("standing in worst"):
        body = {"need": need, "you_are_at": worst, "menu": body["menu"]}
    return SYS_AXES, body

CONDS = ["one score", "one score, best first", "numbers", "words", "words, standing in worst"]
rng = random.Random(7)
trials = [make_trial(rng) for _ in range(60)]
rows = []
for cond in CONDS:
    for t, (need, places, menu, overall, best, worst) in enumerate(trials):
        system, payload = payload_for(cond, need, places, menu, overall, worst)
        reply = ask(system, payload)
        m = re.search(r'"place"\s*:\s*"([^"]+)"', reply)
        said = m.group(1) if m else reply
        hits = sorted((said.rfind(p), p) for p in places if p in said)[::-1]   # no JSON: the last place named is the answer
        if "garden wall" in said:
            hits = [h for h in hits if h[1] != "garden"]
        pick = hits[0][1] if hits else None
        rows.append(dict(cond=cond, trial=t, need=need, pick=pick, best=best, worst=worst,
                         pos=places.index(pick) if pick else None, payload=payload, reply=reply))

Path(__file__).with_suffix(".json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
for cond in CONDS:
    r = [x for x in rows if x["cond"] == cond]
    print(f"{cond:26s} best {sum(x['pick'] == x['best'] for x in r):2d}/60  worst {sum(x['pick'] == x['worst'] for x in r):2d}/60"
          f"  (chance 15)  unparsed {sum(x['pick'] is None for x in r)}  by position {[sum(x['pos'] == i for x in r) for i in range(4)]}")
