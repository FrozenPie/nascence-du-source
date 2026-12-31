"""J-6216 / D-1530 (travis, 2026-12-15): a split on a key whose tiebreak seat has not passed a labelled reference
returns no verdict. Stub _ask, temp log, no model calls, nothing live written."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401
from core import judge_panel as jp  # noqa: E402
from core import follow_line as fl  # noqa: E402
assert Path(jp.__file__).resolve().parent.parent == ROOT, "imported the wrong tree"

tmp = Path(tempfile.mkdtemp(prefix="j6216_"))
jp._DATA, jp._LOG, jp._INPUTS_LOG = tmp, tmp / "judge_panel_log.jsonl", tmp / "judge_inputs_log.jsonl"
jp.JUDGE_2, jp.JUDGE_2_MODEL = "http://stub-judge2:11449", "stub-second-model"   # two voters, so a split can happen
OTHER = "http://stub-override:1"
VOTES, calls = {}, []


async def fake_ask(session, url, system, user, key, timeout=1, num_predict=200):
    calls.append(url)
    return VOTES[url], "stub why", None, 0.01


jp._ask = fake_ask


def run(key, v1, v2, v3=True, **kw):
    calls.clear()
    VOTES.update({jp.JUDGE_1: v1, jp.JUDGE_2: v2, jp.TIEBREAK: v3, OTHER: v3, kw.get("tiebreak_url") or OTHER: v3})
    return asyncio.run(jp.rule_detail("sys", "usr", key, context="j6216", **kw))


assert jp.REQUIRE_REFERENCED_TIEBREAK is True and jp.TIEBREAK_REFERENCE_PASSED == frozenset()

# 1. no seat has a pass: every split is no verdict, the tiebreak is not asked (shared seat, override, both directions)
for key in ("supported", "follows", "advances", "answers", "cuts"):
    for v1, v2 in ((True, False), (False, True)):
        d = run(key, v1, v2)
        assert d["verdict"] is None and d["how"] == "split_no_tiebreak" and d["tb_unreferenced"] is True, (key, d)
        assert d["why"] is None and d["hub3"] is None and len(calls) == 2, (key, d, calls)
for url in (jp._dreamer.judge1_url(), OTHER):
    d = run("metaphor", True, False, tiebreak_url=url)
    assert d["verdict"] is None and d["tb_unreferenced"] is True and len(calls) == 2, (d, calls)
assert asyncio.run(jp.rule("sys", "usr", "supported")) is None

# 2. agreement is untouched; a D-0530 constant key keeps its own marker
d = run("supported", True, True)
assert d["verdict"] is True and d["how"] == "agreed" and d["tb_unreferenced"] is False, d
d = run("held", True, False)
assert d["how"] == "split_no_tiebreak" and d["tb_skipped"] is True and d["tb_unreferenced"] is False, d

# 3. a pass is for one key on one seat with one model
jp.TIEBREAK_REFERENCE_PASSED = frozenset({("supported", jp.TIEBREAK, jp.TIEBREAK_MODEL)})
d = run("supported", True, False, False)
assert d["verdict"] is False and d["how"] == "tiebreak" and d["tb_unreferenced"] is False and calls[-1] == jp.TIEBREAK, d
assert run("follows", True, False)["how"] == "split_no_tiebreak"
assert run("supported", True, False, tiebreak_url=OTHER)["how"] == "split_no_tiebreak"
jp.TIEBREAK_REFERENCE_PASSED = frozenset({("supported", jp.TIEBREAK, "another-model")})
assert run("supported", True, False)["how"] == "split_no_tiebreak"
jp.TIEBREAK_REFERENCE_PASSED = frozenset({("metaphor", jp._dreamer.judge1_url(), jp._dreamer.judge1_model())})
assert run("metaphor", True, False, tiebreak_url=jp._dreamer.judge1_url())["how"] == "tiebreak"
jp.TIEBREAK_REFERENCE_PASSED = frozenset()

# 4. revert switch
jp.REQUIRE_REFERENCED_TIEBREAK = False
assert run("supported", True, False)["how"] == "tiebreak"
jp.REQUIRE_REFERENCED_TIEBREAK = True

# 5. logged row field and the status() count
rows = [json.loads(l) for l in jp._LOG.read_text(encoding="utf-8").splitlines()]
assert any(r.get("tb_unreferenced") for r in rows)
assert all("tb_unreferenced" not in r for r in rows if r["how"] != "split_no_tiebreak")
assert jp.status()["tb_unreferenced_24h"]["supported"]["no_verdict"] >= 2

# 6. D-0596 holds: a cuts split with no verdict is "no", not "partly" (partly would show the Against line)
cargo = {"grounds": [{"origin": "o", "text": "g"}], "against": {"text": "obj"}, "why": {"text": "w"},
         "consequences": [{"text": "c"}]}
VOTES.update({jp.JUDGE_1: False, jp.JUDGE_2: True})
out = asyncio.run(fl._judge("claim", cargo, "j6216q"))
assert out["c"] == "no" and out["c_how"] == "split_no_tiebreak" and out["c_split_not_cut"] is True, out
assert out["a"] == "partly" and out["b"] == "partly", out
print("J-6216 OK")
