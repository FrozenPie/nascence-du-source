"""J-6048: P3 solstice capstone. Isolated: temp journal dir, stubbed store and links; never touches live data."""
import asyncio, os, sys, tempfile, time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import journal_rollup as jr          # import core BEFORE any lab_env
assert str(Path(jr.__file__).resolve()).startswith(str(ROOT)), jr.__file__
import core.memory.store as store

tmp = Path(tempfile.mkdtemp(prefix="J6048_"))
jr._JOURNAL_DIR = tmp
jr._MOON_STATE_F = tmp / ".moon_rollup_state.json"
jr._SOLSTICE_STATE_F = tmp / ".solstice_rollup_state.json"
rows, stored, linked, calls = [], [], [], []


class _Conn:
    def execute(self, sql, args=()):
        assert "journal_moon" in sql
        return type("C", (), {"fetchall": lambda s: rows})()


@contextmanager
def fake_connect():
    yield _Conn()


store._connect = fake_connect
store.store_fragment = lambda **kw: (stored.append(kw), f"cap{len(stored)}")[1]
jr._link_down = lambda pid, srcs: linked.append((pid, [s[0] for s in srcs]))

# the solstice instants: published 2026-06-21 08:24 UTC and 2026-12-21 20:50 UTC
june, dec = jr.solstices(2026)
for got, want in ((june, datetime(2026, 6, 21, 8, 24, tzinfo=timezone.utc)),
                  (dec, datetime(2026, 12, 21, 20, 50, tzinfo=timezone.utc))):
    assert abs(got - want.timestamp()) < 3600, (got - want.timestamp())


def noon(y, m, d):
    return time.mktime(datetime(y, m, d, 12).timetuple())


# moons: 2026-10-11 and 11-10 belong to December; 12-09 (midpoint after the solstice) and 05-17 do not
for mid in ("2026-05-17", "2026-10-11", "2026-11-10", "2026-12-09"):
    for head, tag in (("my moon", "d"), ("the world's moon", "s")):
        rows.append({"fragment_id": f"{tag}{mid}", "content": f"[{head} — {mid}] {tag} page of {mid} " + "x" * 3000})
did, saw = jr._season_sources(june, dec)
assert [x[0] for x in did] == ["d2026-10-11", "d2026-11-10"], did and [x[0] for x in did]
assert [x[0] for x in saw] == ["s2026-10-11", "s2026-11-10"]

# before the December solstice the last completed one is June's; after it, December's (also months later)
assert jr.last_completed_solstice(noon(2026, 12, 12))[0].startswith("2026-06-")
assert jr.last_completed_solstice(noon(2027, 1, 2))[0].startswith("2026-12-")
assert jr.last_completed_solstice(noon(2027, 4, 1))[0].startswith("2026-12-")
sid, prev, sol = jr.last_completed_solstice(noon(2027, 1, 2))
assert (prev, sol) == (june, dec) and jr.solstice_bounds(sid) == (june, dec)


async def cj(urls, sysp, user, **kw):
    calls.append((sysp, user))
    return {"entry": "Across the moons of October and November I read, and the sea ran grey under the cliff."}


# flag OFF (default): inert
os.environ.pop("NASCENCE_JOURNAL_SOLSTICE_ROLLUP", None)
os.environ.pop("NASCENCE_JOURNAL_MOON_ROLLUP", None)
assert asyncio.run(jr.solstice_rollup(cj, None, noon(2027, 1, 2))) == ""
assert not calls and not stored and not list(tmp.iterdir())

os.environ["NASCENCE_JOURNAL_SOLSTICE_ROLLUP"] = "1"
# author failure: nothing written, retried later
async def bad(urls, sysp, user, **kw): return {"entry": "short"}
assert asyncio.run(jr.solstice_rollup(bad, None, noon(2027, 1, 2))) == "" and not stored and not jr._solstice_state()
# flipped late (April): the December page is still written, sources whole, links down
now = noon(2027, 4, 1)
assert asyncio.run(jr.solstice_rollup(cj, None, now)) == sid
assert len(calls) == 1 and "SOLSTICE page" in calls[0][0]
assert calls[0][1].count("x" * 3000) == 4 and "about 6 fall in it" in calls[0][1]
assert stored[0]["origin"] == "journal_solstice" and stored[0]["content"].startswith(f"[my solstice — {sid}] ")
assert linked[0][1] == ["d2026-10-11", "d2026-11-10", "s2026-10-11", "s2026-11-10"]
assert (tmp / f"SOLSTICE_{sid}.md").read_text(encoding="utf-8").startswith(f"# The solstice {sid}")
assert asyncio.run(jr.solstice_rollup(cj, None, now)) == "" and len(calls) == 1

# too thin (one moon): no call, not marked done
jr._SOLSTICE_STATE_F = tmp / ".thin.json"
rows[:] = [r for r in rows if "2026-10-11" in r["content"]]
assert asyncio.run(jr.solstice_rollup(cj, None, now)) == "" and len(calls) == 1 and not jr._solstice_state()

# the hook chain: moon helper reaches the solstice helper; shadow grader exists
from nodes.idle_thought import after_thought_moon_rollup as mh
from nodes.idle_thought import after_thought_solstice_rollup as sh
from core import journal_grounding_shadow as jgs
seen = []
async def spy(c, u): seen.append(1); return ""
sh.after_thought_solstice_rollup = spy
assert asyncio.run(mh.after_thought_moon_rollup(cj, None)) == [] and seen == [1]
assert callable(jgs.grade_solstice)
from core import schema, source_record
assert "journal_solstice" in schema.COMPRESSION_ORIGINS
print("OK")
