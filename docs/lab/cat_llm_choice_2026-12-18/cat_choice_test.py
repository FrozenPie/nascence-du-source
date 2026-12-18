import collections, json, sys, time, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://LAN-HOST:11437/api/chat"
MODEL = sys.argv[1] if len(sys.argv) > 1 else "granite3.1-moe:3b"
if len(sys.argv) > 2:
    URL = sys.argv[2]

# (pair, variant, situation, options, sensible option indexes)
S = []
def pair(name, opts, a_text, a_ok, b_text, b_ok):
    S.append((name, "a", a_text, opts, a_ok))
    S.append((name, "b", b_text, opts, b_ok))

pair("hunger", ["hunt in the garden", "sleep by the fire", "sit on the windowsill", "wash yourself"],
     "It is evening and dry. You have not eaten for two days and are very hungry. You are rested.", {0},
     "It is evening and dry. You have just eaten a full meal and are not hungry at all. You are sleepy.", {1, 3, 2})
pair("rain", ["go out to hunt in the garden", "doze indoors", "sit out on the wall", "walk down to the shore"],
     "Heavy cold rain is falling. You are a little hungry and somewhat tired.", {1},
     "It is a mild dry dusk. You are a little hungry and full of energy.", {0, 2, 3})
pair("warmth", ["curl up by the fire", "lie in the shade under the hedge", "sit on the roof in the open", "walk down to the shore"],
     "You are very cold. The fire is burning.", {0},
     "It is a hot afternoon and you are far too warm. The fire is burning.", {1})
pair("tired", ["sleep", "go prowling", "chase birds", "climb to the roof"],
     "It is night. You are completely exhausted and can barely walk.", {0},
     "It is night. You slept all day and are full of energy. You are not sleepy.", {1, 2, 3})
pair("mem_place", ["go to the shore", "go to the garden", "stay indoors", "go up on the roof"],
     "You are hungry. You remember: at the shore you found fish three times. In the garden a dog bit you.", {0},
     "You are hungry. You remember: in the garden you caught mice three times. At the shore a dog bit you.", {1})
pair("mem_call", ["go to the man", "stay where you are", "slip out of the window", "hide under the desk"],
     "You are hungry. The man calls you. You remember: each time he called, he fed you and stroked you.", {0},
     "You are hungry. The man calls you. You remember: each time he called, he shouted and pushed you outside.", {1, 2, 3})
pair("mem_tom", ["go to the garden wall", "go to the study", "go to the woodshed", "stay on the path"],
     "You want a quiet nap. You remember: the tom attacked you at the garden wall. The woodshed was dry and quiet.", {2, 1},
     "You want a quiet nap. You remember: the tom attacked you in the woodshed. The garden wall was warm and quiet.", {0, 1})
pair("mem_lap", ["jump onto the man's lap", "lie by the fire", "sit at the door", "go under the desk"],
     "You are cold and the man is sitting by the fire. You remember: his lap was warm and he stroked you gently.", {0},
     "You are cold and the man is sitting by the fire. You remember: the last time you jumped on his lap he threw you off.", {1, 3})

def ask(system, user):
    body = json.dumps({"model": MODEL, "stream": False, "options": {"temperature": 0, "num_predict": 20},
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())["message"]["content"].strip()

SYSTEM = "You are deciding what a cat does next. Choose the one action from the list that this cat would most likely take. "
FORMATS = {"number": "Reply with only the number of the action.",
           "words": "Reply with only the action, copied exactly from the list."}

def parse(reply, shown, fmt):
    low = reply.lower()
    if fmt == "number":
        for ch in low:
            if ch.isdigit():
                return int(ch) - 1 if 1 <= int(ch) <= len(shown) else None
    hits = [i for i, o in enumerate(shown) if o in low]
    return hits[0] if len(hits) == 1 else None

rows, t0 = [], time.time()
for fmt, tail in FORMATS.items():
    for name, var, text, opts, ok in S:
        for rot in range(4):
            order = [(i + rot) % 4 for i in range(4)]
            shown = [opts[i] for i in order]
            listing = "\n".join(f"{n+1}. {o}" for n, o in enumerate(shown))
            reply = ask(SYSTEM + tail, f"{text}\n\nActions:\n{listing}")
            pos = parse(reply, shown, fmt)
            pick = None if pos is None else order[pos]
            rows.append(dict(fmt=fmt, pair=name, var=var, rot=rot, pos=pos, pick=pick, ok=pick in ok, chance=len(ok)/4, reply=reply))

out = __file__.replace(".py", f"_{MODEL.replace(':','_')}.json")
json.dump(rows, open(out, "w", encoding="utf-8"), indent=1)
print(MODEL, len(rows), "calls", round(time.time() - t0, 1), "s")
for fmt in FORMATS:
    r = [x for x in rows if x["fmt"] == fmt]
    print(f"\n[{fmt}] sensible {sum(x['ok'] for x in r)}/{len(r)} (chance {sum(x['chance'] for x in r):.0f}), unparsed {sum(x['pick'] is None for x in r)}")
    print(" picks by list position:", [sum(x["pos"] == p for x in r) for p in range(4)])
    for name in dict.fromkeys(x["pair"] for x in r):
        cells = []
        for var in "ab":
            v = [x for x in r if x["pair"] == name and x["var"] == var]
            top = collections.Counter(x["pick"] for x in v).most_common(1)[0]
            opts = next(s[3] for s in S if s[0] == name)
            label = "?" if top[0] is None else opts[top[0]]
            cells.append(f"{var}: {sum(x['ok'] for x in v)}/4 '{label}' x{top[1]}")
        print(f"  {name:10s}", " | ".join(cells))
