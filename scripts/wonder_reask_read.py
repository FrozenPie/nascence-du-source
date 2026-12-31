"""J-5292: read the WONDER_REASK shadow log against the asked-wonder baseline. Read-only, no model, no hub.

Window = from the first re-ask call onward. "before" is the asked stream as it is; "after" is the same stream with
each re-ask that would have been asked added in. A repeat is Jaccard >= 0.5 against any earlier asked wonder (any age),
the measure behind the 0.331 baseline (F-6114).

    python scripts/wonder_reask_read.py [--would-ask PATH] [--reask PATH]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.lane2_wonder_reask import asked_repeat_share  # noqa: E402


def load(path: Path) -> list:
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            r = json.loads(line)
            r["ts"] = float(r["ts"])
            rows.append(r)
        except Exception:
            pass
    return rows


def window_share(rows: list, start: float) -> dict:
    """Repeat share of the asked rows at or after `start`, with everything earlier counted as history."""
    rows = sorted(rows, key=lambda r: r["ts"])
    every = asked_repeat_share(rows)
    pre = asked_repeat_share([r for r in rows if r["ts"] < start])
    n, rep = every["asked"] - pre["asked"], every["repeats"] - pre["repeats"]
    return {"asked": n, "repeats": rep, "share": round(rep / n, 3) if n else None}


def summarise(wonders: list, reasks: list) -> dict:
    out = {"asked_all_time": asked_repeat_share(sorted(wonders, key=lambda r: r["ts"]))}
    called = [r for r in reasks if r.get("called")]
    if not called:
        out["reask"] = "no re-ask rows yet"
        return out
    start = min(r["ts"] for r in called)
    stand_ins = [{"ts": r["ts"], "wonder": r.get("new_wonder"), "would_ask": True} for r in called if r.get("would_ask")]
    causes: dict = {}
    for r in called:
        causes[str(r.get("cause") or "ok")] = causes.get(str(r.get("cause") or "ok"), 0) + 1
    out["reask"] = {"calls": len(called), "causes": causes, "would_ask": len(stand_ins),
                    "lexical_repeat": sum(1 for r in called if r.get("lexical_repeat")),
                    "days": round((max(r["ts"] for r in called) - start) / 86400.0, 2)}
    out["window_before"] = window_share(wonders, start)
    out["window_after"] = window_share(wonders + stand_ins, start)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--would-ask", type=Path, default=ROOT / "data" / "lane2_would_ask.jsonl")
    ap.add_argument("--reask", type=Path, default=ROOT / "data" / "lane2_wonder_reask.jsonl")
    a = ap.parse_args()
    print(json.dumps(summarise(load(a.would_ask), load(a.reask)), indent=2))


if __name__ == "__main__":
    main()
