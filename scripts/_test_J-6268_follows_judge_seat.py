"""J-6268 / D-1563: the follows key can be seated on gemma :11442 behind a flag. Stub _ask, temp-path logs, no model, no live data."""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402,F401  (BEFORE lab_env)
from core import judge_panel as jp  # noqa: E402
from core import follows_judge_seat as seat  # noqa: E402

assert Path(jp.__file__).resolve().is_relative_to(ROOT), jp.__file__
tmp = Path(tempfile.mkdtemp(prefix="J-6268_"))
jp._DATA, jp._LOG, jp._INPUTS_LOG = tmp, tmp / "log.jsonl", tmp / "inputs.jsonl"
jp._capture_inputs = lambda *a, **k: None

CALLS = []


async def fake_ask(session, url, system, user, key, timeout=0, num_predict=0):
    CALLS.append(url)
    return True, "stub", None, 0.0


jp._ask = fake_ask


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    assert cond, name


def run(**kw):
    CALLS.clear()
    return asyncio.run(jp.rule_detail("s", "u", "follows", context="t", **kw))


os.environ.pop(seat.FLAG, None)
check("flag off: no override", seat.judge_url() is None)
os.environ[seat.FLAG] = "1"
os.environ["NASCENCE_DREAMER_ENGINE"] = "yi"
check("flag on but dreamer is not gemma: falls back", seat.judge_url() is None)
os.environ["NASCENCE_DREAMER_ENGINE"] = "gemma"
check("flag on + gemma: :11442", seat.judge_url() == "http://127.0.0.1:11442")
os.environ[seat.FLAG] = "0"
check("flag 0: off", seat.judge_url() is None)

r = run()
check("default call: unchanged seats", CALLS == [jp.JUDGE_1] if jp.seats_are_one_voter() else CALLS == [jp.JUDGE_1, jp.JUDGE_2])
r = run(judge_url="http://127.0.0.1:11442")
check("override: exactly one ask, on :11442", CALLS == ["http://127.0.0.1:11442"])
check("override: one_call, hub 11442, verdict from it", r["one_call"] and r["hub1"] == r["hub2"] == "11442" and r["verdict"] is True)

import inspect  # noqa: E402
from core import follow_line as fl  # noqa: E402
src = inspect.getsource(fl)
check("follow_line passes the seat only on the follows key", src.count("judge_url=_follows_seat.judge_url()") == 1
      and '"follows", context=f"follow_line:b:' in src)
print("ALL OK")
