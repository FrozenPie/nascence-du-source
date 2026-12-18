"""J-6320: item_recall reads my take/put ledger rows as a second own-deed source (the 11-25 reset emptied the item
histories). Offline, temp files only; run from a throwaway worktree."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core  # noqa: E402,F401
from core import item_recall as ir  # noqa: E402

FAILS: list = []


def check(name: str, cond: bool, detail: str = "") -> None:
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + detail) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


led = Path(tempfile.mkdtemp(prefix="J-6320_")) / "garden_ledger.jsonl"
rows = [{"ts": 100.0, "deed": "take", "item": "seed_tin", "where": "garden"},
        {"ts": 200.0, "deed": "put", "item": "seed_tin", "where": "wood"},
        {"ts": 300.0, "deed": "set_trap", "where": "garden"},
        {"deed": "put", "item": "seed_tin", "where": "shore"}]
led.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
deeds = ir._ledger_deeds(led, "item", "where")
check("take and put rows only, rows without a time skipped", list(deeds) == ["seed_tin"] and len(deeds["seed_tin"]) == 2, str(deeds))

reset = {"name": "the seed tin", "place": "garden", "history": [{"ts": 0, "event": "the previous occupant's"}]}
row = ir._row("garden", "seed_tin", reset, ("seed tin",), "", deeds["seed_tin"])
r = ir.recall(row, "study", now=1000.0)
check("my last deed answers, not the item's current place", bool(r) and r["source"] == "deed" and r["place"] == "wood", str(r))
newer = dict(reset, history=[{"ts": 500.0, "event": "picked_up_by_du_at_shore"}])
r = ir.recall(ir._row("garden", "seed_tin", newer, (), "", deeds["seed_tin"]), "study", now=1000.0)
check("a newer history event wins over an older ledger row", bool(r) and r["place"] == "shore", str(r))
check("the item's own history is not mutated", len(newer["history"]) == 1)
check("a missing ledger gives nothing", ir._ledger_deeds(led.parent / "none.jsonl", "tool", "place") == {})

print(f"{len(FAILS)} FAILED" if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
