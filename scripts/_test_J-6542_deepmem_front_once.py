"""J-6542 (D-1650): nodes/idle_thought/attempt_deep_memory_question.py. Switch off (default): the front question is
returned every tick and one record row is written per tick. Switch on: a front question fed once gives way to the next
unfed question, then to nothing. Temp record path; scholar.memo_peek is faked; no model, no live store."""
import json, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert ROOT in Path(core.__file__).resolve().parents, core.__file__
import core.profile as pr
pr.guard_path = lambda p: p
from core import scholar as sc
from nodes.idle_thought import attempt_deep_memory_question as m
assert ROOT in Path(m.__file__).resolve().parents, m.__file__

F = []
def check(l, c):
    print(("  ok   " if c else "  FAIL ") + l)
    if not c: F.append(l)

class S:
    def __init__(self, qs): self.background_curiosities = qs

A = "Why do mourning doves coo at dawn?"
B = "What colour is an Adelie penguin's plumage?"
C = "How does a river carve a canyon over time?"
stored = set()
sc.memo_peek = lambda q: q in stored

with tempfile.TemporaryDirectory() as d:
    m._LOG_F = Path(d) / "front.jsonl"
    rows = lambda: [json.loads(l) for l in m._LOG_F.read_text(encoding="utf-8").splitlines()] if m._LOG_F.exists() else []
    os.environ.pop("NASCENCE_DEEPMEM_FRONT_ONCE", None)
    os.environ.pop("NASCENCE_DEEPMEM_FRONT_RECORD", None)
    check("switch defaults off, record defaults on", not m.enabled() and m.record_enabled())

    # --- switch off: nothing changes, the count is recorded
    m._reset(); stored.clear(); stored.add(B)
    st = S([A, B, C])
    got = []
    for _ in range(5):
        q = m.attempt_deep_memory_question(st, A); got.append(q); m.mark_fed(q)
    r = rows()
    check("off: the front question every tick", got == [A] * 5)
    check("off: one row per tick", len(r) == 5 and all(x["switch"] is False and x["feed_question"] == A for x in r))
    check("off: front_fed counts the real feeds 0..4", [x["front_fed"] for x in r] == [0, 1, 2, 3, 4])
    check("off: question text is whole in the row", r[0]["front"] == A)
    check("off: simulation takes B (stored answer), then C, C again (no answer)",
          [x["would_feed"] for x in r] == [A, B, C, C, C])
    check("off: unfed others 2,2,1,1,1", [x["unfed_others"] for x in r] == [2, 2, 1, 1, 1])
    check("off: stored-answer flag on the would-feed", [x["would_feed_has_stored_answer"] for x in r] == [None, True, False, False, False])
    stored.add(C)
    m.attempt_deep_memory_question(st, A); m.mark_fed(A)
    m.attempt_deep_memory_question(st, A)
    r = rows()
    check("off: once C is fed in the simulation, nothing is left", r[-2]["would_feed"] == C and r[-1]["would_feed"] == "" and r[-1]["unfed_others"] == 0)

    # --- record switch off: no row, same answer
    os.environ["NASCENCE_DEEPMEM_FRONT_RECORD"] = "0"
    n0 = len(rows())
    check("record off: still the front question, no row", m.attempt_deep_memory_question(st, A) == A and len(rows()) == n0)
    os.environ.pop("NASCENCE_DEEPMEM_FRONT_RECORD", None)

    # --- switch on
    os.environ["NASCENCE_DEEPMEM_FRONT_ONCE"] = "1"
    m._reset(); stored.clear(); m._LOG_F.unlink()
    st = S([A, B, C])
    seq = []
    for _ in range(5):
        q = m.attempt_deep_memory_question(st, A); seq.append(q)
        if q: m.mark_fed(q)                       # every pick is fed
    check("on: A, B, C, then nothing, nothing", seq == [A, B, C, "", ""])
    r = rows()
    check("on: rows say switch on and the real pick", all(x["switch"] for x in r) and [x["feed_question"] for x in r] == seq)

    m._reset()
    seq = []
    for _ in range(6):
        q = m.attempt_deep_memory_question(st, A); seq.append(q)
        if q == A: m.mark_fed(q)                  # B and C never feed (no stored answer)
    check("on: an unfed B does not block C", seq == [A, B, C, B, C, B])

    m._reset()
    seq = []
    for _ in range(3):
        seq.append(m.attempt_deep_memory_question(st, A))   # the front never feeds
    check("on: a front question not yet fed is kept", seq == [A, A, A])

    # a question that leaves the list and comes back is fed again
    m._reset()
    m.attempt_deep_memory_question(S([A]), A); m.mark_fed(A)
    check("on: lone fed front -> nothing", m.attempt_deep_memory_question(S([A]), A) == "")
    m.attempt_deep_memory_question(S([B]), B); m.mark_fed(B)
    check("on: A returns after leaving the list -> fed again", m.attempt_deep_memory_question(S([A, B]), A) == A)

    # front moves to a question already fed while behind: not fed twice
    m._reset()
    st = S([A, B, C])
    for _ in range(2):
        m.mark_fed(m.attempt_deep_memory_question(st, A))   # A then B
    check("on: front moves to B (already fed) -> C", m.attempt_deep_memory_question(st, B) == C)

    # short questions are not candidates; duplicates count once
    m._reset()
    st = S([A, "short one", A, B])
    m.mark_fed(m.attempt_deep_memory_question(st, A))
    check("on: skips a short question and a duplicate", m.attempt_deep_memory_question(st, A) == B)
    check("on: unfed others counted once", rows()[-1]["unfed_others"] == 1)

    # fail-open
    class Bad:
        @property
        def background_curiosities(self): raise RuntimeError("boom")
    check("failure keeps the front question", m.attempt_deep_memory_question(Bad(), A) == A)
    check("empty front -> empty", m.attempt_deep_memory_question(S([]), "") == "")
    m.mark_fed(None); m.mark_fed("")
    os.environ.pop("NASCENCE_DEEPMEM_FRONT_ONCE", None)

# --- wiring in the node (source text only; the node is not run)
src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("_think calls the helper once", src.count("_bq = _dmq_part(state, _bq0)") == 1)
i = src.index("_bq = _dmq_part(state, _bq0)"); j = src.index("_bq = _bq0   # J-6542"); k = src.index("_cmemsvc.ask, \"curiosity\", _bq")
check("the fragment-store ask is back on the lingering question", i < j < k)
check("the feed is marked where the seed line is built", "_dmq_fed(question)" in src[src.index("def _flow_deep_memory"):][:900])
print("FAILED: %d" % len(F) if F else "ALL OK")
sys.exit(1 if F else 0)
