"""D-1528: every letter attempt is accounted for. Temp folders, stubbed model, no network."""
import asyncio
import json

from core import peers, peer_letter_outcome as plo


def _setup(monkeypatch, tmp_path):
    monkeypatch.setattr(peers, "_CORR_DIR", tmp_path / "Correspondence")
    monkeypatch.setattr(peers, "_PEER_LETTER_QUALITY_LOG", tmp_path / "quality.jsonl")
    return tmp_path / plo.NAME


def _rows(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def test_refused_letter_is_recorded_and_flagged(monkeypatch, tmp_path, caplog):
    log = _setup(monkeypatch, tmp_path)
    from core import peer_letter_notes as notes

    async def refuse(*a, **k):
        raise notes.NotesFailed("letter prompt bigger than the window")

    monkeypatch.setattr(notes, "on", lambda: True)
    monkeypatch.setattr(notes, "thread_for_letter", refuse)
    monkeypatch.setattr(peers, "_du_world_context", lambda: "")
    with caplog.at_level("WARNING", logger="nascence"):
        assert asyncio.run(peers.deliver_daily("darwin", force=True)) is False
    row = _rows(log)[-1]
    assert row["sent"] is False and "bigger than the window" in row["why"]
    assert "NO LETTER from darwin" in caplog.text
    lines, flags = plo.lines(log)
    assert "NOT SENT 1 time(s)" in lines[0] and flags


def test_crash_is_recorded(monkeypatch, tmp_path):
    log = _setup(monkeypatch, tmp_path)

    async def boom(persona, *, force):
        raise RuntimeError("x")

    monkeypatch.setattr(peers, "_deliver_daily", boom)
    try:
        asyncio.run(peers.deliver_daily("darwin", force=True))
    except RuntimeError:
        pass
    assert "RuntimeError" in _rows(log)[-1]["why"]


def test_sent_clears_the_flag_and_not_due_writes_nothing(monkeypatch, tmp_path):
    log = _setup(monkeypatch, tmp_path)
    plo.record(log, "darwin", False, "w")

    async def ok(persona, *, force):
        return True

    monkeypatch.setattr(peers, "_deliver_daily", ok)
    assert asyncio.run(peers.deliver_daily("darwin")) is True
    lines, flags = plo.lines(log)
    assert flags == [] and "last sent" in lines[0]

    async def not_due(persona, *, force):
        plo.why(plo.NOT_DUE)
        return False

    monkeypatch.setattr(peers, "_deliver_daily", not_due)
    n = len(_rows(log))
    assert asyncio.run(peers.deliver_daily("darwin")) is False
    assert len(_rows(log)) == n
