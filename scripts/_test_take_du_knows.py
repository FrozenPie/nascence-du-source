"""P-0087 (founder 2026-12-09): the take is given only labelled material of mine and its reply is traced to it.
No model, no network: the hub is stubbed. Run: python scripts/_test_take_du_knows.py"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
import asyncio, json, sys, tempfile, types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import left_lane as LL, take_du_knows as TK  # noqa: E402

assert Path(LL.__file__).resolve().parent.parent == ROOT
LL._OUTCOME_LOG = Path(tempfile.mkdtemp()) / "o.jsonl"
LL._note_call = lambda *a, **k: None
sent, reply = [], {}


class _Resp:
    def raise_for_status(self): pass
    async def json(self): return {"message": {"content": json.dumps(reply)}}
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class _Sess(_Resp):
    def post(self, url, json=None, timeout=None):
        sent.append(json); return _Resp()


LL.aiohttp.ClientSession = _Sess
long_said = "The kettle is on the shelf. " + "word " * 600 + "end-marker."
state = types.SimpleNamespace(observation="Rain is on the window.", recent_inner_thoughts=[{"thought": "I wonder."}],
                              conversation_history=[{"ts": 0, "human": long_said, "entity": "I heard you."}])


def run(**r):
    reply.clear(); reply.update(r)
    return asyncio.run(LL.dispatch("How far is the moon?", input_type="human", state=state))


t = run(literal_ask="The speaker asks how far the moon is.", direct_answer="About 384,000 km.",
        key_facts=["The moon orbits the earth every 27 days.", "Rain is on the window."])
system, user = (m["content"] for m in sent[-1]["messages"])
assert "true in the world" not in system and "384,000" not in system
assert long_said in user and "what a person told me" in user and "[what I see right now]" in user
assert t["direct_answer"] is None and t["key_facts"] == ["Rain is on the window. [what I see right now]"], t
assert "384,000" not in LL.render(t) and "27 days" not in LL.render(t)
# a part of a sentence is not a quote; an ask carrying a new word is dropped
t = run(literal_ask="The speaker asks about the lunar distance.", direct_answer="on the shelf", key_facts=[])
assert t is None, t
t = run(literal_ask="The speaker asks how far the moon is.", direct_answer="The kettle is on the shelf.", key_facts=[])
assert t["direct_answer"].startswith("The kettle is on the shelf. [what a person told me"), t
reply.clear(); reply.update(literal_ask="What is 17 * 23?", direct_answer="wrong", key_facts=["Primes are odd."])
t = asyncio.run(LL.dispatch("What is 17 * 23?", input_type="human"))
assert t["direct_answer"] == "391" and "Primes" not in str(t), t
assert TK.known(None) == []
print("ALL PASS")
