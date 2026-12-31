"""J-5607 stand check: record only. Temp paths only, fake model call."""
import asyncio, json, os, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import commitment_ledger as cl, flow_switch, profile
from nodes.idle_thought import after_thought_stand_check as sc

fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)

tmp = Path(tempfile.mkdtemp())
now = time.time()
old = now - 30 * 86400
long = "I will test the path with a twig. " * 60
active = [
    {"id": "new", "statement": "I will wait.", "load_bearing": True, "held_since": now},
    {"id": "ins", "statement": "Scar is repair tissue.", "load_bearing": True, "held_since": old - 9},
    {"id": "a", "statement": long, "load_bearing": True, "held_since": old - 5},
    {"id": "b", "statement": "I keep the lamp trimmed.", "load_bearing": True, "held_since": old},
]
af = tmp / "active.json"
af.write_text(json.dumps(active), encoding="utf-8")
cl._ACTIVE, cl._LEDGER, cl._SECOND_LOOK_LOG = af, tmp / "ledger.jsonl", tmp / "look.jsonl"
cl._SECOND_LOOK_LOG.write_text(json.dumps({"stand_id": "ins", "kind": "insight"}) + "\n", encoding="utf-8")
sc._LOG_F = tmp / "check.jsonl"
flow_switch._SWITCH_F = tmp / "sw.json"
profile.guard_path = lambda p: p          # temp paths only

calls = []
replies = [{"answer": "I do not hold it", "words": "x"}, {"answer": "", "words": ""}]
# D-1701: "a" answers on the first ask and is not asked again; "b" stays silent and may be asked again
async def fake(urls, system, user, **kw):
    calls.append((system, user))
    if not replies:
        raise RuntimeError("lane down")
    return replies.pop(0)

def run():
    asyncio.run(sc.after_thought_stand_check(fake, ["u"], {"cycle_id": "c1"}))

os.environ.pop("NASCENCE_FLOW_STAND_CHECK_V2", None)
run()
check("off: no call, no file", not calls and not sc._LOG_F.exists())

os.environ["NASCENCE_FLOW_STAND_CHECK_V2"] = "1"
run()
rows = sc._rows()
check("oldest non-insight asked, whole", rows[0]["stand_id"] == "a" and calls[0][1].endswith(long))
check("answer logged", rows[0]["answer"] == "do_not_hold" and rows[0]["record_only"])
check("stands untouched, no ledger event", json.loads(af.read_text(encoding="utf-8")) == active and not cl._LEDGER.exists())
run()
check("gap holds the next ask", len(calls) == 1)
os.environ["NASCENCE_STAND_CHECK_MIN_GAP_S"] = "0"
run()
run()
rows = sc._rows()
check("rotates; silence logged as none", rows[1]["stand_id"] == "b" and rows[1]["answer"] == "none")
check("order of answers swaps", [r["first"] for r in rows] == ["hold", "do_not_hold", "hold"] and calls[0][0] != calls[1][0])
check("error logged, silent stand asked again", rows[2]["answer"] == "error" and rows[2]["stand_id"] == "b")
check("answered stand not re-asked; rows carry the version", [r["stand_id"] for r in rows].count("a") == 1 and all(r["ask_version"] == 2 for r in rows))
check("no 'still', list or mistake in the prompt", not any(w in sc.ask_system(True).lower() for w in ("still", "list", "wrong")))

from nodes.idle_thought import after_thought_bind as b
replies.append({"answer": "I hold it"})
async def via_bind():
    await b.after_thought_bind("t", None, "m", fake, ["u"])
    await asyncio.gather(*list(b._bg_tasks))
asyncio.run(via_bind())
check("hooked from after_thought_bind", sc._rows()[-1]["answer"] == "hold")

sys.exit(1 if fails else 0)
