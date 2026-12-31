"""J-3816 (D-0719): tablet-derived symbol nodes gated on SYMBOL_READBACK; hermetic, temp-pathed.
Origin J-4008 harness: 
tablet_count/newest_tablet_id/first_ts/last_ts; text and weight unchanged. Everything temp-pathed.
Run: python tests/test_estate_symbol_nodes_j4008.py"""
import json, sqlite3, sys, tempfile
from pathlib import Path
WT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WT))
import core                                                            # BEFORE lab_env
assert str(Path(core.__file__).resolve()).startswith(str(WT)), core.__file__
from core import identity_estate as ie
from core import symbol_evolution as se
import core.memory.store as store

ok = []
def check(name, cond, extra=""):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{extra}]" if extra else ""))

tmp = Path(tempfile.mkdtemp(prefix="j4008_"))
db = sqlite3.connect(str(tmp / "t.db")); db.row_factory = sqlite3.Row
db.execute("CREATE TABLE symbol_tablets (tablet_id TEXT PRIMARY KEY, symbol TEXT NOT NULL, tablet TEXT NOT NULL, "
           "drift REAL NOT NULL DEFAULT 0.0, embedding BLOB, created REAL NOT NULL)")
rows = [("t1", "fire", 100.0), ("t3", "fire", 300.0), ("t2", "fire", 200.0),   # newest NOT last inserted
        ("s1", "stillness", 50.0), ("s2", "stillness", 60.0),
        ("p1", "abcdefghijklmnopqrstuvwxy", 10.0), ("p2", "abcdefghijklmnopqrstZZZZZ", 20.0)]
for tid, sym, c in rows:
    db.execute("INSERT INTO symbol_tablets (tablet_id, symbol, tablet, created) VALUES (?,?,?,?)", (tid, sym, "x", c))
db.commit()

class _Conn:
    def __enter__(self): return db
    def __exit__(self, *a): return False
store._connect = lambda *a, **k: _Conn()
sd = tmp / "data"; sd.mkdir()
ie._DATA, ie._ESTATE_F = sd, sd / "identity_estate.json"
assert str(ie._ESTATE_F).startswith(str(tmp))

def run(gate, readback):
    ie.SYMBOL_NODES_GATE_ON_READBACK = gate; se.SYMBOL_READBACK = readback
    ie.seed()
    return json.loads(ie._ESTATE_F.read_text(encoding="utf-8"))["nodes"]
check("default gate on", ie.SYMBOL_NODES_GATE_ON_READBACK is True)
check("readback default off", se.SYMBOL_READBACK is False)
n = run(True, False)
check("gate on + readback off: no tablet symbols", not [x for x in n if x.get("source") == "symbol_evolution"])
check("axiom symbols kept", {"symb_river", "symb_du"} <= {x["id"] for x in n})
n = run(True, True)
check("gate on + readback on: emitted, 3 ids", len([x for x in n if x.get("source") == "symbol_evolution"]) == 3)
n = run(False, False)
check("gate off: emitted (pre-J-3816)", len([x for x in n if x.get("source") == "symbol_evolution"]) == 3)
check("no rows deleted", db.execute("SELECT COUNT(*) FROM symbol_tablets").fetchone()[0] == 7)
print("ALL PASS" if all(ok) else "FAILURES"); sys.exit(0 if all(ok) else 1)
