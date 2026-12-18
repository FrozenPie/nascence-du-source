"""J-6388: dream questions and T4 verdicts keep their origin ids. Temp stores, no model calls.

Run: python scripts/_test_J-6388_origin_ids.py
"""
import asyncio
import json
import sqlite3
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, frontier, left_lane, source_record  # noqa: E402
from core.memory import store  # noqa: E402
from nodes.dream_node import DreamNode  # noqa: E402
from nodes.subconscious_node import SubconsciousNode  # noqa: E402
sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

with lab_env.isolate(db="empty"):
    store._embed = lambda *_a, **_k: None
    flow_switch.on = lambda n: n == "source_record"
    tmp = Path(tempfile.mkdtemp(prefix="J-6388_"))
    frontier._F = tmp / "frontier.json"
    frontier._F_LIGHT = tmp / "frontier.light.json"
    frontier._semantic_match = lambda *a, **k: None
    frontier._answered_match = lambda *a, **k: None

    node = NS(_dream_id="dream_111")
    scenes = [{"symbols": ["the river", "door"]}]
    DreamNode._ground_symbols(node, scenes)
    node._dream_id = "dream_222"
    DreamNode._ground_symbols(node, scenes)          # the same questions met again add no second source
    with store._connect() as c:
        rows = c.execute("SELECT sources FROM source_state WHERE kind='question'").fetchall()
        edges = c.execute("SELECT * FROM memory_edges WHERE 1").fetchall()
    assert len(rows) == 2, rows
    assert all([s[:2] for s in json.loads(r[0])] == [["dream", "dream_111"]] for r in rows), rows
    assert len(edges) == 2, len(edges)

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE memory_fragments (fragment_id, content, timestamp, origin)")
    for i in range(5):
        db.execute("INSERT INTO memory_fragments VALUES (?,?,?,?)", (f"f{i}", "I am here", 10.0 + i, "inner_thought"))

    async def judge(*_a, **_k):
        return {"integrated": True, "confidence": 0.9}
    left_lane.judge_lived_integration = judge
    real = sqlite3.connect
    sqlite3.connect = lambda *a, **k: db
    try:
        verdict = asyncio.run(SubconsciousNode._judge_lived_integration(NS(), {"started_ts": 0}))
    finally:
        sqlite3.connect = real
    assert verdict["evidence_fragment_ids"] == ["f4", "f3", "f2", "f1", "f0"], verdict
print("PASS J-6388")
