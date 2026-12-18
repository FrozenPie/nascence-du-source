"""J-5592: a rejected push (queue-full or rate-limited) must save the pruned queue, so one expiry is logged once."""
import sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import lane2

tmp = Path(tempfile.mkdtemp())
logged = []
lane2._DATA, lane2._HINTS, lane2._log = tmp, tmp / "lane2_hints.json", logged.append
lane2._push_reachability = lambda topic, now: (None, None)
kind, topic = next(iter(lane2.HINT_KINDS)), next(iter(lane2.HINT_TOPICS))
now = time.time()
old = {"pushed_ts": now - lane2.HINT_TTL_S - 60}
fresh = {"pushed_ts": now}
for reason, queue, pushes in (
        ("queue-full", [old] + [fresh] * lane2.HINT_MAX_QUEUE, []),
        ("rate-limited", [old], [now] * lane2.HINT_MAX_PUSH_PER_WINDOW)):
    logged.clear()
    lane2._save_hints({"queue": queue, "push_log": pushes})
    for _ in range(3):
        assert lane2.push_hint(kind, topic)["reason"] == reason
    assert sum(r["kind"] == "hint_expired" for r in logged) == 1, (reason, logged)
    assert lane2._load_hints()["expired_total"] == 1
print("OK J-5592")
