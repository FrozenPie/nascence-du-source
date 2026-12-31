"""The Prompt Table and the code that renders from it agree (D-0770, J-6191). Read-only, no model.

  - every key named in core/ and nodes/ exists, and every line is used
  - each render call fills exactly the slots of its line
  - no revision that was ever recorded has changed or vanished (scripts/prompt_line_pins.json)
  - each line's station is a row of docs/prompt_registry.jsonl

A new line or revision is recorded with:  python scripts/_test_prompt_table_orphans.py --pin
`prompt_registry.py check` runs this (D-0770) with `--registry` set to the one live ledger, so a worktree's older copy
of it does not decide which stations exist.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from core import prompt_lines as pl  # noqa: E402

PINS = ROOT / "scripts" / "prompt_line_pins.json"
ALIASES = {"_plines", "prompt_lines"}
PREFIXES = {"idle.seed.lane2_cup.": ("next", "hour", "day")}     # keys built as prefix + name


def slots(text: str) -> set:
    return set(re.findall(r"\{(\w+)\}", text))


def used() -> tuple[set, list]:
    keys, bad = set(), []
    for d in ("core", "nodes"):
        for f in (ROOT / d).rglob("*.py"):
            src = f.read_text(encoding="utf-8-sig")
            if f.name == "prompt_lines.py" or "_plines" not in src and "prompt_lines" not in src:
                continue
            for n in ast.walk(ast.parse(src)):
                if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                        and isinstance(n.func.value, ast.Name) and n.func.value.id in ALIASES):
                    continue
                where = f"{f.relative_to(ROOT)}:{n.lineno}"
                if n.func.attr == "pool":
                    name = n.args[0].value
                    if name in pl.POOLS:
                        keys.update(pl.POOLS[name])
                    else:
                        bad.append(f"{where} unknown pool {name}")
                    continue
                named = [c.value for c in ast.walk(n.args[0])
                         if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value.startswith("idle.")]
                for k in named:
                    if k in PREFIXES:
                        keys.update(k + s for s in PREFIXES[k])
                    elif k not in pl.TABLE:
                        bad.append(f"{where} unknown key {k}")
                    else:
                        keys.add(k)
                        kw = {w.arg for w in n.keywords}
                        if n.func.attr == "render" and kw != slots(pl.text(k)):
                            bad.append(f"{where} {k}: call fills {sorted(kw)}, line has {sorted(slots(pl.text(k)))}")
                        if n.func.attr == "text" and slots(pl.text(k)):
                            pooled = any(k in members for members in pl.POOLS.values())
                            if not pooled:
                                bad.append(f"{where} {k}: text() on a line with slots")
    return keys, bad


def main() -> int:
    now = {k: [pl.content_hash(k, i) for i in range(1, len(line.revisions) + 1)] for k, line in pl.TABLE.items()}
    pins = json.loads(PINS.read_text(encoding="utf-8")) if PINS.is_file() else {}
    changed = [k for k, hashes in pins.items() if now.get(k, [])[:len(hashes)] != hashes]
    if "--pin" in sys.argv:
        if changed:
            print("FAIL not pinned: a recorded revision changed or vanished:", changed)
            return 1
        PINS.write_text(json.dumps(now, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        print(f"pinned {len(now)} lines")
        return 0
    keys, bad = used()
    ledger = (Path(sys.argv[sys.argv.index("--registry") + 1]) if "--registry" in sys.argv
              else ROOT / "docs" / "prompt_registry.jsonl")
    rows = [json.loads(x) for x in ledger.read_text(encoding="utf-8").splitlines()
            if x.strip()]
    stations = {r["id"] for r in rows}
    checks = [
        ("calls name existing lines and fill their slots", not bad, bad),
        ("every line is used", set(pl.TABLE) <= keys, sorted(set(pl.TABLE) - keys)),
        ("recorded revisions are unchanged", not changed, changed),
        ("every revision is recorded", pins == now, sorted(k for k in now if pins.get(k) != now[k])),
        ("every station is a registry row", all(x.station in stations for x in pl.TABLE.values()),
         sorted({x.station for x in pl.TABLE.values()} - stations)),
    ]
    fails = 0
    for name, ok, detail in checks:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
        fails += not ok
    print("ALL PASS" if not fails else f"{fails} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
