"""J-6171 (F-7206, no-cut rule): Rail C carries its pool candidates and its pick WHOLE, and core/life.py writes answer
lines whole to life_events.jsonl. Pure: no store is written (every reader is stubbed, embed=None)."""
import re
import sys
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from core import frontier, peers  # noqa: E402
from core import grounding_injection as gi  # noqa: E402

assert Path(gi.__file__).resolve().parent.parent == ROOT, gi.__file__
fails: list[str] = []


def ok(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond:
        fails.append(label)


NOW = time.time()
LONG = ("The gull walks the wet sand beside the old jetty and turns over a broken mussel shell with its bill. " * 8).strip()
assert len(LONG) > 600

p = gi.percept_from_life([{"kind": "answer", "line": LONG, "ts": NOW - 5}], NOW)
ok(p and p[0]["text"] == LONG, "percept candidate whole")

q = "Which shells does the gull at the Napier jetty carry up to drop on the rocks, " + "and on which tide, " * 20 + "in June?"
frontier.top_open = lambda k=3: [{"q": q, "source": "t"}]
f = gi._pool_frontier()
ok(f and f[0]["text"] == q, "frontier candidate whole")

peers._read_thread = lambda k: [{"from": k, "text": LONG, "ts": NOW}]
letter = gi._pool_letter()
ok(letter and letter[0]["text"] == LONG, "letter candidate whole")

state = types.SimpleNamespace(conversation_history=[{"human": LONG}], last_human_ts=NOW - 5)
c = gi._pool_conversation(state, NOW)
ok(c and c[0]["text"] == gi.conversation_ground(LONG) and len(c[0]["text"]) > 600, "conversation candidate whole")

pick, scored = gi.choose([{"pool": "percept", "text": LONG, "ref": 1}], {"modal_anchors": [], "modal_first_vec": None},
                         embed=None)
ok(pick and pick["text"] == LONG and scored[0]["text"] == LONG, "pick and scored candidate whole")

src = (ROOT / "core" / "life.py").read_text(encoding="utf-8")
cut = re.findall(r'"line": [^\n}]*\[:\d+\]', src)
ok(not cut, f"core/life.py slices no life_events line {cut}")

print("\nFAILED: %s" % fails if fails else "\nALL OK")
sys.exit(1 if fails else 0)
