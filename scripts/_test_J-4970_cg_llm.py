"""J-4970: LLM claim-status extractor for common_ground_shadow: flag off by default, rate gate, join, fail-open, hermetic."""
import sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import common_ground_shadow as cg
assert str(Path(cg.__file__).resolve()).startswith(str(ROOT)), cg.__file__
fails = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
check(cg.COMMON_GROUND_LLM is True, "flag shipped on (J-5240, 2026-12-01)")
H = "The garden gate is rusted shut. Nothing grows near the wall."   # J-6445: the extractor builds its claims from the turn itself
row = cg.build_row(H, "I will walk the garden gate path.", now=1.0)
d = {"claims": [{"id": "c1", "status": "corrected", "why": "x"}, {"id": "c2", "status": "bogus"}, {"id": "zz", "status": "user_said"}]}
r = cg.build_llm_row(row, d)
check(r["method"] == "llm_v1" and r["labelled"] == 1 and r["claims"][0]["llm_status"] == "corrected" and r["claims"][1]["llm_status"] is None, "join drops unknown ids/statuses")
cg.LLM_RATE = 1.0
check(cg._llm_rate_ok(time.time()) and not cg._llm_rate_ok(time.time()), "single-flight gate")
cg._llm_state["inflight"] = False; cg._llm_state["stamps"] = [time.time()] * cg.LLM_MAX_PER_HOUR
check(not cg._llm_rate_ok(time.time()), "hourly cap")
cg._llm_state.update(inflight=False, stamps=[])
# off: no thread (the shipped default is now on, so switch it off for this case)
cg.COMMON_GROUND_LLM = False
import threading; n = threading.active_count()
cg.after_exchange_llm(row, "h", "r"); check(threading.active_count() == n and not cg._llm_state["inflight"], "off = no thread")
check(cg.LLM_TIMEOUT_S >= 1500, "budget covers the dreamer hub (J-5575)")
import logging
warned = []
class _H(logging.Handler):
    def emit(self, rec): warned.append((rec.levelno, rec.getMessage()))
cg.logger.addHandler(_H())
# on, model unavailable: fail-open, slot freed, nothing written to live data
cg.COMMON_GROUND_LLM = True
tmp = Path(tempfile.mkdtemp()) / "x.jsonl"; cg.LLM_LEDGER = tmp; cg.LLM_URLS = ["http://127.0.0.1:1"]; cg.LLM_TIMEOUT_S = 2
cg.after_exchange_llm(row, H, "r")
for _ in range(60):
    if not cg._llm_state["inflight"]: break
    time.sleep(0.25)
check(not cg._llm_state["inflight"], "fail-open frees slot")
check(any(l == logging.WARNING and "extractor FAILED" in m and "Error" in m for l, m in warned), "failure logged at warning with the exception")
_thread = threading.Thread
def _boom(*a, **k): raise RuntimeError("no thread")
threading.Thread = _boom
cg.after_exchange_llm(row, "h", "r"); threading.Thread = _thread
check(not cg._llm_state["inflight"] and any("did not start" in m and "no thread" in m for _, m in warned), "start failure warns, frees slot")
# on, stubbed model: row appended
import core.model_client as mc
async def fake(*a, **k): return d
mc.call_node_json = fake
cg.after_exchange_llm(row, H, "r")
for _ in range(40):
    if tmp.exists(): break
    time.sleep(0.25)
check(tmp.exists() and "llm_v1" in tmp.read_text(encoding="utf-8"), "stubbed call appends one row")
sys.exit(1 if fails else 0)
