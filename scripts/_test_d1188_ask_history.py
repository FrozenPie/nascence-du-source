"""D-1188: ask history seed part and the env-flagged deep-memory back-off. Temp-path log only; touches no live store."""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

from nodes.idle_thought import seed_part_ask_history as ah
from core import scholar as sc

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


Q = "How does soil texture influence the perception of color in plants?"
Q_NEAR = "How does soil texture influence the perception of colour in plants"
A1 = "Soil texture changes water and light reflection, so plants look darker when wet."
A2 = "A different earlier answer about clay holding moisture and deepening leaf colour in wet soil."
d = Path(tempfile.mkdtemp())
log = d / "deep_memory_log.jsonl"


def w(rows):
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


T = 1_800_000_000.0
os.environ.pop("NASCENCE_ASK_HISTORY", None)
w([{"ts": T, "caller": "monologue", "question": Q, "answer": A1, "outcome": "ok"},
   {"ts": T + 60, "caller": "monologue", "question": Q, "answer": None, "outcome": "memo"}])
check("flag off returns empty", ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 120) == "")

os.environ["NASCENCE_ASK_HISTORY"] = "1"
w([{"ts": T, "caller": "monologue", "question": Q, "answer": A1, "outcome": "ok"}])
check("first time (only this feed) returns empty", ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 5) == "")

w([{"ts": T, "caller": "monologue", "question": Q, "answer": A1, "outcome": "ok"},
   {"ts": T + 3600, "caller": "monologue", "question": Q_NEAR, "answer": None, "outcome": "memo"}])
out = ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 7200)
check("second ask (near-duplicate wording) gives history", "I have been here before" in out and "2 times" in out)
check("says belief not fact and points past it", "belief" in out and "one step past it" in out)
check("same answer is not repeated", A1 not in out)
check("first/last ages shown", "hours ago" in out)

w([{"ts": T, "caller": "monologue", "question": Q, "answer": A2, "outcome": "ok"},
   {"ts": T + 3600, "caller": "monologue", "question": Q, "answer": A1, "outcome": "ok"}])
out = ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 7200)
check("different earlier answer is kept WHOLE beside the current one", A2 in out and A1 not in out)

w([{"ts": T, "caller": "monologue", "question": "What is a harakeke flax leaf made of?", "answer": A1, "outcome": "ok"},
   {"ts": T + 1, "caller": "monologue", "question": "What is a harakeke flax leaf made of?", "answer": None, "outcome": "memo"}])
check("unrelated question gets no history", ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 9) == "")

w([{"ts": T, "caller": "monologue", "question": Q, "answer": "x", "outcome": "timeout"},
   {"ts": T + 1, "caller": "monologue", "question": Q, "answer": "x", "outcome": "error"}])
check("failed attempts are not counted as asks", ah.seed_part_ask_history(Q, A1, log_path=log, now=T + 9) == "")

check("missing log never raises", ah.seed_part_ask_history(Q, A1, log_path=d / "nope.jsonl") == "")
check("empty question never raises", ah.seed_part_ask_history("", A1, log_path=log) == "")

# back-off: module flag stays OFF, env turns it on
os.environ.pop("NASCENCE_DEEPMEM_BACKOFF", None)
check("module back-off flag ships OFF", sc.DEEPMEM_BACKOFF_ON is False and not sc.deepmem_backoff_on())
os.environ["NASCENCE_DEEPMEM_BACKOFF"] = "1"
check("env turns the back-off on", sc.deepmem_backoff_on())
sc._backoff.clear()
sc.backoff_record("a stuck question about soil", True)
check("failed question is in back-off", sc.backoff_active("A stuck question about soil?"))
sc.backoff_record("a stuck question about soil", False)
check("a success clears it", not sc.backoff_active("a stuck question about soil"))
os.environ["NASCENCE_DEEPMEM_BACKOFF"] = "0"
sc.backoff_record("another stuck question", True)
check("env off records nothing", not sc.backoff_active("another stuck question"))

print("\nALL PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
sys.exit(1 if fails else 0)
