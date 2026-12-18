"""J-5926: the pre-fire check's wait grows with the prompt size; the prompt is never cut. No model call, no store."""
import asyncio, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import judge_panel as jp

assert jp.prefire_timeout(2400) == jp.CURIOSITY_PREFIRE_TIMEOUT          # small prompt: the old wait
assert jp.prefire_timeout(28500) == 190.0                                # largest in-window prompt seen
assert jp.prefire_timeout(90000) == jp.CURIOSITY_PREFIRE_TIMEOUT_MAX     # capped

seen = []
async def fake(session, url, system, user, timeout=None, num_predict=None):
    seen.append((len(system) + len(user), timeout, user))
    return {"support": "otter", "answerable": True, "unsupported_link": False, "why": "x"}, None, 0.1

real, jp._curiosity_prefire_ask = jp._curiosity_prefire_ask, fake
try:
    world = "From what I read: the otter " + "swims " * 3000
    asyncio.run(jp.score_curiosity_candidates(["q one", "q two"], "m", split=(world, "own")))
    assert all(t == jp.prefire_timeout(n) and t > 60 for n, t, _ in seen), seen[0][:2]
    assert world in seen[0][2]                                           # whole
    seen.clear()
    asyncio.run(jp.score_curiosity_candidates(["q one"], "m", split=(world, "own"), timeout=7))
    assert seen[0][1] == 7                                               # an explicit timeout still wins
finally:
    jp._curiosity_prefire_ask = real
print("OK")
