"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4945 (cut_everywhere bucket 1): prompt slices in core/left_lane.py and nodes/inner_monologue_node.py were swapped
for core.text_clip.clip_sentence. One site per file: a long text that ends in a sentence is no longer cut mid-word.
No live stores written, no network (the left-lane HTTP post is stopped at _note_call; the seed helper's store reads are
patched)."""
import asyncio, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

LONG = ("The colony splits when two queens are raised in the same season and the workers must choose a side. "
        "Afterwards the losing faction keeps foraging beside the winners and the old boundary slowly dissolves. ") * 20


def _tail_ok(snippet: str) -> bool:
    # ends at a sentence end with the ellipsis, or at a whole word: never inside a word of LONG
    body = snippet.rstrip("…").rstrip()
    return snippet.endswith("…") and (body.endswith(".") or body.split()[-1] in LONG.split())


def test_left_lane():
    from core import left_lane as ll
    seen = {}

    def _stop(payload=None, **kw):
        seen["user"] = payload["messages"][-1]["content"]
        raise RuntimeError("stop before any HTTP")
    ll._note_call = _stop
    res = asyncio.run(ll.grade_work("task", "ref", LONG))     # fail-open: returns None
    assert res is None
    work = seen["user"].split("His work to grade:\n", 1)[1]
    assert len(work) <= 2000 and _tail_ok(work), work[-60:]
    # the old slice would have ended mid-word at exactly 2000 chars
    assert LONG[:2000] != work


def test_inner_monologue():
    from core import frontier
    from nodes import inner_monologue_node as imn
    frontier.open_question_for_seed = lambda *a, **k: {"q": LONG}
    node = object.__new__(imn.InnerMonologueNode)
    node._fetch_divergent_seed = lambda *a, **k: None
    random.random = lambda: 0.9
    random.choice = lambda seq: seq[0]
    out = node._develop_or_branch_seed(5)
    q = out.split('open -- "', 1)[1].split('". Chase THAT', 1)[0]
    assert len(q) <= 150 and _tail_ok(q), q[-60:]
    assert LONG[:150] != q


if __name__ == "__main__":
    test_left_lane(); print("left_lane ok")
    test_inner_monologue(); print("inner_monologue ok")
    print("PASS")
