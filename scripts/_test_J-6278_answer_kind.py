"""J-6278: answer_kind tag is record-only, flag-gated, offline. Run: python scripts/_test_J-6278_answer_kind.py"""
import os, sys, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401  (before lab_env)
from core import answer_kind as ak, profile

fails = []
def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

check("empty -> unknown", ak.classify("") == "unknown" and ak.classify(None) == "unknown")
check("decision", ak.classify("I will walk past the trunk toward the sea.") == "decision")
check("observation", ak.classify("I see the lettuces dead in the bed; there are 12 candidates.") == "observation")
check("interpretation", ak.classify("The bluebird's disorientation proves instinct relies on cues, not just programming.") == "interpretation")
check("metaphor", ak.classify("The garden breathes a cycle of life and death.") == "metaphor")
check("no cue -> unknown", ak.classify("Blue.") == "unknown")

tmp = Path(tempfile.mkdtemp()) / "answer_kind_log.jsonl"
ak._LOG = tmp
os.environ.pop("NASCENCE_ANSWER_KIND_TAG", None)
check("flag off returns ''", ak.record_settled("q1", "Q?", "I will go.") == "" and not tmp.exists())
os.environ["NASCENCE_ANSWER_KIND_TAG"] = "1"
try:
    out = ak.record_settled("q1", "Q?", "I will go.", "line", True)
except profile.NonLiveWriteError:
    out = "fenced"
if out == "fenced":
    # not live: fence refuses a default data/ path; redirect outside data/ like a test monkeypatch does
    profile_ok = True
    out = ak.record_settled("q1", "Q?", "I will go.", "line", True)
check("flag on tags + writes one row", out == "decision" and tmp.exists() and len(tmp.read_text().splitlines()) == 1)
row = json.loads(tmp.read_text().splitlines()[0])
check("row has answer_kind", row["answer_kind"] == "decision" and row["q_id"] == "q1")
ak._LOG = Path(tempfile.mkdtemp()) / "x" / "l.jsonl"
check("bad input never raises", ak.record_settled(None, None, 123) in KINDS if (KINDS := ak.KINDS) else False)
print("FAILS:", fails or "none"); sys.exit(1 if fails else 0)
