"""J-5141: refs_earlier extract-then-check (v6, not wired). Fake panel; no model, no store writes."""
import asyncio
import sys
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
assert Path(core.__file__).resolve().parent.parent == TREE, core.__file__

from core import social_cognition_shadow as S  # noqa: E402

fails = 0


def check(cond, name):
    global fails
    fails += 0 if cond else 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name)


EARLIER = ["The lighthouse keeper never sleeps, I told you.", "Please answer slowly today. 静かな海"]
NOW = "What did you see in the garden?"
ok = lambda why, now=NOW: S.phrase_check(why, now, EARLIER)["ok"]
check(ok('1: "lighthouse keeper never sleeps"'), "real earlier phrase passes")
check(ok("message 2: Answer slowly, today"), "case and punctuation ignored")
check(S.phrase_check("2: lighthouse keeper", NOW, EARLIER)["number_matches"] is False, "wrong number is recorded")
check(ok("2: 静かな海"), "Japanese phrase")
check(not ok("1: the keeper sleeps"), "invented phrase fails")
check(not ok("1: lighthouse keeper", "Is the lighthouse keeper awake?"), "phrase also in current message fails")
check(not ok("1: keeper") and not ok("none") and not ok(None) and not ok("1: none"), "one word / none / empty fail")
check(not ok("1: light house") and not ok("1: house keeper never"), "no partial-word match")

long_text = "start " + "filler " * 400 + "the last words"
u = S._user_refs_v6(long_text, long_text, [long_text, "b"])
check(u.count("the last words") == 3 and "MESSAGE 2:" in u, "v6 prompt: whole text, numbered")
u5 = S._user("refs_earlier", long_text, long_text, [long_text])
check(u5.count("the last words") == 3 and " ..." not in u5, "v5 builder: nothing cut")
u4 = S._user_v4("clause_supported", long_text, long_text, [long_text])
check(u4.count("the last words") == 3, "v4 builder: nothing cut")


class Panel:
    def __init__(self, why):
        self.why, self.seen = why, None

    async def rule_detail(self, system, user, key, **kw):
        self.seen = system
        return {"verdict": True, "how": "agreed", "v1": True, "v2": True,
                "why": self.why, "why1": self.why, "why2": "1: not there at all"}


def run(why, v):
    p = Panel(why)
    return p, asyncio.run(S._rule(p, "refs_earlier", NOW, "r", EARLIER, "c", "", v))


p, r = run("1: lighthouse keeper", S.PROMPT_V6)
check(p.seen == S._SYS_REFS_V6 and r["verdict"] is True and r["v1"] is True and r["v2"] is False, "per-seat check")
p, r = run("1: something invented", S.PROMPT_V6)
check(r["verdict"] is False and r["raw"]["verdict"] is True, "unsupported true turns false, raw kept")
p, r = run("1: something invented", S.PROMPT_V)
check(p.seen == S._SYS["refs_earlier"] and r["verdict"] is True and "raw" not in r, "default path unchanged")
check(S.PROMPT_V == 7 and S.PROMPT_V6 == 6, "v6 not wired; default is v7")
import tempfile  # noqa: E402
from core import shadow_log  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    S._LOG = Path(td) / "s.jsonl"
    conv = Path(td) / "c.jsonl"
    conv.write_text("".join('{"ts": %d, "cycle_id": "c%d", "human": "h", "entity": "r"}\n' % (S.BACKFILL_SINCE_TS + i, i)
                            for i in (1, 2)), encoding="utf-8")
    shadow_log.append(S._LOG, {"cycle_id": "c1", "tracks_intent": True, "prompt_v": 5})
    seen = []

    async def fake(turns, i, backfill=False, prompt_v=None):
        seen.append(turns[i]["cycle_id"])
        return {}
    S.score_turn, real = fake, S.score_turn
    asyncio.run(S.sweep(conv_path=conv))
    S.score_turn = real
    check(seen == ["c2"], "default sweep does not re-score a v5 turn")
print("FAILS:", fails)
sys.exit(1 if fails else 0)
