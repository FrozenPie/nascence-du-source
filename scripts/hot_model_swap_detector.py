"""Hot-model swap detector (J-4159, D-0799).

Reads core/model_client.py as TEXT (no import, no side effects) and extracts the hot lane model:
_MODEL_FIELD and _MODEL_BY_BASE["11433"]. Compares with a recorded baseline
(data/hot_model_swap_baseline.json). A row is appended to data/hot_model_swap_events.jsonl ONLY when
the pair changes. The I-0075 swap-continuity lab job is gated on that file (--gate-rows 1).
First run with no baseline records the baseline and writes no event.

Usage: python scripts/hot_model_swap_detector.py [--source P] [--baseline P] [--events P] [--session S]
Exit 0 always on success; prints one line: BASELINE / UNCHANGED / SWAP.
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOT_PORT = "11433"


def read_hot_models(source: Path) -> dict:
    text = source.read_text(encoding="utf-8")
    m = re.search(r'^_MODEL_FIELD\s*=\s*"([^"]+)"', text, re.M)
    lane = re.search(r'^\s*"%s"\s*:\s*"([^"]+)"' % HOT_PORT, text, re.M)
    if not m or not lane:
        raise ValueError("could not parse _MODEL_FIELD / :%s lane from %s" % (HOT_PORT, source))
    return {"_MODEL_FIELD": m.group(1), "lane_%s" % HOT_PORT: lane.group(1)}


def run(source: Path, baseline: Path, events: Path, session: str = "") -> str:
    cur = read_hot_models(source)
    now = datetime.now(timezone.utc).isoformat()
    if not baseline.exists():
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_text(json.dumps({"models": cur, "recorded": now}, indent=1), encoding="utf-8")
        return "BASELINE"
    old = json.loads(baseline.read_text(encoding="utf-8"))["models"]
    if old == cur:
        return "UNCHANGED"
    events.parent.mkdir(parents=True, exist_ok=True)
    with events.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": now, "event": "hot_model_swap", "from": old, "to": cur, "session": session}) + "\n")
    baseline.write_text(json.dumps({"models": cur, "recorded": now}, indent=1), encoding="utf-8")
    return "SWAP"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(ROOT / "core" / "model_client.py"))
    ap.add_argument("--baseline", default=str(ROOT / "data" / "hot_model_swap_baseline.json"))
    ap.add_argument("--events", default=str(ROOT / "data" / "hot_model_swap_events.jsonl"))
    ap.add_argument("--session", default="")
    a = ap.parse_args()
    print(run(Path(a.source), Path(a.baseline), Path(a.events), a.session))
