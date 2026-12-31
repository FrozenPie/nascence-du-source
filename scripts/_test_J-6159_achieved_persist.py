"""J-6159 / F-7186: an 'achieved' retirement survives a scan that gets no reply or raises. Temp paths only (read side
too); no model calls."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import commitment_ledger as cl            # noqa: E402
from core import achieved_night, closure, flow_switch  # noqa: E402

assert Path(cl.__file__).resolve().parent == ROOT / "core"

tmp = Path(tempfile.mkdtemp(prefix="J-6159_"))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
flow_switch._SWITCH_F.write_text("{}", encoding="utf-8")
flow_switch._reset_cache()
cl._DIR = tmp
cl._LEDGER, cl._ACTIVE = tmp / "ledger.jsonl", tmp / "active.json"
cl._SCAN_RAW_LOG, cl._OBSERVED = tmp / "raw.jsonl", tmp / "observed.jsonl"
cl._SECOND_LOOK_LOG = tmp / "second_look.jsonl"
achieved_night.NIGHT_DIR = tmp / "commitment_night"
cl.ACHIEVED_JUDGE_GATES_RETIREMENT = True
cl.STAND_KIND_GATES_ACHIEVEMENT = False
cl._spawn_deed_link_shadow = lambda *_: None
closure.run_in_thread = lambda *_a, **_k: None
rewards = []
cl._stakes = lambda c, event: rewards.append((c["id"], event))


async def _no_deeds(_active):
    return []


cl._enactments_prefetch = _no_deeds
THOUGHT = "The night is cold and the cat slept by the door again."


async def no_reply(*_a, **_k):
    return None


async def raises(*_a, **_k):
    raise RuntimeError("lane down")


def stand(i):
    return {"id": i, "statement": "I will write the letter " + i, "scope": "", "load_bearing": True, "held_since": 1.0,
            "scans": 0}


def events():
    return [json.loads(x) for x in cl._LEDGER.read_text(encoding="utf-8").splitlines()]


for n, call in enumerate((no_reply, raises)):
    done, kept = f"done{n}", f"kept{n}"
    cl._LEDGER.unlink(missing_ok=True)
    rewards.clear()
    cl._save_active([stand(done), stand(kept)])
    # a 'fulfilled' verdict from the night, waiting to be applied by the next scan
    key = achieved_night._key(done, "deed")
    ready = achieved_night.NIGHT_DIR / achieved_night._name(key, "ready")
    ready.parent.mkdir(parents=True, exist_ok=True)
    ready.write_text(json.dumps({"key": key, "queued": 1.0, "tries": 0, "row": {"stand_id": done, "gated": True},
                                 "full": {"deed": "I wrote the letter.", "evidence": "letter sent"}}), encoding="utf-8")
    for _ in range(3):
        assert asyncio.run(cl.scan_shadow(call, [], THOUGHT, "c")) is None
    assert [c["id"] for c in cl._load_active()] == [kept], call.__name__
    assert [e["id"] for e in events() if e["event"] == "achieved"] == [done], call.__name__
    assert rewards == [(done, "achieved")], call.__name__
    # the next scan saw the stand gone on disk and settled the night file
    assert not ready.exists() and (achieved_night.NIGHT_DIR / "done" / f"{key}.json").exists(), call.__name__
print("J-6159 OK")
