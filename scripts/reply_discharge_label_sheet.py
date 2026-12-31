"""Blind correction labels for the reply_discharge shadow (J-6655). Read-only; prints to stdout; no model calls.

The shadow's cue label cannot see a real correction, so the label is made offline by a reader that is not one of Du's
models (Claude), from the reply and the next human turn only.

  python scripts/reply_discharge_label_sheet.py sheet            # non-stale rows, no prediction or signals shown
  python scripts/reply_discharge_label_sheet.py score labels.json  # {"<resolve_cycle_id first 8>": 0 or 1, ...}

Label 1 = the next turn tells the speaker that something the reply claimed, assumed or framed is wrong, however gently
("that is very true, but you are not ..."). Label 0 = agreement, a new topic, an answer to a question, or added
information that contradicts nothing in the reply.

Rows written before J-6655 hold 240 characters; the whole text is joined from data/founder_conversation_log.jsonl.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def rows(data: Path):
    log = {r.get("cycle_id"): r for r in _jsonl(data / "founder_conversation_log.jsonl")}
    out = []
    for r in _jsonl(data / "logs" / "reply_discharge_shadow.jsonl"):
        if r.get("stale"):
            continue
        reply = (log.get(r["pred_cycle_id"]) or {}).get("entity") or r["reply"]
        turn = (log.get(r["resolve_cycle_id"]) or {}).get("human") or r["next_turn"]
        out.append((r["resolve_cycle_id"][:8], reply, turn, r))
    return out


def auc(scored):
    pos = [p for p, y in scored if y]
    neg = [p for p, y in scored if not y]
    if not pos or not neg:
        return None
    return sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    data = ROOT / "data"
    if "--data" in argv:
        i = argv.index("--data")
        data = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if argv[:1] == ["sheet"]:
        for key, reply, turn, _ in rows(data):
            print(f"=== {key}\nREPLY: {reply}\nNEXT: {turn}\n")
        return 0
    if argv[:1] == ["score"] and len(argv) == 2:
        labels = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        got = [(r, int(labels[key])) for key, _, _, r in rows(data) if key in labels]
        scored = [(r["predicted"]["correction"], y) for r, y in got]
        n, k = len(got), sum(y for _, y in got)
        print(f"labelled {n}, corrections {k}, cue label positives {sum(r['actual_correction'] > 0 for r, _ in got)}")
        print(f"AUC p_correction vs labels: {auc(scored)}")
        if n:
            base = k / n
            print(f"Brier p_correction {sum((p - y) ** 2 for p, y in scored) / n:.3f}, "
                  f"base rate {sum((base - y) ** 2 for _, y in scored) / n:.3f}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
