"""J-6713: the own-mint bound, in memory only (no store is read or written)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import world_substrate as ws        # noqa: E402
from core import world_objects as wo          # noqa: E402

store = {f"study_item_book_{i}": ws.SubstrateObject(object_id=f"study_item_book_{i}", name="a book",
         location="study", object_class="study_item", causal_state={}, physical_state={}, causal_history=[])
         for i in range(ws._SPAWN_CAP)}
ws._load = lambda: store
ws._save = lambda: None
wo.ensure_record = lambda *a, **k: None
fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


check("core is this tree", Path(ws.__file__).resolve().parent.parent == ROOT)
ws._CAP_OWN_MINTS = False
check("flag off: full store mints nothing", ws.spawn_object("shell", "shore", seed="a") is None)
ws._CAP_OWN_MINTS = True
o = ws.spawn_object("shell", "shore", seed="a")
check("flag on: books do not use up the bound", o is not None)
check("the mint is counted", ws._own_mint_count(store) == 1)
o.location = "gone"
check("a gone find is not counted", ws._own_mint_count(store) == 0)
ws._SPAWN_CAP = 1
ws.spawn_object("shell", "shore", seed="b")
check("flag on: own mints are still bounded", ws.spawn_object("shell", "shore", seed="c") is None)
print("FAILS:", fails or "none")
sys.exit(1 if fails else 0)
