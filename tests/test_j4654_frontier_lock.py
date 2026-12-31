"""J-4654 (redo of J-4030, F-4721, F-5570): frontier mutators are thread-safe (module RLock) and follow_line's offload flag keeps the
loop responsive. Hermetic: _F / _F_LIGHT point at a tmp dir; no live data/."""
import asyncio, json, threading, time
from pathlib import Path
import pytest
from core import frontier as fr
from core import follow_line as fl


@pytest.fixture
def store(tmp_path, monkeypatch):
    p = tmp_path / "frontier.json"
    monkeypatch.setattr(fr, "_F", p)
    monkeypatch.setattr(fr, "_F_LIGHT", tmp_path / "frontier.light.json")
    monkeypatch.setattr(fr, "_F_LIGHT_DEFAULT", tmp_path / "frontier.light.json")
    monkeypatch.setattr(fr, "_SEM_SHADOW_LOG", tmp_path / "sem.jsonl")
    monkeypatch.setattr(fr, "FRONTIER_SEMANTIC_MERGE", "off")
    monkeypatch.setattr(fl, "SHADOW_LOG", tmp_path / "fl_shadow.jsonl")
    monkeypatch.setattr(fl, "_publish", lambda *a, **k: None)
    return p


def _word(n):
    import itertools
    a = "bcdfglmnprstv"; b = "aeiou"
    return "".join(a[(n // (13 ** k)) % 13] + b[(n // (5 ** k)) % 5] for k in range(4)) + "".join(chr(97 + (n * 7 + k * 3) % 26) for k in range(3))


def _q(tag, i):
    return "why does the %s %s %s %s happen near the mill" % (_word(i * 31 + ord(tag) * 977), _word(i * 17 + 5 + ord(tag)), _word(i * 53 + 11 + ord(tag) * 3), _word(i * 91 + 3 + ord(tag) * 5))


def _seed_big(p, n=20000):
    rows = [{"id": f"f{i}", "q": "faded old question number %d about nothing in particular " % i + "x" * 600,
             "status": "faded", "source": "curiosity", "t": 1.0} for i in range(n)]
    p.write_text(json.dumps({"questions": rows}), encoding="utf-8")
    return p.stat().st_size


def test_concurrent_no_lost_updates(store):
    _seed_big(store, 300)
    errs = []

    def w(tag):
        try:
            for i in range(12):
                fr.note_question_ex(_q(tag, i), "curiosity")
        except Exception as e:
            errs.append(e)
    ts = [threading.Thread(target=w, args=(c,)) for c in "abcd"]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert not errs
    texts = [q.get("q", "") for q in json.loads(store.read_text(encoding="utf-8"))["questions"]]
    for c in "abcd":
        for i in range(12):
            assert _q(c, i) in texts, (c, i)


def test_offload_flag_off_is_inline(store, monkeypatch):
    _seed_big(store, 50)
    monkeypatch.setattr(fl, "FOLLOW_LINE_OFFLOAD", False)
    ent = fr.note_question_ex("how do the glacier moraines carry boulders across the valley floor", "curiosity")
    fl._set_line(ent["id"], state="waiting")
    assert fr.get(ent["id"])["line"]["state"] == "waiting"        # synchronous: visible immediately


def test_offload_on_loop_lag_and_result(store, monkeypatch):
    size = _seed_big(store, 20000)
    assert size > 10_000_000
    ent = fr.note_question_ex("how do the glacier moraines carry boulders across the valley floor", "curiosity")
    qid = ent["id"]

    async def run(flag):
        monkeypatch.setattr(fl, "FOLLOW_LINE_OFFLOAD", flag)
        worst = 0.0
        stop = False

        async def ticker():
            nonlocal worst
            last = time.perf_counter()
            while not stop:
                await asyncio.sleep(0.01)
                now = time.perf_counter(); worst = max(worst, now - last - 0.01); last = now
        tk = asyncio.create_task(ticker())
        await asyncio.sleep(0.05)
        e = await fl.board_async(_q("Z", 1 if flag else 2), "curiosity")
        fl._set_line(qid, state="firing%s" % flag)
        await asyncio.sleep(1.5 if flag else 0.05)
        stop = True; await tk
        return worst, e
    lag_off, e0 = asyncio.run(run(False))
    lag_on, e1 = asyncio.run(run(True))
    assert e0 and e1
    time.sleep(0.5)
    with fr._LOCK:
        assert fr.get(qid)["line"]["state"] == "firingTrue"          # ordered, landed
    print("loop lag off=%.3fs on=%.3fs" % (lag_off, lag_on))
    assert lag_on < lag_off


def test_every_rmw_function_holds_the_lock(store):
    """Every public frontier function that load-modify-saves (the 21 of F-5570) is wrapped by @_locked or goes
    through _edit: while another thread holds _LOCK the call must block."""
    import inspect
    ent = fr.note_question_ex("how do the glacier moraines carry boulders across the valley floor", "curiosity")
    qid = ent["id"]
    calls = {
        "note_question_ex": lambda: fr.note_question_ex(_q("Q", 1), "curiosity"),
        "set_line": lambda: fr.set_line(qid, state="x"),
        "resolve": lambda: fr.resolve(qid),
        "fill_slot": lambda: fr.fill_slot(qid, "what", "t"),
        "attach_finding": lambda: fr.attach_finding(qid, "t", "x"),
        "attach_lookup_finding": lambda: fr.attach_lookup_finding(qid, "t", "x"),
        "note_attempt": lambda: fr.note_attempt(qid, False, "t"),
        "reopen": lambda: fr.reopen(qid),
        "mark_provisional": lambda: fr.mark_provisional(qid, "how", "why"),
        "set_down": lambda: fr.set_down(qid),
        "stamp_gate": lambda: fr.stamp_gate(qid, {"g": 1}),
        "record_pursuit": lambda: fr.record_pursuit(qid, True),
        "harvest_tablet": lambda: fr.harvest_tablet("what holds the mill wheel upright against the flood"),
        "open_questions": lambda: fr.open_questions(1),
        "open_question_for_seed": lambda: fr.open_question_for_seed(),
        "closeable_seed": lambda: fr.closeable_seed(),
        "resolve_if_addressed": lambda: fr.resolve_if_addressed("glacier moraines carry boulders across the valley floor"),
    }
    held = threading.Event(); release = threading.Event()

    def holder():
        with fr._LOCK:
            held.set(); release.wait(5)
    t = threading.Thread(target=holder); t.start(); held.wait(2)
    try:
        for name, call in calls.items():
            done = threading.Event()
            th = threading.Thread(target=lambda c=call: (c(), done.set()), daemon=True); th.start()
            assert not done.wait(0.15), name + " ran without taking the frontier lock"
    finally:
        release.set(); t.join()


def test_nonlive_write_error_propagates_with_flag_on(store, monkeypatch):
    from core import profile
    monkeypatch.setattr(fl, "FOLLOW_LINE_OFFLOAD", True)

    def boom(*a, **k):
        raise profile.NonLiveWriteError("fenced")
    monkeypatch.setattr(profile, "guard_path", boom)
    with pytest.raises(profile.NonLiveWriteError):
        fl._set_line("q1", state="x")


def test_board_async_flag_on_matches_board(store, monkeypatch):
    monkeypatch.setattr(fl, "enabled", lambda: True)
    monkeypatch.setattr(fl, "_ride", lambda *a, **k: None)
    monkeypatch.setattr(fl, "FOLLOW_LINE_OFFLOAD", True)
    e = asyncio.run(fl.board_async("why do the mill wheels stand upright in the flood", "asked"))
    assert e and fr.get(e["id"]) is not None
