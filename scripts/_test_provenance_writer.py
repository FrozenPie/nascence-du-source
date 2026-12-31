"""D-1467 (docs/staged/provenance_labels.md): the writing model is recorded, and the teacher / pen friend labels name it.
Isolated empty db and temp files, no model server. LAB_ALLOW_CONTENTION=1 is fine.

Run: python scripts/_test_provenance_writer.py
"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import aiohttp  # noqa: E402
from core import (dreamer_engine, flow_switch, model_client, peers, provenance, source_record, teacher,  # noqa: E402
                  training_log)
from core.memory import store  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

LIVE = [ROOT / "data" / p for p in ("memory/nascence.db", "dream_log.jsonl", "teacher_state.json")]
LIVE += sorted((ROOT / "data" / "Correspondence").glob("*/thread.jsonl"))


def canary():
    return [(str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in LIVE if p.exists()]


LETTER = "The finches on the lower island carry heavier beaks than those I saw to the north of it."
HUMAN = "Travis says the kettle in the kitchen has been boiling over since early this morning."


class Reply:
    def __init__(self, url, body):
        self.url, self.body = url, body

    async def __aenter__(self):
        if ":11439" in self.url:
            raise aiohttp.ClientError("down")
        return self

    async def __aexit__(self, *a):
        return False

    def raise_for_status(self):
        pass

    async def json(self):
        return self.body


class Session:
    body: dict = {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    def post(self, url, **_kw):
        return Reply(url, Session.body)


def by(kind, ident):
    with store._connect() as c:
        if not c.execute("SELECT 1 FROM sqlite_master WHERE name='written_by'").fetchone():
            return None
        r = c.execute("SELECT model, server, share FROM written_by WHERE kind=? AND id=?", (kind, ident)).fetchone()
    return None if r is None else tuple(r)


before = canary()
with lab_env.isolate(db="empty"):
    store._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: n in ("source_record", "label_seed", "label_recall")
    model_client.aiohttp.ClientSession = Session
    tmp = Path(tempfile.mkdtemp())
    # J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
    import importlib as _il
    for _mn, _an in (("core.telemetry", "_CALLS"), ("core.telemetry", "_LAT"), ("core.telemetry", "_STATIONS"), ("core.arousal", "_LOG"), ("core.geometry_census", "_LOG"), ("core.provisions", "_F"), ("core.provisions", "_LOG"), ("core.sky_shadow", "_LOG"), ("core.world_objects", "_OBJECTS_F"), ("core.world_substrate", "_SUBSTRATE_F"), ("core.locomotion", "_POS_F")):
        _mo = _il.import_module(_mn)
        setattr(_mo, _an, type(getattr(_mo, _an))(tmp / Path(str(getattr(_mo, _an))).name))

    # failover: :11439 is down, the second server answers and is the one recorded
    Session.body = {"model": "falcon3:7b", "message": {"content": json.dumps({"letter": LETTER, "echo": HUMAN})}}
    got = asyncio.run(model_client.call_node_json(["http://127.0.0.1:11439", "http://127.0.0.1:11440"],
                                                  "system words", "Someone said: " + HUMAN))
    assert got["letter"] == LETTER
    f = store.store_fragment("(my letter to Ada) " + LETTER, origin="lived", context_stamp=False)
    assert by("fragment", f)[:2] == ("falcon3:7b", "http://127.0.0.1:11440"), by("fragment", f)
    # words that were in the prompt are not the model's; a percept is never attributed; nothing heard = no row
    assert by("fragment", store.store_fragment(HUMAN, origin="lived", context_stamp=False)) is None
    assert by("fragment", store.store_fragment(LETTER + " ", origin="sound", context_stamp=False)) is None
    assert by("fragment", store.store_fragment("something no model has ever said here", origin="lived",
                                               context_stamp=False)) is None

    # the raw-posted path (judge, take, essay seats)
    words = "A raw posted reply about the tide leaving a line of weed along the shingle."
    dreamer_engine.post_args("http://127.0.0.1:11437", {"messages": [{"role": "user", "content": "q"}]})
    dreamer_engine.chat_reply({"model": "granite3.1-moe:3b", "message": {"content": words}})
    assert source_record.who_wrote(words)["model"] == "granite3.1-moe:3b"

    # dreams, file rows, training rows
    assert source_record.dream("dream_1", [{"narrative": LETTER}])["written_by"]["model"] == "falcon3:7b"
    assert by("dream", "dream_1")[0] == "falcon3:7b"
    assert source_record.stamp({}, LETTER)["written_by"]["model"] == "falcon3:7b"
    assert "written_by" not in source_record.stamp({}, "words nobody generated at any time")
    training_log._LOG_DIR = tmp
    training_log._dir_ready = False
    training_log.profile.guard_path = lambda p: p
    training_log.log_example("n", "Someone said: " + HUMAN, {"a": 1})
    assert json.loads((tmp / "n.jsonl").read_text(encoding="utf-8"))["written_by"]["model"] == "falcon3:7b"

    # a record that cannot be written never blocks the memory
    real = source_record._BY_SCHEMA
    source_record._BY_SCHEMA = "THIS IS NOT SQL"
    g = store.store_fragment(LETTER + " Again.", origin="lived", context_stamp=False)
    assert g
    source_record._BY_SCHEMA = real

    # switch off: nothing noted, nothing written
    flow_switch.on = lambda n: False
    n = len(source_record._HEARD)
    source_record.heard("u", "m", "a reply that must not be kept anywhere at all", "p")
    assert len(source_record._HEARD) == n
    flow_switch.on = lambda n: n in ("source_record", "label_seed", "label_recall")

    # labels
    peers._CORR_DIR = tmp / "Correspondence"
    peers._append_thread("darwin", "darwin", LETTER)
    row = peers._read_thread("darwin")[-1]
    assert row["written_by"]["model"] == "falcon3:7b"
    name = peers.PERSONAS["darwin"]["name"]
    assert peers.letter_model(name, LETTER) == "falcon3:7b"
    head = peers.letter_heading("darwin", row)
    assert head == f"{name}'s letter to you (written through the model falcon3:7b; {name} may be wrong):\n\"", head
    assert "through the model falcon3:7b" in peers._thread_context("darwin", n=2, for_me=True)
    assert "through the model" not in peers._thread_context("darwin", n=2)
    assert provenance.tag("recall", "x", "peer_text", author=name, model="") == \
        f"({name} told me, through a model that was not recorded; may be wrong) x"
    assert provenance.tag("recall", "x", "peer_text", author=name) == f"({name} told me; may be wrong) x"
    assert teacher._label("x", "unsure", model="falcon3:7b") == \
        "(my teacher told me, through the model falcon3:7b; may be wrong; unsure) x"
    assert teacher._label("x", "unsure", "Travis") == "(Travis told me; may be wrong; unsure) x"
    assert peers.remember_inbound("darwin")
    with store._connect() as c:
        fid, content = c.execute("SELECT fragment_id, content FROM memory_fragments WHERE content LIKE "
                                 "'(a letter from%'").fetchone()
    assert content.startswith(f"(a letter from {name}) ({name} told me, through the model falcon3:7b; may be wrong) ")
    assert by("fragment", fid)[0] == "falcon3:7b"

assert canary() == before, "a live store changed"
print("ok: provenance writer + labels")
