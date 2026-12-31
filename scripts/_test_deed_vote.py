"""core/deed_vote.py: the two-of-three vote and what it does to dispatch's candidates. No model, no live file."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import deed_vote as dv, sentence_reader_live as srl  # noqa: E402

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    ok or fails.append(name)


def rec(mod=None, best="fire", act=()):
    cl = [] if mod is None else [{"verb": "light", "best": best, "neg": False, "mod": mod, "thing": "fire", "near": True}]
    return {"clauses": cl, "act": list(act)}


def classify(text, intention="", *, location="study"):
    return [{"family": "fire", "verdict": "DEED", "object": "fire", "clause": text}] if "light" in text else []


class RD:
    def __init__(self, sentences, records):
        self.cycle, self.sentences, self.records = "t", sentences, records
        self.vetoed, self.added = [], []

    def sentences_of(self, clause):
        return [s for s in self.sentences if clause and clause in s]


dv._write = lambda row: None
srl._decided = lambda *a: None
asked = []


def run(sentence, record, answer, candidate=True):
    asked.clear()
    dv.ask = lambda *a: (asked.append(1), answer)[1]
    cands = [("fire", "fire", {"family": "fire", "clause": sentence}, sentence)] if candidate else []
    thought = cands[0][3] if cands else sentence
    return dv.apply(RD([sentence], [record]), thought, "", cands, "study", classify)


kept, dead = run("I will light it.", rec("will"), (False, "", ""))
check("grammar and reader agree: kept, model not asked", len(kept) == 1 and not asked and not dead)
kept, dead = run("The light on the water.", rec(), (False, "", ""))
check("grammar alone, model no: dropped and dead for the latches", not kept and asked and dead)
kept, dead = run("I mean to light it.", rec(), (True, "light", "fire"))
check("grammar alone, model yes: kept", len(kept) == 1)
kept, dead = run("I want the hearth warm.", rec("means"), (True, "light", "fire"), candidate=False)
check("reader alone, model yes: added as a reader act", len(kept) == 1 and kept[0][0] == "fire" and kept[0][2]["reader"])
kept, dead = run("I want to think of the hearth.", rec("means", act=["fire"]), (False, "", ""), candidate=False)
check("reader alone, model no: nothing added", not kept)
kept, dead = run("The light on the water.", rec(), None)
check("model not answering: judged as before (kept)", len(kept) == 1)
kept, dead = run("The stones are wet.", rec("doing"), (True, "light", "fire"), candidate=False)
check("neither: nothing, model not asked", not kept and not asked)
kept, dead = run("I must decide whether to light it now.", rec("will"), (True, "light", "fire"))
check("an open choice: no hand, model not asked, dead for the latches", not kept and not asked and dead)
kept, dead = run("I will light it before deciding whether to stay.", rec("will"), (False, "", ""))
check("a choice named later in a willed sentence: kept", len(kept) == 1)
dv._verdict.clear()
check("place: an open choice is stopped", dv.place_says("I must choose: light it or wait.", rec("will"), "t", "x") is False)
dv._verdict.clear()
dv.enabled = lambda: True
kinds = {"I will light it.": None, "I weigh the light.": "metaphor", "I light it now.": "will"}
dv._kind = lambda sentence, thought: kinds[sentence]
check("place: reader says will, model not needed", dv.place_says("I will light it.", rec("will"), "t", "x") is True)
check("place: reader disagrees, model says metaphor: stopped", dv.place_says("I weigh the light.", rec("doing"), "t", "x") is False)
check("place: reader disagrees, model says will: kept", dv.place_says("I light it now.", rec("doing"), "t", "x") is True)
dv._kind = lambda sentence, thought: None
check("place: model not answering: no vote", dv.place_says("I see.", rec("doing"), "t", "x") is None)
dv._verdict[srl._squash("I weigh the light.")] = True
check("place: dispatch's verdict is kept", dv.place_says("I weigh the light.", rec("doing"), "t", "x") is True)
from core import hands
dv.stops = lambda *a: True
check("looking is never voted down", hands.wants("I look at the tide instead.", ("look",)))
check("another act still is", not hands.wants("I weigh the stone.", ("weigh",)))
# D-1629 (a): an added deed must name the thing it acts on
kept, dead = run("I mean to let the sensation bleed.", rec("means"), (True, "light", "fire"), candidate=False)
check("added deed naming its hand's thing through the object: kept", len(kept) == 1)
kept, dead = run("I mean to let the sensation bleed.", rec("means"), (True, "light", "sensation"), candidate=False)
check("added deed naming nothing of its hand: not added", not kept)
check("note: my own writing needs no thing", dv.names_thing("note", "I will write it.", ""))
check("look takes any thing", dv.names_thing("look", "I will look.", ""))

# D-1629 (b): an undecided keepsake thought does not latch
from core import keepsakes as kp
kp_kept = []
kp.keep = lambda item, *a, **k: kp_kept.append(item) or "kept"
kp._flow_on = lambda name: False
for name, text in (("if", "I must decide if I will pocket a piece of broken glass or turn back to the books."),
                   ("whether, mid-sentence", "I pause before I decide whether to pocket this shell; the tide waits."),
                   ("colon", "It is cold. I need to decide: do I pocket this stone or let the sea take it?")):
    check("undecided keep does not latch (" + name + ")", kp.keep_act(text) is None and not kp_kept)
for name, text in (("plain", "I pocket the flat stone."),
                   ("choice named after the verb", "I pocket the flat stone before deciding whether to stay."),
                   ("choice in an earlier sentence", "I must decide whether to stay. I pocket the flat stone.")):
    kp_kept.clear()
    check("keep still latches (" + name + ")", kp.keep_act(text) == "kept" and bool(kp_kept))
print("FAILED" if fails else "OK", len(fails))
sys.exit(1 if fails else 0)
