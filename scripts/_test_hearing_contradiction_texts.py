"""The SOLIDIFY judges get the tension's own member texts, whole (founder 2026-12-09). No model, no network, lab DB."""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import left_lane, provisional_identity as pi          # core BEFORE lab_env (path hijack)
from core.memory import store
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate

sent = []


class _Resp:
    def raise_for_status(self): pass
    async def json(self): return {"message": {"content": json.dumps({"integrated": False, "confidence": 0.9, "reason": "x"})}}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Session:
    def post(self, url, json=None, timeout=None):
        sent.append(json)
        return _Resp()
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


left_lane.aiohttp.ClientSession = _Session
left_lane._note_call = lambda *a, **k: None

LONG = "I hold that the river is me. " * 60

import tempfile as _tf
from pathlib import Path
# J-6587 (F-7837): the test fence refused these live-file writes; each store now points at a temp path.
import importlib as _il
for _mn, _an in (("core.telemetry", "_LAT"),):
    _mo = _il.import_module(_mn)
    setattr(_mo, _an, type(getattr(_mo, _an))(Path(_tf.mkdtemp()) / Path(str(getattr(_mo, _an))).name))
with isolate(db="empty", also=[(pi, ["_PROV", "_LOG"])]):
    with store._connect() as c:
        for eid, ts, src, draft, corr in (
                ("a", 1.0, "unresolved_thought", LONG, ["unresolved: x"]),
                ("b", 2.0, "critic_rejection", "I am only stone.", ["you also said you flow"]),
                ("c", 3.0, "prediction_error", "On factual_recall: I felt 0.85 but measured 0.50", ["prediction_error:y"])):
            c.execute("INSERT INTO shadow_events (event_id,timestamp,cycle_id,raw_input,rejected_draft,corrections,source) "
                      "VALUES (?,?,?,?,?,?,?)", (eid, ts, "t", "t", draft, json.dumps(corr), src))
    texts = pi.contradiction_texts(["c", "b", "a"])
    assert len(texts) == 2 and texts[0] == LONG.strip(), texts          # whole, oldest first, gauge row left out
    assert "you also said you flow" in texts[1] and "unresolved: x" not in texts[0]
    rec = pi.open_probation("new self", "unresolved: x", "old self", "unresolved: x", {}, now=time.time(),
                            excluded_texts=texts)
    assert rec["excluded_texts"] == texts and pi.current()["excluded_texts"] == texts
    asyncio.run(left_lane.judge_lived_integration("old self", "unresolved: x", ["I think"] * 4, texts))
    assert len(sent) == 2 and all(LONG.strip() in p["messages"][1]["content"] for p in sent)
    sent.clear()
    asyncio.run(left_lane.judge_lived_integration("old self", "unresolved: x", ["I think"] * 4))
    assert "The contradiction itself" not in sent[0]["messages"][1]["content"]
print("PASS")
