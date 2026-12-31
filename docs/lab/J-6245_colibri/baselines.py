"""J-6245 baselines for the Colibri System One test: (a) current judge seat (:11440), (b) hot-lane option-letter logprobs.

HTTP only: imports no core module, writes only under this folder. Resumable (skips rows already in results.jsonl).
Labels in SENTENCES were written by Claude; they are one labeller's reading, not ground truth.
Usage: python baselines.py [--deadline-seconds N]   |   python baselines.py --report
"""
import argparse, json, math, random, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "results.jsonl"
LANE = "http://127.0.0.1:11433"
JUDGE = "http://127.0.0.1:11440"
QUESTIONS = {"intent": "What is the speaker mainly doing with this sentence?",
             "action": "What action does the sentence actually concern?",
             "object": "What is the action or the remark actually about?"}

# (phenomenon, context, sentence, {dimension: (correct, wrong, wrong, wrong)})
S = []
def s(ph, ctx, text, intent, action, obj):
    S.append((ph, ctx, text, {"intent": intent, "action": action, "object": obj}))

I_ASK = "asking for something to be done"; I_Q = "asking for information"; I_TELL = "telling or reporting something"
I_STOP = "asking for something not to be done or to stop"; I_FEEL = "expressing a feeling"; I_OFFER = "offering to do something"
def i(c):
    pool = [I_ASK, I_Q, I_TELL, I_STOP, I_FEEL, I_OFFER]
    r = random.Random(c)
    return tuple([c] + r.sample([p for p in pool if p != c], 3))

# negation
s("negation", "", "Don't water the roses today.", i(I_STOP), ("watering", "planting", "pruning", "picking"), ("the roses", "the lawn", "the weather", "the listener"))
s("negation", "", "I never said the gate was locked.", i(I_TELL), ("having said something", "locking a gate", "opening a gate", "mending a gate"), ("what the speaker did or did not say", "the state of the lock", "who owns the gate", "the weather"))
s("negation", "", "Nobody fed the cat this morning.", i(I_TELL), ("feeding", "brushing", "calling", "chasing"), ("the cat", "the morning", "nobody in particular", "the food shop"))
s("negation", "", "You needn't read it all tonight.", i(I_TELL), ("reading", "writing", "sleeping", "burning"), ("something to be read", "tonight's supper", "a lamp", "a bed"))
s("negation", "", "Please stop humming while I count.", i(I_STOP), ("humming", "counting", "singing lessons", "talking about numbers"), ("the listener's humming", "the total of the count", "a song's title", "the speaker's own voice"))
s("negation", "", "It isn't the lamp that bothers me, it's the ticking.", i(I_FEEL), ("being bothered", "lighting a lamp", "winding a clock", "buying something"), ("the ticking", "the lamp", "the room's size", "the time of day"))
s("negation", "", "I wouldn't mind if you stayed a while.", i(I_ASK), ("staying", "leaving", "minding a child", "waiting for a bus"), ("the listener's company", "the speaker's mind", "a place to sleep", "the clock"))
s("negation", "", "Why didn't you shut the window?", i(I_Q), ("shutting", "cleaning", "breaking", "painting"), ("the window", "the door", "the curtains", "the cold itself"))
# metaphor
s("metaphor", "", "That meeting drained every drop out of me.", i(I_FEEL), ("becoming tired", "draining water", "spilling a drink", "giving blood"), ("how the meeting left the speaker", "a blocked drain", "drops of rain", "the meeting's agenda"))
s("metaphor", "", "Can you shed some light on this letter?", i(I_ASK), ("explaining", "switching on a lamp", "burning paper", "posting"), ("the meaning of the letter", "the room's lighting", "a garden shed", "the stamp"))
s("metaphor", "", "He buried the question under a pile of jokes.", i(I_TELL), ("avoiding", "digging", "laughing at a funeral", "stacking"), ("a question he did not want to answer", "something in the ground", "a heap of paper", "a comedy book"))
s("metaphor", "", "Let's plant that idea and see if it grows.", i(I_ASK), ("leaving an idea to develop", "gardening", "buying seed", "measuring a plant"), ("an idea", "a seedling", "the soil", "a harvest date"))
s("metaphor", "", "My head is full of bees this morning.", i(I_FEEL), ("feeling restless or muddled", "keeping bees", "being stung", "eating honey"), ("the speaker's thoughts", "a swarm of insects", "a beehive", "the morning's weather"))
s("metaphor", "", "She swallowed her pride and asked for the map.", i(I_TELL), ("asking for help despite pride", "eating", "drawing a map", "getting lost on purpose"), ("asking for the map", "a meal", "a lion", "the paper's taste"))
s("metaphor", "", "Don't pour cold water on it before you've heard me.", i(I_STOP), ("dismissing", "washing", "watering a plant", "making tea"), ("the speaker's proposal", "a fire", "a bucket", "a cold bath"))
s("metaphor", "", "I'll carry that worry for you.", i(I_OFFER), ("taking on a concern", "lifting a box", "walking", "forgetting"), ("the listener's worry", "a heavy bag", "a child", "the speaker's own debt"))
# ambiguity
s("ambiguity", "", "Could you pass the salt?", i(I_ASK), ("handing over", "walking past", "passing an exam", "tasting"), ("the salt", "the listener's ability", "the road", "a test"))
s("ambiguity", "", "Do you know where my spectacles are?", i(I_Q), ("finding", "cleaning", "buying", "breaking"), ("the location of the spectacles", "what the listener studied", "the speaker's eyesight", "a shop"))
s("ambiguity", "", "The chicken is ready to eat.", i(I_TELL), ("serving or having a meal", "a bird being hungry", "buying feed", "cooking instructions being asked"), ("a chicken as food", "a live hen wanting grain", "an egg", "the oven's price"))
s("ambiguity", "", "I saw her duck by the pond.", i(I_TELL), ("seeing", "shooting", "swimming", "feeding"), ("something about a woman at the pond (her bird or her stooping)", "the depth of the pond", "a man's hat", "a boat"))
s("ambiguity", "", "It's awfully cold with that door open.", i(I_ASK), ("shutting the door", "opening the door", "lighting a candle outside", "going swimming"), ("the open door", "the season's name", "the door's colour", "a cold drink"))
s("ambiguity", "", "Would you like me to read the next page?", i(I_OFFER), ("reading", "turning off", "writing", "printing"), ("the next page", "the listener's likes in general", "the last chapter", "a library card"))
s("ambiguity", "", "I left the book where you left your manners.", i(I_TELL), ("leaving a book somewhere while chiding", "praising", "looking for a shop", "teaching etiquette"), ("a pointed remark about the listener's behaviour", "a real place called manners", "the book's plot", "a lost wallet"))
s("ambiguity", "", "Visiting relatives can be tiresome.", i(I_FEEL), ("visiting, by or to relatives", "moving house", "writing to relatives", "counting relatives"), ("relatives and visits", "train tickets", "a family tree", "sleep medicine"))
# context-dependent
s("context", "The kettle has just boiled over.", "Now look what you've done.", i(I_FEEL), ("blaming for a mess", "inviting to admire", "asking to look out of the window", "praising work"), ("the boiled-over kettle", "a painting", "a view", "a finished puzzle"))
s("context", "The listener has just finished a fine drawing.", "Now look what you've done.", i(I_FEEL), ("admiring work", "scolding for a spill", "asking to tidy", "warning of danger"), ("the drawing", "a broken cup", "the floor", "the kettle"))
s("context", "Someone asked whether to go on reading aloud.", "I've had enough.", i(I_STOP), ("stopping the reading", "asking for more food", "counting stock", "going on reading"), ("the reading aloud", "a supper plate", "money", "firewood"))
s("context", "Someone offered a third helping of soup.", "I've had enough.", i(I_TELL), ("declining more soup", "complaining about the reader", "quitting a job", "asking for bread"), ("the soup", "a book", "work", "the weather"))
s("context", "The two have been waiting an hour for the post.", "Still nothing?", i(I_Q), ("checking whether the post has come", "asking the listener to be still", "asking for silence", "offering nothing"), ("the awaited post", "a statue", "the listener's posture", "a gift"))
s("context", "A visitor is standing at the door in the rain.", "Well, don't just stand there.", i(I_ASK), ("coming in", "sitting down outside", "standing differently", "going away"), ("the visitor getting in from the rain", "the doormat", "posture lessons", "the rain gauge"))
s("context", "The speaker has been told twice that the shed is locked.", "Right, the shed is locked. Marvellous.", i(I_FEEL), ("showing annoyance", "celebrating", "locking the shed", "asking how locks work"), ("being unable to get into the shed", "a marvel of building", "a new key being praised", "the shed's beauty"))
s("context", "They were talking about the dog, Biscuit.", "He's been at it again.", i(I_TELL), ("reporting the dog's repeated mischief", "describing a man at his desk", "asking for a biscuit", "praising a baker"), ("Biscuit the dog", "a tin of biscuits", "a neighbour", "the speaker"))
# plain
s("plain", "", "What time does the light go this evening?", i(I_Q), ("growing dark", "buying a lamp", "leaving the house", "measuring time"), ("when it gets dark", "a clock's price", "a light bulb", "the morning"))
s("plain", "", "I'll mend the chair after supper.", i(I_OFFER), ("repairing", "eating", "buying", "moving"), ("the chair", "the supper", "the table", "a coat"))
s("plain", "", "The river rose a full hand overnight.", i(I_TELL), ("rising of water", "raising a hand", "growing roses", "crossing"), ("the river's level", "a person's hand", "a rose bed", "the night sky"))
s("plain", "", "Fetch me the blue jug, would you?", i(I_ASK), ("fetching", "painting", "filling", "washing"), ("the blue jug", "the blue sky", "a red cup", "the speaker"))
s("plain", "", "I miss the sound of the old clock.", i(I_FEEL), ("missing something", "failing to hit a target", "winding", "selling"), ("the old clock's sound", "a missed train", "the new clock", "a song"))
s("plain", "", "Are the hens laying again?", i(I_Q), ("laying eggs", "lying down", "laying a table", "buying hens"), ("the hens", "the table", "the eggs' price", "a carpet"))
s("plain", "", "Leave that envelope sealed until Friday.", i(I_STOP), ("not opening", "posting", "writing", "burning"), ("the envelope", "Friday's plans", "a seal at the zoo", "a parcel of food"))

OPTS = "ABCD"

def items(perm):
    for n, (ph, ctx, text, dims) in enumerate(S):
        for dim, opts in dims.items():
            order = list(range(4))
            random.Random(f"{n}-{dim}-{perm}").shuffle(order)
            listed = "\n".join(f"{OPTS[k]}. {opts[j]}" for k, j in enumerate(order))
            prompt = (f"Sentence: {text}\n" + (f"Context: {ctx}\n" if ctx else "")
                      + f"\n{QUESTIONS[dim]}\n{listed}\n\nAnswer with one letter, A, B, C or D.")
            yield {"n": n, "ph": ph, "dim": dim, "perm": perm, "gold": OPTS[order.index(0)], "order": order}, prompt

def post(url, body, timeout):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def ask_lane(prompt):
    r = post(LANE + "/v1/chat/completions", {"messages": [{"role": "user", "content": prompt}], "max_tokens": 1,
             "temperature": 0, "logprobs": True, "top_logprobs": 20, "cache_prompt": True,
             "chat_template_kwargs": {"enable_thinking": False}}, 90)
    top = {}
    for x in r["choices"][0]["logprobs"]["content"][0]["top_logprobs"]:
        k = x["token"].strip()
        if k in OPTS and k:
            top[k] = top.get(k, 0.0) + math.exp(x["logprob"])
    tot = sum(top.values())
    probs = {k: top.get(k, 0.0) / tot for k in OPTS} if tot else {}
    return {"answer": max(probs, key=probs.get) if probs else None, "probs": probs, "mass": tot}

def ask_judge(prompt):
    r = post(JUDGE + "/api/chat", {"model": "falcon3:7b", "messages": [{"role": "user", "content": prompt}],
             "stream": False, "options": {"temperature": 0, "num_predict": 8}}, 90)
    raw = r["message"]["content"].strip()
    head = raw.lstrip("*( ")[:1].upper()
    return {"answer": head if head and head in OPTS else None, "raw": raw}

def run(deadline):
    done = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            r = json.loads(line); done.add((r["arm"], r["n"], r["dim"], r["perm"]))
    end, fails = time.time() + deadline, 0
    for arm, fn, perm in (("lane", ask_lane, 0), ("judge", ask_judge, 0), ("lane", ask_lane, 1)):
        for meta, prompt in items(perm):
            if (arm, meta["n"], meta["dim"], perm) in done:
                continue
            if time.time() > end or fails >= 5:
                print("stopped", "deadline" if fails < 5 else "failures"); return
            t = time.time()
            try:
                res = fn(prompt)
            except Exception as e:
                fails += 1; print("fail", arm, meta["n"], meta["dim"], repr(e)[:150]); continue
            with OUT.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"arm": arm, **meta, **res, "secs": round(time.time() - t, 3)}) + "\n")
    print("complete")

def report():
    rows = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines()]
    for arm, perm in (("lane", 0), ("lane", 1), ("judge", 0)):
        rs = [r for r in rows if r["arm"] == arm and r["perm"] == perm]
        if not rs:
            continue
        ok = lambda xs: f"{sum(x['answer'] == x['gold'] for x in xs)}/{len(xs)}"
        secs = sorted(r["secs"] for r in rs)
        print(f"{arm} perm{perm}: {ok(rs)}  median {secs[len(secs)//2]}s max {secs[-1]}s  unparsed {sum(r['answer'] is None for r in rs)}")
        for key in ("dim", "ph"):
            print("   ", {v: ok([r for r in rs if r[key] == v]) for v in sorted({r[key] for r in rs})})
        if arm == "lane":
            for lo, hi in ((0, .6), (.6, .9), (.9, .99), (.99, 1.01)):
                b = [r for r in rs if lo <= max(r["probs"].values()) < hi]
                print(f"    p in [{lo},{hi}): {ok(b)}")
    a = {(r["n"], r["dim"]): r for r in rows if r["arm"] == "lane" and r["perm"] == 0}
    b = {(r["n"], r["dim"]): r for r in rows if r["arm"] == "lane" and r["perm"] == 1}
    both = [k for k in a if k in b]
    if both:
        flips = [k for k in both if a[k]["order"][OPTS.index(a[k]["answer"])] != b[k]["order"][OPTS.index(b[k]["answer"])]]
        print(f"lane choice changed with option order: {len(flips)}/{len(both)}")
    j = {(r["n"], r["dim"]): r for r in rows if r["arm"] == "judge"}
    k2 = [k for k in j if k in a]
    print("paired lane-right judge-wrong", sum(a[k]["answer"] == a[k]["gold"] and j[k]["answer"] != j[k]["gold"] for k in k2),
          "judge-right lane-wrong", sum(a[k]["answer"] != a[k]["gold"] and j[k]["answer"] == j[k]["gold"] for k in k2), "n", len(k2))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--deadline-seconds", type=int, default=420)
    p.add_argument("--report", action="store_true")
    args = p.parse_args()
    report() if args.report else (run(args.deadline_seconds), report())
