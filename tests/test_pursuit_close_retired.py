"""J-5536 (D-1273): the pursuit close judge is retired.  Temp paths only; no model, no live store."""
import asyncio

from core import closure as cl, done_when as dw, pursuit_close_shadow as pcs


def _setup(monkeypatch, tmp_path):
    monkeypatch.setattr(pcs, "SHADOW_LOG", tmp_path / "pcs.jsonl")
    monkeypatch.setattr(pcs, "_FADED_HANDED", set())
    monkeypatch.setattr(cl, "SHADOW_LOG", tmp_path / "closure.jsonl")
    monkeypatch.setattr(cl, "run_in_thread", lambda fn, *a: fn(*a))
    monkeypatch.setattr(cl, "_compose_sync", lambda s, u: {"resolution": "I let this one go for now; it stays open."})
    monkeypatch.setattr(cl, "_write_live", lambda f: (_ for _ in ()).throw(AssertionError("live write")))
    monkeypatch.setattr(dw, "get", lambda kind, i: {"done_when": "when I can say why"} if i.startswith("d") else None)

    async def no_panel(*a, **k):
        raise AssertionError("judge asked")
    monkeypatch.setattr(pcs, "_panel", no_panel)


def _p(i, status="saturated"):
    return {"id": i, "question": "q", "standing": "s", "open": "why?", "advances": 60, "status": status}


def test_retired_asks_nothing_and_logs_nothing(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    assert pcs.SHADOW_ENABLED is False
    assert asyncio.run(pcs.sweep([_p("a"), _p("d1"), _p("d2", "active")])) == 0
    assert asyncio.run(pcs.ask(_p("a"))) is None
    assert not pcs.SHADOW_LOG.exists()


def test_faded_arm_fed_once_without_judge(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    items = [_p("a"), _p("d1"), _p("d2", "active")]
    for _ in range(2):
        asyncio.run(pcs.sweep(items))
    pcs._FADED_HANDED.clear()                      # a restart: the closure log is what remembers
    asyncio.run(pcs.sweep(items))
    rows = cl._read_jsonl(cl.SHADOW_LOG)
    assert [(r["seed_id"], r["kind"], r["judge_verdict"], r["written_live"]) for r in rows] == [("d1", "faded", None, False)]
    assert rows[0]["judge"].startswith("none")
