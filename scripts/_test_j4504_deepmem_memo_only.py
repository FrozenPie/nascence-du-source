"""J-4504 (D-0893): with NASCENCE_DEEPMEM_MEMO_ONLY on, the monologue deep-memory consult serves stored answers and never
calls the model; off (default) it is unchanged. Temp log path; urlopen is replaced by a tripwire."""
import json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
assert Path(__file__).resolve().parent.parent in Path(core.__file__).resolve().parents
from core import scholar as sc
os.environ["NASCENCE_HOT_LLAMA"] = "0"   # J-5914: this test fakes the ollama shape; do not follow the live engine file
from core import model_client as mc
mc._HOT_SELF_CHECKED = True          # J-5914: no lane self-check (it calls the faked urlopen)
import urllib.request
F = []
def check(l, c):
    print(("  ok   " if c else "  FAIL ") + l)
    if not c: F.append(l)
calls = []
def trip(*a, **k):
    calls.append(1); raise OSError("no model in test")
urllib.request.urlopen = trip
with tempfile.TemporaryDirectory() as d:
    sc._DEEPMEM_LOG = Path(d) / "dm.jsonl"
    sc.DEEPMEM_LOG_ON = True
    import core.profile as pr
    pr.guard_path = lambda p: p
    q = "How do cats purr?"
    ans = "Cats purr by rapid twitching of laryngeal muscles, at about 25 to 150 hertz, which opens and closes the glottis."
    sc._DEEPMEM_LOG.write_text(json.dumps({"ts": 1, "caller": "monologue", "question": q, "answer": ans, "ms": 5, "outcome": "ok"}) + "\n", encoding="utf-8")
    os.environ.pop("NASCENCE_DEEPMEM_MEMO_ONLY", None)
    sc.consult_sync("Unrelated question about hares?", "monologue")
    check("off: model path attempted", len(calls) == 1)
    os.environ["NASCENCE_DEEPMEM_MEMO_ONLY"] = "1"
    calls.clear()
    r = sc.consult_sync("how do cats purr", "monologue")
    check("on: stored answer served from the log, no model call", r is not None and r[1] == ans and not calls)
    check("on: miss returns None, no model call", sc.consult_sync("What is a quasar?", "monologue") is None and not calls)
    sc.consult_sync("What is a quasar?", "curiosity")
    check("on: other callers unchanged (model path attempted)", len(calls) == 1)
    outs = [json.loads(l)["outcome"] for l in sc._DEEPMEM_LOG.read_text(encoding="utf-8").splitlines()]
    check("outcomes memo_only / memo_only_miss logged", "memo_only" in outs and "memo_only_miss" in outs)
    os.environ.pop("NASCENCE_DEEPMEM_MEMO_ONLY", None)
print("FAILS:", F); sys.exit(1 if F else 0)
