"""cat_mind_shadow: log only, never blocks, never moves the cat. Ledger and flags redirected to a temp dir;
the model call is replaced, so nothing leaves this process. --live makes one real call to the Ramses hub."""
import random
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from core import cat, cat_mind_shadow as m, model_client, profile  # noqa: E402

B = {"hunger": 0.8, "energy": 0.9, "warmth": 0.5}
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


# not live + real ledger path: nothing is asked
check("non-live process asks nothing", m.after_bout({}, B, "hunt", True, "dusk", "clear", False, 1.0) is None)

tmp = Path(tempfile.mkdtemp())
m._LEDGER, m._FLAGS_F = tmp / "cat_mind_shadow.jsonl", tmp / "life_flags.json"
line = m.body_line(B, "dusk", True, True, True, cat.COLD_BAND, cat.HOT_BAND)
check("body line says hunger and fear wants", "wants food" in line and "wants to hide" in line)
check("exhausted offers sleep only", m.options({"energy": 0.1}, False) == ["sleep"])
check("injured offers no hunt", not {"hunt", "prowl"} & set(m.options(B, True, random.Random(1))))
check("parse json", m.parse('{"action": "go hunting"}', ["hunt", "doze"]) == "hunt")
check("parse refuses two", m.parse("go hunting or doze lightly", ["hunt", "doze"]) is None)

real = model_client.call_node
if "--live" not in sys.argv:
    async def fake(*a, **k):
        time.sleep(0.3)
        return '{"action": "go hunting"}'
    model_client.call_node = fake
else:
    # keep the real call's telemetry out of Du's data/
    from core import telemetry
    for n in ("log_llm_call", "log_thought_station", "log_llm_latency"):
        setattr(telemetry, n, lambda *a, **k: None)

state = {"harm": {}}
before = repr(state), repr(B)
t0 = time.time()
th = m.after_bout(state, B, "hunt", True, "dusk", "clear", False, t0)
check("returns at once", th is not None and time.time() - t0 < 0.2)
if th:
    th.join(40)
rows = m._LEDGER.read_text(encoding="utf-8").splitlines() if m._LEDGER.exists() else []
check("one row written", len(rows) == 1)
print("     ", rows[0] if rows else None)
check("state and body untouched", (repr(state), repr(B)) == before)
check("stale bout asks nothing", m.after_bout(state, B, "hunt", False, "dusk", "clear", False, t0) is None)
m._FLAGS_F.write_text('{"cat_mind_shadow": false}', encoding="utf-8")
check("flag off asks nothing", m.after_bout(state, B, "hunt", True, "dusk", "clear", False, t0) is None)
model_client.call_node = real
print("FAILED: " + ", ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
