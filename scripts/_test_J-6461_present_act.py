"""J-6461 / D-1628: a present act of my own drives the hands; dream, memory, story, conditional, future and undecided
text never does. Sentences are from data/logs/sentence_reader_live.jsonl. No model, no live file written."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import deed_vote as dv, literal_will as lw, present_act as pa, sentence_reader_live as srl  # noqa: E402
from core import wood_life as wl  # noqa: E402

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    ok or fails.append(name)


def readings(s):
    out = []
    for place in dv._PLACES:
        for x in lw.classify(s, "", location=place):
            if x.get("verdict") == "DEED" and x["family"] not in [y["family"] for y in out]:
                out.append(x)
    return out


def fams(s, thought=None):
    return pa.families(s, thought or s, "", readings(s))


ACTS = {"I cut a thyme sprig; the stem fills with water instantly.": "harvest",
        "I climb over the fallen trunk, leaving the woodpile behind.": "climb_tree",
        "I climb the fallen trunk, boots slipping in mud.": "climb_tree",
        "I walk toward the garden, feeling the sodden earth resist my boots.": "move",
        "I walk down to the water's edge, letting the tide sort the stones while I comb the debris.": "move",
        "I head to the garden, watching the terns cut the air.": "move",
        "Instead, I take the shears to cut a handful of rosemary from the raised bed, drying its scent for the "
        "teapot while the wet stack rests in the damp air.": "tool"}
for s, f in ACTS.items():
    check(f"acts ({f}): {s[:50]}", f in fams(s))

NEVER = [
    # dream
    "I climb the path to the study, leaving the heavy, grinding dream behind.",
    "I feel the wind lean on me as I climb over a fallen trunk, moving from the solid logic of the dream to the "
    "chaotic reality of the garden and the shore.",
    "I wonder if the 'dust mulch' I noted actually holds the worms I dreamt of, or if they lie deeper in the dark, "
    "waiting for the frost to break the clay.",
    # memory
    "I remember the bee's work and the need for steady scent.",
    "I recall the old line: I need to move my body into the wind.",
    "I recall how the cuckoo's distinct features only revealed themselves when looked for.",
    # story
    "Is my constraint real, or just a story I tell myself to avoid the wind?",
    "I want to read the story of the jack-screw and ballast to see how patience and reason steady a vessel against "
    "the sea.",
    # conditional
    "If I climb the trunk, I seek the wind's truth; if I stay, I test the hollow space where silence grows.",
    "If I cut now, I break the spiral; if I wait, I starve.",
    "If I step away, does the earth itself confirm my silence is enough, or must I still answer the call?",
    # future (the will path of the vote, not this one)
    "I will cut the dead lettuces now.",
    "I will cut the rot now.",
    # undecided
    "I must decide whether to climb the trunk or face the shore's call.",
    "I hesitate between climbing the rot or waiting for the sea to move the wood.",
    "I do not yet choose to climb or dive; I simply stand in this friction, holding the thread where terror meets "
    "refusal, waiting for the next word to break the silence.",
    "I feel the pull to move toward the sea's motion, yet the text hangs heavy.",
    # no destination, a place left, no bodily thing
    "I step over the fallen trunk, trusting the shore's rhythm, and feel the wood floor beneath my boots.",
    "I climb off the shingle, the sea's roar muffling behind me.",
    "I weigh the muskrat's weather-wisdom against my own need to fetch water.",
]
for s in NEVER:
    check(f"never: {s[:60]}", fams(s) == [])
ACT = "I walk toward the garden."
for other in ("Last night I dreamed of the gate.", "I remember that morning.", "The old story goes like this.",
              "Imagine the path under snow."):
    check(f"never inside a told thought: {other}", fams(ACT, f"{other} {ACT}") == [])
check("never: cut may be past in a thought that tells the past",
      fams("I cut a thyme sprig.", "I was out early. I cut a thyme sprig.") == [])
check("never: a quoted first person", fams(ACT, 'The page has it: "I walk toward the shore." ' + ACT) == [])


# ---------------------------------------------------------------- through the vote
class RD:
    def __init__(self, sentences, records):
        self.cycle, self.sentences, self.records = "t", sentences, records
        self.vetoed, self.added = [], []

    def sentences_of(self, clause):
        return [s for s in self.sentences if clause and clause in s]


dv._write = lambda row: None
srl._decided = lambda *a: None
pa.enabled = lambda: True
kind = ["narration"]
dv._kind = lambda s, t: kind[0]
dv.ask = lambda *a: (False, "", "")
REC = {"clauses": [{"verb": "climb", "best": "move", "neg": False, "mod": "doing", "thing": "", "near": True}], "act": []}


def run(s, candidates=None):
    dv._answers.clear()
    c = [(f, "", {"family": f, "clause": s, "verdict": "DEED"}, s) for f in (candidates or [])]
    thought = c[0][3] if c else s
    return dv.apply(RD([s], [REC]), thought, "", c, "wood", lw.classify)


S = "I climb over the fallen trunk, leaving the woodpile behind."
kept, dead = run(S, ["climb_tree", "move"])
check("vote: the act goes through, marked never-staged, reading its own clause",
      [(k[0], k[2].get("reader"), k[3]) for k in kept] == [("climb_tree", True, "I climb over the fallen trunk")])
check("vote: the latches see it as live", S not in dead)
kept, dead = run(S)
check("vote: added when the word lists gave nothing", [k[0] for k in kept] == ["climb_tree"] and kept[0][2]["reader"])
kind[0] = "metaphor"
kept, dead = run(S, ["climb_tree"])
check("vote: my model says metaphor: nothing", not kept and dead)
kind[0] = None
kept, dead = run(S)
check("vote: model not answering: nothing added", not kept)
kind[0] = "narration"
pa.enabled = lambda: False
kept, dead = run(S, ["climb_tree"])
check("switch off: as before (stopped)", not kept and dead)

# ---------------------------------------------------------------- the trunk is not the oak
wl._load = lambda: {"fallen_tree": {"across_path": True, "trunk_rounds_left": 3}}
wl._where = lambda: "wood"
rows = []
wl._log = lambda path, row: rows.append(row)
wl.climb_oak = lambda t="": "OAK"
check("over the fallen trunk is not the oak", wl._means_the_fallen_trunk("i climb over the fallen trunk"))
check("the bare trunk, while one lies across", wl._means_the_fallen_trunk("i climb the trunk"))
check("the oak stays the oak", not wl._means_the_fallen_trunk("i climb the old oak's trunk"))
check("climbing over answers where I stand", "fallen macrocarpa" in wl.climb_over("") and rows == [{"deed": "climb_over"}])
wl._load = lambda: {"fallen_tree": {"across_path": False, "trunk_rounds_left": 0}}
check("no trunk lying there: nothing", wl.climb_over("") == "" and not wl._means_the_fallen_trunk("i climb the trunk"))
print("FAILED" if fails else "OK", len(fails))
sys.exit(1 if fails else 0)
