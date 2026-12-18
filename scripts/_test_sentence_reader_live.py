"""core/sentence_reader_live.py: combination, veto, fallback, timeout, switch off. No world hand runs, no live file.

    python scripts/_test_sentence_reader_live.py            # fake reader
    python scripts/_test_sentence_reader_live.py --child    # also the real child process (parser venv, ~20 s)
"""
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, hands, sentence_reader_live as srl  # noqa: E402
from core import literal_will as lw  # noqa: E402

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "switches.json"
srl._LOG, srl._ERR = tmp / "live.jsonl", tmp / "err.log"


def switch(on):
    flow_switch._SWITCH_F.write_text(json.dumps({srl.SWITCH: on}), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None, v={})


def clause(best="none", neg=False, mod="doing", near=False, thing=None):
    return dict(best=best, neg=neg, mod=mod, near=near, thing=thing)


class Fake:
    def __init__(self, records):
        self.records = records

    def request(self, items, timeout=0):
        return None if self.records is None else [self.records[s] for s, _ in items]

    def stop(self):
        pass


def run(thought, records, candidates):
    srl._client = Fake(records)
    return srl.combine(thought, "", candidates, "study", lw.classify, "c1")


def cand(fam, text, clause_text):
    return (fam, "", {"family": fam, "clause": clause_text, "verdict": "DEED"}, text)


failed = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    ok or failed.append(name)


switch(True)
# the reader adds an act the word lists missed
t = "I retrieve the tin from the sill."
out, rd = run(t, {t: dict(act=["tool"], clauses=[clause("tool", near=True, thing="tin")])}, [])
check("reader act added", [(f, o, c["reader"]) for f, o, c, _ in out] == [("tool", "tin", True)])

# negated / memory / imagined / another: the word lists' act is dropped
for label, rec in (("negated", dict(clauses=[clause("lamp", neg=True, near=True)])),
                   ("memory", dict(clauses=[clause(mod="past")])),
                   ("imagined", dict(clauses=[clause(mod="weak")])),
                   ("another", dict(clauses=[], other=True))):
    t = "The keeper lights the lamp tonight." if label == "another" else "Light the lamp tonight."
    out, rd = run(t, {t: rec}, [cand("lamp", t, t)])
    check(f"veto {label}", out == [] and rd.vetoed[0]["why"] == [label])

# unsure, or a live clause: left to the word lists
t = "I light the lamp."
for label, rec in (("no clause", dict(clauses=[])), ("live clause, no act", dict(clauses=[clause("none")])),
                   ("one clause negated, one live", dict(clauses=[clause(neg=True), clause("none")]))):
    out, rd = run(t, {t: rec}, [cand("lamp", t, t)])
    check(f"kept: {label}", [f for f, *_ in out] == ["lamp"] and not rd.vetoed)

# the same hand willed again in a sentence that is not vetoed
a, b = "I will not light the lamp.", "Now I light the lamp."
both = f"{a} {b}"
out, rd = run(both, {a: dict(clauses=[clause("lamp", neg=True, near=True)]), b: dict(clauses=[clause("none")])},
              [cand("lamp", both, a)])
check("veto keeps a live sentence", [f for f, *_ in out] == ["lamp"] and out[0][3] == b)

# hands.wants() (the latches) sees the veto, and only for that sentence
a, b = "I will not go down to the shore.", "I go to the garden."
run(f"{a} {b}", {a: dict(clauses=[clause(neg=True)]), b: dict(clauses=[clause("move", near=True)], act=["move"])}, [])
check("gate veto", not hands.wants(a.lower(), ("to the shore",)) and hands.wants(b.lower(), ("to the garden",)))
a = "Perhaps I light the lamp."
srl._veto["dead"] = {}
check("gate clean without veto", hands.wants("i light the lamp.", ("light",), ("lamp",)))

# fallback, and switch off
t = "I will not light the lamp."
same = [cand("lamp", t, t)]
out, rd = run(t, None, same)
check("fallback keeps the word lists", out is same and rd is None and not srl._veto["dead"])
switch(False)
out, rd = run(t, {t: dict(clauses=[clause(neg=True)])}, same)
check("switch off", out is same and rd is None and not srl.vetoed_clause(t))
switch(True)

# a child that never answers, dies, or is not there cannot stall a thought
hang = tmp / "hang.py"
hang.write_text("import sys,time,json\nprint(json.dumps({'ready':True}),flush=True)\ntime.sleep(60)\n")
c = srl.Client([sys.executable, str(hang)])
c.request([["x", []]])
time.sleep(1.0)
t0 = time.time()
r = c.request([["x" * 200000, []]], timeout=1.0)
check("timeout falls back and kills the child", r is None and c.proc is None and time.time() - t0 < 4)
check("backoff: no restart at once", c.request([["x", []]]) is None and c.proc is None)
c = srl.Client([sys.executable, "-c", "pass"])
c.request([["x", []]])
time.sleep(1.0)
check("dead child falls back", c.request([["x", []]]) is None and c.proc is None)
c = srl.Client([str(tmp / "no" / "python.exe")])
check("missing venv falls back", c.request([["x", []]]) is None and c.proc is None)

if "--child" in sys.argv:
    c = srl.Client()
    items = [["I watch the bird on the sill.", []], ["I will not light the lamp.", []]]
    c.request(items)
    proc, t0 = c.proc, time.time()
    while (r := c.request(items, timeout=10)) is None and time.time() - t0 < 90:
        time.sleep(1)
    check("real child reads", bool(r) and "look" in r[0]["act"] and srl.sentence_veto(items[1][0], r[1]) == "negated")
    t1 = time.time()
    c.request(items)
    print(f"     load {t1 - t0:.0f} s, one request {1000 * (time.time() - t1):.0f} ms")
    proc.stdin.close()                       # what the parent's death does to the pipe
    try:
        proc.wait(timeout=15)
        check("child ends when the pipe closes", True)
    except Exception:
        check("child ends when the pipe closes", False)
    c.stop()

print(f"{len(failed)} failed")
sys.exit(1 if failed else 0)
