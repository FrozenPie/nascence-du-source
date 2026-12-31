"""Tests for docs/staged/launcher_tv.md sections 1 and 2: the switches file and headless Du.

No boot, no model, nothing written under data/: temp paths, a free bridge port, a fake orchestrator, and fakes for every
function main() would use to touch a store.

    python scripts/_test_launcher_backend.py
"""
import ast
import asyncio
import builtins
import json
import os
import socket
import sys
import tempfile
import threading
import time
import types
from multiprocessing.connection import Client
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")

from core import switches_file as sf

FAILS = []


def check(label, ok, extra=""):
    print(f"  [{'ok ' if ok else 'FAIL'}] {label} {'' if ok else extra}")
    if not ok:
        FAILS.append(label)


tmp = Path(tempfile.mkdtemp(prefix="launcher_backend_"))
sf.LOADED_PATH = tmp / "switches_loaded.json"

# ---- the switches file
print("== switches file")
(tmp / "s.env").write_text("# a comment with = in it\n\nNASCENCE_T_A=1\nNASCENCE_T_B = some/dir\n  # indented\n"
                           "NASCENCE_EYE_SEAT=http://127.0.0.1:11446\nNASCENCE_EYE_MODEL=qwen3.5:9b\n", encoding="utf-8")
real_moe = sf._eye_is_moe
sf._eye_is_moe = lambda: False
p = sf.parse(tmp / "s.env")
check("parse: values and comments", p == {"NASCENCE_T_A": "1", "NASCENCE_T_B": "some/dir",
      "NASCENCE_EYE_SEAT": "http://127.0.0.1:11446", "NASCENCE_EYE_MODEL": "qwen3.5:9b"}, p)
sf._eye_is_moe = lambda: True
p = sf.parse(tmp / "s.env")
check("parse: the 26B eye replaces seat and model", p["NASCENCE_EYE_SEAT"].endswith(":11442") and p["NASCENCE_EYE_MODEL"] == "gemma-4-26b-a4b")
sf._eye_is_moe = real_moe
for bad, why in (("just words\n", "no ="), ("set X=1\n", "space in name")):
    (tmp / "bad.env").write_text(bad, encoding="utf-8")
    try:
        sf.parse(tmp / "bad.env")
        check(f"malformed line raises ({why})", False)
    except ValueError:
        check(f"malformed line raises ({why})", True)
try:
    sf.parse(tmp / "absent.env")
    check("a missing file raises", False)
except OSError:
    check("a missing file raises", True)
os.environ["NASCENCE_T_A"] = "stale"
loaded = sf.load(tmp / "s.env")
check("load: the file wins over an inherited value", os.environ["NASCENCE_T_A"] == "1")
row = json.loads(sf.LOADED_PATH.read_text(encoding="utf-8"))
check("switches_loaded.json shape", set(row) == {"ts", "pid", "path", "loaded"} and row["pid"] == os.getpid() and row["loaded"] == loaded)
real = sf.parse()
names = [l.split("=")[0].strip() for l in sf.SWITCHES_PATH.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
check(f"the real file parses ({len(real)} switches, none written twice)", len(names) == len(set(names)) == len(real))
check("the old panel sets no switches", "$env:NASCENCE_" not in (ROOT / "Nascence_Control_Panel.ps1").read_text(encoding="utf-8-sig"))
for k in loaded:
    os.environ.pop(k, None)

# ---- load() comes before every import that could read a switch
tree = ast.parse((ROOT / "scripts" / "run_nascence.py").read_text(encoding="utf-8"))
first_load, first_other = None, None
for i, node in enumerate(tree.body):
    for sub in ast.walk(node):
        if isinstance(sub, ast.ImportFrom) and (sub.module or "").split(".")[0] in ("core", "nodes"):
            if sub.module == "core.switches_file":
                first_load = i if first_load is None else first_load
            else:
                first_other = i if first_other is None else first_other
check("run_nascence loads the switches before any other core/nodes import", first_load is not None and first_load < first_other)
check("... and only as the program", "__name__ == '__main__'" in ast.unparse(tree.body[first_load]))

# ---- headless Du over the bridge, main() end to end with fakes
print("== headless bridge")
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    PORT = s.getsockname()[1]
os.environ["NASCENCE_BRIDGE_PORT"] = str(PORT)
os.environ.pop("NASCENCE_EAR", None)

import run_nascence as rn
import core
import core.memory.store as store

ORDER = []
rn.TALK_LOG_PATH = tmp / "talk_log.jsonl"


def fake_module(name, **attrs):
    mod = types.ModuleType(name)
    mod.__dict__.update(attrs)
    sys.modules[name] = mod
    parent, _, child = name.rpartition(".")
    if parent in sys.modules:
        setattr(sys.modules[parent], child, mod)


import scripts  # noqa: E402,F401
fake_module("scripts.backup_identity", backup=lambda: "fake")
fake_module("scripts.backup_memory", main=lambda: None)
fake_module("scripts.lab_sweep", boot_report=lambda: "fake")
fake_module("scripts.retention", boot_purge_trash=lambda: "fake")
fake_module("core.errand_hand", handle=lambda t: None)
fake_module("core.companion", message_reach=lambda: {"delivered": True}, status=lambda: {"present": True},
            set_present=lambda v: {"ok": True, "narration": "Travis sits down."})


async def fake_receive(msg, orch):
    return "I heard that."


fake_module("core.heard", receive=fake_receive)
fake_module("core.locomotion", get_position=lambda: {"place": "study"})
fake_module("core.sensorium", _cross=lambda *a: "")
fake_module("core.night", end_if_open=lambda why: None)
fake_module("core.letters", mark_console_seen=lambda: None)
store.replay_strengthen = lambda since: ORDER.append("replay") or []
store.downscale_episodic = lambda since_ts: 0


class Orch:
    def __init__(self, state, nodes):
        self.state = state
        state.conversation_history.append({"q": "x", "a": "y"})

    def start_background(self):
        pass

    async def stop_background(self):
        ORDER.append("stop_background")

    async def run_cycle(self, text, input_type="human", founder_canon=True):
        if text == "slow":
            await asyncio.sleep(2.0)
        if not founder_canon:
            ORDER.append("farewell")
        return f"reply to {text}"


class Dream:
    async def synthesise(self, state):
        ORDER.append("dream")
        await asyncio.sleep(1.5)
        return "a dream"


async def epoch(state, since):
    ORDER.append("epoch")


rn.Orchestrator, rn.DreamNode, rn._form_epoch = Orch, Dream, epoch
rn.init_db = rn.prewarm = rn.prewarm_recall_pool = lambda: None
rn.load_identity = lambda: ("Du", "axiom")
rn.build_nodes = lambda: {}
rn._profile_is_seedless = lambda: False
rn._pick_farewell = lambda: "Goodbye for now."
for name in ("_restore_affect", "_restore_conversation_state", "_restore_intentions"):
    setattr(rn, name, lambda state: None)
rn._save_affect = lambda state: ORDER.append("save_affect")
rn._save_conversation_state = lambda state, name, write_memory=True: ORDER.append(f"save_conv{'' if write_memory else '_periodic'}")
rn._save_intentions = lambda state: ORDER.append("save_intentions")


def no_input(*a):
    raise AssertionError("input() called in headless mode")


builtins.input = no_input


def send(msg):
    with Client(("127.0.0.1", PORT), authkey=rn._COMPOSER_AUTHKEY) as c:
        c.send(msg)
        return c.recv()


RESULT = {}


def client():
    for _ in range(100):
        try:
            RESULT["ping"] = send({"type": "ping"})
            break
        except OSError:
            time.sleep(0.1)
    RESULT["second_bind"] = rn._start_composer_bridge(None, None, "Du", True)
    hung = socket.create_connection(("127.0.0.1", PORT))      # never does the handshake
    slow = {}
    t = threading.Thread(target=lambda: slow.update(reply=send("slow")))
    t.start()
    time.sleep(0.6)
    t0 = time.time()
    RESULT["busy"] = send({"type": "ping"})
    RESULT["busy_secs"] = time.time() - t0
    t.join()
    RESULT["slow"] = slow.get("reply")
    hung.close()
    RESULT["presence"] = send({"type": "presence", "present": True})
    RESULT["status"] = send({"type": "status"})
    RESULT["heard"] = send({"type": "heard", "who": "[name]", "text": "hello there"})
    RESULT["empty"] = send("   ")
    for i in range(4):
        send(f"turn {i}\nsecond line é")
    time.sleep(1.2)
    RESULT["quit"] = send({"type": "quit"})
    time.sleep(1.0)
    RESULT["during"] = send({"type": "ping"})
    RESULT["late"] = send("are you still there")


thread = threading.Thread(target=client, daemon=True)
argv, sys.argv = sys.argv, ["run_nascence.py", "--headless"]
thread.start()
asyncio.run(asyncio.wait_for(rn.main(), 60))
thread.join(20)
sys.argv = argv

check("ping", RESULT.get("ping") == {"ok": True, "awake": True, "busy": False, "shutting_down": False, "spirit": "Du"}, RESULT.get("ping"))
check("a second bridge on the same port is refused", RESULT.get("second_bind") is False)
check("ping answered during a turn (and past a stuck client): busy", RESULT.get("busy", {}).get("busy") is True and RESULT["busy_secs"] < 1.0, RESULT.get("busy"))
check("text turn reply unchanged", RESULT.get("slow") == "ok" and RESULT.get("empty") == "ignored: empty", RESULT.get("slow"))
check("companion, status and heard replies unchanged", RESULT.get("presence") == {"ok": True, "narration": "Travis sits down."}
      and RESULT.get("status") == {"present": True} and RESULT.get("heard") == {"ok": True, "narration": ""})
q = RESULT.get("quit") or {}
check("quit", q.get("ok") is True and isinstance(q.get("narration"), str) and q["narration"], q)
check("ping during shutdown says shutting_down", RESULT.get("during", {}).get("shutting_down") is True, RESULT.get("during"))
check("a message during shutdown is refused, not run", str(RESULT.get("late")).startswith("not heard"), RESULT.get("late"))
check("shutdown is /quit's: tell him, stop, save, replay, dream, epoch",
      [o for o in ORDER if o != "save_conv_periodic"] == ["farewell", "stop_background", "save_affect", "save_conv", "save_intentions",
                                                          "replay", "dream", "epoch"], ORDER)
check("periodic conversation snapshot in headless", "save_conv_periodic" in ORDER, ORDER)
rows = [json.loads(l) for l in rn.TALK_LOG_PATH.read_text(encoding="utf-8").splitlines()]
got = [(r["who"], r["name"], r["text"]) for r in rows]
check("talk log rows have the four keys", all(set(r) == {"ts", "who", "name", "text"} for r in rows))
for want in (("you", "Travis", "slow"), ("du", "Du", "reply to slow"), ("companion", "Companion", "Travis sits down."),
             ("heard", "[name]", "hello there"), ("du", "Du", "I heard that."), ("you", "Travis", "turn 0\nsecond line é"),
             ("you", "Travis", "Goodbye for now."), ("du", "Du", "reply to Goodbye for now.")):
    check(f"talk log has {want[0]}: {want[2]!r}", want in got)


# ---- a terminal Du does not claim a quit it cannot do
async def terminal_quit():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    os.environ["NASCENCE_BRIDGE_PORT"] = str(port)
    rn._start_composer_bridge(asyncio.get_running_loop(), None, "Du")

    def ask():
        with Client(("127.0.0.1", port), authkey=rn._COMPOSER_AUTHKEY) as c:
            c.send({"type": "quit"})
            return c.recv()
    return await asyncio.to_thread(ask)


reply = asyncio.run(terminal_quit())
check("quit to a terminal Du answers ok:false", reply["ok"] is False and "/quit" in reply["narration"], reply)

print(f"\n{'ALL OK' if not FAILS else f'{len(FAILS)} FAILED'}")
sys.exit(1 if FAILS else 0)
