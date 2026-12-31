"""J-5815: the symbol tablet model call is retired (P-0067, 2026-12-09). Rewritten from the J-3808 cutoff test:
a due tablet makes no model call and stores nothing, and the observer gets one row. Offline, temp sink."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core                                              # noqa: E402
assert TREE in Path(core.__file__).resolve().parents, core.__file__
from core import model_client as mc                      # noqa: E402
from core import observer_sink                           # noqa: E402
from core import symbol_evolution as se                  # noqa: E402

calls, stored = [], []


async def _no_model(*a, **k):
    calls.append(a)
    return {"tablet": "x"}


mc.call_node_json = mc.call_node = _no_model
se.memory_store.store_symbol_tablet = lambda *a: stored.append(a) or "id"
observer_sink._SINK_F = Path(tempfile.mkdtemp(prefix="j5815_")) / "judge_verdicts.jsonl"

eng = se.SymbolEvolutionEngine.__new__(se.SymbolEvolutionEngine)
eng._base_urls = []
asyncio.run(eng.write_tablet(None, "fire", 0.5, "ctx"))
rows = [json.loads(x) for x in observer_sink._SINK_F.read_text(encoding="utf-8").splitlines()]
assert calls == [] and stored == [], (calls, stored)
assert len(rows) == 1 and rows[0]["verdict"] == "tablet_due_not_written", rows
assert rows[0]["payload"] == {"symbol": "fire", "drift": 0.5}, rows
assert not hasattr(se, "call_node_json"), "symbol_evolution imports a model call again"
print("ok")
