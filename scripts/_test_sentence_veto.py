"""D-1577: the sentence reader as a veto on the old word checks (core/sentence_veto.py). Temp files only.
--child also runs the real reader under the parser venv."""
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, profile, sentence_reader_live as srl, sentence_veto as sv  # noqa: E402
from core import garden  # noqa: E402

tmp = Path(tempfile.mkdtemp())
flow_switch._SWITCH_F = tmp / "switches.json"
srl._LOG, srl._ERR = tmp / "live.jsonl", tmp / "err.log"
profile.guard_path = lambda *a, **k: None          # enabled() refuses a test otherwise; every path here is temporary


def switches(**kw):
    flow_switch._SWITCH_F.write_text(json.dumps(dict({srl.SWITCH: True}, **kw)), encoding="utf-8")
    flow_switch._cache.update(ts=0.0, path=None, v={})


def clause(verb, neg=False, mod="doing"):
    return dict(verb=verb, neg=neg, mod=mod, best="none", near=False, thing=None)


class Fake:
    records: dict = {}

    def request(self, items, timeout=0):
        out = [self.records.get(s.lower()) for s, _ in items]
        return None if None in out else out

    def stop(self):
        pass


def case(text, rec):
    srl._records.clear()
    sv._logged.clear()
    Fake.records = {s.lower(): rec for s in srl._split(text)} if rec is not None else {}


failed = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    ok or failed.append(name)


real = srl._client
srl._client = Fake()
switches()
mow = "the salt air mixes with cut grass."
for label, text, rec, stopped in (
        ("mention", mow, dict(clauses=[]), True),
        ("another verb only", mow, dict(clauses=[clause("watch")]), True),
        ("question", "should i cut the grass?", dict(clauses=[clause("cut", mod="weak")]), True),
        ("negated", "i will not cut the grass.", dict(clauses=[clause("cut", neg=True)]), True),
        ("past never vetoes", "i cut the grass.", dict(clauses=[clause("cut", mod="past")]), False),
        ("weak never vetoes", "perhaps i cut the grass.", dict(clauses=[clause("cut", mod="weak")]), False),
        ("one live clause", "i will not sit; i cut the grass.", dict(clauses=[clause("cut", neg=True), clause("cut")]), False),
        ("reader down", mow, None, False)):
    case(text, rec)
    check(label, sv.veto("garden:mow", text, sv._GARDEN_MORE["mow"], lambda s: "cut" in s) is stopped)

case(mow, dict(clauses=[]))
check("garden _wills stopped", garden._wills(mow, "mow", loose=False) is False)
check("logged", any(json.loads(x)["kind"] == "old_veto" for x in srl._LOG.read_text(encoding="utf-8").splitlines()))
switches(sentence_veto_garden=False)
check("place switch off", garden._wills(mow, "mow", loose=False) is True)
switches(sentence_reader_live=False)
check("reader switch off", garden._wills(mow, "mow", loose=False) is True)
switches()
case("the letter to travis lingers.", dict(clauses=[]))
check("letter mention", sv.letter("the letter to travis lingers."))
check("travis should know is left alone", not sv.letter("travis should know this."))
case("another book waits on the shelf.", dict(clauses=[]))
check("book mention", sv.another_book("another book waits on the shelf."))
case("the saucer of milk sits by the stove.", dict(clauses=[]))
check("cat mention", sv.cat_tend("the saucer of milk sits by the stove."))
case("the call of the morepork reaches the cat.", dict(clauses=[]))
check("call mention", sv.cat_call("the call of the morepork reaches the cat."))

if "--child" in sys.argv:
    srl._client = real
    srl._records.clear()
    t0 = time.time()
    while srl.records_for(["I cut the grass."]) is None and time.time() - t0 < 120:
        time.sleep(1)
    check("real child: mention stopped", sv.letter("the letter to travis lingers on the desk."))
    check("real child: will kept", not sv.letter("i want to write a letter to travis."))
    check("real child: verb field", all("verb" in c for r in srl.records_for(["I want to feed her."]) for c in r["clauses"]))
    real.stop()

print(f"{len(failed)} failed")
sys.exit(1 if failed else 0)
