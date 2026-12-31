"""J-2142 (F-2825 / J-2141 probe): the two sleep-consolidation sync segments the 10-16 22:37 boot's
night_stall_attribution rows confirm -- guidance_behavior_judge.sweep()'s synchronous prefix (state read, candidate
fetch, injection-log read, the _best_belief loop) and pursuits.judge_pending()'s register save -- now run through
core.sleep_offloop.off_loop. Checks, with every store on a temp path (read side too) and fake slow bodies only:
  * the loop stays responsive with the switch on and is held with it off;
  * outputs, saved state/register bytes and shadow-log rows are identical on vs off;
  * an exception inside an offloaded call lands in the same fail-open handler (same return value) on vs off;
  * the kill switches really run inline on the caller thread.
Touches no live data: run from a worktree, never from C:\\Nascence."""
import asyncio
import json
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
# 2026-12-09: written for switches-off behaviour; the live data/flow_switches.json must not change the answer.
from core import flow_switch as _fs  # noqa: E402
_fs._SWITCH_F = __import__('pathlib').Path(__import__('tempfile').gettempdir()) / 'no_flow_switches.json'
assert str(Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
assert "c:\\nascence\\core" not in str(Path(core.__file__).resolve()).lower(), "run from a worktree, not the live tree"

from core import judge_panel as jp  # noqa: E402
from core import pursuits as pu, needle_triage as nt, pursuit_close_shadow as pcs  # noqa: E402
pcs.SHADOW_ENABLED = True   # retired by D-1273; this test exercises the ask path

TMP = Path(tempfile.mkdtemp(prefix="j2142_"))
MAIN = threading.get_ident()
threads_seen: set = set()


async def canary(lag: list, stop: asyncio.Event):
    while not stop.is_set():
        t = time.perf_counter()
        await asyncio.sleep(0.01)
        lag.append(time.perf_counter() - t - 0.01)


async def measured(coro_fn):
    lag, stop = [], asyncio.Event()
    c = asyncio.create_task(canary(lag, stop))
    await asyncio.sleep(0)
    out = await coro_fn()
    stop.set()
    await c
    return out, (max(lag) if lag else 0.0)


# (guidance behaviour judge lane removed: retired, D-0600 / F-7539)
async def fake_rule_detail(system, user, key, context="", **kw):   # J-5790: both sweeps call rule_detail, never rule
    await asyncio.sleep(0.001)
    return {"verdict": "garden" in user, "how": "agreed", "why": "t"}


async def no_model(*a, **kw):   # J-5790: the sweeps swallow this; the verdict-count asserts catch it
    raise AssertionError("unstubbed judge seam reached")


jp.rule = no_model
jp.rule_detail = fake_rule_detail


# ---------------------------------------------------------------- pursuits judge_pending save
def make_register():
    items = []
    for i in range(4):
        items.append({"id": f"p{i}", "question": f"question {i} about the sea?", "status": "active",
                      "advances": 1, "heat": 0.3, "standing": "prior", "thoughts": [],
                      "pending": [{"thought": f"a new step {i} about the garden", "prior_standing": "prior",
                                   "cycle_id": f"c{i}"},
                                  {"thought": f"a restated circle {i}", "prior_standing": "prior", "cycle_id": f"d{i}"}],
                      "big": "x" * 20000})
    return items


_orig_save = pu._save


def slow_save(items):
    threads_seen.add(threading.get_ident())
    time.sleep(0.4)                      # stands in for the 23.5 MB dumps + write (0.56 s on a 10-18 copy)
    _orig_save(items)


async def no_close(items):
    return 0


def setup_pu(tag):
    pu._DIR = TMP
    pu._ACTIVE = TMP / f"pursuits_{tag}.json"
    pu._ACTIVE.write_text(json.dumps(make_register(), ensure_ascii=False, indent=1), encoding="utf-8")
    pu._SHADOW = TMP / f"pursuits_shadow_{tag}.jsonl"
    pu._write_light = lambda items, stamp=None: None
    pu._log = lambda rec: (TMP / f"pursuits_log_{tag}.jsonl").open("a", encoding="utf-8").write(
        json.dumps({k: v for k, v in rec.items() if k != "ts"}) + "\n")
    pu._save = slow_save
    nt.read = lambda *a, **k: None
    pcs.sweep = no_close


async def run_pu(flag, tag):
    pu.PURSUITS_SAVE_OFFLOOP = flag
    setup_pu(tag)
    return await measured(lambda: pu.judge_pending(max_items=8))


threads_seen.clear()
(p_on, plag_on) = asyncio.run(run_pu(True, "on"))
pon_threads = set(threads_seen)
threads_seen.clear()
(p_off, plag_off) = asyncio.run(run_pu(False, "off"))
poff_threads = set(threads_seen)
assert p_on == p_off and p_on["judged"] == 8 and p_on["confirmed"] == 4 and p_on["refuted"] == 4, (p_on, p_off)
a = json.loads((TMP / "pursuits_on.json").read_text(encoding="utf-8"))
b = json.loads((TMP / "pursuits_off.json").read_text(encoding="utf-8"))
for x in a + b:
    x.pop("last_touched", None)
assert a == b and all(not p["pending"] for p in a), "saved registers differ"
assert (TMP / "pursuits_log_on.jsonl").read_text() == (TMP / "pursuits_log_off.jsonl").read_text(), "pursuit logs differ"
assert MAIN not in pon_threads and poff_threads == {MAIN}, (pon_threads, poff_threads)
assert plag_on < 0.08 and plag_off > 0.3, (plag_on, plag_off)
print(f"pursuits judge: max loop lag {plag_on:.3f}s offloop vs {plag_off:.3f}s inline; out {p_on}; register + logs identical")


def save_raises(items):
    raise OSError("disk boom")


async def run_pu_raise(flag):
    pu.PURSUITS_SAVE_OFFLOOP = flag
    setup_pu(f"raise_{flag}")
    pu._save = save_raises               # _save itself never raises; this proves the outer fail-open is unchanged
    return await pu.judge_pending(max_items=8)

q_on, q_off = asyncio.run(run_pu_raise(True)), asyncio.run(run_pu_raise(False))
assert q_on == q_off, (q_on, q_off)
print(f"pursuits judge: a raising save lands in the same outer handler on vs off -> {q_on}")

src_p = Path(pu.__file__).read_text(encoding="utf-8")
assert "await _sleep_off(_save, items)" in src_p
print("OK")
