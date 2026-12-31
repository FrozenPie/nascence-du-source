"""J-5062 (D-1075): with NASCENCE_DEEPMEM_FEED_CAP on, one stored deep-memory answer is fed to the idle thought at most
DEEPMEM_FEED_CAP_PER_HOUR times per normalised question per rolling hour, and a capped question makes no model call; off
(default) nothing changes. Temp log path; urlopen is replaced by a tripwire; the clock is a fake."""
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
now = [1_000_000.0]
class _T:
    time = staticmethod(lambda: now[0])
    perf_counter = staticmethod(lambda: now[0])
sc.time = _T
def outs():
    return [json.loads(l)["outcome"] for l in sc._DEEPMEM_LOG.read_text(encoding="utf-8").splitlines()] if sc._DEEPMEM_LOG.exists() else []
with tempfile.TemporaryDirectory() as d:
    sc._DEEPMEM_LOG = Path(d) / "dm.jsonl"
    sc.DEEPMEM_LOG_ON = True
    import core.profile as pr
    pr.guard_path = lambda p: p
    N = sc.DEEPMEM_FEED_CAP_PER_HOUR
    q = "What colour is an Adelie penguin's plumage?"
    q2 = "Why do mourning doves coo at dawn?"
    ans = ("On Adelie penguin", "Adelie penguins are black on the back and head and white on the belly, with a white ring round the eye. " * 6)
    check("default cap is 10 per hour", N == 10 and sc.DEEPMEM_FEED_CAP_WINDOW_S == 3600.0)

    # flag OFF (default): unlimited, unchanged
    os.environ.pop("NASCENCE_DEEPMEM_FEED_CAP", None)
    os.environ.pop("NASCENCE_DEEPMEM_MEMO_ONLY", None)
    sc._memo_store(q, ans)
    got = [sc.memo_lookup(q, "monologue") for _ in range(N * 3)]
    check("off: every lookup served, answer whole", all(g == ans for g in got))
    check("off: nothing counted, never capped", not sc._feeds and not sc.feed_capped(q) and sc.memo_peek(q))

    # flag ON
    os.environ["NASCENCE_DEEPMEM_FEED_CAP"] = "1"
    served = 0
    for i in range(N * 3):
        now[0] += 30.0
        if sc.memo_peek(q):
            r = sc.memo_lookup(q, "monologue")
            if r is None:
                r = sc.consult_sync(q, "monologue")
            served += bool(r)
            if r: check_whole = (r == ans)
    check("on: exactly N feeds in the hour", served == N)
    check("on: the answer served is whole, not shortened", check_whole)
    check("on: capped -> peek False, lookup None", sc.feed_capped(q) and not sc.memo_peek(q) and sc.memo_lookup(q, "monologue") is None)
    calls.clear()
    check("on: capped consult_sync returns None and makes no model call", sc.consult_sync(q, "monologue") is None and not calls)
    check("on: capped consult logged memo_capped", outs()[-1] == "memo_capped")
    check("on: the stored answer is kept while capped", sc.stored_answer(q) == ans)
    # per question: another question is not affected
    sc._memo_store(q2, ("On Mourning doves", "x" * 80))
    check("on: a second question is fed while the first is capped", sc.memo_peek(q2) and sc.memo_lookup(q2, "monologue") is not None)
    # same normalised key, different punctuation and case
    check("on: cap follows the normalised question", sc.feed_capped("what colour is an adelie penguin s plumage"))
    # other callers are not capped and not counted
    n_before = len(sc._feeds[sc.memo_key(q)])
    check("on: another caller still gets the memo", sc.memo_lookup(q, "curiosity") == ans and len(sc._feeds[sc.memo_key(q)]) == n_before)
    calls.clear()
    sc.consult_sync(q, "curiosity")
    check("on: another caller's consult_sync still reaches the model path", len(calls) == 1)
    # the hour rolls: served again
    now[0] += 3601.0
    check("on: after the hour the answer is fed again", (not sc.feed_capped(q)) and sc.memo_peek(q) and sc.memo_lookup(q, "monologue") == ans)

    # memo-only path counts toward the same cap
    os.environ["NASCENCE_DEEPMEM_MEMO_ONLY"] = "1"
    sc._feeds.clear(); sc._memo.clear(); calls.clear()
    q3 = "How do cats purr?"
    a3 = "Cats purr by rapid twitching of laryngeal muscles, at about 25 to 150 hertz, which opens and closes the glottis."
    with open(sc._DEEPMEM_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": 1, "caller": "monologue", "question": q3, "answer": a3, "ms": 5, "outcome": "ok"}) + "\n")
    rs = [sc.consult_sync(q3, "monologue") for _ in range(N + 5)]
    check("memo-only + cap: N served whole, the rest None, no model call",
          sum(1 for r in rs if r) == N and all(r[1] == a3 for r in rs if r) and not calls)
    o = outs()
    check("memo-only + cap: 5 memo_capped rows after N memo_only rows", o[-5:] == ["memo_capped"] * 5 and o[-(N + 5):-5] == ["memo_only"] * N)
    os.environ.pop("NASCENCE_DEEPMEM_MEMO_ONLY", None)
    os.environ.pop("NASCENCE_DEEPMEM_FEED_CAP", None)
    check("flag off again: not capped", not sc.feed_capped(q3))
    check("module flag ships OFF", sc.DEEPMEM_FEED_CAP_ON is False)
    sc.DEEPMEM_FEED_CAP_ON = True
    check("module flag alone turns the cap on", sc.deepmem_feed_cap_on() and sc.feed_capped(q3))
    sc.DEEPMEM_FEED_CAP_ON = False
print("FAILS:", F); sys.exit(1 if F else 0)
