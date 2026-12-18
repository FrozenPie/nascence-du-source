"""J-5355 offline test: cause split by hub / 24h / worst keys. No live stores."""
import json, os, tempfile, time
from core.judge_panel_causes import cause_view, load_rows, pulse_lines
now = time.time()
rows = [{"ts": now - 10, "key": "a", "how": "unavailable", "v1": None, "v2": None, "err1": "timeout", "err2": "parse"},
        {"ts": now - 20, "key": "a", "how": "unavailable", "v1": None, "v2": True, "err1": "timeout"},
        {"ts": now - 30, "key": "b", "how": "agreed", "v1": True, "v2": True},
        {"ts": now - 99999, "key": "b", "how": "unavailable", "v1": None, "v2": None, "err1": "http", "err2": "http"}]
v = cause_view(rows, rows, now)
assert v["by_hub"]["j1"] == {"n": 4, "null": 3, "causes": {"timeout": 2, "http": 1}}
assert v["last_24h"]["j2"]["causes"] == {"parse": 1} and v["last_24h"]["rulings"] == 3
assert v["worst_keys"] == [{"key": "a", "unavailable": 2, "rulings": 2}]
assert any("J1" in l for l in pulse_lines(v))
d = tempfile.mkdtemp(); p = os.path.join(d, "l.jsonl")
open(p, "w").write(json.dumps(rows[0]) + "\n\x00\x00\x00\n" + json.dumps(rows[2]) + "\n")
assert len(load_rows(p)) == 2
print("OK")
